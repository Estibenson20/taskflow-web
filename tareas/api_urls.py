"""Rutas de la API REST de TaskFlow Data."""

from rest_framework.routers import DefaultRouter

from .api_views import TareaViewSet

router = DefaultRouter()
router.register("tareas", TareaViewSet, basename="tarea")

urlpatterns = router.urls