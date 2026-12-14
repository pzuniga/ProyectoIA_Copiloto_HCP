"""Comprueba la evaluación por página sin PDF privados, índice real ni llamadas al modelo."""

import json  # Comprueba la cobertura del banco y el informe de salida.
from unittest.mock import Mock, call  # Sustituye al buscador y revisa sus parámetros.

import pytest  # Parametriza casos y aísla las rutas de la aplicación.
from langchain_core.documents import Document  # Representa un fragmento simulado.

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
