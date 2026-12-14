"""Traduce los errores de validación y del servicio a respuestas JSON uniformes."""

from fastapi import FastAPI  # Registra los manejadores en la aplicación.
from fastapi.exceptions import RequestValidationError  # Identifica solicitudes inválidas.
from fastapi.responses import JSONResponse  # Devuelve el estado HTTP y el cuerpo JSON.
from starlette.exceptions import HTTPException  # Incluye rutas inexistentes y métodos incorrectos.

from api.esquemas import ErrorAPI  # Define los campos comunes de los errores.
from src.config import ConfiguracionError  # Detecta una configuración incompleta.
from src.errores_gemini import ERRORES_GEMINI, mensaje_gemini  # Comparte el diagnóstico con la consola.
from src.prevencion_prompt_inyection import IntentoDeInyeccionError  # Identifica bloqueos preventivos.
from src.rag_indexer import VectorStoreVacio  # Detecta la falta de un índice utilizable.
from src.vectores_pdf import IndiceIncompleto  # Distingue un índice vectorial desactualizado.


def error(estado, codigo, mensaje, campos=None, headers=None) -> JSONResponse:
    """Construye un error sin exponer el cuerpo de la solicitud ni excepciones internas."""
    datos = ErrorAPI(codigo=codigo, mensaje=mensaje, campos=campos or [])
    return JSONResponse(status_code=estado, content=datos.model_dump(), headers=headers)


async def error_http(request, exc: HTTPException):
    """Explica los errores de ruta y conserva las cabeceras del protocolo HTTP."""
    if exc.status_code == 404:
        return error(404, "no_encontrado", "La ruta solicitada no existe.")
    if exc.status_code == 405:
        return error(405, "metodo_no_permitido", "Método HTTP no permitido.", headers=exc.headers)
    return error(exc.status_code, "error_http", "No se pudo procesar la solicitud.", headers=exc.headers)


async def entrada_invalida(request, exc: RequestValidationError):
    """Indica los campos que se deben corregir sin repetir los valores recibidos."""
    campos = []
    for fallo in exc.errors():
        nombre = fallo["loc"][-1] if fallo["loc"] else None
        if fallo["loc"][:2] == ("body", "historial"):
            nombre = "historial"
        elif nombre not in ("pregunta", "k", "antecedente", "solo_fuentes"):
            nombre = "cuerpo"
        if nombre not in campos:
            campos.append(nombre)
    return error(422, "entrada_invalida", "Revisa los campos y límites indicados en /docs.", campos)


async def consulta_bloqueada(request, exc):
    """Comunica el bloqueo de instrucciones sospechosas."""
    return error(400, "consulta_bloqueada", "Consulta bloqueada por seguridad.")


async def servicio_no_disponible(request, exc):
    """Distingue fallos de configuración, de indexación y del proveedor externo."""
    if isinstance(exc, IndiceIncompleto):
        return error(503, "indice_incompleto", "Revisa la preparación de Chroma para los PDF.")
    if isinstance(exc, VectorStoreVacio):
        return error(503, "indice_no_disponible", "Prepara el índice con python -m src.indice_pdf.")
    if isinstance(exc, ConfiguracionError):
        return error(503, "configuracion_incompleta", "Revisa la configuración local de Gemini.")
    return error(503, "gemini_no_disponible", mensaje_gemini(exc))


async def error_interno(request, exc):
    """Evita devolver detalles técnicos de errores inesperados."""
    return error(500, "error_interno", "No se pudo completar la consulta.")


def registrar(app: FastAPI) -> None:
    """Asocia cada excepción con su respuesta HTTP."""
    app.add_exception_handler(HTTPException, error_http)
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(IntentoDeInyeccionError, consulta_bloqueada)
    for tipo in (VectorStoreVacio, ConfiguracionError, *ERRORES_GEMINI):
        app.add_exception_handler(tipo, servicio_no_disponible)
    app.add_exception_handler(Exception, error_interno)
