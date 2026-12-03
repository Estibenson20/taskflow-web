"""Vistas de la API REST de TaskFlow."""

from django.db.models import QuerySet
from rest_framework import permissions, viewsets

from .models import Tarea
from .serializers import TareaSerializer


class TareaViewSet(viewsets.ModelViewSet):
    """CRUD de tareas: cualquiera puede leer; solo usuarios autenticados pueden escribir."""

    serializer_class = TareaSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self) -> QuerySet[Tarea]:
        """Devuelve las tareas (la más reciente primero) y permite filtrar: /api/tareas/?estado=pendiente."""
        tareas = Tarea.objects.all().order_by("-creado_en")
        estado = self.request.query_params.get("estado")
        if estado:
            tareas = tareas.filter(estado=estado)
        return tareas

    def perform_create(self, serializer: TareaSerializer) -> None:
        """Al crear por la API, la tarea queda a nombre del usuario autenticado."""
        serializer.save(creado_por=self.request.user)