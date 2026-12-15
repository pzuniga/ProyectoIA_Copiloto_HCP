"""Mide la recuperación por fragmento en una muestra fija del banco HCP v1."""

from collections import Counter  # Numera los fragmentos dentro de cada página.
from statistics import mean  # Calcula los promedios por pregunta.

from src.indice_pdf import fragmentos_pdf  # Obtiene el orden original del índice.
from src.rag_indexer import generar_id  # Relaciona el contenido recuperado con su ID.

# Cada referencia identifica documento, página física y posición desde uno.
REFERENCIAS = {
    "NCH-01": ["NCH:19:1", "NCH:29:1"],
    "NCH-03": ["NCH:29:2"],
    "CON-01": ["CON:19:2"],
    "MIN-01": ["MIN:33:1"],
    "MAN-02": ["MAN:16:1"],
    "VER-02": ["VER:21:1"],
    "EA3-01": ["EA3:26:2"],
    "GHG-01": ["GHG:49:1"],
    "GHG-02": ["GHG:50:1"],
    "PACT-01": ["PACT:26:1"],
    "PACT-02": ["PACT:28:2"],
}


def identificar_fragmentos() -> dict[str, str]:
    """Asigna etiquetas legibles antes de consultar cualquiera de los buscadores."""
    posiciones = Counter()
    etiquetas = {}
    for doc in fragmentos_pdf():
        pagina = f"{doc.metadata['id']}:{doc.metadata['paginas']}"
        posiciones[pagina] += 1
        etiquetas[generar_id(doc)] = f"{pagina}:{posiciones[pagina]}"
    if len(etiquetas) != sum(posiciones.values()):
        raise ValueError("Hay fragmentos idénticos en la misma página. Revisa los ID.")
    for caso, ids in REFERENCIAS.items():
        if not set(ids).issubset(etiquetas.values()):
            raise ValueError(f"Falta evidencia de {caso}. Revisa la versión del corpus.")
    return etiquetas


def medir_fragmentos(recuperados: dict[str, list[str]]) -> dict:
    """Calcula precisión, recall y F1 por caso y promedia cada indicador."""
    resultados = {}
    for k in (1, 2, 3, 4):
        filas = []
        for caso, esperados in REFERENCIAS.items():
            encontrados = recuperados[caso][:k]
            aciertos = len(set(esperados).intersection(encontrados))
            precision = aciertos / k
            recall = aciertos / len(esperados)
            f1 = 2 * precision * recall / (precision + recall) if aciertos else 0
            filas.append({
                "id": caso, "esperados": esperados, "recuperados": encontrados,
                "precision": precision, "recall": recall, "f1": f1,
            })
        promedios = {m: mean(f[m] for f in filas) for m in ("precision", "recall", "f1")}
        resultados[str(k)] = {"promedios": promedios, "casos": filas}
    return resultados
