// El servicio anterior puede omitir el estado. No deducimos el motivo de una abstención.
export function tituloResultado(local, estado) {
  if (estado === 'caso_declarado') return 'Tu caso'
  if (estado === 'caso_recordado') return 'Según tu conversación'
  if (estado === 'caso_pendiente') return 'Falta identificar el producto'
  if (local) return 'Resultados en PDF'
  const titulos = {
    aclaracion: 'Falta un dato',
    sin_evidencia: 'Evidencia insuficiente',
    citas_invalidas: 'Citas sin verificar',
  }
  return titulos[estado] ?? 'Respuesta'
}

// Separa el texto de las referencias y de las negritas sin procesar HTML.
export function partesRespuesta(texto) {
  const limpio = texto.replace(/^[ \t]*[-*]\s+/gm, '• ')
  return limpio.split(/(\*\*[^*]+\*\*)/g).flatMap((parte, indice) => {
    const negrita = indice % 2 === 1
    const contenido = negrita ? parte.slice(2, -2).trim() : parte
    return contenido.split(/(\[\d+\])/g).filter(Boolean).map((texto) => ({
      texto, negrita, numero: /^\[\d+\]$/.test(texto) ? Number(texto.slice(1, -1)) : null,
    }))
  })
}

// Un valor desconocido no equivale a cero.
export function numero(valor, unidad = '') {
  if (!Number.isFinite(valor)) return 'Sin datos'
  const formato = valor.toLocaleString('es-CL', { maximumFractionDigits: 8 })
  return unidad ? formato + ' ' + unidad : formato
}

export function duracion(ms) {
  if (!Number.isFinite(ms)) return 'Sin datos'
  return ms >= 1000 ? numero(Number((ms / 1000).toFixed(3)), 's') : numero(ms, 'ms')
}
