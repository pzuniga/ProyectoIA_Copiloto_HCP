// Controles de la consulta y del inventario local.
const formulario = document.querySelector("#consulta");
const pregunta = document.querySelector("#pregunta");
const estado = document.querySelector("#estado");
const resultado = document.querySelector("#resultado");
const sugerencias = document.querySelector("#sugerencias");
const ejemplos = document.querySelectorAll("[data-pregunta]");

// Distingue los datos aportados por el usuario de los resultados documentales.
const titulosCaso = {
  caso_declarado: "Tu caso",
  caso_recordado: "Según tu conversación",
  caso_pendiente: "Falta identificar el producto",
};

function textoVisible(texto) {
  return texto.replaceAll("**", "").replace(/^\*\s+/gm, "• ");
}

// Cada pestaña conserva hasta cinco intercambios por modo, únicamente en memoria.
const conversaciones = {local: [], ia: []};
const maxTurnos = 5;
let solicitud = null;

function mostrarHistorial() {
  const turnos = conversaciones[formulario.elements.modo.value];
  document.querySelector("#contador").textContent = "Historial de este modo · " + turnos.length + "/" + maxTurnos;
  const historial = document.querySelector("#historial");
  historial.replaceChildren();
  for (const turno of [...turnos].reverse()) {
    const fila = document.createElement("details");
    const titulo = document.createElement("summary");
    titulo.textContent = turno.pregunta;
    const texto = document.createElement("p");
    texto.textContent = textoVisible(turno.respuesta);
    fila.append(titulo, texto);
    for (const cita of turno.citas) {
      fila.append(panelCita(cita, turno.pregunta));
    }
    historial.append(fila);
  }
}

// Muestra la cobertura que tiene el índice activo.
async function cargarCatalogo() {
  const cobertura = document.querySelector("#cobertura");
  try {
    const respuesta = await fetch("/corpus");
    const fuentes = await respuesta.json();
    if (!respuesta.ok) throw new Error(fuentes.mensaje);
    document.querySelector("#cuenta").textContent = fuentes.length;
    let total = 0, texto = 0;
    for (const fuente of fuentes) {
      total += fuente.paginas;
      texto += fuente.con_texto;
      const fila = document.createElement("li");
      const detalle = document.createElement("small");
      detalle.textContent = fuente.con_texto + " de " + fuente.paginas + " páginas con texto";
      fila.append(fuente.titulo, detalle);
      document.querySelector("#lista").append(fila);
    }
    cobertura.textContent = total + " páginas en total · " + texto + " con texto consultable";
  } catch (error) {
    cobertura.textContent = error.message;
    estado.textContent = "Revisa el índice de documentos. " + error.message;
  }
}

// Resalta términos de la pregunta sin interpretar el contenido del PDF como HTML.
function fragmento(texto, consulta) {
  const parrafo = document.createElement("p");
  const palabras = new Set(consulta.toLowerCase().match(/\p{L}{4,}/gu));
  for (const parte of texto.split(/(\p{L}+)/u)) {
    if (palabras.has(parte.toLowerCase())) {
      const marca = document.createElement("mark");
      marca.textContent = parte;
      parrafo.append(marca);
    } else parrafo.append(parte);
  }
  return parrafo;
}

// Presenta las métricas que ya calcula FastAPI. Un costo desconocido se muestra sin estimar.
function mostrarMetricas(datos) {
  const panel = document.querySelector("#metricas");
  panel.open = false;
  const lista = panel.querySelector("dl");
  lista.replaceChildren();
  const filas = [
    ["Buscador", {chroma: "Chroma", sqlite: "SQLite", memoria: "Conversación local"}[datos.buscador] ?? "Sin datos"],
    ["Intercambios previos", datos.turnos_previos ?? 0],
    ["Tiempo total", (datos.tiempo_total_ms / 1000).toLocaleString("es-CL", {maximumFractionDigits: 3}) + " s"],
    ["Tiempo de búsqueda", datos.tiempo_ms.busqueda + " ms"]
  ];
  if (datos.fuente_glosario) filas.push(["Glosario bilingüe", datos.fuente_glosario]);
  if (datos.buscador === "memoria") filas.push(["Tokens de chat", 0]);
  if (datos.buscador === "chroma" || datos.tiempo_ms.generacion > 0) {
    filas.push(["Prompt", datos.version_prompt], ["Tiempo de generación", datos.tiempo_ms.generacion + " ms"],
      ["Tokens por historial (aprox.)", datos.tokens_historial_estimados ?? 0],
      ["Tokens de chat", datos.tokens?.total ?? "Sin datos"],
      ["Costo estimado del chat", datos.costo_estimado_usd == null ? "Sin datos" :
        "USD " + datos.costo_estimado_usd.toLocaleString("es-CL", {maximumFractionDigits: 8})]);
  }
  for (const [nombre, valor] of filas) {
    const termino = document.createElement("dt");
    const detalle = document.createElement("dd");
    termino.textContent = nombre;
    detalle.textContent = valor;
    lista.append(termino, detalle);
  }
}

// Cada fuente se abre por separado para mantener legible el historial.
function panelCita(cita, pregunta) {
  const detalle = document.createElement("details");
  const titulo = document.createElement("summary");
  const archivo = document.createElement("small");
  titulo.textContent = "[" + cita.numero + "] " + (cita.seccion || cita.fuente) + " · pág. " + cita.paginas;
  archivo.textContent = cita.fuente;
  detalle.append(titulo, fragmento(cita.fragmento, pregunta), archivo);
  return detalle;
}

// Conserva los números de cita que asignó la cadena.
function presentar(datos, local, texto) {
  const lista = document.querySelector("#citas");
  lista.replaceChildren();
  document.querySelector("#titulo").textContent = titulosCaso[datos.metricas.estado] ??
    (local ? "Resultados en PDF" : "Respuesta");
  const respuesta = document.querySelector("#respuesta");
  respuesta.textContent = local && datos.citas.length ? "" : textoVisible(datos.respuesta);
  for (const cita of datos.citas) lista.append(panelCita(cita, texto));
  mostrarMetricas(datos.metricas);
  resultado.hidden = false;
  document.querySelector("#titulo").focus({preventScroll: true});
  if (resultado.getBoundingClientRect().bottom > window.innerHeight) {
    resultado.scrollIntoView({block: "start"});
  }
}

// Evita que cambien la pregunta o el modo mientras llega la respuesta.
function esperar(activo) {
  for (const control of [...formulario.elements, ...ejemplos]) control.disabled = activo;
  document.querySelector("#accion").textContent = activo ? "Consultando…" : "Consultar";
  formulario.setAttribute("aria-busy", String(activo));
}

// Consulta la misma API que utiliza Swagger e informa los errores sin perder la pregunta.
async function consultar(evento) {
  evento.preventDefault();
  if (solicitud) return;
  const texto = pregunta.value.trim();
  const local = formulario.elements.modo.value === "local";
  resultado.hidden = true;
  if (texto.length < 3) {
    estado.textContent = "Escribe al menos tres caracteres.";
    return;
  }
  sugerencias.open = false;
  document.querySelector("#catalogo").open = false;
  const turnos = conversaciones[formulario.elements.modo.value];
  const historial = turnos.map(turno => ({
    pregunta: turno.pregunta, respuesta: Array.from(turno.respuesta).slice(0, 1200).join("")
  }));
  const control = new AbortController();
  solicitud = control;
  esperar(true);
  estado.textContent = local ? "Buscando en los documentos…" : "Preparando respuesta con Gemini…";
  try {
    const respuesta = await fetch("/consultar", {
      method: "POST", headers: {"Content-Type": "application/json"},
      signal: control.signal,
      body: JSON.stringify({pregunta: texto, solo_fuentes: local, historial})
    });
    const datos = await respuesta.json();
    if (control.signal.aborted) return;
    if (!respuesta.ok) {
      estado.textContent = datos.mensaje;
      return;
    }
    estado.textContent = "";
    presentar(datos, local, texto);
    turnos.push({pregunta: texto, respuesta: datos.respuesta, citas: datos.citas});
    if (turnos.length > maxTurnos) turnos.shift();
    mostrarHistorial();
    pregunta.value = "";
  } catch {
    if (!control.signal.aborted) estado.textContent = "No se pudo conectar con el servicio. Vuelve a intentarlo.";
  } finally {
    if (solicitud === control) {
      solicitud = null;
      esperar(false);
    }
  }
}

// Limpia los resultados al cambiar la consulta o el modo.
function actualizar() {
  document.querySelector("#aviso").hidden = formulario.elements.modo.value === "local";
  estado.textContent = "";
  resultado.hidden = true;
}

document.querySelector("#nueva").addEventListener("click", () => {
  solicitud?.abort();
  solicitud = null;
  esperar(false);
  conversaciones.local = [];
  conversaciones.ia = [];
  pregunta.value = "";
  document.querySelector("#respuesta").textContent = "";
  document.querySelector("#citas").replaceChildren();
  document.querySelector("#metricas dl").replaceChildren();
  actualizar();
  mostrarHistorial();
  pregunta.focus();
});
formulario.addEventListener("change", evento => {
  if (evento.target.name === "modo") mostrarHistorial();
});
mostrarHistorial();
formulario.addEventListener("submit", consultar);
formulario.addEventListener("input", actualizar);
pregunta.addEventListener("keydown", evento => {
  if (evento.key === "Enter" && !evento.shiftKey && !evento.isComposing) {
    evento.preventDefault();
    formulario.requestSubmit();
  }
});
for (const boton of ejemplos) {
  boton.addEventListener("click", () => {
    sugerencias.open = false;
    pregunta.value = boton.dataset.pregunta;
    actualizar();
    pregunta.focus();
  });
}
cargarCatalogo();
