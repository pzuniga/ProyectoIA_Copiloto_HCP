"""Comprueba la evaluación por página sin PDF privados, índice real ni llamadas al modelo."""

import json  # Comprueba la cobertura del banco y el informe de salida.
from unittest.mock import Mock, call  # Sustituye al buscador y revisa sus parámetros.

import pytest  # Parametriza casos y aísla las rutas de la aplicación.
from langchain_core.documents import Document  # Representa un fragmento simulado.

from src import evaluacion_fragmentos as muestra  # Contrasta los pasajes de referencia.
from src import evaluacion_rag as evaluacion  # Evalúa preguntas y calcula indicadores.


@pytest.mark.parametrize("paginas,primera,p1,p4,recall,rr", [
    ([], None, 0, 0, 0, 0),
    ([19], 1, 1, 0.25, 0.5, 1),
    ([29, 29, 19, 19], 1, 1, 0.5, 1, 1),
    ([5, 5, 5, 19, 29], 4, 0, 0.25, 0.5, 0.25),
    ([5, 6, 7, 8, 19], None, 0, 0, 0, 0),
])
def test_puntuacion(paginas, primera, p1, p4, recall, rr):
    """Mantiene el corte en cuatro y evita contar dos veces una página repetida."""
    resultado = evaluacion.puntuar({("NCH", 19), ("NCH", 29)}, [("NCH", p) for p in paginas])
    assert resultado == {
        "primera_posicion": primera, "precision_1": p1, "precision_4": p4,
        "recall_4": recall, "rr_4": rr,
    }


def test_banco_de_referencia():
    """Comprueba que la versión inicial conserva las 20 preguntas y sus 21 referencias."""
    banco = json.loads(evaluacion.BANCO.read_text(encoding="utf-8"))
    casos = banco["casos"]
    assert len(casos) == len({c["id"] for c in casos}) == len({c["pregunta"] for c in casos}) == 20
    assert all(c["referencias"] and c["respuesta_esperada"] for c in casos)
    paginas = [(c["id"], r["fuente"], r["pagina_pdf"]) for c in casos for r in c["referencias"]]
    assert len(paginas) == len(set(paginas)) == 21
    assert len({fuente for _, fuente, _ in paginas}) == 8


def test_informe_por_idioma(tmp_path, monkeypatch):
    """Distingue documentos, incluye los fallos en el promedio y protege el texto privado."""
    casos = [
        {"id": "CON-01", "pregunta": "¿Qué unidad?", "respuesta_esperada": "Dato reservado",
         "referencias": [{"fuente": "CON", "pagina_pdf": 19}]},
        {"id": "PACT-01", "pregunta": "¿Qué incluye?", "respuesta_esperada": "Otro dato",
         "referencias": [{"fuente": "PACT", "pagina_pdf": 19}]},
    ]
    ruta = tmp_path / "banco.json"
    ruta.write_text(json.dumps({"version": "1", "version_catalogo": "2", "casos": casos}))
    fuentes = [{"archivo": f + ".pdf", "id": f, "paginas": 20, "fragmentos": 22}
               for f in ("CON", "PACT")]
    docs = [Document(page_content="Texto privado", metadata={"fuente": f, "paginas": "19"})
            for f in ("PACT.pdf", "CON.pdf")]
    buscador = Mock(side_effect=[docs, []])
    monkeypatch.setattr(evaluacion, "BANCO", ruta)
    monkeypatch.setattr(evaluacion.config, "CARPETA_LOGS", tmp_path)
    monkeypatch.setattr(evaluacion, "inventario", Mock(return_value=fuentes))
    monkeypatch.setattr(evaluacion, "buscar_pdf", buscador)
    evaluacion.main()

    assert buscador.call_args_list == [call("¿Qué unidad?", 4), call("¿Qué incluye?", 4)]
    texto = (tmp_path / "evaluacion_rag.json").read_text(encoding="utf-8")
    assert "Texto privado" not in texto and "Dato reservado" not in texto
    informe = json.loads(texto)
    assert informe["casos"][0]["primera_posicion"] == 2
    assert informe["resumen"]["global"] == {
        "preguntas": 2, "precision_1": 0, "precision_4": 0.125, "recall_4": 0.5, "mrr_4": 0.25,
    }
    assert informe["resumen"]["inglés"]["recall_4"] == 0
    assert informe["resumen"]["español"]["recall_4"] == 1


def test_referencia_ausente(monkeypatch):
    """Evita tratar un índice sin la fuente requerida como un error del buscador."""
    monkeypatch.setattr(evaluacion, "inventario", Mock(return_value=[]))
    with pytest.raises(ValueError, match="NCH-01"):
        evaluacion.evaluar(json.loads(evaluacion.BANCO.read_text(encoding="utf-8")))


def test_referencias_antes_de_buscar():
    """Comprueba que la muestra usa casos y páginas del banco original."""
    banco = json.loads(evaluacion.BANCO.read_text(encoding="utf-8"))
    casos = {c["id"]: c for c in banco["casos"]}
    assert 8 <= len(muestra.REFERENCIAS) <= 15
    for caso, etiquetas in muestra.REFERENCIAS.items():
        paginas = {f"{r['fuente']}:{r['pagina_pdf']}" for r in casos[caso]["referencias"]}
        assert {etiqueta.rsplit(":", 1)[0] for etiqueta in etiquetas} == paginas


def test_precision_recall_y_f1(monkeypatch):
    """Distingue dos partes de la misma página y conserva los ceros al promediar."""
    monkeypatch.setattr(muestra, "REFERENCIAS", {"a": ["A:1:1", "A:1:2"], "b": ["B:2:1"]})
    resultado = muestra.medir_fragmentos({"a": ["A:1:1", "A:1:2"], "b": ["B:2:2"]})
    assert resultado["1"]["promedios"] == {"precision": 0.5, "recall": 0.25, "f1": 1 / 3}
    assert resultado["2"]["promedios"]["f1"] == 0.5
    assert resultado["3"]["promedios"]["f1"] == pytest.approx(0.4)
    assert resultado["4"]["promedios"]["f1"] == pytest.approx(1 / 3)


def test_ensayos_separados(tmp_path, monkeypatch):
    """Comprueba que cada ensayo envía solo la pregunta y conserva su informe."""
    fuente = {"id": "GHG", "archivo": "guia.pdf", "paginas": 1, "fragmentos": 1}
    doc = Document(page_content="Pasaje privado", metadata={"fuente": "guia.pdf", "paginas": "1", "id": "GHG"})
    caso = {"id": "X", "pregunta": "¿Qué datos se piden?", "referencias": [{"fuente": "GHG", "pagina_pdf": 1}]}
    banco = tmp_path / "banco.json"
    banco.write_text(json.dumps({"version": "1", "version_catalogo": "2", "casos": [caso]}))
    monkeypatch.setattr(evaluacion, "BANCO", banco)
    monkeypatch.setattr(evaluacion.config, "CARPETA_LOGS", tmp_path)
    monkeypatch.setattr(evaluacion, "inventario", lambda: [fuente])
    monkeypatch.setattr(muestra, "REFERENCIAS", {"X": ["GHG:1:1"]})
    monkeypatch.setattr(muestra, "fragmentos_pdf", lambda: [doc])
    indice = Mock()
    monkeypatch.setattr(evaluacion, "cargar_vectores", Mock(return_value=indice))
    buscar = Mock(return_value=[doc])
    monkeypatch.setattr(evaluacion, "buscar_similares", buscar)
    for _ in range(2):
        evaluacion.main("chroma", por_fragmento=True)
    assert buscar.call_args_list == [call(indice, caso["pregunta"], 4)] * 2
    rutas = list(tmp_path.glob("evaluacion_chroma_*.json"))
    assert len(rutas) == 2
    informe = rutas[0].read_text(encoding="utf-8")
    assert "Pasaje privado" not in informe
    assert json.loads(informe)["por_fragmento"]["1"]["promedios"]["f1"] == 1
