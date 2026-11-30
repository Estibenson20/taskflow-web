"""Serializers de TaskFlow Data: traducen tareas entre objetos Python y JSON."""

from rest_framework import serializers

from .models import Tarea


class TareaSerializer(serializers.ModelSerializer):
    """Convierte una Tarea en JSON y valida los datos que llegan para crearla o editarla."""

    class Meta:
        model = Tarea
        fields = ["id", "descripcion", "estado", "creado_en"]
        read_only_fields = ["id", "creado_en"]