// La pestaña conserva los resultados completos. La API recibe texto sin documentos ni métricas.
export const MAX_TURNOS = 5
const MAX_RESPUESTA = 1200

export function nuevaConversacion() {
  return { local: [], ia: [] }
}

// Separa las búsquedas privadas de los intercambios que se pueden enviar a Gemini.
export function agregarTurno(conversaciones, modo, turno) {
  return {
    ...conversaciones,
    [modo]: [...conversaciones[modo], turno].slice(-MAX_TURNOS),
  }
}

export function paraConsulta(turnos) {
  return turnos.slice(-MAX_TURNOS).map(({ pregunta, resultado }) => ({
    pregunta,
    respuesta: Array.from(resultado.respuesta).slice(0, MAX_RESPUESTA).join(''),
  }))
}
