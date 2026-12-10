"""Pruebas de proyectos, sprints, prioridad y responsables: API, permisos, validaciones y relaciones."""

from datetime import date

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Proyecto, Sprint, Tarea


class SprintApiTests(TestCase):
    """La API de sprints y su relación con las tareas."""

    def setUp(self) -> None:
        self.usuario = User.objects.create_user("ana", password="DevNova2026!")
        self.cliente = APIClient()
        self.cliente.force_authenticate(user=self.usuario)
        self.sprint = Sprint.objects.create(
            nombre="Sprint 1", fecha_inicio="2026-12-01", fecha_fin="2026-12-14"
        )

    def test_crear_sprint_autenticado(self) -> None:
        respuesta = self.cliente.post(
            "/api/sprints/",
            {"nombre": "Sprint 2", "fecha_inicio": "2026-12-15", "fecha_fin": "2026-12-28"},
            format="json",
        )
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(Sprint.objects.count(), 2)

    def test_anonimo_lee_pero_no_crea_sprint(self) -> None:
        anonimo = APIClient()
        self.assertEqual(anonimo.get("/api/sprints/").status_code, 200)
        respuesta = anonimo.post(
            "/api/sprints/",
            {"nombre": "Intruso", "fecha_inicio": "2026-12-15", "fecha_fin": "2026-12-28"},
            format="json",
        )
        self.assertEqual(respuesta.status_code, 401)

    def test_fecha_fin_anterior_al_inicio_es_400(self) -> None:
        respuesta = self.cliente.post(
            "/api/sprints/",
            {"nombre": "Sprint raro", "fecha_inicio": "2026-12-20", "fecha_fin": "2026-12-10"},
            format="json",
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("fecha_fin", respuesta.data)

    def test_crear_tarea_dentro_de_un_sprint(self) -> None:
        respuesta = self.cliente.post(
            "/api/tareas/", {"descripcion": "Diseñar login", "sprint": self.sprint.id}, format="json"
        )
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(respuesta.data["sprint"], self.sprint.id)
        self.assertEqual(respuesta.data["sprint_nombre"], "Sprint 1")

    def test_filtrar_tareas_por_sprint(self) -> None:
        Tarea.objects.create(descripcion="Del sprint", sprint=self.sprint)
        Tarea.objects.create(descripcion="Sin sprint")
        respuesta = self.cliente.get(f"/api/tareas/?sprint={self.sprint.id}")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(len(respuesta.data), 1)
        self.assertEqual(respuesta.data[0]["descripcion"], "Del sprint")

    def test_total_tareas_del_sprint(self) -> None:
        Tarea.objects.create(descripcion="Tarea A", sprint=self.sprint)
        Tarea.objects.create(descripcion="Tarea B", sprint=self.sprint)
        respuesta = self.cliente.get(f"/api/sprints/{self.sprint.id}/")
        self.assertEqual(respuesta.data["total_tareas"], 2)

    def test_borrar_sprint_conserva_sus_tareas(self) -> None:
        tarea = Tarea.objects.create(descripcion="Sobrevive", sprint=self.sprint)
        respuesta = self.cliente.delete(f"/api/sprints/{self.sprint.id}/")
        self.assertEqual(respuesta.status_code, 204)
        tarea.refresh_from_db()
        self.assertIsNone(tarea.sprint)


class ProyectoYPrioridadTests(TestCase):
    """Proyectos que agrupan sprints, y prioridad de las tareas."""

    def setUp(self) -> None:
        self.usuario = User.objects.create_user("ana", password="DevNova2026!")
        self.cliente = APIClient()
        self.cliente.force_authenticate(user=self.usuario)
        self.proyecto = Proyecto.objects.create(nombre="App de pagos")
        self.sprint = Sprint.objects.create(
            nombre="Sprint 1", fecha_inicio="2026-12-01", fecha_fin="2026-12-14", proyecto=self.proyecto
        )

    def test_crear_proyecto(self) -> None:
        respuesta = self.cliente.post("/api/proyectos/", {"nombre": "Portal web"}, format="json")
        self.assertEqual(respuesta.status_code, 201)

    def test_anonimo_no_crea_proyecto(self) -> None:
        respuesta = APIClient().post("/api/proyectos/", {"nombre": "Intruso"}, format="json")
        self.assertEqual(respuesta.status_code, 401)

    def test_sprint_muestra_su_proyecto(self) -> None:
        respuesta = self.cliente.get(f"/api/sprints/{self.sprint.id}/")
        self.assertEqual(respuesta.data["proyecto_nombre"], "App de pagos")

    def test_tarea_nace_con_prioridad_media(self) -> None:
        respuesta = self.cliente.post("/api/tareas/", {"descripcion": "Revisar logs"}, format="json")
        self.assertEqual(respuesta.data["prioridad"], "media")

    def test_prioridad_invalida_es_400(self) -> None:
        respuesta = self.cliente.post(
            "/api/tareas/", {"descripcion": "Revisar logs", "prioridad": "urgentisima"}, format="json"
        )
        self.assertEqual(respuesta.status_code, 400)

    def test_filtrar_por_prioridad(self) -> None:
        Tarea.objects.create(descripcion="Importante", prioridad="alta")
        Tarea.objects.create(descripcion="Puede esperar", prioridad="baja")
        respuesta = self.cliente.get("/api/tareas/?prioridad=alta")
        self.assertEqual([t["descripcion"] for t in respuesta.data], ["Importante"])

    def test_filtrar_tareas_por_proyecto(self) -> None:
        Tarea.objects.create(descripcion="Del proyecto", sprint=self.sprint)
        Tarea.objects.create(descripcion="Suelta")
        respuesta = self.cliente.get(f"/api/tareas/?proyecto={self.proyecto.id}")
        self.assertEqual([t["descripcion"] for t in respuesta.data], ["Del proyecto"])


class ResponsablesTests(TestCase):
    """Relación muchos a muchos: una tarea tiene varios responsables y un usuario varias tareas."""

    def setUp(self) -> None:
        self.ana = User.objects.create_user("ana", password="DevNova2026!")
        self.luis = User.objects.create_user("luis", password="DevNova2026!")
        self.cliente = APIClient()
        self.cliente.force_authenticate(user=self.ana)

    def test_asignar_varios_responsables(self) -> None:
        respuesta = self.cliente.post(
            "/api/tareas/", {"descripcion": "Deploy", "responsables": ["ana", "luis"]}, format="json"
        )
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(sorted(respuesta.data["responsables"]), ["ana", "luis"])

    def test_tarea_sin_responsables_es_valida(self) -> None:
        respuesta = self.cliente.post("/api/tareas/", {"descripcion": "Sin dueño"}, format="json")
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(respuesta.data["responsables"], [])

    def test_responsable_inexistente_es_400(self) -> None:
        respuesta = self.cliente.post(
            "/api/tareas/", {"descripcion": "Deploy", "responsables": ["fantasma"]}, format="json"
        )
        self.assertEqual(respuesta.status_code, 400)

    def test_un_usuario_tiene_varias_tareas(self) -> None:
        for texto in ["Tarea uno", "Tarea dos"]:
            Tarea.objects.create(descripcion=texto).responsables.add(self.luis)
        self.assertEqual(self.luis.tareas_asignadas.count(), 2)

    def test_filtrar_mis_tareas(self) -> None:
        Tarea.objects.create(descripcion="De luis").responsables.add(self.luis)
        compartida = Tarea.objects.create(descripcion="Compartida")
        compartida.responsables.add(self.ana, self.luis)
        respuesta = self.cliente.get("/api/tareas/?responsable=luis")
        self.assertEqual(sorted(t["descripcion"] for t in respuesta.data), ["Compartida", "De luis"])


class FormularioWebTests(TestCase):
    """El formulario web guarda prioridad, sprint y responsables."""

    def setUp(self) -> None:
        self.ana = User.objects.create_user("ana", password="DevNova2026!")
        self.luis = User.objects.create_user("luis", password="DevNova2026!")
        self.sprint = Sprint.objects.create(
            nombre="Sprint 1", fecha_inicio="2026-12-01", fecha_fin="2026-12-14"
        )
        self.client.force_login(self.ana)

    def test_formulario_muestra_opciones(self) -> None:
        respuesta = self.client.get("/tareas/nueva/")
        self.assertContains(respuesta, "Sprint 1")
        self.assertContains(respuesta, "luis")

    def test_crear_tarea_completa_desde_la_web(self) -> None:
        self.client.post(
            "/tareas/nueva/",
            {
                "descripcion": "Preparar demo",
                "prioridad": "alta",
                "sprint": self.sprint.id,
                "responsables": [self.ana.id, self.luis.id],
            },
        )
        tarea = Tarea.objects.get(descripcion="Preparar demo")
        self.assertEqual(tarea.prioridad, "alta")
        self.assertEqual(tarea.sprint, self.sprint)
        self.assertEqual(tarea.responsables.count(), 2)
        self.assertEqual(tarea.creado_por, self.ana)

    def test_prioridad_manipulada_se_vuelve_media(self) -> None:
        self.client.post("/tareas/nueva/", {"descripcion": "Truco", "prioridad": "hackeada"})
        self.assertEqual(Tarea.objects.get(descripcion="Truco").prioridad, "media")


class PermisosPorDuenoTests(TestCase):
    """Cada quien puede VER todas las tareas, pero solo cambiar o borrar las suyas."""

    def setUp(self) -> None:
        self.ana = User.objects.create_user("ana", password="DevNova2026!")
        self.estiben = User.objects.create_user("estiben", password="DevNova2026!")
        self.admin = User.objects.create_user("jefe", password="DevNova2026!", is_staff=True)
        self.tarea_de_estiben = Tarea.objects.create(descripcion="Tarea de Estiben", creado_por=self.estiben)
        self.url = f"/api/tareas/{self.tarea_de_estiben.id}/"
        self.cliente = APIClient()

    def test_ana_puede_ver_la_tarea_de_estiben(self) -> None:
        self.cliente.force_authenticate(user=self.ana)
        respuesta = self.cliente.get(self.url)
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(respuesta.data["puede_modificar"])
        self.assertFalse(respuesta.data["puede_eliminar"])

    def test_ana_no_puede_completar_la_tarea_de_estiben(self) -> None:
        self.cliente.force_authenticate(user=self.ana)
        respuesta = self.cliente.patch(self.url, {"estado": "completada"}, format="json")
        self.assertEqual(respuesta.status_code, 403)

    def test_ana_no_puede_eliminar_la_tarea_de_estiben(self) -> None:
        self.cliente.force_authenticate(user=self.ana)
        self.assertEqual(self.cliente.delete(self.url).status_code, 403)
        self.assertTrue(Tarea.objects.filter(id=self.tarea_de_estiben.id).exists())

    def test_estiben_puede_completar_y_eliminar_la_suya(self) -> None:
        self.cliente.force_authenticate(user=self.estiben)
        self.assertEqual(self.cliente.patch(self.url, {"estado": "completada"}, format="json").status_code, 200)
        self.assertEqual(self.cliente.delete(self.url).status_code, 204)

    def test_responsable_puede_completar_pero_no_eliminar(self) -> None:
        self.tarea_de_estiben.responsables.add(self.ana)
        self.cliente.force_authenticate(user=self.ana)
        self.assertEqual(self.cliente.patch(self.url, {"estado": "completada"}, format="json").status_code, 200)
        self.assertEqual(self.cliente.delete(self.url).status_code, 403)

    def test_administrador_puede_todo(self) -> None:
        self.cliente.force_authenticate(user=self.admin)
        self.assertEqual(self.cliente.delete(self.url).status_code, 204)


class FechasSprintTests(TestCase):
    """El admin también rechaza un sprint que termina antes de empezar."""

    def test_clean_rechaza_fechas_invertidas(self) -> None:
        sprint = Sprint(nombre="Sprint malo", fecha_inicio=date(2026, 12, 20), fecha_fin=date(2026, 12, 10))
        with self.assertRaises(ValidationError):
            sprint.full_clean()

    def test_rango_en_formato_corto(self) -> None:
        sprint = Sprint.objects.create(nombre="Sprint 1", fecha_inicio="2026-12-01", fecha_fin="2026-12-14")
        sprint.refresh_from_db()
        self.assertEqual(sprint.rango, "01/12 – 14/12")


class FormulariosProyectoSprintTests(TestCase):
    """Crear proyectos y sprints desde la página web."""

    def setUp(self) -> None:
        self.ana = User.objects.create_user("ana", password="DevNova2026!")
        self.client.force_login(self.ana)

    def test_anonimo_es_enviado_al_login(self) -> None:
        self.client.logout()
        respuesta = self.client.get("/tareas/sprints/nuevo/")
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn("/login/", respuesta.url)

    def test_crear_proyecto_desde_la_web(self) -> None:
        respuesta = self.client.post("/tareas/proyectos/nuevo/", {"nombre": "Portal web", "descripcion": ""})
        self.assertRedirects(respuesta, "/tareas/sprints/nuevo/")
        self.assertTrue(Proyecto.objects.filter(nombre="Portal web").exists())

    def test_crear_sprint_desde_la_web(self) -> None:
        proyecto = Proyecto.objects.create(nombre="App de pagos")
        respuesta = self.client.post(
            "/tareas/sprints/nuevo/",
            {"nombre": "Sprint 3", "proyecto": proyecto.id, "fecha_inicio": "2027-01-04", "fecha_fin": "2027-01-15"},
        )
        self.assertRedirects(respuesta, "/tareas/")
        self.assertEqual(Sprint.objects.get(nombre="Sprint 3").proyecto, proyecto)

    def test_sprint_con_fechas_invertidas_no_se_guarda(self) -> None:
        respuesta = self.client.post(
            "/tareas/sprints/nuevo/",
            {"nombre": "Sprint malo", "fecha_inicio": "2027-01-15", "fecha_fin": "2027-01-04"},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "no puede ser anterior")
        self.assertFalse(Sprint.objects.filter(nombre="Sprint malo").exists())
