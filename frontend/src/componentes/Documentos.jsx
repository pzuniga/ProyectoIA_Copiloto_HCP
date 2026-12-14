import catalogo from '../../../docs/catalogo_corpus.json'

// Referencia documental del proyecto. La cobertura del índice se consultará en /corpus.
function Documentos() {
  return (
    <details id="catalogo" name="ayuda">
      <summary>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4v16m4-16v16m4-14v14m4-16 5 15" /></svg>
        Documentos de referencia <span id="cuenta">{catalogo.fuentes.length}</span>
      </summary>
      <ul>
        {catalogo.fuentes.map((fuente) => (
          <li key={fuente.id}>
            {fuente.corto}
            <small>{fuente.paginas} páginas</small>
          </li>
        ))}
      </ul>
    </details>
  )
}

export default Documentos
