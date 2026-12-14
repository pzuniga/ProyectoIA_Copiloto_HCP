"""Ejecuta el banco de cierre con Chroma y Gemini solo bajo petición explícita."""

import argparse  # Exige activar las consultas con costo.
import json  # Lee el banco y conserva los resultados para revisión local.
from datetime import datetime, timezone  # Separa los ensayos por fecha UTC.

from src import config  # Obtiene las rutas y el modelo efectivo.
from src.errores_gemini import ERRORES_GEMINI, mensaje_gemini  # Evita exponer datos internos.
from src.rag_cadena import ServicioRAG  # Usa la misma cadena que la API.

CASOS = ("PACT-02", "GHG-01") * 3 + ("CON-01", "MIN-01", "NCH-01", "EA3-02")


def ejecutar(servicio: ServicioRAG) -> None:
    """Guarda cada respuesta y sus referencias sin copiar el texto de los PDF."""
    banco = config.RAIZ_PROYECTO / "docs/banco_hcp_v1.json"
    preguntas = {c["id"]: c["pregunta"] for c in json.loads(banco.read_text(encoding="utf-8"))["casos"]}
    fecha = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    config.CARPETA_LOGS.mkdir(parents=True, exist_ok=True)
    ruta = config.CARPETA_LOGS / f"validacion_gate3_{fecha}.jsonl"
    print(f"Resultados locales en {ruta}")
    with ruta.open("x", encoding="utf-8") as archivo:
        for numero, caso in enumerate(CASOS, 1):
            print(f"{numero}/{len(CASOS)} {caso}", flush=True)
            resultado = servicio.consultar(preguntas[caso], k=3)
            citas = [{k: c[k] for k in ("numero", "fuente", "paginas")} for c in resultado["citas"]]
            fila = {"caso": caso, "modelo": config.MODELO_CHAT, "respuesta": resultado["respuesta"],
                    "citas": citas, "metricas": resultado["metricas"]}
            print(json.dumps(fila, ensure_ascii=False), file=archivo, flush=True)
            print(fila["respuesta"], citas, flush=True)


def main() -> None:
    """Detiene el ensayo al primer fallo para evitar consultas repetidas."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gemini", action="store_true", required=True,
                        help="Envía diez preguntas y sus pasajes a Gemini. Puede generar costos.")
    parser.parse_args()
    if config.MODELO_CHAT.removeprefix("models/") != "gemini-3.5-flash-lite":
        parser.error("Revisa MODELO_CHAT. La evaluación requiere gemini-3.5-flash-lite.")
    config.BUSQUEDA_PDF = "chroma"
    try:
        ejecutar(ServicioRAG())
    except ERRORES_GEMINI as error:
        parser.exit(1, mensaje_gemini(error) + "\n")
    except Exception:
        parser.exit(1, "Ensayo interrumpido. Revisa el índice y el último registro local.\n")


if __name__ == "__main__":
    main()
