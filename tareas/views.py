from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from .forms import ProyectoForm, SprintForm
from .models import Tarea
from .servicios import agregar_tarea, obtener_sprints, obtener_tareas, obtener_usuarios


def home(request: HttpRequest) -> HttpResponse:
    return redirect("listar")


def listar_tareas(request: HttpRequest) -> HttpResponse:
    tareas = obtener_tareas()
    return render(request, "tareas/listar.html", {"tareas": tareas})


@login_required
def crear_tarea(request: HttpRequest) -> HttpResponse:
    error = None
    if request.method == "POST":
        descripcion = request.POST.get("descripcion", "").strip()
        prioridad = request.POST.get("prioridad", "media")
        if prioridad not in dict(Tarea.PRIORIDADES):
            prioridad = "media"
        if descripcion:
            agregar_tarea(
                descripcion,
                request.user,
                prioridad=prioridad,
                sprint_id=request.POST.get("sprint") or None,
                responsables_ids=request.POST.getlist("responsables"),
            )
            return redirect("listar")
        else:
            error = "La descripción no puede estar vacía."
    contexto = {
        "error": error,
        "prioridades": Tarea.PRIORIDADES,
        "sprints": obtener_sprints(),
        "usuarios": obtener_usuarios(),
    }
    return render(request, "tareas/crear.html", contexto)


@login_required
def crear_proyecto(request: HttpRequest) -> HttpResponse:
    form = ProyectoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        proyecto = form.save()
        messages.success(request, f"Proyecto «{proyecto.nombre}» creado.")
        return redirect("crear_sprint")  # lo natural después de crear un proyecto es crearle sprints
    return render(request, "tareas/formulario.html", {"form": form, "titulo": "Nuevo proyecto"})


@login_required
def crear_sprint(request: HttpRequest) -> HttpResponse:
    form = SprintForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        sprint = form.save()
        messages.success(request, f"Sprint «{sprint.nombre}» creado ({sprint.rango}).")
        return redirect("listar")
    return render(request, "tareas/formulario.html", {"form": form, "titulo": "Nuevo sprint"})
