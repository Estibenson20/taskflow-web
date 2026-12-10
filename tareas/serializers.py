"""Serializers de TaskFlow: traducen proyectos, sprints y tareas entre objetos Python y JSON."""

from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Proyecto, Sprint, Tarea
from .permisos import puede_eliminar, puede_modificar


def _validar_nombre(valor: str) -> str:
    """Un nombre debe tener al menos 3 caracteres (sin contar espacios a los lados)."""
    limpio = valor.strip()
    if len(limpio) < 3:
        raise serializers.ValidationError("El nombre debe tener al menos 3 caracteres.")
    return limpio


class ProyectoSerializer(serializers.ModelSerializer):
    """Convierte un Proyecto en JSON."""

    total_sprints = serializers.SerializerMethodField()

    class Meta:
        model = Proyecto
        fields = ["id", "nombre", "descripcion", "creado_en", "total_sprints"]
        read_only_fields = ["id", "creado_en"]

    def get_total_sprints(self, proyecto: Proyecto) -> int:
        """Cuántos sprints tiene este proyecto."""
        return proyecto.sprints.count()

    def validate_nombre(self, valor: str) -> str:
        return _validar_nombre(valor)


class SprintSerializer(serializers.ModelSerializer):
    """Convierte un Sprint en JSON y valida que sus fechas tengan sentido."""

    proyecto_nombre = serializers.ReadOnlyField(source="proyecto.nombre")
    total_tareas = serializers.SerializerMethodField()

    class Meta:
        model = Sprint
        fields = ["id", "nombre", "fecha_inicio", "fecha_fin", "proyecto", "proyecto_nombre", "total_tareas"]
        read_only_fields = ["id"]

    def get_total_tareas(self, sprint: Sprint) -> int:
        """Cuántas tareas pertenecen a este sprint."""
        return sprint.tareas.count()

    def validate_nombre(self, valor: str) -> str:
        return _validar_nombre(valor)

    def validate(self, datos: dict) -> dict:
        """La fecha de fin no puede ser anterior a la fecha de inicio."""
        inicio = datos.get("fecha_inicio", getattr(self.instance, "fecha_inicio", None))
        fin = datos.get("fecha_fin", getattr(self.instance, "fecha_fin", None))
        if inicio and fin and fin < inicio:
            raise serializers.ValidationError(
                {"fecha_fin": "La fecha de fin no puede ser anterior a la fecha de inicio."}
            )
        return datos


class TareaSerializer(serializers.ModelSerializer):
    """Convierte una Tarea en JSON y valida los datos que llegan para crearla o editarla."""

    creado_por = serializers.ReadOnlyField(source="creado_por.username")
    sprint_nombre = serializers.ReadOnlyField(source="sprint.nombre")
    responsables = serializers.SlugRelatedField(
        many=True,
        slug_field="username",
        queryset=get_user_model().objects.all(),
        required=False,
    )
    # Le dicen a la página qué botones mostrar a quien consulta.
    # Ojo: esto es solo para la interfaz; la protección real está en permisos.py.
    puede_modificar = serializers.SerializerMethodField()
    puede_eliminar = serializers.SerializerMethodField()

    class Meta:
        model = Tarea
        fields = [
            "id", "descripcion", "estado", "prioridad", "creado_en",
            "creado_por", "responsables", "sprint", "sprint_nombre",
            "puede_modificar", "puede_eliminar",
        ]
        read_only_fields = ["id", "creado_en"]

    def _usuario(self):
        request = self.context.get("request")
        return request.user if request else None

    def get_puede_modificar(self, tarea: Tarea) -> bool:
        usuario = self._usuario()
        return bool(usuario) and puede_modificar(usuario, tarea)

    def get_puede_eliminar(self, tarea: Tarea) -> bool:
        usuario = self._usuario()
        return bool(usuario) and puede_eliminar(usuario, tarea)

    def validate_descripcion(self, valor: str) -> str:
        """La descripción debe tener al menos 3 caracteres (sin contar espacios a los lados)."""
        limpio = valor.strip()
        if len(limpio) < 3:
            raise serializers.ValidationError("La descripción debe tener al menos 3 caracteres.")
        return limpio
