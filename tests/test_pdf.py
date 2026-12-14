"""Verifica el índice, la interfaz y las consultas sin usar PDF privados ni servicios externos."""

import json  # Crea un catálogo mínimo para cada prueba.
from unittest.mock import Mock  # Simula el modelo y comprueba qué recibe.

import pytest  # Aísla los datos del proyecto y verifica fallos previstos.
from fastapi.testclient import TestClient  # Consulta las rutas en memoria.
from langchain_core.messages import AIMessage  # Representa la respuesta de prueba.

from api.main import app  # Sirve los archivos web y la API.
from src import config, indice_pdf  # Configura el directorio temporal y construye el índice.
from src.rag_cadena import ServicioRAG, obtener_servicio_rag  # Sustituye solo la generación.


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    """Prepara una fuente ficticia con una página de texto y otra sin texto."""
    monkeypatch.setattr(config, "BUSQUEDA_PDF", "sqlite")
    monkeypatch.setattr(config, "CARPETA_PDF", tmp_path)
    monkeypatch.setattr(config, "INDICE_PDF", tmp_path / "prueba.sqlite")
    monkeypatch.setattr(config, "CARPETA_LOGS", tmp_path)
    monkeypatch.setattr(indice_pdf, "CATALOGO", tmp_path / "catalogo.json")
    ficha = {"id": "PR", "archivo": "guia(1).pdf", "corto": "Guía de prueba", "paginas": 2}
    indice_pdf.CATALOGO.write_text(json.dumps({"fuentes": [ficha]}), encoding="utf-8")
    (tmp_path / "guia.pdf").touch()
    paginas = [(1, ""), (2, "La mantención se mide por hora de servicio.")]
    monkeypatch.setattr(indice_pdf, "leer_paginas", Mock(return_value=paginas))
    servicio = ServicioRAG(modelo=Mock())
    monkeypatch.setitem(app.dependency_overrides, obtener_servicio_rag, lambda: servicio)
    return servicio


def test_reindexar_y_conservar_ultimo_indice(entorno, tmp_path):
    """Evita duplicados y protege el índice anterior si falta una fuente."""
    anterior = indice_pdf.indexar_pdf()
    assert indice_pdf.indexar_pdf() == anterior
    assert anterior[0]["con_texto"] == anterior[0]["fragmentos"] == 1
    (tmp_path / "guia.pdf").rename(tmp_path / "otro.pdf")
    with pytest.raises(ValueError, match="guia"):
        indice_pdf.indexar_pdf()
    resultado, = indice_pdf.buscar_pdf("mantencion", 4)
    assert resultado.metadata["paginas"] == "2"
    assert resultado.metadata["fuente"] == "guia.pdf"


@pytest.mark.parametrize("consulta", ["categoría 3", "Categoria 3", "CATEGORÍA 12"])
def test_categoria_numerada(entorno, consulta):
    """Distingue números de categoría aunque el resto del texto sea idéntico."""
    numero = consulta.split()[-1]
    indice_pdf.leer_paginas.return_value = [
        (1, "Métodos para la categoría 1."),
        (2, f"Métodos para la categoría {numero}."),
    ]
    indice_pdf.indexar_pdf()
    primero, = indice_pdf.buscar_pdf(consulta, 1)
    assert primero.metadata["paginas"] == "2"


def test_interfaz_e_indice_faltante(entorno):
    """Entrega los recursos web y distingue un índice pendiente de una búsqueda vacía."""
    with TestClient(app) as cliente:
        pagina = cliente.get("/").text
        assert "Buscar en PDF" in pagina
        for panel in ("sugerencias", "catalogo", "metricas"):
            assert f'<details id="{panel}"' in pagina
        assert "<dialog" not in pagina and "<details open" not in pagina
        for archivo in ("estilo.css", "consulta.js", "andes.svg"):
            assert cliente.get("/web/" + archivo).status_code == 200
        assert cliente.get("/corpus").status_code == 503
        assert cliente.get("/datos/pdf/guia.pdf").status_code == 404
        consulta = {"pregunta": "mantención", "solo_fuentes": True}
        assert cliente.post("/consultar", json=consulta).status_code == 503
        indice_pdf.indexar_pdf()
        assert cliente.get("/corpus").json()[0]["paginas"] == 2
        datos = cliente.post("/consultar", json=consulta).json()
        assert datos["citas"][0]["paginas"] == "2"
        assert datos["metricas"]["tokens"]["total"] == 0
        consulta["pregunta"] = "zzzinexistente"
        assert cliente.post("/consultar", json=consulta).json()["citas"] == []
        consulta["solo_fuentes"] = "false"
        assert cliente.post("/consultar", json=consulta).status_code == 422
        entorno.modelo.invoke.assert_not_called()


def test_generacion_con_pagina(entorno):
    """Verifica que el modelo recibe la página y que la respuesta permite contrastarla."""
    indice_pdf.indexar_pdf()
    entorno.modelo.invoke.return_value = AIMessage(content="Una hora de servicio [1].")
    with TestClient(app) as cliente:
        respuesta = cliente.post("/consultar", json={"pregunta": "¿Cómo se mide la mantención?"})
    assert respuesta.json()["citas"][0]["fuente"] == "guia.pdf"
    mensajes = entorno.modelo.invoke.call_args.args[0].to_messages()
    assert "guia.pdf | pág. 2" in mensajes[1].content


def test_seguimiento_local_y_reinicio(entorno):
    """Ejecuta búsquedas en SQLite con y sin la pregunta previa, sin chat ni embeddings."""
    indice_pdf.indexar_pdf()
    with TestClient(app) as cliente:
        cuerpo = {"pregunta": "¿Y la unidad?", "solo_fuentes": True}
        turno = {"pregunta": "Mantención minera", "respuesta": "Revisa los fragmentos recuperados."}
        datos = cliente.post("/consultar", json={**cuerpo, "historial": [turno]}).json()
        assert datos["fuentes"] == ["guia.pdf"]
        assert datos["metricas"]["turnos_previos"] == 1
        assert datos["metricas"]["tokens_historial_estimados"] == datos["metricas"]["tokens"]["total"] == 0
        assert cliente.post("/consultar", json=cuerpo).json()["citas"] == []
        entorno.modelo.invoke.assert_not_called()


def test_cambio_de_tema_y_pregunta_breve(entorno):
    """Una consulta completa cambia el tema y pasa a ser la referencia del seguimiento."""
    indice_pdf.leer_paginas.return_value = [
        (1, "Cemento gris a la salida de planta."),
        (2, "Mantención en minería."),
    ]
    indice_pdf.indexar_pdf()
    historial = [{"pregunta": "¿Cuánto cemento gris sale de la planta?", "respuesta": "Revisa la guía."}]
    with TestClient(app) as cliente:
        for pregunta in ("¿Cómo se mide la mantención en minería?", "¿Y la unidad?",
                         "¿Qué límites del sistema debería considerar?"):
            datos = cliente.post("/consultar", json={
                "pregunta": pregunta, "historial": historial, "solo_fuentes": True,
            }).json()
            assert [c["paginas"] for c in datos["citas"]] == ["2"]
            historial.append({"pregunta": pregunta, "respuesta": datos["respuesta"]})
    entorno.modelo.invoke.assert_not_called()
