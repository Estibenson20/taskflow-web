"""Serializers de TaskFlow Data: traducen tareas entre objetos Python y JSON."""

from rest_framework import serializers

from .models import Tarea


class TareaSerializer(serializers.ModelSerializer):
    """Convierte una Tarea en JSON y valida los datos que llegan para crearla o editarla."""

    creado_por = serializers.ReadOnlyField(source="creado_por.username")

    class Meta:
        model = Tarea
        fields = ["id", "descripcion", "estado", "creado_en", "creado_por"]
        read_only_fields = ["id", "creado_en"]

    def validate_descripcion(self, valor: str) -> str:
        """La descripción debe tener al menos 3 caracteres (sin contar espacios a los lados)."""
        limpio = valor.strip()
        if len(limpio) < 3:
            raise serializers.ValidationError("La descripción debe tener al menos 3 caracteres.")
        return limpio