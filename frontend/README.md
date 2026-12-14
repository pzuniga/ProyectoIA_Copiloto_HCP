# React y Vite | Conversación temporal

React consulta la configuración y el catálogo del servicio activo. La búsqueda local es el modo inicial. En «Con Gemini», la declaración y el recuerdo del producto se resuelven localmente cuando se reconocen. Para generar respuestas técnicas se comparten con el proveedor la pregunta, el historial reciente de ese modo y los pasajes seleccionados. Puede generar costos. La [memoria de nivel 2](../docs/memoria_nivel_2.md) se mantiene en la pestaña. Las credenciales permanecen en FastAPI.

## Cómo ejecutar en Windows

En la raíz del repositorio, con el entorno de Python preparado, inicia FastAPI únicamente si el puerto 8014 está libre.

```powershell
$env:MODELO_CHAT = "gemini-3.5-flash-lite"
.\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8014
```

El puerto 8014 separa el desarrollo de la instancia del puerto 8002. Si Docker o Uvicorn ya ocupan el puerto, revisa [la salud del servicio activo](http://127.0.0.1:8014/salud) antes de iniciar otra instancia. Comprueba que el servidor corresponda a la versión que quieres evaluar.

En otra terminal, desde la raíz, usa Node.js y npm (entorno probado con Node 24.19.0 y npm 11.17.0). Ejecuta `npm.cmd ci` al instalar o si cambia el archivo de bloqueo.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Abre [React](http://127.0.0.1:5173/). Abre «Detalles de conexión». El modelo mostrado debe coincidir con el de FastAPI. La rama develop usa por defecto `gemini-3.5-flash-lite`. Si aparece otro nombre, revisa el proceso o contenedor del puerto 8014 y sus variables de entorno. Reiniciar Vite por sí solo no cambia ese valor.

## Prueba de la interfaz

1. En «Documentos disponibles» revisa las páginas con texto que informa `GET /corpus`. Si falla, pulsa «Reintentar».
2. Abre «Preguntas para empezar mi proyecto». Las cinco preguntas cubren el concepto, el objetivo, la cantidad de producto, las etapas y los datos. Elige «¿Qué cantidad de producto evalúo?» y comprueba que puedes editar el ejemplo de cemento gris. Para reproducir la prueba, conserva el texto original y pulsa Enter o «Consultar». Mayús + Enter permite escribir otra línea. Se envía `POST /consultar` con `solo_fuentes: true` y `k: 3`. Con el índice de referencia, la primera cita corresponde a la página 19 de construcción.
3. Despliega una fuente para leer su fragmento. Escribe «¿Y su unidad?» y consulta. Abre «Consultas anteriores» para leer la primera pregunta y sus pasajes. Cambia de modo y comprueba que el contador comienza en cero. Vuelve a la búsqueda local y comprueba que conserva los dos intercambios.
4. «Con Gemini» usa `solo_fuentes: false`. Comprueba primero el modelo y el buscador en «Detalles de conexión». «Dejar de esperar» interrumpe la espera en el navegador. Una solicitud recibida por el servidor podría continuar y generar costos.
5. En una respuesta con citas, pulsa el número entre corchetes para abrir el fragmento. «Copiar» incluye la respuesta, el archivo y la página de cada referencia. Si falta evidencia o falló la verificación, revisa el aviso antes de continuar.
6. Abre «Detalles de la consulta» para revisar el buscador y los tiempos. En modo Gemini también aparecen la versión del prompt, los tokens y el costo estimado del chat. «Sin datos» indica que falta una medición.
7. Pulsa «Nueva conversación» y comprueba que el contador vuelve a cero en ambos modos. Prueba también a recargar y a reiniciar con una consulta pendiente. El servidor puede terminar una solicitud que ya recibió.
8. Para verificar el cliente sin consumir tokens, ejecuta `node --test` desde `frontend`. Las pruebas sustituyen `fetch` y verifican ambos modos, catálogo, cancelación, historial y errores. Vite permite renderizar los componentes en Node sin un navegador. También comprueban el formato de las respuestas, las citas y las métricas.

`Asistente.jsx` usa `useState` para la pregunta y el modo, y `useRef` para el foco y el acordeón. `Documentos.jsx` recorre las fuentes con `.map()`. Los tres acordeones iniciales comparten el atributo HTML `name` para que solo quede uno abierto.

La etapa 14.2.4 usa dos componentes. React pasa el resultado a `Respuesta.jsx` mediante propiedades. Este componente muestra los pasajes con `<details>` y entrega las mediciones a `Metricas.jsx`. La API conserva la responsabilidad de verificar las citas.

## Qué demostrar

1. `main.jsx` monta el componente `App`. Al entrar, `useEffect` solicita el estado y cancela la solicitud si se desmonta el componente.
2. `src/api/cliente.js` llama a `/api/salud`. Vite elimina el prefijo `/api` y reenvía la solicitud a FastAPI en el puerto 8014.
3. `useState` permite mostrar el resultado o un aviso de error. El acordeón HTML muestra la configuración de búsqueda.
4. Compara [la respuesta del proxy](http://127.0.0.1:5173/api/salud) con [la respuesta directa](http://127.0.0.1:8014/salud). Esto acredita conectividad y configuración. La disponibilidad de Gemini se comprueba por separado.

Para detener Vite usa Ctrl+C. Para comprobar la compilación ejecuta `npm.cmd run build` dentro de `frontend`. La compilación usa la base `/web/`. En Docker, FastAPI entrega `dist` desde `api/web` y recibe las solicitudes en `/salud`, `/corpus` y `/consultar` sin el prefijo de Vite. Consulta la [verificación del despliegue](../docs/cierre_gate3_mejorado.md#comprobar-docker-en-windows).
