"""Configuración del panel de administración de TaskFlow."""

from django.contrib import admin

from .models import Tarea


@admin.register(Tarea)
class TareaAdmin(admin.ModelAdmin):
    """Muestra las tareas en una tabla con filtros y buscador."""

    list_display = ("id", "descripcion", "estado", "creado_por", "creado_en")
    list_filter = ("estado", "creado_por")
    search_fields = ("descripcion",)
