"""Vistas web de TaskFlow: listado y creación de tareas."""

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from .servicios import agregar_tarea, obtener_tareas


def home(request: HttpRequest) -> HttpResponse:
    """Redirige la página de inicio al listado de tareas."""
    return redirect("listar")


def listar_tareas(request: HttpRequest) -> HttpResponse:
    """Muestra el listado de tareas del sprint."""
    tareas = obtener_tareas()
    return render(request, "tareas/listar.html", {"tareas": tareas})


@login_required
def crear_tarea(request: HttpRequest) -> HttpResponse:
    """Muestra el formulario (GET) y crea la tarea a nombre del usuario (POST). Exige sesión."""
    error = None
    if request.method == "POST":
        descripcion = request.POST.get("descripcion", "").strip()
        if descripcion:
            agregar_tarea(descripcion, request.user)
            return redirect("listar")
        else:
            error = "La descripción no puede estar vacía."
    return render(request, "tareas/crear.html", {"error": error})