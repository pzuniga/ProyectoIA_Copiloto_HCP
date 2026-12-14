import { useId, useRef, useState } from 'react'
import { partesRespuesta, tituloResultado } from '../utilidades/respuesta.js'
import Metricas from './Metricas.jsx'

function Respuesta({ resultado, local }) {
  const { respuesta, citas, metricas } = resultado
  const [aviso, setAviso] = useState('')
  const fuentes = useRef(null)
  const prefijo = useId()

  // Cada referencia conserva el número original, incluso si solo se citó el pasaje 3.
  function abrirCita(numero) {
    const panel = fuentes.current.querySelector('[data-cita="' + numero + '"]')
    if (!panel) return
    panel.open = true
    panel.querySelector('summary').focus()
    panel.scrollIntoView({ block: 'nearest' })
  }

  async function copiar() {
    const referencias = citas.map((cita) => '[' + cita.numero + '] ' + cita.fuente + ' · pág. ' + cita.paginas)
    try {
      await navigator.clipboard.writeText([respuesta, ...referencias].join('\n'))
      setAviso('Respuesta y referencias copiadas.')
    } catch {
      setAviso('No se pudo copiar. Selecciona el texto para copiarlo manualmente.')
    }
  }

  return (
    <section className="resultado" aria-label="Resultados" aria-live="polite">
      <div className="barra-resultado">
        <h2>{tituloResultado(local, metricas?.estado)}</h2>
        {!local && citas.length > 0 && (
          <button className="borde" onClick={copiar}>Copiar</button>
        )}
      </div>
      {aviso && <small role="status">{aviso}</small>}
      {(!local || citas.length === 0) && (
        <p className="texto-respuesta">
          {partesRespuesta(respuesta).map(({ texto, numero, negrita }, indice) => {
            if (numero && citas.some((cita) => cita.numero === numero)) {
              return (
                <button key={indice} className="referencia" aria-label={'Abrir fuente ' + numero}
                  aria-controls={prefijo + '-cita-' + numero} onClick={() => abrirCita(numero)}>
                  {texto}
                </button>
              )
            }
            return negrita ? <strong key={indice}>{texto}</strong> : texto
          })}
        </p>
      )}
      <div ref={fuentes}>
        {citas.map((cita) => (
          <details key={cita.numero} data-cita={cita.numero} id={prefijo + '-cita-' + cita.numero}>
            <summary>
              <span className="numero-cita">[{cita.numero}]</span>
              <span>{cita.seccion || cita.fuente} · pág. {cita.paginas}</span>
            </summary>
            <p>{cita.fragmento}</p>
            <small>{cita.fuente}</small>
          </details>
        ))}
      </div>
      <Metricas datos={metricas} local={local} />
    </section>
  )
}

export default Respuesta
