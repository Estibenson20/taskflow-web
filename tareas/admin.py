"""Configuración del panel de administracion de TasKFlow."""
from django.contrib import admin

from .models import Tarea

admin.site.register(Tarea)
