"""Vistas de la API REST de TaskFlow."""

from django.db.models import QuerySet
from rest_framework import permissions, viewsets

from .models import Proyecto, Sprint, Tarea
from .permisos import EsDuenoDeLaTarea
from .serializers import ProyectoSerializer, SprintSerializer, TareaSerializer


class ProyectoViewSet(viewsets.ModelViewSet):
    """CRUD de proyectos: cualquiera puede leer; solo usuarios autenticados pueden escribir."""

    queryset = Proyecto.objects.all()
    serializer_class = ProyectoSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class SprintViewSet(viewsets.ModelViewSet):
    """CRUD de sprints: cualquiera puede leer; solo usuarios autenticados pueden escribir."""

    serializer_class = SprintSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self) -> QuerySet[Sprint]:
        """Devuelve los sprints y permite filtrar por proyecto: /api/sprints/?proyecto=1."""
        sprints = Sprint.objects.all()
        proyecto = self.request.query_params.get("proyecto")
        if proyecto:
            sprints = sprints.filter(proyecto_id=proyecto)
        return sprints


class TareaViewSet(viewsets.ModelViewSet):
    """CRUD de tareas.

    - Leer: cualquiera.
    - Crear: cualquier usuario autenticado (la tarea queda a su nombre).
    - Completar / editar: el creador, un responsable o un administrador.
    - Eliminar: solo el creador o un administrador.
    """

    serializer_class = TareaSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, EsDuenoDeLaTarea]

    def get_queryset(self) -> QuerySet[Tarea]:
        """Devuelve las tareas (la más reciente primero) y permite filtrar.

        Ejemplos: ?estado=pendiente · ?prioridad=alta · ?sprint=1 · ?proyecto=1 · ?responsable=ana
        (los filtros se pueden combinar: ?sprint=1&prioridad=alta)
        """
        tareas = Tarea.objects.all().order_by("-creado_en")
        estado = self.request.query_params.get("estado")
        if estado:
            tareas = tareas.filter(estado=estado)
        sprint = self.request.query_params.get("sprint")
        if sprint:
            tareas = tareas.filter(sprint_id=sprint)
        prioridad = self.request.query_params.get("prioridad")
        if prioridad:
            tareas = tareas.filter(prioridad=prioridad)
        proyecto = self.request.query_params.get("proyecto")
        if proyecto:
            tareas = tareas.filter(sprint__proyecto_id=proyecto)
        responsable = self.request.query_params.get("responsable")
        if responsable:
            tareas = tareas.filter(responsables__username=responsable).distinct()
        return tareas

    def perform_create(self, serializer: TareaSerializer) -> None:
        """Al crear por la API, la tarea queda a nombre del usuario autenticado."""
        serializer.save(creado_por=self.request.user)
