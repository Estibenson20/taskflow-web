"""Serlializers de TasKFlow Data: traducen tareas en objetos python y JSON."""

from rest_framework import serializers

from .models import Tarea


class TareaSerializer(serializers.ModelSerializer):
    """Convierte una Tarea en JSON y valida los datos que llegan para crearla o editarla."""
    class Meta:
        model = 
        fields = ["id", "descripcion", "estado"]
        read_only_fields = ["id", "creado_en"]
