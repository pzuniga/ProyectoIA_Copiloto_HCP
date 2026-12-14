"""Comprueba el ensayo de cierre sin llamadas a Gemini."""

import json  # Revisa las filas locales del ensayo.
from unittest.mock import Mock  # Simula las respuestas del chat y la recuperación.

import pytest  # Verifica la interrupción ante fallos.
from langchain_core.documents import Document  # Representa un pasaje local.
from langchain_core.messages import AIMessage  # Aporta una respuesta con cita.

from src import config  # Aísla los registros temporales.
from src.rag_cadena import ServicioRAG  # Ejecuta la cadena con componentes simulados.
from src.validar_gate3 import CASOS, ejecutar, main  # Verifica el plan de diez consultas.


def test_ensayo_local(tmp_path, monkeypatch):
    """Comprueba repeticiones, métricas y ausencia del texto de los documentos."""
    monkeypatch.setattr(config, "CARPETA_LOGS", tmp_path)
    servicio = ServicioRAG(Mock(), Mock())
    ficha = Document(page_content="Pasaje privado", metadata={"fuente": "ficha.txt", "paginas": "9"})
    servicio.vector_store.as_retriever.return_value.invoke.return_value = [ficha]
    servicio.modelo.invoke.return_value = AIMessage(content="Resultado de prueba [1].")
    ejecutar(servicio)
    ruta, = tmp_path.glob("validacion_gate3_*.jsonl")
    texto = ruta.read_text(encoding="utf-8")
    filas = [json.loads(linea) for linea in texto.splitlines()]
    assert len(filas) == servicio.modelo.invoke.call_count == 10
    assert CASOS.count("PACT-02") == CASOS.count("GHG-01") == 3
    assert [fila["caso"] for fila in filas] == list(CASOS)
    assert all(f["metricas"]["k"] == 3 and f["citas"][0]["paginas"] == "9" for f in filas)
    assert "Pasaje privado" not in texto


def test_sin_autorizacion(monkeypatch):
    """Sin la opción explícita no se ejecutan las consultas."""
    monkeypatch.setattr("sys.argv", ["validar_gate3"])
    with pytest.raises(SystemExit) as salida:
        main()
    assert salida.value.code == 2
