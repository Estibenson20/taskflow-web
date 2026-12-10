from django.urls import path

from . import views

urlpatterns = [
    path("", views.listar_tareas, name="listar"),
    path("nueva/", views.crear_tarea, name="crear"),
    path("proyectos/nuevo/", views.crear_proyecto, name="crear_proyecto"),
    path("sprints/nuevo/", views.crear_sprint, name="crear_sprint"),
]
