"""Vistas de la API REST de TaskFlow Data."""

from django.db.models import QuerySet
from rest_framework import viewsets

from .models import Tarea
from .serializers import TareaSerializer


class TareaViewSet(viewsets.ModelViewSet):
    """CRUD completo de tareas: listar, crear, consultar, actualizar y eliminar."""

    serializer_class = TareaSerializer

    def get_queryset(self) -> QuerySet[Tarea]:
        """Devuelve las tareas (la más reciente primero) y permite filtrar: /api/tareas/?estado=pendiente."""
        tareas = Tarea.objects.all().order_by("-creado_en")
        estado = self.request.query_params.get("estado")
        if estado:
            tareas = tareas.filter(estado=estado)
        return tareas