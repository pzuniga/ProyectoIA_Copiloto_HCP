// Consulta la configuración publicada por FastAPI sin enviar preguntas a Gemini.
export async function obtenerSalud(signal) {
  const respuesta = await fetch('/api/salud', { signal, cache: 'no-store' })
  if (!respuesta.ok) throw new Error('FastAPI no está disponible.')
  const datos = await respuesta.json()
  if (datos.estado !== 'OK' || !datos.modelo_chat || !datos.modelo_embeddings) {
    throw new Error('Respuesta de salud incompleta.')
  }
  return datos
}
