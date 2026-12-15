import { duracion, numero } from '../utilidades/respuesta.js'

// El detalle de generación está incluido en el tiempo total.
function Metricas({ datos, local }) {
  if (!datos) return null
  if (datos.buscador === 'memoria') {
    return (
      <details className="metricas">
        <summary>Detalles de la consulta</summary>
        <p>Respuesta local basada en tus mensajes. Sin búsqueda documental ni llamadas a Gemini.</p>
        <dl>
          <div><dt>Intercambios previos</dt><dd>{numero(datos.turnos_previos)}</dd></div>
          <div><dt>Tokens de chat</dt><dd>0</dd></div>
        </dl>
      </details>
    )
  }
  const tiempos = datos.tiempo_ms ?? {}
  const buscadores = { sqlite: 'SQLite', chroma: 'Chroma' }
  const filas = [
    ['Buscador', buscadores[datos.buscador] ?? datos.buscador ?? 'Sin datos'],
    ['Fragmentos solicitados (k)', numero(datos.k)],
    ['Fragmentos descartados', numero(datos.chunks_descartados)],
    ['Intercambios previos', numero(datos.turnos_previos)],
    ['Tiempo total', duracion(datos.tiempo_total_ms)],
    ['Búsqueda', duracion(tiempos.busqueda)],
  ]

  if (datos.fuente_glosario) filas.push(['Glosario bilingüe', datos.fuente_glosario])
  if (!local) {
    filas.push(
      ['Versión del prompt', datos.version_prompt ?? 'Sin datos'],
      ['Preparación del prompt', duracion(tiempos.armado_prompt)],
      ['Generación', duracion(tiempos.generacion)],
      ['Tokens de entrada', numero(datos.tokens?.entrada)],
      ['Tokens adicionales por historial (aprox.)', numero(datos.tokens_historial_estimados)],
      ['Tokens de salida', numero(datos.tokens?.salida)],
      ['Tokens totales', numero(datos.tokens?.total)],
      ['Costo estimado del chat', numero(datos.costo_estimado_usd, 'USD')],
    )
  }

  return (
    <details className="metricas">
      <summary>Detalles de la consulta</summary>
      <dl>
        {filas.map(([nombre, valor]) => (
          <div key={nombre}><dt>{nombre}</dt><dd>{valor}</dd></div>
        ))}
      </dl>
      {!local && datos.detalle_generacion_ms && (
        <small>La generación incluye {duracion(datos.detalle_generacion_ms.cliente)} para obtener el cliente
          y {duracion(datos.detalle_generacion_ms.invocacion)} de invocación al modelo.</small>
      )}
      <small>{local ? 'Búsqueda local sin llamadas a Gemini.' : 'El historial está incluido en la entrada. Su aporte se estima con 4 caracteres por token. El costo excluye los embeddings.'}</small>
    </details>
  )
}

export default Metricas
