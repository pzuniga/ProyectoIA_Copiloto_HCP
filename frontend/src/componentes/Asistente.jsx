import { useEffect, useRef, useState } from 'react'
import { consultarAsistente } from '../api/cliente.js'

// Estos ejemplos solo completan el campo. El usuario puede editar la pregunta.
const EJEMPLOS = [
  {
    nombre: 'Cemento gris',
    pregunta: '¿Qué unidad declarada corresponde al cemento gris a la salida de planta?',
    icono: 'm3 9 11-5 7 4v8l-11 5-7-4Zm0 0 7 4 11-5m-11 5v8M9 6l7 4',
  },
  {
    nombre: 'Mantención minera',
    pregunta: '¿Qué unidad declarada se usa para el servicio de mantención en minería?',
    icono: 'M3 16h18v3H3zM5 16v-3a7 7 0 0 1 5-7m4 0a7 7 0 0 1 5 7v3m-9-5V4h4v7',
  },
  {
    nombre: 'Unidad funcional',
    pregunta: '¿Qué es una unidad funcional?',
    icono: 'M3 6q5-2 9 1 4-3 9-1v13q-5-2-9 1-4-3-9-1ZM12 7v13',
  },
]

function Asistente() {
  const [pregunta, setPregunta] = useState('')
  const [modo, setModo] = useState('local')
  const campo = useRef(null)
  const ejemplos = useRef(null)

  const [resultado, setResultado] = useState(null)
  const [error, setError] = useState('')
  const [cargando, setCargando] = useState(false)
  const solicitud = useRef(null)

  useEffect(() => () => solicitud.current?.abort(), [])

  // Evita mostrar una respuesta anterior al cambiar la pregunta o el modo.
  function actualizar(texto, nuevoModo = modo) {
    setPregunta(texto)
    setModo(nuevoModo)
    setResultado(null)
    setError('')
  }

  async function enviar(evento) {
    evento.preventDefault()
    if (solicitud.current) return
    const texto = pregunta.trim()
    if (texto.length < 3) {
      setError('Escribe una pregunta de al menos tres caracteres.')
      campo.current.focus()
      return
    }

    const control = new AbortController()
    solicitud.current = control
    ejemplos.current.open = false
    setCargando(true)
    setError('')
    setResultado(null)
    try {
      const datos = await consultarAsistente(texto, modo, control.signal)
      if (!control.signal.aborted) setResultado(datos)
    } catch (fallo) {
      if (!control.signal.aborted) setError(fallo.message)
    } finally {
      solicitud.current = null
      setCargando(false)
    }
  }

  function alPresionarTecla(evento) {
    if (evento.key === 'Enter' && !evento.shiftKey && !evento.nativeEvent.isComposing) {
      evento.preventDefault()
      evento.currentTarget.form.requestSubmit()
    }
  }

  function elegirEjemplo(texto) {
    actualizar(texto)
    ejemplos.current.open = false
    campo.current.focus()
  }

  return (
    <>
      <form id="consulta" onSubmit={enviar} aria-busy={cargando} noValidate>
        <textarea
          ref={campo}
          aria-label="Tu pregunta"
          required
          minLength={3}
          maxLength={1000}
          rows={3}
          placeholder="Ej. ¿Qué es una unidad funcional?"
          value={pregunta}
          disabled={cargando}
          onKeyDown={alPresionarTecla}
          onChange={(evento) => actualizar(evento.target.value)}
        />
        <div className="barra">
          <div className="modos" role="group" aria-label="Tipo de consulta">
            <label>
              <input type="radio" name="modo" value="local" checked={modo === 'local'} disabled={cargando} onChange={() => actualizar(pregunta, 'local')} />
              <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10" cy="10" r="6.8" /><path d="m15 15 6 6" /></svg>
              Buscar en PDF
            </label>
            <label>
              <input type="radio" name="modo" value="ia" checked={modo === 'ia'} disabled={cargando} onChange={() => actualizar(pregunta, 'ia')} />
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 4Q10 13 2 13q8 0 8 9 0-9 8-9-8 0-8-9ZM19 2v6m-3-3h6" /></svg>
              Con Gemini
            </label>
          </div>
          <button className="enviar" type="submit" disabled={cargando}>
            {cargando ? 'Consultando…' : 'Consultar'}
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 12h17m-7-7 7 7-7 7" /></svg>
          </button>
        </div>
        {modo === 'ia' && <small id="aviso">Este modo comparte tu pregunta y los fragmentos seleccionados con Gemini.</small>}
      </form>
      {cargando && (
        <div className="espera">
          <span role="status">{modo === 'local' ? 'Buscando en los PDF…' : 'Esperando la respuesta de Gemini…'}</span>
          <button type="button" className="borde" onClick={() => solicitud.current?.abort()}>Dejar de esperar</button>
        </div>
      )}
      {error && <p role="alert">{error}</p>}
      {resultado && (
        <section className="resultado" aria-label="Resultados" aria-live="polite">
          <h2>{modo === 'local' ? 'Resultados en PDF' : 'Respuesta'}</h2>
          {(modo === 'ia' || !resultado.citas.length) && <p>{resultado.respuesta}</p>}
          {resultado.citas.map((cita) => (
            <details key={cita.numero}>
              <summary>[{cita.numero}] {cita.seccion || cita.fuente} · pág. {cita.paginas}</summary>
              <p>{cita.fragmento}</p>
              <small>{cita.fuente}</small>
            </details>
          ))}
        </section>
      )}
      <details id="sugerencias" name="ayuda" ref={ejemplos}>
        <summary>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 18h6m-5 3h4M9 15c0-2-4-3-4-7a7 7 0 0 1 14 0c0 4-4 5-4 7z" /></svg>
          Preguntas de ejemplo
        </summary>
        <div className="ejemplos">
          {EJEMPLOS.map((ejemplo) => (
            <button className="borde" key={ejemplo.nombre} type="button" disabled={cargando} onClick={() => elegirEjemplo(ejemplo.pregunta)}>
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d={ejemplo.icono} /></svg>
              {ejemplo.nombre}
            </button>
          ))}
        </div>
      </details>
    </>
  )
}

export default Asistente
