import { useEffect, useState } from 'react'
import { obtenerSalud } from './api/cliente.js'
import Asistente from './componentes/Asistente.jsx'
import Documentos from './componentes/Documentos.jsx'
import './App.css'

// Consulta la configuración real al iniciar la aplicación.
function App() {
  const [salud, setSalud] = useState(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    const control = new AbortController()
    obtenerSalud(control.signal)
      .then(setSalud)
      .catch(() => {
        if (!control.signal.aborted) setError(true)
      })
    return () => control.abort()
  }, [])

  return (
    <>
      <header>
        <div className="marca">
          <svg width="39" height="42" viewBox="0 0 40 42" aria-hidden="true">
            <path fill="#006752" d="M20 0 38 10v21L20 42 2 31V10Z"/>
            <path fill="#bde78e" d="M30 9C29 22 33 29 15 30Q27 19 26 16L13 28C6 14 22 15 30 9"/>
          </svg>
          Copiloto HCP
        </div>
      </header>
      <main>
        <h1>¿Qué quieres consultar?</h1>
        <p className="bajada">Explora guías y normas sobre huella de carbono de producto.</p>
        <Asistente />
        <Documentos />
        <details id="conexion" name="ayuda">
          <summary>
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12h5l3-8 4 16 3-8h5" /></svg>
            Detalles de conexión
          </summary>
          {error ? (
            <p role="alert">Revisa FastAPI en el puerto 8014 y recarga la página.</p>
          ) : salud ? (
            <>
              <p>FastAPI está disponible. Modelo configurado <strong>{salud.modelo_chat}</strong></p>
              <p>{salud.modelo_embeddings}</p>
            </>
          ) : (
            <p role="status">Conectando con FastAPI…</p>
          )}
        </details>
      </main>
      <div className="paisaje" aria-hidden="true" />
    </>
  )
}

export default App
