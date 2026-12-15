"""Evalúa la recuperación de páginas del banco HCP sin generar respuestas."""

import argparse  # Selecciona el recuperador sin cambiar la API.
import json  # Lee el banco y escribe el informe local.
import sqlite3  # Identifica la versión del motor local.
from datetime import datetime, timezone  # Distingue los ensayos por fecha UTC.
from platform import python_version, system  # Registra el entorno de ejecución.
from statistics import mean  # Promedia las métricas por pregunta.
from uuid import uuid4  # Distingue ejecuciones que comparten la misma marca de tiempo.

from src import config  # Ubica el banco y los informes del proyecto.
from src.evaluacion_fragmentos import (
    identificar_fragmentos,  # Asigna los ID de la muestra de clase antes de buscar.
    medir_fragmentos,  # Compara los cortes del mismo orden, incluido k = 3 de la interfaz.
)
from src.indice_pdf import (
    SOLAPAMIENTO_PDF, TAMANO_PDF,  # Parámetros de división de páginas.
    buscar_pdf, inventario,  # Consulta el índice local e identifica las fuentes.
)
from src.rag_indexer import (
    VectorStoreVacio,  # Identifica una base sin preparar.
    buscar_similares,  # Usa el mismo recuperador que ServicioRAG.
    generar_id,  # Identifica cada pasaje sin guardar su texto.
)
from src.vectores_pdf import cargar_vectores  # Verifica el índice antes de medir.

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


def evaluar(banco: dict, motor: str = "sqlite", por_fragmento: bool = False) -> dict:
    """Envía solo la pregunta al buscador y contrasta la fuente y la página física."""
    if motor not in {"sqlite", "chroma", "prueba"}:
        raise ValueError("Buscador desconocido.")
    etiquetas = identificar_fragmentos() if por_fragmento else {}
    ids = {}
    fuentes = inventario()
    indice = None if motor == "sqlite" else cargar_vectores(local=motor == "prueba")
    archivos = {f["archivo"]: f["id"] for f in fuentes}
    limites = {f["id"]: f["paginas"] for f in fuentes}
    filas = []
    for caso in banco["casos"]:
        esperadas = {(r["fuente"], r["pagina_pdf"]) for r in caso["referencias"]}
        if any(not 1 <= pagina <= limites.get(fuente, 0) for fuente, pagina in esperadas):
            raise ValueError(f"Referencia fuera del índice en {caso['id']}. Revisa el catálogo.")
        pregunta = caso["pregunta"]
        documentos = buscar_pdf(pregunta, K) if indice is None else buscar_similares(indice, pregunta, K)
        if por_fragmento:
            ids[caso["id"]] = [etiquetas[generar_id(doc)] for doc in documentos]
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
        "fecha": datetime.now(timezone.utc).isoformat(), "motor": motor,
        "modelo_embeddings": config.MODELO_EMBEDDINGS if motor == "chroma" else None,
        "busqueda": "bm25_glosario_v1" if motor == "sqlite" else config.TIPO_BUSQUEDA,
        "chunk_size": TAMANO_PDF, "chunk_overlap": SOLAPAMIENTO_PDF,
        "por_fragmento": medir_fragmentos(ids) if por_fragmento else {},
        "banco": banco["version"], "catalogo": banco["version_catalogo"], "k": K,
        "sistema": system(), "python": python_version(), "sqlite": sqlite3.sqlite_version,
        "documentos": len(fuentes), "fragmentos": sum(f["fragmentos"] for f in fuentes),
        "resumen": resumen, "casos": filas,
    }


def main(motor: str = "sqlite", por_fragmento: bool = False) -> None:
    """Muestra la clasificación y guarda las métricas sin copiar el texto de los PDF."""
    print("Simulación local sin capacidad multilingüe" if motor == "prueba" else f"Buscador {motor}")
    informe = evaluar(json.loads(BANCO.read_text(encoding="utf-8")), motor, por_fragmento)
    fecha = datetime.fromisoformat(informe["fecha"]).strftime("%Y%m%dT%H%M%SZ")
    ruta = config.CARPETA_LOGS / f"evaluacion_{motor}_{fecha}_{uuid4().hex[:8]}.json"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    texto = json.dumps(informe, ensure_ascii=False, indent=2) + "\n"
    ruta.write_text(texto, encoding="utf-8")
    if motor == "sqlite":
        (ruta.parent / "evaluacion_rag.json").write_text(texto, encoding="utf-8")

    print("Caso      Esperadas         Recuperadas en orden")
    for fila in informe["casos"]:
        meta = ", ".join(f"{f}:{p}" for f, p in fila["esperadas"])
        orden = ", ".join(f"{f}:{p}" for f, p in fila["recuperadas"])
        print(f"{fila['id']:<9} {meta:<17} {orden or 'Sin resultados'}")
    print("\nFuente     Casos  Precision@1  Precision@4  Recall@4   MRR@4")
    for grupo, m in informe["resumen"].items():
        print(f"{grupo:<10} {m['preguntas']:>5} {m['precision_1']:>12.2%} "
              f"{m['precision_4']:>12.2%} {m['recall_4']:>9.2%} {m['mrr_4']:>7.4f}")
    if por_fragmento:
        print("\nPor fragmento    Precisión    Recall      F1")
        for k, detalle in informe["por_fragmento"].items():
            m = detalle["promedios"]
            print(f"k = {k:<12} {m['precision']:>8.2%} {m['recall']:>9.2%} {m['f1']:>8.2%}")
    print(f"Informe local en {ruta}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Comparar la recuperación sin generar respuestas")
    parser.add_argument("--motor", choices=["sqlite", "prueba", "chroma"], default="sqlite",
                        help="chroma envía las 20 preguntas a Gemini para generar embeddings")
    opciones = parser.parse_args()
    try:
        main(opciones.motor, por_fragmento=True)
    except (VectorStoreVacio, config.ConfiguracionError) as error:
        parser.exit(1, f"{error}\n")
    except Exception as error:
        if opciones.motor != "chroma":
            raise
        parser.exit(1, f"Falló la evaluación ({type(error).__name__}). Revisa el índice y Gemini.\n")
