from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Proyecto(models.Model):
    """Proyecto del equipo (por ejemplo: "App de pagos"). Agrupa varios sprints."""

    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self) -> str:
        return self.nombre


class Sprint(models.Model):
    """Periodo de trabajo de un proyecto (por ejemplo: "Sprint 1", del 1 al 14 de diciembre)."""

    nombre = models.CharField(max_length=100)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    proyecto = models.ForeignKey(
        Proyecto,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sprints",
    )

    class Meta:
        ordering = ["-fecha_inicio"]

    def __str__(self) -> str:
        return self.nombre

    def clean(self) -> None:
        """Validación del modelo (la usa el admin): el sprint no puede terminar antes de empezar."""
        if self.fecha_inicio and self.fecha_fin and self.fecha_fin < self.fecha_inicio:
            raise ValidationError({"fecha_fin": "La fecha de fin no puede ser anterior a la fecha de inicio."})

    @property
    def rango(self) -> str:
        """Fechas del sprint en formato corto, por ejemplo: 01/12 – 14/12."""
        return f"{self.fecha_inicio:%d/%m} – {self.fecha_fin:%d/%m}"


class Tarea(models.Model):
    ESTADOS = [
        ("pendiente", "Pendiente"),
        ("completada", "Completada"),
    ]
    PRIORIDADES = [
        ("baja", "Baja"),
        ("media", "Media"),
        ("alta", "Alta"),
    ]
    descripcion = models.CharField(max_length=200)
    estado = models.CharField(max_length=20, choices=ESTADOS, default="pendiente")
    prioridad = models.CharField(max_length=10, choices=PRIORIDADES, default="media")
    creado_en = models.DateTimeField(auto_now_add=True)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tareas",
    )
    responsables = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="tareas_asignadas",
    )
    sprint = models.ForeignKey(
        Sprint,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tareas",
    )

    def __str__(self) -> str:
        return f"{self.id}. {self.descripcion} [{self.estado}]"
