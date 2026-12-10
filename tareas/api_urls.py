from rest_framework.routers import DefaultRouter

from .api_views import ProyectoViewSet, SprintViewSet, TareaViewSet

router = DefaultRouter()
router.register("proyectos", ProyectoViewSet, basename="proyecto")
router.register("sprints", SprintViewSet, basename="sprint")
router.register("tareas", TareaViewSet, basename="tarea")
urlpatterns = router.urls
