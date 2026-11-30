"""Vistas de la API REST de TaskFlow Data."""

from rest_framework import viewsets

from .models import Tarea
from .serializers import TareaSerializer


class TareaViewSet(viewsets.ModelViewSet):
    """CRUD completo de tareas: listar, crear, consultar, actualizar y eliminar."""

    queryset = Tarea.objects.all().order_by("-creado_en")
    serializer_class = TareaSerializer