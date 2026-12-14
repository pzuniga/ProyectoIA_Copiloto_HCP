# React y Vite | Etapa 14.2.1

Esta pantalla comprueba la comunicación con FastAPI (R7). El formulario de consulta sigue disponible en la interfaz original del puerto 8002. Este paso no usa Gemini ni requiere claves en React.

## Cómo ejecutar en Windows

En la raíz del repositorio, con el entorno de Python preparado, inicia FastAPI únicamente si el puerto 8002 está libre.

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8002
```

Si Docker o Uvicorn ya ocupan el puerto, revisa [la salud del servicio activo](http://127.0.0.1:8002/salud) antes de iniciar otra instancia. Comprueba que el servidor corresponda a la versión que quieres evaluar.

En otra terminal, desde la raíz, usa Node.js y npm (entorno probado con Node 24.19.0 y npm 11.17.0). Ejecuta `npm.cmd ci` al instalar o si cambia el archivo de bloqueo.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Abre [React](http://127.0.0.1:5173/). El modelo mostrado debe coincidir con el de FastAPI. La rama develop usa por defecto `gemini-3.5-flash-lite`. Si aparece otro nombre, revisa el proceso o contenedor del puerto 8002 y sus variables de entorno. Reiniciar Vite por sí solo no cambia ese valor.

## Qué demostrar

1. `main.jsx` monta el componente `App`. Al entrar, `useEffect` solicita el estado y cancela la solicitud si se desmonta el componente.
2. `src/api/cliente.js` llama a `/api/salud`. Vite elimina el prefijo `/api` y reenvía la solicitud a FastAPI en el puerto 8002.
3. `useState` permite mostrar el resultado o un aviso de error. El acordeón HTML muestra la configuración de búsqueda.
4. Compara [la respuesta del proxy](http://127.0.0.1:5173/api/salud) con [la respuesta directa](http://127.0.0.1:8002/salud). Esto acredita conectividad y configuración. La disponibilidad de Gemini se comprueba por separado.

Para detener Vite usa Ctrl+C. Para comprobar la compilación ejecuta `npm.cmd run build` dentro de `frontend`. La integración del contenido de `dist` en Docker queda para la etapa de despliegue.
