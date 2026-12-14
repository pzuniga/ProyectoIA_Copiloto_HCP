"""Ejecuta una consulta de huella de carbono con recuperación de evidencia y citas."""

import argparse  # Recibe la pregunta y las opciones de consola.
import json  # Presenta las respuestas y métricas en la terminal.
from functools import lru_cache  # Reutiliza el servicio sin guardar conversaciones.
from html import escape  # Mantiene el texto del usuario dentro de sus delimitadores.
from time import perf_counter  # Mide la duración completa de la consulta.

from src import config  # Define los parámetros predeterminados.
from src.errores_gemini import ERRORES_GEMINI, codigo_proveedor, mensaje_gemini  # Diagnóstico seguro.
from src.indice_pdf import buscar_pdf  # Recupera texto y páginas del índice local.
from src.llm import obtener_modelo_chat  # Crea el cliente de generación cuando se necesita.
from src.metricas import guardar_jsonl, medir, resumir_uso  # Registra duración, tokens y costo.
from src.prevencion_prompt_inyection import (
    IntentoDeInyeccionError,  # Distingue bloqueos de errores de entrada.
    filtrar_documentos,  # Descarta instrucciones incrustadas en los fragmentos.
    validar_pregunta,  # Comprueba la consulta antes de usar servicios externos.
)
from src.prompts import CITAS_INVALIDAS, PROMPT_RAG, SIN_INFORMACION, VERSION_PROMPT_RAG  # Plantilla y control de versión.
from src.rag_indexer import (
    VectorStoreVacio,  # Permite indicar cómo preparar la base.
    buscar_similares,  # Recupera fichas técnicas mediante LangChain.
)
from src.utilidades import (
    citas_utilizadas,  # Verifica la numeración devuelta.
    extraer_texto,  # Lee la respuesta visible del modelo.
    formatear_contexto,  # Prepara los fragmentos y las referencias.
)
from src.vectores_pdf import cargar_vectores  # Comprueba el índice de PDF sin regenerarlo.


class ServicioRAG:
    """Coordina la validación, la búsqueda y la respuesta para una consulta."""

    def __init__(self, vector_store=None, modelo=None):
        """Permite sustituir la base y el modelo durante las pruebas."""
        self.vector_store = vector_store
        self.modelo = modelo

    def consultar(self, pregunta: str, k: int | None = None, antecedente: str = "",
                  solo_fuentes: bool = False) -> dict:
        """Responde con fuentes verificables y deja un registro por intento."""
        inicio = perf_counter()
        k = config.K_POR_DEFECTO if k is None else k
        tiempos = dict.fromkeys(["seguridad", "busqueda", "armado_prompt", "generacion"], 0.0)
        metricas = {
            "tiempo_ms": tiempos, "k": k, "version_prompt": VERSION_PROMPT_RAG,
            "tokens": {"entrada": 0, "salida": 0, "total": 0}, "costo_estimado_usd": 0.0,
            "chunks_descartados": 0,
        }
        estado = "error"
        etapa = "seguridad"
        try:
            with medir(tiempos, etapa):
                validar_pregunta(pregunta)
                if antecedente:
                    validar_pregunta(antecedente)
                if type(k) is not int or not 1 <= k <= 8:
                    raise ValueError("k debe ser un entero entre 1 y 8.")

            etapa = "busqueda"
            with medir(tiempos, etapa):
                consulta = f"{antecedente} {pregunta}".strip()
                if self.vector_store is not None and not solo_fuentes:
                    metricas["buscador"] = "chroma"
                    documentos = buscar_similares(self.vector_store, consulta, k)
                elif not solo_fuentes and config.BUSQUEDA_PDF == "chroma":
                    metricas["buscador"] = "chroma"
                    metricas["modelo_embeddings"] = config.MODELO_EMBEDDINGS
                    documentos = buscar_similares(cargar_vectores(), consulta, k)
                else:
                    metricas["buscador"] = "sqlite"
                    documentos = buscar_pdf(consulta, k)

            etapa = "armado_prompt"
            with medir(tiempos, etapa):
                seguros = filtrar_documentos(documentos)
                metricas["chunks_descartados"] = len(documentos) - len(seguros)
                contexto, referencias = formatear_contexto(seguros)
                if seguros and not solo_fuentes:
                    mensajes = PROMPT_RAG.invoke({
                        "contexto": contexto, "pregunta": escape(pregunta),
                        "antecedente": escape(antecedente),
                    })

            respuesta, citas = SIN_INFORMACION, []
            motivo = "sin_evidencia"
            if solo_fuentes:
                motivo = "busqueda_local"
                citas = referencias
                respuesta = ("Revisa los fragmentos recuperados." if citas else
                             "No encontré coincidencias. Prueba con otras palabras.")
            elif seguros:
                etapa = "generacion"
                with medir(tiempos, etapa):
                    detalle = metricas["detalle_generacion_ms"] = {}
                    with medir(detalle, "cliente"):
                        modelo = self.modelo if self.modelo is not None else obtener_modelo_chat()
                    metricas["tokens"], metricas["costo_estimado_usd"] = None, None
                    with medir(detalle, "invocacion"):
                        mensaje = modelo.invoke(mensajes)
                    uso = getattr(mensaje, "usage_metadata", None)
                    metricas["tokens"], metricas["costo_estimado_usd"] = resumir_uso(uso)
                    texto = extraer_texto(mensaje.content)
                    if texto != "SIN_EVIDENCIA":
                        citas = citas_utilizadas(texto, referencias)
                        if citas:
                            motivo, respuesta = "respondida", texto
                        elif texto.startswith("¿") and texto.endswith("?") and texto.count("?") == 1 and "[" not in texto:
                            motivo, respuesta = "aclaracion", texto
                        else:
                            motivo, respuesta = "citas_invalidas", CITAS_INVALIDAS

            estado = motivo
            metricas["estado"] = estado
            return {
                "respuesta": respuesta, "fuentes": [c["fuente"] for c in citas],
                "citas": citas, "metricas": metricas,
            }
        except IntentoDeInyeccionError:
            estado = "bloqueada"
            raise
        except Exception as error:
            metricas["etapa_error"] = etapa
            metricas["tipo_error"] = type(error).__name__
            metricas["codigo_http_proveedor"] = codigo_proveedor(error)
            raise
        finally:
            metricas["tiempo_total_ms"] = round((perf_counter() - inicio) * 1000, 3)
            guardar_jsonl(pregunta if isinstance(pregunta, str) else "", estado, metricas)


@lru_cache(maxsize=1)
def obtener_servicio_rag() -> ServicioRAG:
    """Reutiliza el servicio durante el proceso sin compartir el historial de usuarios."""
    return ServicioRAG()


def main() -> None:
    """Ejecuta una pregunta o una sesión temporal desde la consola."""
    parser = argparse.ArgumentParser(description="Consulta los PDF del catálogo HCP")
    entrada = parser.add_mutually_exclusive_group(required=True)
    entrada.add_argument("pregunta", nargs="?", help="Pregunta entre comillas")
    entrada.add_argument("--conversar", action="store_true", help="Conserva la pregunta anterior")
    parser.add_argument("--k", type=int, default=config.K_POR_DEFECTO)
    parser.add_argument("--solo-fuentes", action="store_true", help="Busca sin llamar a Gemini")
    args = parser.parse_args()
    servicio = obtener_servicio_rag()
    anterior = ""
    while True:
        pregunta = input("Pregunta (Enter para salir): ").strip() if args.conversar else args.pregunta
        if args.conversar and not pregunta:
            break
        try:
            resultado = servicio.consultar(pregunta, args.k, anterior, args.solo_fuentes)
            print(json.dumps(resultado, ensure_ascii=False, indent=2))
            anterior = pregunta
        except (IntentoDeInyeccionError, VectorStoreVacio, config.ConfiguracionError) as error:
            if not args.conversar:
                parser.exit(1, f"{error}\n")
            print(error)
        except ERRORES_GEMINI as error:
            mensaje = mensaje_gemini(error)
            if not args.conversar:
                parser.exit(1, mensaje + "\n")
            print(mensaje)
        except ValueError:
            parser.exit(1, "Verifica la pregunta, el valor de k (1 a 8) y la configuración.\n")
        except Exception:
            parser.exit(1, "Falló la consulta. Revisa el índice, Gemini y el último registro local.\n")
        if not args.conversar:
            break


if __name__ == "__main__":
    main()
