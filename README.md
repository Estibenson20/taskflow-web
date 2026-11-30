# TaskFlow Data 3.0 – DevNova

Aplicación web para gestionar las tareas del sprint del equipo de DevNova.
Evoluciona TaskFlow 1.0 (consola) a una aplicación Django con base de datos y API REST.

- **Módulo 2 – TaskFlow Web 2.0:** listar y crear tareas desde el navegador.
- **Módulo 3 – TaskFlow Data 3.0:** persistencia en SQLite con el ORM de Django y API REST con CRUD completo.

## Tecnologías
- Python 3.14
- Django 6.1
- Django REST Framework
- SQLite (base de datos de desarrollo)

## Instalación
1. Ubicarse en la carpeta del proyecto `TaskFlow_web`.
2. Crear y activar el entorno virtual:
   ```
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. Instalar dependencias:
   ```
   python -m pip install -r requirements.txt
   ```
4. Crear las tablas de la base de datos:
   ```
   python manage.py migrate
   ```
5. (Opcional) Crear un usuario administrador:
   ```
   python manage.py createsuperuser
   ```
6. Encender el servidor:
   ```
   python manage.py runserver
   ```

## Rutas principales
| Ruta | Descripción |
|---|---|
| `/tareas/` | Listado de tareas (web) |
| `/tareas/nueva/` | Formulario para crear una tarea (web) |
| `/admin/` | Panel de administración de Django |
| `/api/tareas/` | API REST: colección de tareas |
| `/api/tareas/<id>/` | API REST: una tarea |

## API REST (JSON)
| Método | Ruta | Acción | Respuesta exitosa |
|---|---|---|---|
| GET | `/api/tareas/` | Listar tareas | 200 OK |
| POST | `/api/tareas/` | Crear tarea | 201 Created |
| GET | `/api/tareas/<id>/` | Consultar una tarea | 200 OK |
| PATCH | `/api/tareas/<id>/` | Actualizar (ej. completar) | 200 OK |
| DELETE | `/api/tareas/<id>/` | Eliminar tarea | 204 No Content |

Errores controlados: `400 Bad Request` si la descripción está vacía o el estado no es válido, y `404 Not Found` si la tarea no existe.

Filtro por estado: `GET /api/tareas/?estado=pendiente` o `?estado=completada`. La descripción debe tener al menos 3 caracteres.

La página `/tareas/` consume esta misma API con JavaScript (`tareas/static/tareas/tareas.js`): filtros, buscador, contadores, completar/reabrir y eliminar sin recargar la página.

Ejemplo para crear una tarea (POST):
```json
{ "descripcion": "Preparar demo" }
```

Ejemplo para completar una tarea (PATCH):
```json
{ "estado": "completada" }
```

Ejemplo de respuesta:
```json
{
  "id": 1,
  "descripcion": "Revisar pull request",
  "estado": "completada",
  "creado_en": "2026-11-27T20:35:33-05:00"
}
```

## Estructura del proyecto
```
TaskFlow_web/
├── config/                # Configuración global (settings, urls raíz)
├── tareas/
│   ├── models.py          # Modelo Tarea (descripción, estado, fecha de creación)
│   ├── servicios.py       # Lógica de negocio: consultas y creación con el ORM
│   ├── views.py           # Vistas web (HTML)
│   ├── urls.py            # Rutas web
│   ├── serializers.py     # Traducción Tarea <-> JSON y validaciones
│   ├── api_views.py       # ViewSet con el CRUD de la API
│   ├── api_urls.py        # Rutas de la API (router de DRF)
│   ├── admin.py           # Registro del modelo en el admin
│   ├── templates/tareas/  # base.html, listar.html, crear.html
│   └── static/tareas/     # estilos.css
├── manage.py
└── requirements.txt
```

## Decisiones de diseño
- **Una sola fuente de verdad:** la web, el admin y la API usan el mismo modelo `Tarea` y la misma base de datos.
- **Vistas delgadas:** la lógica vive en `servicios.py`. Al migrar de JSON (Módulo 2) a base de datos (Módulo 3) no fue necesario cambiar `views.py`.
- **Web y API separadas:** rutas en `urls.py` (HTML) y `api_urls.py` (JSON).
- **Estado controlado:** el campo `estado` usa `choices` (`pendiente`, `completada`); no acepta texto libre.
- **Plantillas con herencia:** `base.html` contiene el encabezado y la navegación.
- **Seguridad básica:** protección CSRF en el formulario y validación de descripción vacía.
- **Patrón Post/Redirect/Get:** tras crear una tarea se redirige al listado para evitar reenvíos.
- **Tipado:** las funciones usan anotaciones de tipo (`HttpRequest`, `HttpResponse`, `QuerySet[Tarea]`).

## Autor
Estibenson Mendez – Curso de Desarrollo Backend con Python.