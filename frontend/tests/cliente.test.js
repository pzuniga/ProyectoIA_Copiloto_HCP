import assert from 'node:assert/strict'
import test from 'node:test'
import { consultarAsistente, listarDocumentos } from '../src/api/cliente.js'

// Sustituye fetch durante cada prueba para no contactar a Gemini.
for (const modo of ['local', 'ia']) {
  test('Envía la pregunta en modo ' + modo, async (t) => {
    const peticion = t.mock.method(globalThis, 'fetch', async () =>
      Response.json({ respuesta: 'Ejemplo', citas: [] }))
    const datos = await consultarAsistente('¿Qué es la HCP?', modo)
    const [ruta, opciones] = peticion.mock.calls[0].arguments
    assert.equal(ruta, '/api/consultar')
    assert.equal(opciones.method, 'POST')
    assert.deepEqual(JSON.parse(opciones.body), {
      pregunta: '¿Qué es la HCP?', solo_fuentes: modo === 'local', k: 3,
    })
    assert.equal(datos.respuesta, 'Ejemplo')
  })
}

test('Obtiene el catálogo activo', async (t) => {
  t.mock.method(globalThis, 'fetch', async (ruta) => {
    assert.equal(ruta, '/api/corpus')
    return Response.json([{ id: 'CON', paginas: 123 }])
  })
  assert.equal((await listarDocumentos())[0].paginas, 123)
})

test('Conserva el mensaje público del error 503', async (t) => {
  t.mock.method(globalThis, 'fetch', async () =>
    Response.json({ mensaje: 'Servicio temporalmente no disponible' }, { status: 503 }))
  await assert.rejects(consultarAsistente('Pregunta de prueba', 'ia'), /temporalmente/)
})

test('Evita mostrar la página de error del proxy', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => new Response('<html>Detalle interno</html>', { status: 502 }))
  await assert.rejects(listarDocumentos(), /FastAPI no está disponible/)
})
