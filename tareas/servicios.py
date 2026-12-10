"""Lógica de negocio de TaskFlow: consultas y creación con el ORM."""

from django.contrib.auth.models import User
from django.db.models import QuerySet

from .models import Sprint, Tarea


def obtener_tareas() -> QuerySet[Tarea]:
    return Tarea.objects.all().order_by("-creado_en")


def obtener_sprints() -> QuerySet[Sprint]:
    """Sprints con su proyecto (para el formulario de nueva tarea)."""
    return Sprint.objects.select_related("proyecto").all()


def obtener_usuarios() -> QuerySet[User]:
    """Usuarios activos que pueden ser responsables de una tarea."""
    return User.objects.filter(is_active=True).order_by("username")


def agregar_tarea(
    descripcion: str,
    usuario: User,
    prioridad: str = "media",
    sprint_id: str | None = None,
    responsables_ids: list[str] | None = None,
) -> Tarea:
    """Crea una tarea a nombre de `usuario`, con su prioridad, sprint y responsables."""
    sprint = Sprint.objects.filter(id=sprint_id).first() if sprint_id else None
    tarea = Tarea.objects.create(
        descripcion=descripcion, creado_por=usuario, prioridad=prioridad, sprint=sprint
    )
    if responsables_ids:
        tarea.responsables.set(User.objects.filter(id__in=responsables_ids))
    return tarea
