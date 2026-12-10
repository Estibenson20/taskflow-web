"""Pruebas automáticas de TaskFlow Data: modelo, vistas web y API REST."""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .models import Tarea


class ModeloTareaTests(TestCase):
    """Reglas de negocio del modelo Tarea."""

    def test_tarea_nueva_nace_pendiente(self) -> None:
        """Toda tarea nueva nace pendiente y con fecha de creación."""
        tarea = Tarea.objects.create(descripcion="Revisar PR")
        self.assertEqual(tarea.estado, "pendiente")
        self.assertIsNotNone(tarea.creado_en)


class VistasWebTests(TestCase):
    """Flujo del navegador: listar y crear tareas."""

    def setUp(self) -> None:
        """Antes de cada prueba: un usuario normal con sesión iniciada."""
        self.usuario = User.objects.create_user(username="ana", password="DevNova2026!")
        self.client.force_login(self.usuario)

    def test_listado_responde_200(self) -> None:
        """La página del listado carga correctamente."""
        respuesta = self.client.get(reverse("listar"))
        self.assertEqual(respuesta.status_code, 200)

    def test_crear_tarea_guarda_y_redirige(self) -> None:
        """Una descripción válida se guarda y redirige al listado."""
        respuesta = self.client.post(reverse("crear"), {"descripcion": "Preparar demo"})
        self.assertRedirects(respuesta, reverse("listar"))
        self.assertEqual(Tarea.objects.count(), 1)
        self.assertEqual(Tarea.objects.first().creado_por, self.usuario)

    def test_anonimo_es_enviado_al_login(self) -> None:
        """Sin sesión, /tareas/nueva/ redirige al login y no crea nada."""
        self.client.logout()
        respuesta = self.client.post(reverse("crear"), {"descripcion": "Intruso"})
        self.assertRedirects(respuesta, f"{reverse('login')}?next={reverse('crear')}")
        self.assertEqual(Tarea.objects.count(), 0)

    def test_crear_tarea_vacia_muestra_error(self) -> None:
        """Una descripción vacía no se guarda y muestra el aviso."""
        respuesta = self.client.post(reverse("crear"), {"descripcion": "   "})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "La descripción no puede estar vacía.")
        self.assertEqual(Tarea.objects.count(), 0)


class ApiTareasTests(TestCase):
    """CRUD completo de la API REST."""

    def setUp(self) -> None:
        """Antes de cada prueba: un usuario autenticado en la API y una tarea de ejemplo."""
        self.usuario = User.objects.create_user(username="ana", password="DevNova2026!")
        self.api = APIClient()
        self.api.force_authenticate(user=self.usuario)
        self.tarea = Tarea.objects.create(descripcion="Tarea de prueba", creado_por=self.usuario)
        self.url_detalle = f"/api/tareas/{self.tarea.id}/"

    def test_listar(self) -> None:
        """GET /api/tareas/ devuelve la lista en JSON."""
        respuesta = self.api.get("/api/tareas/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(len(respuesta.json()), 1)

    def test_crear(self) -> None:
        """POST crea una tarea pendiente y responde 201."""
        respuesta = self.api.post("/api/tareas/", {"descripcion": "Nueva desde API"}, format="json")
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(respuesta.json()["estado"], "pendiente")
        self.assertEqual(respuesta.json()["creado_por"], "ana")
        self.assertEqual(Tarea.objects.count(), 2)

    def test_crear_vacia_responde_400(self) -> None:
        """POST con descripción vacía es rechazado."""
        respuesta = self.api.post("/api/tareas/", {"descripcion": ""}, format="json")
        self.assertEqual(respuesta.status_code, 400)

    def test_estado_invalido_responde_400(self) -> None:
        """Un estado fuera de los choices es rechazado."""
        respuesta = self.api.patch(self.url_detalle, {"estado": "terminada"}, format="json")
        self.assertEqual(respuesta.status_code, 400)

    def test_detalle(self) -> None:
        """GET /api/tareas/<id>/ devuelve una sola tarea."""
        respuesta = self.api.get(self.url_detalle)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["descripcion"], "Tarea de prueba")

    def test_completar_con_patch(self) -> None:
        """PATCH cambia el estado a completada en la base de datos."""
        respuesta = self.api.patch(self.url_detalle, {"estado": "completada"}, format="json")
        self.assertEqual(respuesta.status_code, 200)
        self.tarea.refresh_from_db()
        self.assertEqual(self.tarea.estado, "completada")

    def test_eliminar(self) -> None:
        """DELETE elimina la tarea y responde 204."""
        respuesta = self.api.delete(self.url_detalle)
        self.assertEqual(respuesta.status_code, 204)
        self.assertEqual(Tarea.objects.count(), 0)

    def test_tarea_inexistente_responde_404(self) -> None:
        """Pedir un id que no existe responde 404."""
        respuesta = self.api.get("/api/tareas/999/")
        self.assertEqual(respuesta.status_code, 404)

    def test_filtrar_por_estado(self) -> None:
        """GET /api/tareas/?estado=completada devuelve solo las completadas."""
        Tarea.objects.create(descripcion="Ya terminada", estado="completada")
        respuesta = self.api.get("/api/tareas/?estado=completada")
        self.assertEqual(respuesta.status_code, 200)
        datos = respuesta.json()
        self.assertEqual(len(datos), 1)
        self.assertEqual(datos[0]["estado"], "completada")

    def test_descripcion_muy_corta_responde_400(self) -> None:
        """La validación personalizada rechaza descripciones de menos de 3 caracteres."""
        respuesta = self.api.post("/api/tareas/", {"descripcion": "ab"}, format="json")
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("descripcion", respuesta.json())


class PermisosApiTests(TestCase):
    """Autorización de la API: anónimo vs. autenticado (con token)."""

    def setUp(self) -> None:
        """Antes de cada prueba: un cliente anónimo, un usuario y una tarea."""
        self.anonimo = APIClient()
        self.usuario = User.objects.create_user(username="ana", password="DevNova2026!")
        self.tarea = Tarea.objects.create(descripcion="Tarea protegida")
        self.url_detalle = f"/api/tareas/{self.tarea.id}/"

    def test_anonimo_puede_leer(self) -> None:
        """Leer la lista no exige sesión."""
        respuesta = self.anonimo.get("/api/tareas/")
        self.assertEqual(respuesta.status_code, 200)

    def test_anonimo_no_puede_crear(self) -> None:
        """POST sin autenticación responde 401 y no crea nada."""
        respuesta = self.anonimo.post("/api/tareas/", {"descripcion": "Intruso"}, format="json")
        self.assertEqual(respuesta.status_code, 401)
        self.assertEqual(Tarea.objects.count(), 1)

    def test_anonimo_no_puede_eliminar(self) -> None:
        """DELETE sin autenticación responde 401 y la tarea sigue existiendo."""
        respuesta = self.anonimo.delete(self.url_detalle)
        self.assertEqual(respuesta.status_code, 401)
        self.assertTrue(Tarea.objects.filter(id=self.tarea.id).exists())

    def test_obtener_token_y_usarlo(self) -> None:
        """Con usuario y contraseña se obtiene un token, y con él se puede crear."""
        respuesta = self.anonimo.post(
            "/api/token/", {"username": "ana", "password": "DevNova2026!"}, format="json"
        )
        self.assertEqual(respuesta.status_code, 200)
        token = respuesta.json()["token"]

        cliente = APIClient()
        cliente.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        respuesta = cliente.post("/api/tareas/", {"descripcion": "Creada con token"}, format="json")
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(respuesta.json()["creado_por"], "ana")

    def test_token_con_clave_incorrecta_falla(self) -> None:
        """Una contraseña incorrecta no entrega token."""
        respuesta = self.anonimo.post(
            "/api/token/", {"username": "ana", "password": "mala"}, format="json"
        )
        self.assertEqual(respuesta.status_code, 400)

