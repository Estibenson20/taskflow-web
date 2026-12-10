"""Permisos de TaskFlow: quién puede modificar o eliminar cada tarea."""

from rest_framework import permissions
from rest_framework.request import Request

from .models import Tarea


def puede_modificar(usuario, tarea: Tarea) -> bool:
    """Completar / reabrir / editar: el creador, un responsable o un administrador."""
    if not usuario.is_authenticated:
        return False
    if usuario.is_staff or tarea.creado_por_id == usuario.id:
        return True
    return tarea.responsables.filter(id=usuario.id).exists()


def puede_eliminar(usuario, tarea: Tarea) -> bool:
    """Eliminar: solo el creador o un administrador."""
    if not usuario.is_authenticated:
        return False
    return usuario.is_staff or tarea.creado_por_id == usuario.id


class EsDuenoDeLaTarea(permissions.BasePermission):
    """Todos pueden VER cualquier tarea, pero solo su dueño puede cambiarla o borrarla."""

    message = "No puedes modificar ni eliminar tareas de otro usuario."

    def has_object_permission(self, request: Request, view, tarea: Tarea) -> bool:
        if request.method in permissions.SAFE_METHODS:  # GET, HEAD, OPTIONS: solo leer
            return True
        if request.method == "DELETE":
            return puede_eliminar(request.user, tarea)
        return puede_modificar(request.user, tarea)
