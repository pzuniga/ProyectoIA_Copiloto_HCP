import { paraConsulta } from '../utilidades/memoria.js'

// En desarrollo Vite usa el proxy. En Docker FastAPI sirve la web y la API.
const prefijo = import.meta.env?.PROD ? '' : '/api'

async function pedir(ruta, opciones) {
  let respuesta
  try {
    respuesta = await fetch(prefijo + ruta, { cache: 'no-store', ...opciones })
  } catch (error) {
    if (error.name === 'AbortError') throw error
    throw new Error('No se pudo conectar con el servicio. Vuelve a intentarlo.')
  }

  const datos = await respuesta.json().catch(() => null)
  if (!respuesta.ok) {
    throw new Error(datos?.mensaje || 'FastAPI no está disponible. Revisa la conexión.')
  }
  if (!datos) throw new Error('El servicio devolvió una respuesta vacía.')
  return datos
}

export async function obtenerSalud(signal) {
  const datos = await pedir('/salud', { signal })
  if (datos.estado !== 'OK' || !datos.modelo_chat || !datos.modelo_embeddings) {
    throw new Error('Respuesta de salud incompleta.')
  }
  return datos
}

export async function listarDocumentos(signal) {
  const documentos = await pedir('/corpus', { signal })
  if (!Array.isArray(documentos)) throw new Error('No se pudo leer el catálogo.')
  return documentos
}

// Tres fragmentos para mantener la configuración de los ensayos del Gate 3.
export async function consultarAsistente(pregunta, modo, signal, turnos = []) {
  const cuerpo = { pregunta, solo_fuentes: modo !== 'ia', k: 3 }
  if (turnos.length) cuerpo.historial = paraConsulta(turnos)
  const datos = await pedir('/consultar', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(cuerpo),
    signal,
  })
  // Un reinicio puede ocurrir incluso después de recibir las cabeceras HTTP.
  signal?.throwIfAborted()
  if (typeof datos.respuesta !== 'string' || !datos.respuesta.trim() || !Array.isArray(datos.citas)) {
    throw new Error('La respuesta del servicio está incompleta.')
  }
  return datos
}
