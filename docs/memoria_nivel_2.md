# Memoria temporal del Copiloto HCP

Esta mejora de `develop` es posterior a [Gate 3](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/gate3-final). La memoria ayuda a interpretar el caso del usuario. Las afirmaciones técnicas requieren respaldo en las fuentes que se recuperan en la consulta actual.

## Probar en la web

1. En **Buscar en PDF**, pregunta «¿Qué unidad declarada corresponde al cemento gris a la salida de planta?».
2. Continúa con «¿Y qué límites debería considerar?». En **Detalles de la consulta** debe figurar un intercambio previo. Revisa las fuentes actuales y despliega la pregunta anterior para comparar las referencias.
3. Cambia a **Con Gemini**. Ese modo empieza con su propio historial vacío. Puedes volver al modo local sin enviar nada a Gemini.
4. Pulsa **Nueva conversación** para cambiar de caso. Se vacían ambos historiales de la pestaña. Recargar tiene el mismo efecto. En la consola, `python -m src.rag_cadena --conversar --solo-fuentes` permite probar sin clave. Escribe `/nueva` para reiniciar o pulsa Enter en blanco para salir.

En Windows reinicia FastAPI con el código actualizado y ejecuta [React](../frontend/README.md). El puerto 8014 sirve también la interfaz sencilla de FastAPI. En Docker hay que reconstruir la imagen para incorporar los cambios.

## Contrato de la API

El cliente adjunta a `POST /consultar` hasta cinco pares de pregunta y respuesta en orden cronológico. El historial es opcional. Se conserva el campo `antecedente` para clientes anteriores. Ejemplo local sin credenciales.

```json
{
  "pregunta": "¿Y qué límites debería considerar?",
  "solo_fuentes": true,
  "k": 3,
  "historial": [
    {
      "pregunta": "¿Qué unidad declarada corresponde al cemento gris a la salida de planta?",
      "respuesta": "Revisa los fragmentos recuperados."
    }
  ]
}
```

| Etapa | Comportamiento y evidencia |
|---|---|
| Entrada (R5, R7) | [Pydantic](../api/esquemas.py) valida la estructura. Cada pregunta admite de 3 a 1.000 caracteres y cada respuesta previa de 1 a 1.200. Los clientes recortan solo el texto que reenvían. La API rechaza excesos o campos desconocidos con 422 y bloquea patrones sospechosos en ambos textos con 400. |
| Recuperación (R3, R6) | [La cadena](../src/rag_cadena.py) hace una sola búsqueda. Para seguimientos breves o con referencias al caso, agrega hasta 160 caracteres de cada pregunta previa hasta encontrar la última consulta autónoma. Las respuestas del modelo quedan fuera de la búsqueda. La [regla local](../src/memoria.py) puede confundir una pregunta corta sobre otro producto. Al cambiar de proyecto conviene reiniciar. |
| Generación (R4) | Las consultas independientes conservan `hcp_pdf_v5`. En los seguimientos, [hcp_pdf_v6](../src/prompts.py) separa el historial del contexto documental. Se escapan los textos y se retira la numeración de citas previas. El modelo recibe hasta cinco intercambios incluso si la búsqueda fue autónoma. Las referencias se validan contra los fragmentos actuales. Comprobar la numeración no basta para asegurar exactitud técnica. |
| Privacidad (R10) | Cada pestaña mantiene dos historiales independientes en memoria. No se usa almacenamiento del navegador ni una sesión en FastAPI. Los pasajes previos y las métricas quedan en la vista y se excluyen del historial enviado. El registro JSONL conserva la pregunta actual con enmascaramiento básico y métricas. Reiniciar no borra esos registros ni revoca peticiones que el servidor ya recibió. |
| Consumo (R12) | Buscar en PDF usa SQLite sin llamadas al proveedor. Con Gemini se comparte el historial de ese modo. Si se activa Chroma, la consulta de búsqueda se comparte con el modelo de embeddings. La memoria no agrega llamadas al modelo. `turnos_previos` cuenta los intercambios y `tokens_historial_estimados` aproxima el texto adicional del prompt a razón de cuatro caracteres por token. El total del proveedor ya incluye ese aporte. La estimación de costo del chat excluye los embeddings. |

## Comprobaciones reproducibles (R8 y R9)

En la raíz, ejecuta `.\.venv\Scripts\python.exe -m pytest -q`. Dentro de `frontend`, ejecuta `node --test` y `npm.cmd run build`. Las pruebas de la [API](../tests/test_api.py), [SQLite](../tests/test_pdf.py), [consola](../tests/test_rag_cadena.py), [cliente](../frontend/tests/memoria.test.js) e [interfaz](../frontend/tests/interfaz.test.js) cubren aislamiento, cinco turnos, reinicio, referencias independientes, validación y respuestas tardías.

En la comprobación local con SQLite y tres resultados por pregunta, la consulta de cemento llevó a la página 19 de la guía de construcción. Al preguntar por la unidad declarada del servicio de mantención en minería, apareció primero la página 33 de la guía de proveedores mineros. «¿Y su unidad?» mantuvo esa página como primer resultado. Es una comprobación de recuperación. La generación se ensayó con respuestas simuladas y los componentes de React se renderizaron en Node.
