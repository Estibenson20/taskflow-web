# TaskFlow Secure 4.0 – DevNova

Aplicación web Back-End para gestionar las tareas del sprint del equipo de **DevNova**, construida con **Python, Django y Django REST Framework**.

Proyecto integrador del curso de Desarrollo Back-End (Módulos 1 a 5). Escenario: **seguimiento de tareas**.

- **Repositorio:** https://github.com/Estibenson20/taskflow-web
- **Imagen Docker:** https://hub.docker.com/r/estibenson20/taskflow_web

---

## 1. Problema y alcance

**Necesidad:** las tareas del sprint de DevNova se perdían entre mensajes, notas y hojas de cálculo. El equipo necesita una herramienta interna para registrarlas, consultarlas y actualizarlas, controlando quién puede modificarlas.

**Usuarios:**
| Rol | Qué puede hacer |
|---|---|
| Visitante (anónimo) | Ver el listado de tareas y consultar la API en modo lectura |
| Usuario autenticado | Crear, completar, reabrir y eliminar tareas (web y API) |
| Administrador | Todo lo anterior, más gestionar usuarios y tareas en `/admin/` |

**Reglas principales:**
- Toda tarea nace en estado `pendiente` y registra su fecha de creación automáticamente.
- El estado solo puede ser `pendiente` o `completada`.
- La descripción es obligatoria y debe tener al menos 3 caracteres.
- Cada tarea guarda qué usuario la creó (trazabilidad). Este dato lo pone el servidor, no el cliente.
- Leer es libre; escribir exige identificarse (sesión en la web o token en la API).

## 2. Evolución del proyecto
| Versión | Módulo | Qué se agregó |
|---|---|---|
| 1.0 | Python | Gestor de tareas en consola con POO y archivo JSON |
| 2.0 | Django | Interfaz web: listar y crear tareas, plantillas con herencia, CSRF |
| 3.0 | ORM y API REST | Base de datos SQLite, modelo `Tarea`, admin y API CRUD con DRF |
| 4.0 | Seguridad y despliegue | Login, permisos, tokens, variables de entorno, checklist de seguridad y Docker |

## 3. Tecnologías
| Herramienta | Uso |
|---|---|
| Python 3.14 | Lenguaje |
| Django 6.1 | Framework web, ORM, autenticación y admin |
| Django REST Framework | API REST (serializers, viewsets, routers, permisos y tokens) |
| SQLite | Base de datos de desarrollo |
| python-dotenv | Lectura del archivo `.env` |
| WhiteNoise | Archivos estáticos con `DEBUG=False` |
| Docker / Docker Compose | Entorno de ejecución reproducible |
| JavaScript (fetch) | Interactividad del listado consumiendo la propia API |
| Postman | Pruebas de los endpoints |
| Git / GitHub | Control de versiones |

## 4. Modelo de datos

```mermaid
erDiagram
    USUARIO ||--o{ TAREA : "crea (creado_por)"
    USUARIO ||--o| TOKEN : "tiene"
    USUARIO {
        int id PK
        string username
        string password "hash PBKDF2"
        bool is_staff
    }
    TAREA {
        int id PK
        string descripcion "max 200, min 3"
        string estado "pendiente o completada"
        datetime creado_en "automatica"
        int creado_por_id FK "nullable, SET NULL"
    }
    TOKEN {
        string key PK
        int user_id FK
        datetime created
    }
```

- **Usuario → Tarea (1 a muchos):** un usuario crea muchas tareas. Si se elimina el usuario, sus tareas se conservan sin creador (`on_delete=SET_NULL`).
- **Usuario → Token (1 a 1):** cada usuario puede tener un token para usar la API.
- El modelo `Usuario` y el modelo `Token` los aportan Django y DRF; el modelo `Tarea` es propio (`tareas/models.py`).

La imagen del diagrama también está en `docs/diagrama_modelo.png`.

## 5. Estructura del proyecto
```
TaskFlow_web/
├── config/                  # Configuración global (settings, urls raíz)
├── tareas/
│   ├── models.py            # Modelo Tarea y relación con el usuario
│   ├── servicios.py         # Lógica de negocio (consultas y creación con el ORM)
│   ├── views.py             # Vistas web (listar, crear con login)
│   ├── urls.py              # Rutas web
│   ├── serializers.py       # Tarea <-> JSON y validaciones
│   ├── api_views.py         # ViewSet de la API con permisos
│   ├── api_urls.py          # Rutas de la API (router de DRF)
│   ├── admin.py             # Panel de administración
│   ├── tests.py             # 20 pruebas automáticas
│   ├── templates/           # base, listar, crear, login, 404 y 500
│   └── static/tareas/       # estilos.css y tareas.js
├── docs/                    # Diagrama, colección de Postman y evidencias
├── Dockerfile
├── docker-compose.yml
├── .env.example             # Plantilla de variables (sin secretos)
├── requirements.txt
├── SEGURIDAD_CHECKLIST.md
└── manage.py
```

## 6. Variables de entorno
Se leen del archivo `.env` (que **no** se sube al repositorio). Copiar `.env.example` como `.env` y completar:

| Variable | Obligatoria | Descripción | Ejemplo (no sensible) |
|---|---|---|---|
| `SECRET_KEY` | Sí | Clave criptográfica de Django. Larga y aleatoria | Generar con el comando de abajo |
| `DEBUG` | No (por defecto `False`) | `True` solo en desarrollo | `True` |
| `ALLOWED_HOSTS` | No (por defecto `localhost,127.0.0.1`) | Dominios permitidos, separados por coma | `127.0.0.1,localhost` |
| `USAR_HTTPS` | No (por defecto `False`) | `True` activa cookies seguras y redirección a HTTPS. Solo con certificado | `False` |

Generar una `SECRET_KEY` (solo letras, números, `-` y `_`, para evitar problemas con Docker Compose):
```
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

## 7. Instalación y ejecución local
```
python -m venv venv
.\venv\Scripts\activate          # Windows (en Linux/Mac: source venv/bin/activate)
python -m pip install -r requirements.txt
copy .env.example .env           # y completar SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Abrir http://127.0.0.1:8000/

## 8. Ejecución con Docker

**Opción A: construir desde el código (Docker Compose)**
```
docker compose up --build
```
El contenedor aplica las migraciones, reúne los archivos estáticos y arranca en http://localhost:8000/. Las variables se toman del `.env` (no se copian dentro de la imagen).

**Opción B: usar la imagen publicada en Docker Hub**
```
docker run --rm -p 8000:8000 --env-file .env estibenson20/taskflow_web:v1
```

**Crear usuarios dentro del contenedor** (en otra terminal, con el contenedor encendido):
```
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py shell -c "from django.contrib.auth.models import User; User.objects.create_user('ana', password='DevNova2026!')"
```

Apagar: `Ctrl + C` y luego `docker compose down`.

## 9. Usuarios de prueba
| Usuario | Contraseña | Rol | Cómo se crea |
|---|---|---|---|
| `ana` | `DevNova2026!` | Usuario normal | Comando de la sección 8 o desde el shell |
| (el tuyo) | (la tuya) | Administrador | `python manage.py createsuperuser` |

Son credenciales **de prueba**: no deben usarse en un entorno real.

## 10. Rutas web
| Ruta | Acceso | Descripción |
|---|---|---|
| `/` | Libre | Redirige al listado |
| `/tareas/` | Libre (lectura) | Listado con contadores, filtros y buscador. Con sesión: completar, reabrir y eliminar |
| `/tareas/nueva/` | **Requiere sesión** | Formulario para crear una tarea |
| `/login/` y `/logout/` | Libre | Inicio y cierre de sesión (el logout solo acepta POST) |
| `/admin/` | Administrador | Panel de administración de Django |

## 11. API REST
| Método | Ruta | Acción | Acceso | Respuesta exitosa |
|---|---|---|---|---|
| POST | `/api/token/` | Obtener token con usuario y contraseña | Libre | 200 |
| GET | `/api/tareas/` | Listar tareas | Libre | 200 |
| GET | `/api/tareas/?estado=pendiente` | Filtrar por estado | Libre | 200 |
| POST | `/api/tareas/` | Crear tarea | **Autenticado** | 201 |
| GET | `/api/tareas/<id>/` | Consultar una tarea | Libre | 200 |
| PATCH | `/api/tareas/<id>/` | Actualizar (ej. completar) | **Autenticado** | 200 |
| PUT | `/api/tareas/<id>/` | Reemplazar una tarea | **Autenticado** | 200 |
| DELETE | `/api/tareas/<id>/` | Eliminar tarea | **Autenticado** | 204 |

**Errores controlados:** `400` datos inválidos (descripción vacía o corta, estado fuera de las opciones) · `401` sin autenticación en una escritura · `404` la tarea no existe.

**Autenticación con token:**
1. `POST /api/token/` con `{"username": "ana", "password": "DevNova2026!"}` → responde `{"token": "..."}`.
2. Enviar el encabezado `Authorization: Token <token>` en las peticiones de escritura.

Ejemplo de respuesta:
```json
{
  "id": 1,
  "descripcion": "Revisar pull request",
  "estado": "completada",
  "creado_en": "2026-12-07T11:23:00-05:00",
  "creado_por": "ana"
}
```

## 12. Pruebas

**Pruebas automáticas (20):**
```
python manage.py test
```
| Grupo | Qué verifica |
|---|---|
| `ModeloTareaTests` | Toda tarea nace pendiente y con fecha |
| `VistasWebTests` | Listado, creación con sesión, validación de vacío y redirección del anónimo al login |
| `ApiTareasTests` | CRUD completo, filtro por estado, validaciones (400) y tarea inexistente (404) |
| `PermisosApiTests` | El anónimo lee pero no crea ni elimina (401); el token permite escribir; clave incorrecta no entrega token |

Usan una base de datos temporal, así que no modifican los datos reales.

**Pruebas de endpoints con Postman:** importar `docs/TaskFlow.postman_collection.json` y ejecutar la colección completa (*Run collection*) con el servidor encendido. Contiene 14 peticiones y 18 verificaciones en orden: token, permisos del anónimo, CRUD, validaciones y eliminación.

**Evidencias:** capturas de pantalla en `docs/evidencias/`:

| Archivo | Qué demuestra |
|---|---|
| `01_web_anonimo.png` | Visitante sin sesión: puede ver las tareas, pero no completarlas ni eliminarlas. |
| `02_web_sesion_ana.png` | Usuario `ana` con sesión iniciada: botones de completar, reabrir y eliminar. |
| `03_admin_tareas.png` | Panel de administración con filtros por estado y por autor. |
| `04_pagina_404.png` | Página de error 404 propia (con `DEBUG=False`). |
| `05_docker_compose_up.png` | Contenedor levantado con `docker compose up --build`. |
| `06_docker_app.png` | La aplicación funcionando desde el contenedor en `localhost:8000`. |
| `07_postman_coleccion.png` | Colección de Postman completa: 18/18 pruebas exitosas. |
| `08_postman_token.png` | Obtención del token (`POST /api/token/` → 200). |
| `09_postman_crear_201.png` | Creación de tarea con token (201) y `creado_por` asignado automáticamente. |
| `10_postman_anonimo_401.png` | Intento de crear sin token rechazado (401). |
| `11_github_repo.png` | Repositorio publicado en GitHub. |
| `12_dockerhub_imagen.png` | Imagen publicada en Docker Hub. |

## 13. Seguridad
Resumen (detalle en `SEGURIDAD_CHECKLIST.md`):
- Autenticación por sesión (web) y por token (API). Autorización con `@login_required` e `IsAuthenticatedOrReadOnly`.
- Secretos en `.env`, excluido de Git y de la imagen Docker. La `SECRET_KEY` original se rotó porque había quedado en el historial.
- `DEBUG` apagado por defecto y páginas de error propias, sin detalles internos.
- CSRF en todos los formularios POST y en las peticiones de JavaScript.
- Validaciones en la vista web y en el serializer.
- Revisión con `python manage.py check --deploy`.

## 14. Decisiones técnicas
- **Vistas delgadas y capa de servicios:** la lógica vive en `servicios.py`. Al pasar de JSON (Módulo 2) a base de datos (Módulo 3) no fue necesario cambiar `views.py`.
- **Una sola fuente de verdad:** la web, el admin y la API usan el mismo modelo y la misma base de datos. La propia página `/tareas/` consume la API con JavaScript.
- **Web y API separadas:** rutas en `urls.py` (HTML) y `api_urls.py` (JSON).
- **`IsAuthenticatedOrReadOnly`:** el escenario es una herramienta interna donde consultar no es sensible, pero modificar sí.
- **`creado_por` lo asigna el servidor** (`perform_create` y `request.user`): un cliente no puede crear tareas a nombre de otro.
- **Ocultar botones no es la seguridad:** el listado oculta las acciones al anónimo por comodidad, pero la protección real está en la API.
- **`docker-compose.yml` lee el `.env`:** se corrigió el ejemplo de clase, que tenía la `SECRET_KEY` escrita dentro del archivo versionado.
- **Tipado y docstrings** en funciones y métodos, siguiendo la retroalimentación del Módulo 1.

## 15. Limitaciones conocidas
- **Datos del contenedor:** la base SQLite vive dentro del contenedor; `docker compose down` la elimina. En producción se usaría un volumen o una base de datos externa (PostgreSQL).
- **Servidor de desarrollo:** el contenedor usa `runserver`. En producción se usaría un servidor WSGI como Gunicorn.
- **HTTPS:** no se configuró certificado; por eso HSTS y las cookies seguras quedan apagadas (`USAR_HTTPS=False`).
- **Permisos por rol:** cualquier usuario autenticado puede modificar cualquier tarea; no hay permisos por propietario ni por grupo.
- **Despliegue público:** la aplicación se ejecuta localmente con Docker y la imagen está publicada en Docker Hub; no está desplegada en una plataforma con URL pública.
- **Correo:** el proyecto no envía correos (Django marca `mail.E001` en `check --deploy`).

## 16. Uso de inteligencia artificial
- **Herramienta:** Claude (Anthropic).
- **Rol:** asistente de apoyo durante el desarrollo.
- **Se usó para:**
  - Explicación paso a paso de los conceptos de cada módulo (Django, ORM, DRF, seguridad y Docker).
  - Interpretación de mensajes de error y orientación para corregirlos.
  - Revisión del código escrito y propuestas de mejora.
  - Apoyo en la redacción de la documentación (este README, el checklist de seguridad y la colección de Postman).
- **Verificación:** el funcionamiento fue comprobado por el autor con las 20 pruebas automáticas (`python manage.py test`) y la colección de Postman (18/18 pruebas exitosas).

## 17. Fuentes y librerías
- Django Software Foundation. *Documentación de Django*. https://docs.djangoproject.com/
- Encode. *Django REST Framework*. https://www.django-rest-framework.org/
- Docker. *Docker Docs*. https://docs.docker.com/
- OWASP Foundation. *OWASP Top 10*. https://owasp.org/www-project-top-ten/
- Librerías: python-dotenv, WhiteNoise (ver `requirements.txt`).
- Material del curso de Desarrollo Back-End, Módulos 1 a 5.

## Autor
**Estibenson Mendez** – Proyecto integrador individual del curso de Desarrollo Back-End con Python.
