"""Define las entradas y salidas de la API del Copiloto HCP."""

from pydantic import (
    BaseModel,  # Valida los datos de cada solicitud y respuesta.
    ConfigDict,  # Configura la limpieza de texto y los campos admitidos.
    Field,  # Declara límites, descripciones y ejemplos para Swagger.
)

from src.memoria import Historial  # Comparte la estructura y el límite de intercambios.


class Consulta(BaseModel):
    """Recibe la pregunta, los parámetros de búsqueda y el contexto temporal opcional."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    pregunta: str = Field(
        min_length=3, max_length=1000,
        description="Pregunta sobre la huella de carbono de un producto o servicio.",
        examples=["¿Qué unidad declarada corresponde al cemento gris a la salida de planta?"],
    )
    solo_fuentes: bool = Field(
        default=False, strict=True, description="Recupera fragmentos sin enviar datos a Gemini.",
    )
    k: int | None = Field(
        default=None, ge=1, le=8, strict=True,
        description="Máximo de fragmentos recuperados. Si se omite, se usa la configuración del servicio.",
    )
    historial: Historial = Field(
        default_factory=list,
        description="Hasta cinco intercambios del mismo modo, en orden cronológico y sin documentos.",
    )
    antecedente: str = Field(
        default="", max_length=1000,
        description="Contexto opcional del caso. La API no guarda una sesión conversacional.",
    )


class Salud(BaseModel):
    """Identifica el servicio activo y los modelos configurados."""

    estado: str
    modelo_chat: str
    modelo_embeddings: str


class Cita(BaseModel):
    """Vincula una referencia numerada con el fragmento recuperado."""

    numero: int
    fuente: str
    paginas: str
    seccion: str
    fragmento: str


class Metricas(BaseModel):
    """Describe la latencia, el consumo del chat y los parámetros de recuperación."""

    tiempo_ms: dict[str, float]
    detalle_generacion_ms: dict[str, float] | None = None
    estado: str
    tiempo_total_ms: float
    tokens: dict[str, int] | None
    costo_estimado_usd: float | None
    k: int
    chunks_descartados: int
    version_prompt: str
    turnos_previos: int
    tokens_historial_estimados: int
    buscador: str | None = None
    fuente_glosario: str | None = None
    modelo_embeddings: str | None = None


class Respuesta(BaseModel):
    """Devuelve el texto generado, sus referencias y las métricas de la consulta."""

    respuesta: str
    fuentes: list[str]
    citas: list[Cita]
    metricas: Metricas


class ErrorAPI(BaseModel):
    """Mantiene la misma estructura JSON para todos los errores de la API."""

    codigo: str
    mensaje: str
    campos: list[str] = Field(default_factory=list)
