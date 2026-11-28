from django.http import HttpRequest, HttpResponse, request

from django.shortcuts import redirect, render

from .servicios import agregar_tarea, obtener_tareas


def home(request: HttpRequest) -> HttpResponse:
    """Página de prueba: confirma que TaskFlow Web responde."""
    return redirect("listar")


def listar_tareas(request: HttpRequest) -> HttpResponse:
    """Vista para listar todas las tareas del sprint."""
    tareas = obtener_tareas()
    return render(request, "tareas/listar.html", {"tareas": tareas})

def crear_tarea(request: HttpRequest) -> HttpResponse:
    """Vista para crear una nueva tarea."""
    error = None
    if request.method == "POST":
        descripcion = request.POST.get("descripcion", "").strip()
        if descripcion:
            agregar_tarea(descripcion)
            return redirect("listar")
        else:
            error = "La descripción no puede estar vacía."
    return render(request, "tareas/crear.html", {"error": error})