// TaskFlow Web: el listado consume la API REST (/api/tareas/).
// Incluye filtros por estado (en el servidor), buscador en vivo, contadores,
// completar / reabrir (PATCH), eliminar (DELETE) y avisos.

const API_URL = "/api/tareas/";
const lista = document.getElementById("lista-tareas");
const buscador = document.getElementById("buscador");
const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]").value;
const puedeEditar = lista.dataset.autenticado === "si";
let filtroActual = "";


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


// ---------- Contadores (siempre sobre TODAS las tareas) ----------
async function actualizarContadores() {
    const tareas = await llamarApi(API_URL);
    const completadas = tareas.filter((t) => t.estado === "completada").length;

    document.getElementById("total").textContent = tareas.length;
    document.getElementById("completadas").textContent = completadas;
    document.getElementById("pendientes").textContent = tareas.length - completadas;
}


// ---------- Dibujar una tarea ----------
function crearElementoTarea(tarea) {
    const li = document.createElement("li");
    li.className = "tarea";
    li.dataset.id = tarea.id;
    li.dataset.estado = tarea.estado;

    const fecha = new Date(tarea.creado_en).toLocaleString("es-CO", {
        dateStyle: "short",
        timeStyle: "short",
    });
    const etiqueta = tarea.estado === "completada" ? "Completada" : "Pendiente";
    const textoBoton = tarea.estado === "completada" ? "Reabrir" : "Completar";
    const creador = tarea.creado_por ? `por ${tarea.creado_por}` : "";
    const acciones = puedeEditar
        ? `<div class="acciones">
               <button type="button" class="btn-cambiar">${textoBoton}</button>
               <button type="button" class="btn-eliminar">Eliminar</button>
           </div>`
        : "";

    li.innerHTML = `
        <div class="info">
            <span class="texto"></span>
            <span class="estado ${tarea.estado}">${etiqueta}</span>
            <small>${fecha} <span class="creador"></span></small>
        </div>
        ${acciones}
    `;
    // textContent (y no innerHTML) para la descripción: así nadie puede inyectar HTML.
    li.querySelector(".texto").textContent = `${tarea.id} - ${tarea.descripcion}`;
    li.querySelector(".creador").textContent = creador;
    return li;
}


// ---------- Cargar la lista desde la API (con filtro por estado) ----------
async function cargarTareas(estado = filtroActual) {
    filtroActual = estado;
    const url = estado ? `${API_URL}?estado=${estado}` : API_URL;

    try {
        const tareas = await llamarApi(url);
        lista.innerHTML = "";
        tareas.forEach((tarea) => lista.appendChild(crearElementoTarea(tarea)));
        filtrarPorTexto();
        await actualizarContadores();
    } catch (error) {
        mostrarAviso("No se pudieron cargar las tareas.", "error");
    }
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
        cargarTareas(boton.dataset.estado);
    });
});

buscador.addEventListener("input", filtrarPorTexto);

if (!puedeEditar) {
    document.getElementById("aviso-sesion").hidden = false;
}

cargarTareas();