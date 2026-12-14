"""Evalúa la recuperación de páginas del banco HCP sin generar respuestas."""

import json  # Lee el banco y escribe el informe local.
import sqlite3  # Identifica la versión del motor y sus errores.
from platform import python_version, system  # Registra el entorno de ejecución.
from statistics import mean  # Promedia las métricas por pregunta.

from src import config  # Ubica el banco y los informes del proyecto.
from src.indice_pdf import buscar_pdf, inventario  # Usa la misma búsqueda local que la API.
from src.rag_indexer import VectorStoreVacio  # Informa si falta preparar el índice.

BANCO = config.RAIZ_PROYECTO / "docs/banco_hcp_v1.json"
K = 4
FUENTES_EN_INGLES = {"GHG", "PACT"}


def puntuar(esperadas: set[tuple], recuperadas: list[tuple]) -> dict:
    """Cuenta cada página una vez sin alterar las posiciones de los fragmentos."""
    if not esperadas:
        raise ValueError("Cada pregunta necesita al menos una página de referencia.")
    primeras = recuperadas[:K]
    aciertos = len(esperadas.intersection(primeras))
    posicion = next((i for i, pagina in enumerate(primeras, 1) if pagina in esperadas), None)
    return {
        "primera_posicion": posicion,
        "precision_1": int(posicion == 1),
        "precision_4": aciertos / K,
        "recall_4": aciertos / len(esperadas),
        "rr_4": 1 / posicion if posicion else 0,
    }


def resumir(filas: list[dict]) -> dict:
    """Da el mismo peso a cada pregunta, incluso si la búsqueda no devolvió nada."""
    return {
        "preguntas": len(filas),
        "precision_1": mean(f["precision_1"] for f in filas),
        "precision_4": mean(f["precision_4"] for f in filas),
        "recall_4": mean(f["recall_4"] for f in filas),
        "mrr_4": mean(f["rr_4"] for f in filas),
    }


def evaluar(banco: dict) -> dict:
    """Envía solo la pregunta al buscador y contrasta la fuente y la página física."""
    fuentes = inventario()
    archivos = {f["archivo"]: f["id"] for f in fuentes}
    limites = {f["id"]: f["paginas"] for f in fuentes}
    filas = []
    for caso in banco["casos"]:
        esperadas = {(r["fuente"], r["pagina_pdf"]) for r in caso["referencias"]}
        if any(not 1 <= pagina <= limites.get(fuente, 0) for fuente, pagina in esperadas):
            raise ValueError(f"Referencia fuera del índice en {caso['id']}. Revisa el catálogo.")
        documentos = buscar_pdf(caso["pregunta"], K)
        recuperadas = [(archivos[d.metadata["fuente"]], int(d.metadata["paginas"]))
                       for d in documentos]
        idioma = "inglés" if any(f in FUENTES_EN_INGLES for f, _ in esperadas) else "español"
        filas.append({
            "id": caso["id"], "idioma_fuente": idioma,
            "esperadas": sorted(esperadas), "recuperadas": recuperadas,
            **puntuar(esperadas, recuperadas),
        })

    if not filas:
        raise ValueError("El banco de evaluación está vacío.")
    resumen = {"global": resumir(filas)}
    for idioma in ("español", "inglés"):
        grupo = [f for f in filas if f["idioma_fuente"] == idioma]
        if grupo:
            resumen[idioma] = resumir(grupo)
    return {
        "banco": banco["version"], "catalogo": banco["version_catalogo"], "k": K,
        "sistema": system(), "python": python_version(), "sqlite": sqlite3.sqlite_version,
        "documentos": len(fuentes), "fragmentos": sum(f["fragmentos"] for f in fuentes),
        "resumen": resumen, "casos": filas,
    }


def main() -> None:
    """Muestra la clasificación y guarda las métricas sin copiar el texto de los PDF."""
    informe = evaluar(json.loads(BANCO.read_text(encoding="utf-8")))
    ruta = config.CARPETA_LOGS / "evaluacion_rag.json"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(informe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("Caso      Esperadas         Recuperadas en orden")
    for fila in informe["casos"]:
        meta = ", ".join(f"{f}:{p}" for f, p in fila["esperadas"])
        orden = ", ".join(f"{f}:{p}" for f, p in fila["recuperadas"])
        print(f"{fila['id']:<9} {meta:<17} {orden or 'Sin resultados'}")
    print("\nFuente     Casos  Precision@1  Precision@4  Recall@4   MRR@4")
    for grupo, m in informe["resumen"].items():
        print(f"{grupo:<10} {m['preguntas']:>5} {m['precision_1']:>12.2%} "
              f"{m['precision_4']:>12.2%} {m['recall_4']:>9.2%} {m['mrr_4']:>7.4f}")
    print(f"Informe local en {ruta}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, sqlite3.Error, VectorStoreVacio) as error:
        raise SystemExit(str(error)) from error
