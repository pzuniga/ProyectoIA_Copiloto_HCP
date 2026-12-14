import assert from 'node:assert/strict'
import test from 'node:test'
import { consultarAsistente } from '../src/api/cliente.js'
import { agregarTurno, nuevaConversacion, paraConsulta } from '../src/utilidades/memoria.js'

function ejemplo(id) {
  return {
    id, pregunta: 'Consulta ' + id,
    resultado: { respuesta: 'Respuesta ' + id, citas: [{ fragmento: 'privado' }], metricas: { k: 3 } },
  }
}

test('Conserva los cinco últimos intercambios sin alterar la sesión anterior', () => {
  const vacia = nuevaConversacion()
  let memoria = vacia
  for (let i = 1; i <= 7; i++) memoria = agregarTurno(memoria, 'ia', ejemplo(i))
  assert.deepEqual(memoria.ia.map(t => t.id), [3, 4, 5, 6, 7])
  assert.deepEqual(vacia.ia, [])
  assert.deepEqual(memoria.local, [])
})

test('Otra pestaña y una nueva conversación empiezan sin historial', () => {
  let a = nuevaConversacion()
  const b = nuevaConversacion()
  a = agregarTurno(a, 'local', ejemplo(1))
  a = agregarTurno(a, 'ia', ejemplo(2))
  assert.equal(a.ia.length, 1)
  assert.deepEqual(b, { local: [], ia: [] })
  a = nuevaConversacion()
  assert.deepEqual(a, b)
})

test('Envía únicamente los textos del modo elegido sin citas, metadatos ni documentos', async (t) => {
  const peticion = t.mock.method(globalThis, 'fetch', async () =>
    Response.json({ respuesta: 'Respuesta pública', citas: [] }))
  const local = agregarTurno(nuevaConversacion(), 'local', ejemplo('privado'))
  const ambos = agregarTurno(local, 'ia', ejemplo('pública'))
  await consultarAsistente('¿Qué datos?', 'ia', undefined, ambos.ia)
  const cuerpo = JSON.parse(peticion.mock.calls[0].arguments[1].body)
  assert.deepEqual(cuerpo.historial, [{ pregunta: 'Consulta pública', respuesta: 'Respuesta pública' }])
  assert.equal(cuerpo.solo_fuentes, false)
  assert.equal(peticion.mock.callCount(), 1)
})

test('Acota los textos en caracteres Unicode sin recortar la respuesta visible', () => {
  const turno = ejemplo(1)
  turno.resultado.respuesta = '🌱'.repeat(1400)
  assert.equal(paraConsulta([turno])[0].respuesta, '🌱'.repeat(1200))
  assert.equal(Array.from(turno.resultado.respuesta).length, 1400)
})

test('Una respuesta incompleta no se transforma en un turno', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => Response.json({ respuesta: '   ', citas: [] }))
  await assert.rejects(consultarAsistente('¿Qué datos?', 'ia'), /incompleta/)
})

test('Una respuesta tardía después de reiniciar no puede reponer el historial', async (t) => {
  const control = new AbortController()
  const pendiente = Promise.withResolvers()
  t.mock.method(globalThis, 'fetch', () => pendiente.promise)
  const solicitud = consultarAsistente('¿Qué límites?', 'ia', control.signal, [ejemplo(1)])
  control.abort()
  pendiente.resolve(Response.json({ respuesta: 'Respuesta tardía', citas: [] }))
  await assert.rejects(solicitud, { name: 'AbortError' })
})
