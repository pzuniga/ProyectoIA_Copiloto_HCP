"""Pruebas de integridad, reindexación y búsqueda del corpus HCP sin usar Gemini."""

import json  # Prepara un catálogo temporal para las pruebas de integridad.
from unittest.mock import patch  # Verifica que la segunda ejecución no calcule vectores.

import pytest  # Comprueba errores y ejecuta los casos de prueba.

from src.rag_indexer import (
    EmbeddingsPrueba,  # Genera vectores locales para las pruebas.
    buscar_similares,  # Recupera los fragmentos técnicos de una consulta.
    cargar_documentos,  # Valida los archivos del corpus frente al catálogo.
    cargar_vectorstore,  # Abre el índice guardado en disco.
    indexar_corpus,  # Actualiza una colección de prueba en Chroma.
)


def test_corpus_huellachile_v2():
    """Comprueba las 35 fichas técnicas y los seis ejercicios simulados."""
    documentos = cargar_documentos()
    tecnicos = [d for d in documentos if d.metadata["id"] != "SIM"]
    assert len(documentos) == 41
    assert len(tecnicos) == 35
    assert len({d.metadata["id"] for d in tecnicos}) == 8
    assert all(d.metadata["paginas"] and d.metadata["seccion"] for d in tecnicos)


def test_reindexacion_y_busqueda(tmp_path):
    """Verifica que se conserven los IDs y se recuperen las referencias de ambos sectores."""
    indice = indexar_corpus(persist_directory=tmp_path, local=True)
    ids = set(indice.get(include=[])["ids"])
    assert len(ids) == 41
    with patch.object(EmbeddingsPrueba, "embed_documents") as calcular:
        indexar_corpus(persist_directory=tmp_path, local=True)
        calcular.assert_not_called()

    guardado = cargar_vectorstore(tmp_path, local=True)
    assert set(guardado.get(include=[])["ids"]) == ids
    consultas = [
        ("¿Qué unidad declarada corresponde al cemento gris a la salida de planta?", "CON_declarada.txt"),
        ("¿Qué unidad declarada se usa para el servicio de mantención en minería?", "MIN_servicio.txt"),
    ]
    for pregunta, esperada in consultas:
        resultados = buscar_similares(guardado, pregunta, k=4)
        assert esperada in [d.metadata["fuente"] for d in resultados]
        assert all(d.metadata["id"] != "SIM" for d in resultados)


def test_cambio_de_ficha_y_errores(tmp_path):
    """Comprueba las actualizaciones y evita modificar el índice si el corpus es inválido."""
    carpeta = tmp_path / "corpus"
    carpeta.mkdir()
    fichas = [{"archivo": nombre, "id": "SIM"} for nombre in ("a.txt", "b.txt")]
    catalogo = {"version": "prueba", "fichas": fichas}
    (tmp_path / "catalogo_corpus.json").write_text(json.dumps(catalogo), encoding="utf-8")
    (carpeta / "a.txt").write_text("Cemento gris", encoding="utf-8")
    ficha = carpeta / "b.txt"
    ficha.write_text("Servicio industrial", encoding="utf-8")
    base = tmp_path / "indice"
    indexar_corpus(carpeta, base, local=True)
    ficha.write_text("Mantención industrial", encoding="utf-8")
    indice = indexar_corpus(carpeta, base, local=True)
    esperados = {"Cemento gris", "Mantención industrial"}
    assert set(indice.get()["documents"]) == esperados

    for texto in ("   ", "Cemento gris"):
        ficha.write_text(texto, encoding="utf-8")
        with pytest.raises(ValueError, match="vacía o duplicada"):
            indexar_corpus(carpeta, base, local=True)
    ficha.unlink()
    with pytest.raises(ValueError, match="catálogo"):
        indexar_corpus(carpeta, base, local=True)
    assert set(indice.get()["documents"]) == esperados
