"""Lógica de negocio de TaskFlow Data: leer y guardar tareas en la base de datos."""

from django.contrib.auth.models import User
from django.db.models import QuerySet

from .models import Tarea


def obtener_tareas() -> QuerySet[Tarea]:
    """Devuelve todas las tareas, de la más reciente a la más antigua."""
    return Tarea.objects.all().order_by("-creado_en")


def agregar_tarea(descripcion: str, usuario: User) -> Tarea:
    """Crea una tarea pendiente a nombre del usuario y la guarda en la base de datos."""
    return Tarea.objects.create(descripcion=descripcion, creado_por=usuario)