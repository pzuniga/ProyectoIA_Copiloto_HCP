import { useEffect, useState } from 'react'
import { listarDocumentos } from '../api/cliente.js'

// El catálogo refleja el índice activo. Un error no impide usar el formulario.
function Documentos() {
  const [documentos, setDocumentos] = useState(null)
  const [error, setError] = useState('')
  const [intento, setIntento] = useState(0)

  useEffect(() => {
    const control = new AbortController()
    listarDocumentos(control.signal)
      .then(setDocumentos)
      .catch((fallo) => {
        if (!control.signal.aborted) setError(fallo.message)
      })
    return () => control.abort()
  }, [intento])

  function reintentar() {
    setError('')
    setIntento(intento + 1)
  }

  return (
    <details id="catalogo" name="ayuda">
      <summary>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4v16m4-16v16m4-14v14m4-16 5 15" /></svg>
        Documentos disponibles
        {documentos && <span id="cuenta">{documentos.length}</span>}
      </summary>
      {error && (
        <div role="alert">
          <p>{error}</p>
          <button className="borde" onClick={reintentar}>Reintentar</button>
        </div>
      )}
      {!documentos && !error && <p role="status">Cargando documentos…</p>}
      {documentos?.length === 0 && <p>No hay documentos indexados.</p>}
      <ul>
        {documentos?.map((fuente) => (
          <li key={fuente.id}>
            {fuente.titulo}
            <small>{fuente.con_texto} de {fuente.paginas} páginas con texto</small>
          </li>
        ))}
      </ul>
    </details>
  )
}

export default Documentos
