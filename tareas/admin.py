from django.contrib import admin

from .models import Proyecto, Sprint, Tarea


@admin.register(Proyecto)
class ProyectoAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "creado_en")
    search_fields = ("nombre",)


@admin.register(Sprint)
class SprintAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "proyecto", "fecha_inicio", "fecha_fin")
    list_filter = ("proyecto",)
    search_fields = ("nombre",)


@admin.register(Tarea)
class TareaAdmin(admin.ModelAdmin):
    list_display = ("id", "descripcion", "estado", "prioridad", "sprint", "creado_por", "creado_en")
    list_filter = ("estado", "prioridad", "sprint", "sprint__proyecto", "responsables", "creado_por")
    search_fields = ("descripcion",)
    filter_horizontal = ("responsables",)
