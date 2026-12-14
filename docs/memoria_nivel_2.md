# Memoria temporal del Copiloto HCP

Esta mejora de `develop` es posterior a [Gate 3](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/gate3-final). La memoria ayuda a interpretar el caso del usuario. Las afirmaciones técnicas requieren respaldo en las fuentes que se recuperan en la consulta actual.

## Probar en la web

En Windows, detén el servidor anterior con Ctrl+C y ejecuta desde la raíz del proyecto en PowerShell.

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8014
```

Abre [el Copiloto](http://127.0.0.1:8014/) y presiona Ctrl+F5. Si usas [React](../frontend/README.md), reinicia también el cliente de desarrollo. En Docker reconstruye la imagen.

Elige **Buscar en PDF** para comprobar la recuperación sin gastar tokens. Envía los mensajes de la tabla uno por uno, sin cambiar de modo ni recargar. La interfaz de FastAPI usa la configuración del servidor (cuatro fragmentos por defecto). React solicita tres. Los números al comienzo de los mensajes son opcionales.

| Mensaje | Resultado verificable con los PDF del proyecto |
|---|---|
| Estoy desarrollando una HCP de cemento gris a la salida de planta. | Confirma el caso sin buscar fuentes. |
| ¿Cuál es mi unidad declarada? | La guía sectorial de construcción, página 19, identifica una tonelada de cemento a la salida de planta. |
| ¿Qué límites del sistema debería considerar? | La ficha de cemento de la página 31 indica A1 a A3 como mínimo bajo EN 16908. |
| ¿Qué datos de actividad necesito recopilar? | La tabla de la página 23 vincula los consumos con facturas y despachos, las toneladas de clínker y cemento con producción y el porcentaje de adiciones con control de calidad. |
| ¿Qué producto estoy evaluando? | «Según lo que indicaste, estás evaluando cemento gris a la salida de planta». En los detalles deben aparecer cuatro intercambios previos y cero tokens de chat. |

En **Con Gemini**, repite desde el primer mensaje para revisar la redacción y las citas. Comprueba que las fuentes que cite correspondan a cemento y a la consulta actual. El historial de cada modo es independiente. **Nueva conversación** o recargar elimina ambos historiales de la pestaña. Tras reiniciar, la última pregunta debe pedirte el producto.

La memoria cubre los cinco últimos intercambios. Para cambiar o reponer un dato puedes escribir «Mi producto es madera aserrada». Solo se reconoce una declaración explícita en un mensaje del usuario. La función usa reglas de lenguaje y puede omitir frases distintas o interpretar mal un cambio de tema. Conviene reiniciar al empezar otro estudio.

En la consola, `python -m src.rag_cadena --conversar --solo-fuentes` permite probar sin clave. Escribe `/nueva` para reiniciar o pulsa Enter en blanco para salir.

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
| Memoria del caso (R5, R7) | Tras validar la entrada, [la regla local](../src/memoria.py) identifica declaraciones y preguntas de recuerdo simples. Usa la última declaración del usuario. Devuelve `caso_declarado`, `caso_recordado` o `caso_pendiente` sin citas. Las preguntas técnicas o mixtas continúan por la cadena documental. |
| Recuperación (R3, R6) | En seguimientos del caso, [la cadena](../src/rag_cadena.py) busca la pregunta actual con la descripción del producto. Para unidad, límites o datos de actividad, [una consulta adicional al índice local](../src/evidencia_caso.py) busca el producto y el tema juntos. Se priorizan hasta dos pasajes sin duplicarlos ni superar `k`. Sin declaración explícita se conserva el mecanismo anterior de incorporar a la búsqueda partes de las preguntas previas. Las respuestas generadas quedan fuera de la búsqueda. |
| Generación (R4) | [Las plantillas](../src/prompts.py) distinguen consultas independientes (`hcp_pdf_v5`), consultas con historial (`hcp_pdf_v6`) y consultas del caso declarado (`hcp_pdf_v7`). La última separa el producto de la evidencia y pide decisiones prácticas para el caso. Se escapan los textos y se retiran los números de citas previas. Las referencias se validan contra los fragmentos actuales. Esta verificación por sí sola no asegura exactitud técnica. |
| Privacidad (R10) | Cada pestaña mantiene dos historiales independientes en memoria. No se usa almacenamiento del navegador ni una sesión en FastAPI. Los pasajes previos y las métricas quedan en la vista y se excluyen del historial enviado. El registro JSONL conserva la pregunta actual con enmascaramiento básico y métricas. Reiniciar no borra esos registros ni revoca peticiones que el servidor ya recibió. |
| Consumo (R12) | Las declaraciones y los recuerdos reconocidos se resuelven en el servidor local sin búsqueda ni generación. Buscar en PDF usa SQLite sin llamadas al proveedor. Al generar una respuesta con Gemini se comparte el historial de ese modo. Si se activa Chroma, la consulta de búsqueda se comparte con el modelo de embeddings. La memoria no agrega llamadas al modelo. `turnos_previos` cuenta los intercambios y `tokens_historial_estimados` aproxima el texto adicional del prompt a razón de cuatro caracteres por token. El total del proveedor ya incluye ese aporte. La estimación de costo del chat excluye los embeddings. |

## Comprobaciones reproducibles (R8 y R9)

En la raíz, ejecuta `.\.venv\Scripts\python.exe -m pytest -q`. Dentro de `frontend`, ejecuta `node --test` y `npm.cmd run build`. Las pruebas de la [API](../tests/test_api.py), [SQLite](../tests/test_pdf.py), [consola](../tests/test_rag_cadena.py), [cliente](../frontend/tests/memoria.test.js) e [interfaz](../frontend/tests/interfaz.test.js) cubren aislamiento, cinco turnos, reinicio, referencias independientes, validación y respuestas tardías.

Se comprobó la secuencia de la tabla con los ocho PDF del índice local, SQLite y cuatro resultados por consulta técnica. Las páginas 19, 31 y 23 de la guía de construcción ocuparon el primer lugar en sus respectivas búsquedas. Las pruebas automatizadas usaron documentos ficticios, Chroma simulado y respuestas de modelo simuladas. Se verificaron tres invocaciones de generación para los cinco mensajes en el modo con modelo. Los componentes React se renderizaron en Node. Falta evaluar la redacción y el respaldo de cada afirmación con Gemini en vivo.
