"""Prepara Chroma a partir de los fragmentos del índice local de PDF."""

import argparse  # Exige elegir entre la simulación local y el envío a Gemini.
import re  # Reconoce los límites y tiempos indicados por el proveedor.
from hashlib import sha256  # Separa los índices según el modelo de embeddings.
from math import ceil  # Redondea la espera hacia arriba.
from time import sleep  # Espera solo ante límites temporales de Gemini.

from langchain_chroma import Chroma  # Persiste los vectores y los metadatos de las citas.
from langchain_google_genai._common import GoogleGenerativeAIError  # Conserva la causa del fallo.

from src import config  # Ubica el volumen y el modelo configurado.
from src.indice_pdf import fragmentos_pdf  # Reutiliza la división por página de SQLite.
from src.rag_indexer import (
    VectorStoreVacio,  # Comunica la falta de datos al servicio.
    abrir_indice,  # Abre Chroma con el cliente real o el de prueba.
    generar_id,  # Detecta cambios de texto o referencia.
)

LOTE = 12  # Permite guardar cada solicitud del corpus actual por separado.


class IndiceIncompleto(VectorStoreVacio):
    """Indica que faltan vectores o que pertenecen a otra versión de los PDF."""


def abrir_vectores(local: bool) -> Chroma:
    """Separa las colecciones de PDF de las fichas, las pruebas y otros modelos."""
    modelo = "local" if local else sha256(config.MODELO_EMBEDDINGS.encode()).hexdigest()[:12]
    return abrir_indice(config.INDICE_PDF.parent / f"chroma_pdf_{modelo}", local)


def diagnosticar_gemini(error: GoogleGenerativeAIError) -> tuple[str, int]:
    """Devuelve un mensaje seguro y los segundos de espera si el límite es temporal."""
    causa = error.__cause__ or error
    codigo = getattr(causa, "code", None)
    if not isinstance(codigo, int):
        return f"Sin código HTTP ({type(causa).__name__}). Revisa la conexión a Gemini.", 0

    # Se inspeccionan los detalles localmente, sin imprimir el mensaje del proveedor.
    detalle = str(getattr(causa, "details", "")).lower()
    if codigo == 429:
        if re.search(r"per[_ ]?day|daily|por día", detalle):
            return "HTTP 429. Cuota diaria agotada. Revisa los límites en AI Studio.", 0
        if re.search(r"limit:\s*0\b|quotavalue['\"]?:\s*['\"]?0\b", detalle):
            return "HTTP 429. Cuota disponible igual a cero. Revisa el proyecto en AI Studio.", 0
        plazo = re.search(r"retrydelay['\"]?:\s*['\"]?(\d+(?:\.\d+)?)s|retry in (\d+(?:\.\d+)?)s", detalle)
        if plazo:
            espera = ceil(float(plazo.group(1) or plazo.group(2))) + 1
            return f"HTTP 429. Gemini indica esperar {espera} s.", espera if espera <= 90 else 0
        if re.search(r"per[_ ]?minute", detalle):
            return "HTTP 429. Se alcanzó el límite por minuto.", 65
        return "HTTP 429. Revisa la cuota de embeddings del proyecto en AI Studio.", 0

    motivos = {
        400: "Solicitud inválida. Revisa el modelo, la clave y el contenido del lote.",
        401: "Revisa la clave de Gemini.",
        403: "Revisa los permisos de la clave y del proyecto.",
        404: "Revisa el nombre del modelo y su disponibilidad.",
        503: "Gemini no está disponible temporalmente.",
    }
    return f"HTTP {codigo}. " + motivos.get(codigo, "Gemini rechazó la solicitud."), 0


def guardar_lote(indice: Chroma, documentos: dict, lote: list[str]) -> None:
    """Reintenta una sola vez el mismo lote si Gemini informa una espera breve."""
    partes = [documentos[clave] for clave in lote]
    try:
        indice.add_documents(partes, ids=lote)
    except GoogleGenerativeAIError as error:
        mensaje, espera = diagnosticar_gemini(error)
        if not espera:
            raise
        print(f"{mensaje} Reintento único en {espera} s.", flush=True)
        sleep(espera)
        indice.add_documents(partes, ids=lote)


def preparar_vectores(local: bool) -> dict:
    """Añade lotes pendientes y retira los obsoletos al completar la carga."""
    documentos = {generar_id(doc): doc for doc in fragmentos_pdf()}
    if not documentos:
        raise VectorStoreVacio("Prepara el índice con python -m src.indice_pdf.")
    indice = abrir_vectores(local)
    previos = set(indice.get(include=[])["ids"])
    pendientes = [clave for clave in documentos if clave not in previos]
    guardados = len(documentos) - len(pendientes)
    print(f"Guardados {guardados} de {len(documentos)} | Pendientes {len(pendientes)}", flush=True)
    for inicio in range(0, len(pendientes), LOTE):
        lote = pendientes[inicio:inicio + LOTE]
        guardar_lote(indice, documentos, lote)
        guardados += len(lote)
        print(f"Indexados {guardados} de {len(documentos)}", flush=True)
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
    except GoogleGenerativeAIError as error:
        mensaje, _ = diagnosticar_gemini(error)
        parser.exit(1, f"Indexación interrumpida. {mensaje} Los lotes guardados se conservan.\n")
    except Exception as error:
        parser.exit(1, f"Falló la indexación ({type(error).__name__}). Revisa el volumen, "
                       "la conexión y la cuota. Puedes reanudar con el mismo comando.\n")
    print(f"Total {datos['total']} | Nuevos {datos['nuevos']} | Retirados {datos['retirados']}")


if __name__ == "__main__":
    main()
