"""Verifica el índice, la interfaz y las consultas sin usar PDF privados ni servicios externos."""

import json  # Crea un catálogo mínimo para cada prueba.
from unittest.mock import Mock  # Simula el modelo y comprueba qué recibe.

import pytest  # Aísla los datos del proyecto y verifica fallos previstos.
from fastapi.testclient import TestClient  # Consulta las rutas en memoria.
from langchain_core.messages import AIMessage  # Representa la respuesta de prueba.

from api.main import app  # Sirve los archivos web y la API.
from src import config, indice_pdf, rag_cadena  # Configura el directorio temporal y construye el índice.
from src.glosario_pdf import terminos_ingles  # Verifica el alcance del glosario local.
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


@pytest.mark.parametrize("modo", ["local", "sqlite", "chroma"])
def test_cinco_consultas_numeradas_del_mismo_caso(entorno, monkeypatch, modo, tmp_path):
    """Reproduce la conversación de prueba con fuentes ficticias y el modelo simulado."""
    indice_pdf.leer_paginas.return_value = [
        (1, "Cemento gris. Unidad declarada de referencia para este ejemplo."),
        (2, "Ficha de cemento. Módulos del ciclo de vida y límites del sistema."),
        (3, "Cemento. Categorías de insumo, datos de actividad, dato de actividad y fuente habitual."),
        (4, "Información genérica del sistema de producto."),
    ]
    indice_pdf.indexar_pdf()
    almacen = Mock()
    buscador = almacen.as_retriever.return_value
    buscador.invoke.return_value = []
    cargar = Mock(return_value=almacen)
    monkeypatch.setattr(rag_cadena, "cargar_vectores", cargar)
    monkeypatch.setattr(config, "BUSQUEDA_PDF", "sqlite" if modo == "sqlite" else "chroma")
    entorno.modelo.invoke.return_value = AIMessage(content="Resultado del ejemplo [1].")
    historial = []
    with TestClient(app) as cliente:
        for texto, pagina in [
            ("1. Estoy desarrollando una HCP de cemento gris a la salida de planta.", None),
            ("2. ¿Cuál es mi unidad declarada?", "1"),
            ("3. ¿Qué límites del sistema debería considerar?", "2"),
            ("4. ¿Qué datos de actividad necesito recopilar?", "3"),
            ("1. ¿Qué producto estoy evaluando?", None),
        ]:
            r = cliente.post("/consultar", json={
                "pregunta": texto, "historial": historial, "k": 4, "solo_fuentes": modo == "local",
            })
            assert r.status_code == 200
            datos = r.json()
            assert datos["metricas"]["turnos_previos"] == len(historial)
            if pagina is None:
                assert "cemento gris a la salida de planta" in datos["respuesta"]
                assert not datos["citas"] and datos["metricas"]["tokens"]["total"] == 0
            else:
                assert datos["citas"][0]["paginas"] == pagina
                assert len({c["fragmento"] for c in datos["citas"]}) == len(datos["citas"]) <= 4
                if modo != "local":
                    sistema, humano = entorno.modelo.invoke.call_args.args[0].to_messages()
                    assert "hcp_pdf_v7" == datos["metricas"]["version_prompt"]
                    assert "cemento gris" not in sistema.content and "decisión práctica" in sistema.content
                    assert "<caso_usuario>cemento gris a la salida de planta</caso_usuario>" in humano.content
                    assert "<pregunta>¿" in humano.content
            historial.append({"pregunta": texto, "respuesta": datos["respuesta"]})
    assert entorno.modelo.invoke.call_count == (0 if modo == "local" else 3)
    assert cargar.call_count == buscador.invoke.call_count == (3 if modo == "chroma" else 0)
    if modo == "chroma":
        ultima = buscador.invoke.call_args.args[0]
        assert "cemento gris" in ultima and "datos de actividad" in ultima
        assert "unidad declarada" not in ultima and "límites" not in ultima
    lineas = (tmp_path / "registro_rag.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 5 and "cemento gris" not in lineas[-1]


@pytest.mark.parametrize("pregunta,origen,clave", [
    ("¿Cuáles son los cinco indicadores de calidad de datos del GHG Protocol Product Standard?", "GHG", "Alpha"),
    ("¿Qué 5 indicadores de calidad de los datos presenta el Protocolo GHG?", "GHG", "Alpha"),
    ("Según PACT v3.0, ¿el límite de la cuna a la puerta incluye el transporte aguas arriba, "
     "el uso y el fin de vida del producto?", "PACT", "Beta"),
    ("¿Y los envases según PACT?", "PACT", "Gamma"),
    ("¿Qué indicadores de calidad de datos contempla el GHG Protocol?", "GHG", "Alpha"),
    ("¿En qué procesos pide GHG Protocol recopilar datos primarios?", "GHG", "Delta"),
])
def test_recuperar_ingles_en_sqlite(entorno, tmp_path, monkeypatch, pregunta, origen, clave):
    """Usa páginas distintas a las del corpus y distractores en español y en la otra fuente."""
    fuentes = []
    for id_fuente in ("GHG", "PACT", "CON"):
        archivo = id_fuente + ".pdf"
        (tmp_path / archivo).touch()
        fuentes.append({"id": id_fuente, "archivo": archivo, "corto": id_fuente, "paginas": 3})
    indice_pdf.CATALOGO.write_text(json.dumps({"fuentes": fuentes}), encoding="utf-8")
    paginas = {
        "GHG": [(1, "Protocol product standard"), (2, "Alpha five data quality indicators."),
                (3, "Delta collect primary data and report packaging.")],
        "PACT": [(1, "Beta upstream transportation. Cradle-to-gate boundary. End of life."),
                 (2, "Gamma packaging and declared unit."), (3, "Data quality indicators and primary data.")],
        "CON": [(1, pregunta), (2, pregunta), (3, pregunta)],
    }
    indice_pdf.leer_paginas.side_effect = lambda ruta, total: paginas[ruta.stem]
    indice_pdf.indexar_pdf()
    cargar = Mock(side_effect=AssertionError("SQLite no debe llamar a Chroma"))
    monkeypatch.setattr(rag_cadena, "cargar_vectores", cargar)
    historial = [{"pregunta": "¿Qué unidad corresponde al cemento gris?", "respuesta": "Consulta anterior."}] * 3
    historial.append({"pregunta": "¿Qué datos primarios exige el GHG Protocol?", "respuesta": "Consulta anterior."})
    cuerpo = {"pregunta": pregunta, "historial": historial, "k": 3}
    entorno.modelo.invoke.return_value = AIMessage(content="Ejemplo respaldado [1].")
    with TestClient(app) as cliente:
        local = cliente.post("/consultar", json={**cuerpo, "solo_fuentes": True}).json()
        entorno.modelo.invoke.assert_not_called()
        chat = cliente.post("/consultar", json=cuerpo).json()
    for datos in (local, chat):
        assert datos["metricas"]["buscador"] == "sqlite"
        assert datos["metricas"]["fuente_glosario"] == origen
        assert 1 <= len(datos["citas"]) <= 3
        assert {c["fuente"] for c in datos["citas"]} == {origen + ".pdf"}
        assert clave in datos["citas"][0]["fragmento"]
    entorno.modelo.invoke.assert_called_once()
    assert clave in entorno.modelo.invoke.call_args.args[0].to_messages()[1].content
    cargar.assert_not_called()


def test_sqlite_conserva_busqueda_general(entorno):
    """Una comparación, un tema desconocido o una fuente ausente no fuerzan el glosario."""
    indice_pdf.indexar_pdf()
    for consulta in ("¿Cómo se mide la mantención?", "¿Qué dice PACT sobre mantención?",
                     "GHG Protocol y PACT, datos primarios para mantención",
                     "Datos primarios de mantención según GHG Protocol"):
        docs, fuente = indice_pdf.buscar_pdf_con_origen(consulta, 3)
        assert fuente is None and docs[0].metadata["id"] == "PR"


def test_comparaciones_no_se_restringen_a_una_fuente():
    """Solo una referencia inequívoca y un concepto del glosario activan la expansión."""
    for pregunta in ("GHG Protocol y PACT, datos primarios", "PACT e ISO 14067, unidad declarada",
                     "¿Qué datos de actividad debo recopilar?", "¿Qué indica PACT sobre minería?"):
        assert terminos_ingles(pregunta) == ("", [])
