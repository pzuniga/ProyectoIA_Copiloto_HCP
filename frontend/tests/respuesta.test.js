import assert from 'node:assert/strict'
import test from 'node:test'
import { duracion, numero, partesRespuesta, tituloResultado } from '../src/utilidades/respuesta.js'

test('Conserva números no consecutivos y citas contiguas incluso en negrita', () => {
  const partes = partesRespuesta('**Datos [3]** [1][3]')
  assert.deepEqual(partes.filter(p => p.numero).map(p => p.numero), [3, 1, 3])
  assert.equal(partes[0].negrita, true)
})

test('Limpia viñetas y saltos de línea del ejemplo de PACT', () => {
  const partes = partesRespuesta('*\n **Unidad:** Producto [1].')
  assert.equal(partes.map(p => p.texto).join(''), '• Unidad: Producto [1].')
})

test('Distingue búsqueda, aclaración, abstención y rechazo de citas', () => {
  assert.equal(tituloResultado(true), 'Resultados en PDF')
  assert.equal(tituloResultado(false, 'aclaracion'), 'Falta un dato')
  assert.equal(tituloResultado(false, 'sin_evidencia'), 'Evidencia insuficiente')
  assert.equal(tituloResultado(false, 'citas_invalidas'), 'Citas sin verificar')
  assert.equal(tituloResultado(false, 'respondida'), 'Respuesta')
})

test('Diferencia costo cero de valores desconocidos y conserva la precisión', () => {
  assert.equal(numero(null, 'USD'), 'Sin datos')
  assert.equal(numero(0, 'USD'), '0 USD')
  assert.equal(numero(0.0005486, 'USD'), '0,0005486 USD')
  assert.equal(numero(undefined), 'Sin datos')
})

test('Muestra segundos o milisegundos según la duración', () => {
  assert.equal(duracion(5838.887), '5,839 s')
  assert.equal(duracion(0.002), '0,002 ms')
  assert.equal(duracion(null), 'Sin datos')
})

test('Identifica el origen conversacional en ambos modos sin presentarlo como un resultado en PDF', () => {
  for (const local of [true, false]) {
    assert.equal(tituloResultado(local, 'caso_declarado'), 'Tu caso')
    assert.equal(tituloResultado(local, 'caso_recordado'), 'Según tu conversación')
    assert.equal(tituloResultado(local, 'caso_pendiente'), 'Falta identificar el producto')
  }
})
