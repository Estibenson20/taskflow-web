// TaskFlow Web: el listado consume la API REST (/api/tareas/).
// Incluye filtros (estado, proyecto, sprint, prioridad y "mis tareas") que se
// resuelven en el servidor, buscador en vivo, contadores, completar / reabrir (PATCH),
// eliminar (DELETE) y avisos.

const API_URL = "/api/tareas/";
const lista = document.getElementById("lista-tareas");
const buscador = document.getElementById("buscador");
const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]").value;
const puedeEditar = lista.dataset.autenticado === "si";
const usuarioActual = lista.dataset.usuario;

const selectProyecto = document.getElementById("filtro-proyecto");
const selectSprint = document.getElementById("filtro-sprint");
const selectPrioridad = document.getElementById("filtro-prioridad");
const casillaMias = document.getElementById("solo-mias"); // solo existe con sesión

// Todos los filtros activos en un solo lugar.
const filtros = { estado: "", proyecto: "", sprint: "", prioridad: "", responsable: "" };
const PRIORIDADES = { alta: "Alta", media: "Media", baja: "Baja" };


// Arma la URL de la API con los filtros que tengan valor.
// Ejemplo: /api/tareas/?sprint=1&prioridad=alta
function construirUrl(incluirEstado = true) {
    const parametros = new URLSearchParams();
    for (const [clave, valor] of Object.entries(filtros)) {
        if (valor && (incluirEstado || clave !== "estado")) {
            parametros.append(clave, valor);
        }
    }
    const consulta = parametros.toString();
    return consulta ? `${API_URL}?${consulta}` : API_URL;
}


// ---------- Aviso flotante ----------
function mostrarAviso(mensaje, tipo = "exito") {
    const aviso = document.getElementById("aviso");
    aviso.textContent = mensaje;
    aviso.className = `aviso ${tipo}`;
    aviso.hidden = false;
    setTimeout(() => {
        aviso.hidden = true;
    }, 2500);
}


// ---------- Hablar con la API ----------
async function llamarApi(url, metodo = "GET", datos = null) {
    const respuesta = await fetch(url, {
        method: metodo,
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrfToken,
        },
        body: datos ? JSON.stringify(datos) : undefined,
    });
    if (!respuesta.ok) {
        throw new Error(`La API respondió ${respuesta.status}`);
    }
    return metodo === "DELETE" ? null : respuesta.json();
}


// ---------- Contadores (sobre el proyecto / sprint / prioridad elegidos, sin importar el estado) ----------
async function actualizarContadores() {
    const tareas = await llamarApi(construirUrl(false));
    const completadas = tareas.filter((t) => t.estado === "completada").length;

    document.getElementById("total").textContent = tareas.length;
    document.getElementById("completadas").textContent = completadas;
    document.getElementById("pendientes").textContent = tareas.length - completadas;
}


// ---------- Dibujar una tarea (una fila de la tabla) ----------
function crearElementoTarea(tarea) {
    const fila = document.createElement("tr");
    fila.className = "tarea";
    fila.dataset.id = tarea.id;
    fila.dataset.estado = tarea.estado;

    const fecha = new Date(tarea.creado_en).toLocaleString("es-CO", {
        dateStyle: "short",
        timeStyle: "short",
    });
    const etiqueta = tarea.estado === "completada" ? "Completada" : "Pendiente";
    const textoBoton = tarea.estado === "completada" ? "Reabrir" : "Completar";
    const prioridad = PRIORIDADES[tarea.prioridad] ? tarea.prioridad : "media";

    // La API dice qué puede hacer quien consulta con ESTA tarea (dueño, responsable o admin).
    // Ocultar botones es solo comodidad: si alguien los fuerza, la API responde 403.
    const botonCambiar = tarea.puede_modificar
        ? `<button type="button" class="btn-cambiar">${textoBoton}</button>`
        : "";
    const botonEliminar = tarea.puede_eliminar
        ? `<button type="button" class="btn-eliminar">Eliminar</button>`
        : "";
    let acciones = `${botonCambiar}${botonEliminar}`;
    if (!acciones && puedeEditar) {
        acciones = `<small class="ajena">Solo lectura</small>`;
    }

    fila.innerHTML = `
        <td class="col-num">${tarea.id}</td>
        <td class="texto"></td>
        <td><span class="estado ${tarea.estado}">${etiqueta}</span></td>
        <td><span class="prioridad ${prioridad}">${PRIORIDADES[prioridad]}</span></td>
        <td class="celda-sprint"></td>
        <td class="responsables"></td>
        <td class="creador"></td>
        <td class="col-fecha">${fecha}</td>
        <td class="acciones">${acciones}</td>
    `;

    // textContent (y no innerHTML) para todo lo que escribe un usuario: así nadie puede inyectar HTML.
    fila.querySelector(".texto").textContent = tarea.descripcion;
    fila.querySelector(".creador").textContent = tarea.creado_por || "—";
    fila.querySelector(".responsables").textContent = tarea.responsables.length
        ? tarea.responsables.join(", ")
        : "—";

    const celdaSprint = fila.querySelector(".celda-sprint");
    if (tarea.sprint_nombre) {
        const chip = document.createElement("span");
        chip.className = "chip-sprint";
        chip.textContent = tarea.sprint_nombre;
        celdaSprint.appendChild(chip);
    } else {
        celdaSprint.textContent = "—";
    }
    return fila;
}


// ---------- Cargar la lista desde la API (con todos los filtros) ----------
async function cargarTareas() {
    try {
        const tareas = await llamarApi(construirUrl());
        lista.innerHTML = "";
        tareas.forEach((tarea) => lista.appendChild(crearElementoTarea(tarea)));
        filtrarPorTexto();
        await actualizarContadores();
    } catch (error) {
        mostrarAviso("No se pudieron cargar las tareas.", "error");
    }
}


// ---------- Llenar las listas de proyectos y sprints desde la API ----------
function llenarSelect(select, elementos, textoTodos, texto = (e) => e.nombre) {
    select.innerHTML = "";
    select.appendChild(new Option(textoTodos, ""));
    elementos.forEach((elemento) => select.appendChild(new Option(texto(elemento), elemento.id)));
}


// ---------- Fechas de los sprints ----------
let sprintsCargados = [];

// "2026-12-01" -> "01/12/2026". Se arma a mano para que la zona horaria no corra el día.
function formatearFecha(texto) {
    const [anio, mes, dia] = texto.split("-");
    return `${dia}/${mes}/${anio}`;
}

function textoSprint(sprint) {
    return `${sprint.nombre} (${formatearFecha(sprint.fecha_inicio).slice(0, 5)} – ${formatearFecha(sprint.fecha_fin).slice(0, 5)})`;
}

// Días que faltan para que termine el sprint (o si ya terminó / aún no empieza).
function estadoDelSprint(sprint) {
    const hoy = new Date();
    hoy.setHours(0, 0, 0, 0);
    const inicio = new Date(`${sprint.fecha_inicio}T00:00:00`);
    const fin = new Date(`${sprint.fecha_fin}T00:00:00`);
    const unDia = 24 * 60 * 60 * 1000;
    if (hoy < inicio) {
        return `Empieza en ${Math.round((inicio - hoy) / unDia)} día(s)`;
    }
    if (hoy > fin) {
        return "Sprint finalizado";
    }
    const quedan = Math.round((fin - hoy) / unDia);
    return quedan === 0 ? "Último día del sprint" : `Quedan ${quedan} día(s)`;
}

async function cargarProyectos() {
    try {
        llenarSelect(selectProyecto, await llamarApi("/api/proyectos/"), "Todos los proyectos");
    } catch (error) {
        mostrarAviso("No se pudieron cargar los proyectos.", "error");
    }
}

// Los sprints dependen del proyecto elegido: /api/sprints/?proyecto=1
async function cargarSprints() {
    const url = filtros.proyecto ? `/api/sprints/?proyecto=${filtros.proyecto}` : "/api/sprints/";
    try {
        sprintsCargados = await llamarApi(url);
        llenarSelect(selectSprint, sprintsCargados, "Todos los sprints", textoSprint);
    } catch (error) {
        mostrarAviso("No se pudieron cargar los sprints.", "error");
    }
}

// El título y la barra de información muestran en qué sprint estamos y sus fechas.
function actualizarTitulo() {
    const info = document.getElementById("info-sprint");
    const sprint = sprintsCargados.find((s) => String(s.id) === filtros.sprint);
    if (!sprint) {
        document.getElementById("titulo").textContent = "Tareas del sprint";
        info.hidden = true;
        return;
    }
    document.getElementById("titulo").textContent = `Tareas de ${sprint.nombre}`;
    const proyecto = sprint.proyecto_nombre ? ` · ${sprint.proyecto_nombre}` : "";
    info.textContent = `📅 Del ${formatearFecha(sprint.fecha_inicio)} al ${formatearFecha(sprint.fecha_fin)} · ${estadoDelSprint(sprint)}${proyecto}`;
    info.hidden = false;
}


// ---------- Buscador en vivo (sobre lo que se ve) ----------
function filtrarPorTexto() {
    const texto = buscador.value.trim().toLowerCase();
    let visibles = 0;

    document.querySelectorAll(".tarea").forEach((tarea) => {
        const descripcion = tarea.querySelector(".texto").textContent.toLowerCase();
        const coincide = descripcion.includes(texto);
        tarea.hidden = !coincide;
        if (coincide) {
            visibles++;
        }
    });

    document.getElementById("sin-resultados").hidden = visibles > 0;
}


// ---------- Completar / Reabrir (PATCH) ----------
async function cambiarEstado(tarea) {
    const nuevoEstado = tarea.dataset.estado === "pendiente" ? "completada" : "pendiente";
    try {
        await llamarApi(`${API_URL}${tarea.dataset.id}/`, "PATCH", { estado: nuevoEstado });
        mostrarAviso(nuevoEstado === "completada" ? "Tarea completada." : "Tarea reabierta.");
        await cargarTareas();
    } catch (error) {
        mostrarAviso("No se pudo actualizar la tarea.", "error");
    }
}


// ---------- Eliminar (DELETE) ----------
async function eliminarTarea(tarea) {
    if (!confirm("¿Seguro que quieres eliminar esta tarea?")) {
        return;
    }
    try {
        await llamarApi(`${API_URL}${tarea.dataset.id}/`, "DELETE");
        tarea.classList.add("saliendo");
        mostrarAviso("Tarea eliminada.");
        setTimeout(cargarTareas, 300);
    } catch (error) {
        mostrarAviso("No se pudo eliminar la tarea.", "error");
    }
}


// ---------- Conectar botones, filtros y buscador ----------
lista.addEventListener("click", (evento) => {
    const tarea = evento.target.closest(".tarea");
    if (evento.target.classList.contains("btn-cambiar")) {
        cambiarEstado(tarea);
    }
    if (evento.target.classList.contains("btn-eliminar")) {
        eliminarTarea(tarea);
    }
});

document.querySelectorAll(".filtro").forEach((boton) => {
    boton.addEventListener("click", () => {
        document.querySelectorAll(".filtro").forEach((b) => b.classList.remove("activo"));
        boton.classList.add("activo");
        filtros.estado = boton.dataset.estado;
        cargarTareas();
    });
});

selectProyecto.addEventListener("change", async () => {
    filtros.proyecto = selectProyecto.value;
    filtros.sprint = ""; // al cambiar de proyecto, el sprint elegido ya no aplica
    await cargarSprints();
    actualizarTitulo();
    cargarTareas();
});

selectSprint.addEventListener("change", () => {
    filtros.sprint = selectSprint.value;
    actualizarTitulo();
    cargarTareas();
});

selectPrioridad.addEventListener("change", () => {
    filtros.prioridad = selectPrioridad.value;
    cargarTareas();
});

if (casillaMias) {
    casillaMias.addEventListener("change", () => {
        filtros.responsable = casillaMias.checked ? usuarioActual : "";
        cargarTareas();
    });
}

buscador.addEventListener("input", filtrarPorTexto);

if (!puedeEditar) {
    document.getElementById("aviso-sesion").hidden = false;
}

cargarProyectos();
cargarSprints();
cargarTareas();
