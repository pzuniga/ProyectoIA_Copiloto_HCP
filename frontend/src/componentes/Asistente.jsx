import { useEffect, useRef, useState } from 'react'
import Respuesta from './Respuesta.jsx'
import { consultarAsistente } from '../api/cliente.js'
import { agregarTurno, MAX_TURNOS, nuevaConversacion } from '../utilidades/memoria.js'

// Estos ejemplos solo completan el campo. El usuario puede editar la pregunta.
const EJEMPLOS = [
  {
    nombre: '¿Qué es la huella de carbono de un producto?',
    pregunta: '¿Qué es la huella de carbono de un producto y para qué sirve?',
  },
  {
    nombre: '¿Cómo defino el objetivo de mi proyecto?',
    pregunta: '¿Cómo defino el objetivo de un estudio de huella de carbono de producto (HCP), el uso previsto y a quién van dirigidos los resultados?',
  },
  {
    nombre: '¿Qué cantidad de producto evalúo?',
    pregunta: 'Si fabrico cemento gris, ¿para qué cantidad de producto se calcula la huella a la salida de planta (unidad declarada)?',
  },
  {
    nombre: '¿Qué etapas incluyo en el cálculo?',
    pregunta: '¿Qué etapas del ciclo de vida de un producto debo incluir en su huella de carbono?',
  },
  {
    nombre: '¿Qué datos necesito reunir?',
    pregunta: '¿Qué datos de materias primas, energía y transporte debo reunir para calcular la huella de carbono de mi producto?',
  },
]

// Los paneles mantienen sus propias citas, aunque varios turnos usen el mismo número.
export function Conversacion({ turnos, modo }) {
  const ultimo = turnos.at(-1)
  if (!ultimo) return null
  return (
    <div className="conversacion" key={ultimo.id}>
      <p className="pregunta-actual"><strong>Tu pregunta</strong>{ultimo.pregunta}</p>
      <Respuesta resultado={ultimo.resultado} local={modo === 'local'} />
      {turnos.length > 1 && (
        <div className="anteriores">
          <h2>Consultas anteriores</h2>
          {turnos.slice(0, -1).reverse().map((turno) => (
            <details key={turno.id}>
              <summary>{turno.pregunta}</summary>
              <Respuesta resultado={turno.resultado} local={modo === 'local'} />
            </details>
          ))}
        </div>
      )}
    </div>
  )
}

function Asistente() {
  const [pregunta, setPregunta] = useState('')
  const [modo, setModo] = useState('local')
  const campo = useRef(null)
  const ejemplos = useRef(null)

  const [conversaciones, setConversaciones] = useState(nuevaConversacion)
  const turnos = conversaciones[modo]
  const ultimo = turnos.at(-1)
  const secuencia = useRef(0)
  const [error, setError] = useState('')
  const [cargando, setCargando] = useState(false)
  const solicitud = useRef(null)

  useEffect(() => () => solicitud.current?.abort(), [])

  function actualizar(texto, nuevoModo = modo) {
    setPregunta(texto)
    setModo(nuevoModo)
    setError('')
  }

  // El reinicio también invalida las respuestas que aún estén en camino.
  function reiniciar() {
    solicitud.current?.abort()
    solicitud.current = null
    setCargando(false)
    setConversaciones(nuevaConversacion())
    actualizar('')
    requestAnimationFrame(() => campo.current?.focus())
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
    try {
      const resultado = await consultarAsistente(texto, modo, control.signal, turnos)
      if (control.signal.aborted) return
      const turno = { id: ++secuencia.current, pregunta: texto, resultado }
      setConversaciones((actual) => agregarTurno(actual, modo, turno))
      setPregunta('')
    } catch (fallo) {
      if (!control.signal.aborted) setError(fallo.message)
    } finally {
      if (solicitud.current === control) {
        solicitud.current = null
        setCargando(false)
      }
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
      <div className="barra-memoria">
        <div>
          <strong>Conversación temporal</strong>
          <small aria-live="polite">Historial de este modo · {turnos.length}/{MAX_TURNOS}</small>
        </div>
        <button type="button" className="borde" onClick={reiniciar} title="Borrar la conversación de ambos modos">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" /></svg>
          Nueva conversación
        </button>
      </div>
      <form id="consulta" onSubmit={enviar} aria-busy={cargando} noValidate>
        <textarea
          ref={campo}
          aria-label="Tu pregunta"
          required
          minLength={3}
          maxLength={1000}
          rows={3}
          placeholder={ultimo ? 'Haz una pregunta de seguimiento…' : 'Ej. ¿Qué es la huella de carbono de un producto?'}
          aria-describedby={modo === 'ia' ? 'memoria aviso' : 'memoria'}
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
        {modo === 'ia' && <small id="aviso">En las consultas técnicas, Gemini recibe tu pregunta, el historial reciente de este modo y los fragmentos seleccionados.</small>}
      </form>
      <small id="memoria">Se conservan los últimos cinco intercambios por modo. Al recargar o reiniciar se borran ambos historiales de la pestaña.</small>
      {cargando && (
        <div className="espera">
          <span role="status">{modo === 'local' ? 'Buscando en los PDF…' : 'Esperando la respuesta de Gemini…'}</span>
          <button type="button" className="borde" onClick={() => solicitud.current?.abort()}>Dejar de esperar</button>
        </div>
      )}
      {error && <p role="alert">{error}</p>}
      <Conversacion turnos={turnos} modo={modo} />
      <details id="sugerencias" name="ayuda" ref={ejemplos}>
        <summary>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 18h6m-5 3h4M9 15c0-2-4-3-4-7a7 7 0 0 1 14 0c0 4-4 5-4 7z" /></svg>
          Preguntas para empezar mi proyecto
        </summary>
        <small>Elige una pregunta y adáptala a tu producto o servicio antes de pulsar «Consultar».</small>
        <div className="ejemplos">
          {EJEMPLOS.map((ejemplo, indice) => (
            <button className="borde" key={ejemplo.nombre} type="button" disabled={cargando} onClick={() => elegirEjemplo(ejemplo.pregunta)}>
              <span>{indice + 1}.</span>
              {ejemplo.nombre}
            </button>
          ))}
        </div>
      </details>
    </>
  )
}

export default Asistente
