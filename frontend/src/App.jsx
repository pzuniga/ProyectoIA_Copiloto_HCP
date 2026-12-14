import { useEffect, useState } from 'react'
import { obtenerSalud } from './api/cliente.js'
import './App.css'

// Pantalla de comprobación previa a la migración del formulario.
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
    <main>
      <h1>Copiloto HCP</h1>
      {error ? (
        <p role="alert">No se pudo comprobar la conexión. Revisa FastAPI en el puerto 8002 y recarga la página.</p>
      ) : (
        <p role="status">{salud ? 'Conexión con FastAPI establecida' : 'Conectando con FastAPI…'}</p>
      )}
      {salud && (
        <>
          <p>Modelo configurado <strong>{salud.modelo_chat}</strong></p>
          <details>
            <summary>Detalles de conexión</summary>
            <p>{salud.modelo_embeddings}</p>
            <p>React → Vite → FastAPI</p>
            <small>Esta comprobación no envía consultas a Gemini.</small>
          </details>
        </>
      )}
    </main>
  )
}

export default App
