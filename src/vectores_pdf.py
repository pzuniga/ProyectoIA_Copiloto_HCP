"""Prepara Chroma a partir de los fragmentos del índice local de PDF."""

import argparse  # Exige elegir entre la simulación local y el envío a Gemini.
from hashlib import sha256  # Separa los índices según el modelo de embeddings.

from langchain_chroma import Chroma  # Persiste los vectores y los metadatos de las citas.

from src import config  # Ubica el volumen y el modelo configurado.
from src.indice_pdf import fragmentos_pdf  # Reutiliza la división por página de SQLite.
from src.rag_indexer import (
    VectorStoreVacio,  # Comunica la falta de datos al servicio.
    abrir_indice,  # Abre Chroma con el cliente real o el de prueba.
    generar_id,  # Detecta cambios de texto o referencia.
)

LOTE = 32


class IndiceIncompleto(VectorStoreVacio):
    """Indica que faltan vectores o que pertenecen a otra versión de los PDF."""


def abrir_vectores(local: bool) -> Chroma:
    """Separa las colecciones de PDF de las fichas, las pruebas y otros modelos."""
    modelo = "local" if local else sha256(config.MODELO_EMBEDDINGS.encode()).hexdigest()[:12]
    return abrir_indice(config.INDICE_PDF.parent / f"chroma_pdf_{modelo}", local)


def preparar_vectores(local: bool) -> dict:
    """Añade lotes pendientes y retira los obsoletos al completar la carga."""
    documentos = {generar_id(doc): doc for doc in fragmentos_pdf()}
    if not documentos:
        raise VectorStoreVacio("Prepara el índice con python -m src.indice_pdf.")
    indice = abrir_vectores(local)
    previos = set(indice.get(include=[])["ids"])
    pendientes = [clave for clave in documentos if clave not in previos]
    for inicio in range(0, len(pendientes), LOTE):
        lote = pendientes[inicio:inicio + LOTE]
        indice.add_documents([documentos[clave] for clave in lote], ids=lote)
        print(f"Indexados {inicio + len(lote)} de {len(pendientes)} pendientes", flush=True)
    retirados = previos.difference(documentos)
    if retirados:
        indice.delete(ids=sorted(retirados))
    if set(indice.get(include=[])["ids"]) != documentos.keys():
        raise IndiceIncompleto("Faltan vectores. Repite la preparación.")
    return {"total": len(documentos), "nuevos": len(pendientes), "retirados": len(retirados)}


def cargar_vectores(local: bool = False) -> Chroma:
    """Comprueba la correspondencia con SQLite antes de aceptar consultas."""
    esperados = {generar_id(doc) for doc in fragmentos_pdf()}
    indice = abrir_vectores(local)
    if not esperados or set(indice.get(include=[])["ids"]) != esperados:
        modo = "--local" if local else "--gemini"
        raise IndiceIncompleto(f"Revisa el corpus y ejecuta python -m src.vectores_pdf {modo}.")
    return indice


def main() -> None:
    """Solo envía fragmentos al proveedor cuando se solicita expresamente."""
    parser = argparse.ArgumentParser(description="Preparar Chroma para los PDF de desarrollo")
    modo = parser.add_mutually_exclusive_group(required=True)
    modo.add_argument("--local", action="store_true", help="Simular vectores sin usar la red")
    modo.add_argument("--gemini", action="store_true", help="Enviar el texto pendiente a Gemini")
    args = parser.parse_args()
    print("Simulación local" if args.local else f"Embeddings con {config.MODELO_EMBEDDINGS}")
    try:
        datos = preparar_vectores(args.local)
    except (VectorStoreVacio, config.ConfiguracionError) as error:
        parser.exit(1, f"{error}\n")
    except Exception as error:
        parser.exit(1, f"Falló la indexación ({type(error).__name__}). Revisa el volumen, "
                       "la conexión y la cuota. Puedes reanudar con el mismo comando.\n")
    print(f"Total {datos['total']} | Nuevos {datos['nuevos']} | Retirados {datos['retirados']}")


if __name__ == "__main__":
    main()
