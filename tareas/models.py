"""Modelos de datos de TaskFlow Data"""

from django.db import models

class Tarea(models.Model):
    """Una tarea del sprint de DevNova."""

    ESTADOS = [
        ("pendiente", "Pendiente"),
        ("completada", "Completada"),
    ]
    descripcion = models.CharField(max_length=200)
    estado = models.CharField(max_length=20, choices=ESTADOS, default="pendiente")
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        """Reprecentación legible: 'id. descripcion [estado]'."""
        return f"{self.id}. {self.descripcion} [{self.estado}]"