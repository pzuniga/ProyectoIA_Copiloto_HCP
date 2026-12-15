import assert from 'node:assert/strict'
import test from 'node:test'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

// Vite transforma el mismo JSX de la aplicación. El renderizado no ejecuta efectos ni usa la red.
test('Muestra el historial y vincula cada cita al panel de su propio intercambio', async (t) => {
  const vite = await createServer({
    server: { middlewareMode: true, hmr: false, watch: null },
    appType: 'custom',
    optimizeDeps: { noDiscovery: true, include: [] },
    logLevel: 'silent',
  })
  t.after(() => vite.close())
  const { default: Asistente, Conversacion } = await vite.ssrLoadModule('/src/componentes/Asistente.jsx')
  const inicio = renderToStaticMarkup(createElement(Asistente))
  assert.match(inicio, /Nueva conversación/)
  assert.match(inicio, /0\/5/)
  assert.doesNotMatch(inicio, /Consultas anteriores/)
  const caso = renderToStaticMarkup(createElement(Conversacion, {
    modo: 'ia',
    turnos: [{ id: 1, pregunta: 'Mi producto es yeso.', resultado: {
      respuesta: 'Tomaré como referencia yeso.', citas: [],
      metricas: { estado: 'caso_declarado', buscador: 'memoria', turnos_previos: 0 },
    } }],
  }))
  assert.match(caso, /Tu caso/)
  assert.match(caso, /Sin búsqueda documental/)
  assert.doesNotMatch(caso, /Resultados en PDF|Sin datos|Abrir fuente/)
  const { default: Metricas } = await vite.ssrLoadModule('/src/componentes/Metricas.jsx')
  const resumen = datos => renderToStaticMarkup(createElement(Metricas, { datos, local: true }))
  assert.match(resumen({ buscador: 'sqlite', fuente_glosario: 'PACT' }), /Glosario bilingüe<\/dt><dd>PACT/)
  assert.doesNotMatch(resumen({ buscador: 'sqlite' }), /Glosario bilingüe/)
  const turnos = [1, 2].map(id => ({
    id, pregunta: 'Pregunta ' + id,
    resultado: {
      respuesta: 'Respuesta ' + id + ' [1].',
      citas: [{ numero: 1, fuente: 'Guía', paginas: String(id), fragmento: '<b>Texto</b>' }],
    },
  }))
  const historial = renderToStaticMarkup(createElement(Conversacion, { turnos, modo: 'ia' }))
  assert.match(historial, /Consultas anteriores/)
  assert.match(historial, /Pregunta 1/)
  assert.match(historial, /Respuesta 2/)
  assert.match(historial, /&lt;b&gt;Texto&lt;\/b&gt;/)
  const ids = [...historial.matchAll(/aria-controls="([^"]+)"/g)].map(m => m[1])
  assert.equal(new Set(ids).size, 2)
  for (const id of ids) assert.ok(historial.includes('id="' + id + '"'))
  assert.equal(renderToStaticMarkup(createElement(Conversacion, { turnos: [], modo: 'ia' })), '')
})
