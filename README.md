# TaskFlow Secure 5.0 – DevNova

Aplicación web Back-End para gestionar **proyectos, sprints y tareas** del equipo de **DevNova**, construida con **Python, Django y Django REST Framework**.

Proyecto integrador del curso de Desarrollo Back-End (Módulos 1 a 5). Escenario: **seguimiento de tareas**.

- **Repositorio:** https://github.com/Estibenson20/taskflow-web
- **Imagen Docker:** https://hub.docker.com/r/estibenson20/taskflow_web

---

## 1. Problema y alcance

**Necesidad:** las tareas del equipo de DevNova se perdían entre mensajes, notas y hojas de cálculo, sin saber a qué proyecto o sprint pertenecían, quién era responsable ni qué era urgente. El equipo necesita una herramienta interna para organizar el trabajo por **proyectos y sprints**, asignar **responsables** y **prioridades**, y controlar quién puede modificar cada tarea.

**Usuarios:**
| Rol | Qué puede hacer |
|---|---|
| Visitante (anónimo) | Ver proyectos, sprints y tareas (web y API en modo lectura) |
| Usuario autenticado | Crear proyectos, sprints y tareas. Completar / editar **sus** tareas o aquellas donde es responsable. Eliminar **solo sus** tareas |
| Administrador (`is_staff`) | Todo lo anterior sobre cualquier tarea, más gestionar usuarios y datos en `/admin/` |

**Reglas principales:**
- Un **proyecto** agrupa varios **sprints**; un sprint agrupa varias **tareas**.
- Un sprint tiene fecha de inicio y de fin; la fecha de fin no puede ser anterior a la de inicio.
- Toda tarea nace en estado `pendiente`, con prioridad `media` (si no se indica otra) y con su fecha de creación automática.
- El estado solo puede ser `pendiente` o `completada`; la prioridad, `baja`, `media` o `alta`.
- La descripción es obligatoria y debe tener al menos 3 caracteres.
- Cada tarea guarda quién la creó (trazabilidad). Este dato lo pone el servidor, no el cliente.
- Una tarea puede tener **varios responsables**, y un usuario puede ser responsable de varias tareas.
- Leer es libre; escribir exige identificarse. Ningún usuario normal puede completar ni eliminar tareas de otro.

## 2. Evolución del proyecto
| Versión | Módulo | Qué se agregó |
|---|---|---|
| 1.0 | Python | Gestor de tareas en consola con POO y archivo JSON |
| 2.0 | Django | Interfaz web: listar y crear tareas, plantillas con herencia, CSRF |
| 3.0 | ORM y API REST | Base de datos SQLite, modelo `Tarea`, admin y API CRUD con DRF |
| 4.0 | Seguridad y despliegue | Login, permisos, tokens, variables de entorno, checklist de seguridad y Docker |
| 5.0 | Proyecto integrador | Proyectos, sprints con fechas, prioridad, responsables (muchos a muchos), permisos por dueño, formularios web y listado en tabla |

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
    PROYECTO ||--o{ SPRINT : "tiene"
    SPRINT ||--o{ TAREA : "agrupa"
    USUARIO ||--o{ TAREA : "crea (creado_por)"
    USUARIO }o--o{ TAREA : "es responsable (responsables)"
    USUARIO ||--o| TOKEN : "tiene"
    PROYECTO {
        int id PK
        string nombre "min 3"
        text descripcion "opcional"
        datetime creado_en "automatica"
    }
    SPRINT {
        int id PK
        string nombre "min 3"
        date fecha_inicio
        date fecha_fin "no antes del inicio"
        int proyecto_id FK "nullable, SET NULL"
    }
    TAREA {
        int id PK
        string descripcion "max 200, min 3"
        string estado "pendiente o completada"
        string prioridad "baja, media o alta"
        datetime creado_en "automatica"
        int creado_por_id FK "nullable, SET NULL"
        int sprint_id FK "nullable, SET NULL"
    }
    USUARIO {
        int id PK
        string username
        string password "hash PBKDF2"
        bool is_staff
    }
    TOKEN {
        string key PK
        int user_id FK
        datetime created
    }
```

El modelo usa los **tres tipos de relación**:

| Tipo | Relación | Cómo se implementa |
|---|---|---|
| **Uno a uno** | Usuario ↔ Token | `OneToOneField` (lo aporta DRF): cada usuario tiene un solo token para la API |
| **Uno a muchos** | Proyecto → Sprints · Sprint → Tareas · Usuario → Tareas creadas | `ForeignKey` en el lado de "los muchos" (`Sprint.proyecto`, `Tarea.sprint`, `Tarea.creado_por`) |
| **Muchos a muchos** | Tareas ↔ Usuarios responsables | `ManyToManyField` (`Tarea.responsables`). Django crea la tabla intermedia `tareas_tarea_responsables` |

- **`on_delete=SET_NULL`:** si se elimina un proyecto, un sprint o un usuario, lo que dependía de él **se conserva** sin esa referencia. No se pierde información.
- Los modelos `Usuario` y `Token` los aportan Django y DRF; `Proyecto`, `Sprint` y `Tarea` son propios (`tareas/models.py`).

La imagen del diagrama también está en `docs/diagrama_modelo.png`.

## 5. Estructura del proyecto
```
TaskFlow_web/
├── config/                  # Configuración global (settings, urls raíz)
├── tareas/
│   ├── models.py            # Modelos Proyecto, Sprint y Tarea y sus relaciones
│   ├── servicios.py         # Lógica de negocio (consultas y creación con el ORM)
│   ├── forms.py             # Formularios web de proyecto y sprint (ModelForm)
│   ├── views.py             # Vistas web (listar; crear tarea, sprint y proyecto con login)
│   ├── urls.py              # Rutas web
│   ├── serializers.py       # Proyecto, Sprint y Tarea <-> JSON y validaciones
│   ├── permisos.py          # Quién puede modificar o eliminar cada tarea
│   ├── api_views.py         # ViewSets de la API con permisos y filtros
│   ├── api_urls.py          # Rutas de la API (router de DRF)
│   ├── admin.py             # Panel de administración
│   ├── tests.py             # Pruebas de la tarea, la web, la API y la autenticación
│   ├── test_proyectos_sprints.py  # Pruebas de proyectos, sprints, prioridad, responsables y permisos
│   ├── templates/           # base, listar, crear, formulario, login, 404 y 500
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
docker run --rm -p 8000:8000 --env-file .env estibenson20/taskflow_web:v2
```
(La etiqueta `v1` corresponde a la versión 4.0, sin proyectos ni sprints.)

**Crear usuarios dentro del contenedor** (en otra terminal, con el contenedor encendido):
```
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py shell -c "from django.contrib.auth.models import User; User.objects.create_user('ana', password='DevNova2026!'); User.objects.create_user('luis', password='DevNova2026!')"
```

Apagar: `Ctrl + C` y luego `docker compose down`.

## 9. Usuarios de prueba
| Usuario | Contraseña | Rol | Para qué sirve |
|---|---|---|---|
| `ana` | `DevNova2026!` | Usuario normal | Crear y gestionar sus tareas |
| `luis` | `DevNova2026!` | Usuario normal | Comprobar que **no** puede completar ni eliminar las tareas de ana |
| (el tuyo) | (la tuya) | Administrador | `python manage.py createsuperuser`. Puede modificar cualquier tarea |

Crear los dos usuarios normales (sin Docker):
```
python manage.py shell -c "from django.contrib.auth.models import User; User.objects.create_user('ana', password='DevNova2026!'); User.objects.create_user('luis', password='DevNova2026!')"
```
Con Docker, usar el comando de la sección 8. La colección de Postman necesita ambos usuarios.

> Para probar los permisos, use **ana** y **luis**: el administrador puede modificar cualquier tarea, así que con él siempre se ven todos los botones.

Son credenciales **de prueba**: no deben usarse en un entorno real.

## 10. Rutas web
| Ruta | Acceso | Descripción |
|---|---|---|
| `/` | Libre | Redirige al listado |
| `/tareas/` | Libre (lectura) | Tabla de tareas con contadores, filtros por estado, proyecto, sprint y prioridad, "Solo mis tareas" y buscador. Muestra las fechas del sprint elegido y los días que le quedan. Los botones Completar / Eliminar aparecen solo en las tareas que el usuario puede modificar |
| `/tareas/nueva/` | **Requiere sesión** | Crear tarea con prioridad, sprint y responsables |
| `/tareas/sprints/nuevo/` | **Requiere sesión** | Crear sprint (nombre, proyecto, fechas con calendario) |
| `/tareas/proyectos/nuevo/` | **Requiere sesión** | Crear proyecto |
| `/login/` y `/logout/` | Libre | Inicio y cierre de sesión (el logout solo acepta POST) |
| `/admin/` | Administrador | Panel de administración de Django |

## 11. API REST
| Método | Ruta | Acción | Acceso | Respuesta exitosa |
|---|---|---|---|---|
| POST | `/api/token/` | Obtener token con usuario y contraseña | Libre | 200 |
| GET | `/api/proyectos/` | Listar proyectos (con `total_sprints`) | Libre | 200 |
| POST / PATCH / DELETE | `/api/proyectos/` · `/api/proyectos/<id>/` | Crear, editar, eliminar proyecto | **Autenticado** | 201 / 200 / 204 |
| GET | `/api/sprints/` · `/api/sprints/?proyecto=<id>` | Listar sprints (con fechas y `total_tareas`) | Libre | 200 |
| POST / PATCH / DELETE | `/api/sprints/` · `/api/sprints/<id>/` | Crear, editar, eliminar sprint | **Autenticado** | 201 / 200 / 204 |
| GET | `/api/tareas/` | Listar tareas | Libre | 200 |
| POST | `/api/tareas/` | Crear tarea (queda a nombre de quien la crea) | **Autenticado** | 201 |
| GET | `/api/tareas/<id>/` | Consultar una tarea | Libre | 200 |
| PATCH / PUT | `/api/tareas/<id>/` | Completar o editar | **Creador, responsable o admin** | 200 |
| DELETE | `/api/tareas/<id>/` | Eliminar tarea | **Creador o admin** | 204 |

**Filtros de tareas** (se pueden combinar): `?estado=pendiente` · `?prioridad=alta` · `?sprint=1` · `?proyecto=1` · `?responsable=ana`. Ejemplo: `/api/tareas/?sprint=1&prioridad=alta`.

**Errores controlados:** `400` datos inválidos (descripción vacía o corta, estado o prioridad fuera de las opciones, fecha de fin anterior al inicio, responsable inexistente) · `401` sin autenticación en una escritura · `403` intentar modificar o eliminar la tarea de otro usuario · `404` el recurso no existe.

**Autenticación con token:**
1. `POST /api/token/` con `{"username": "ana", "password": "DevNova2026!"}` → responde `{"token": "..."}`.
2. Enviar el encabezado `Authorization: Token <token>` en las peticiones de escritura.

Crear una tarea completa:
```json
{"descripcion": "Deploy a producción", "prioridad": "alta", "sprint": 1, "responsables": ["ana", "luis"]}
```

Ejemplo de respuesta:
```json
{
  "id": 1,
  "descripcion": "Deploy a producción",
  "estado": "pendiente",
  "prioridad": "alta",
  "creado_en": "2026-12-09T18:41:00-05:00",
  "creado_por": "ana",
  "responsables": ["ana", "luis"],
  "sprint": 1,
  "sprint_nombre": "Sprint 1",
  "puede_modificar": true,
  "puede_eliminar": true
}
```
`puede_modificar` y `puede_eliminar` indican qué puede hacer **quien consulta**; la página los usa para mostrar u ocultar los botones. La protección real está en `permisos.py`.

## 12. Pruebas

**Pruebas automáticas (54):**
```
python manage.py test
```
| Grupo | Qué verifica |
|---|---|
| `ModeloTareaTests` | Toda tarea nace pendiente y con fecha |
| `VistasWebTests` | Listado, creación con sesión, validación de vacío y redirección del anónimo al login |
| `ApiTareasTests` | CRUD completo, filtro por estado, validaciones (400) y tarea inexistente (404) |
| `PermisosApiTests` | El anónimo lee pero no crea ni elimina (401); el token permite escribir; clave incorrecta no entrega token |
| `SprintApiTests` | CRUD de sprints, fechas invertidas (400), tareas dentro de un sprint, filtro y conteo; borrar un sprint conserva sus tareas |
| `ProyectoYPrioridadTests` | Proyectos, sprint con su proyecto, prioridad por defecto e inválida (400), filtros por prioridad y por proyecto |
| `ResponsablesTests` | Muchos a muchos: varios responsables por tarea, varias tareas por usuario, responsable inexistente (400) y filtro "mis tareas" |
| `PermisosPorDuenoTests` | Otro usuario ve pero no completa ni elimina (403); el dueño sí; el responsable completa pero no elimina; el admin puede todo |
| `FormularioWebTests` · `FormulariosProyectoSprintTests` · `FechasSprintTests` | Formularios web de tarea, sprint y proyecto; validación de fechas en el modelo |

Usan una base de datos temporal, así que no modifican los datos reales.

**Pruebas de endpoints con Postman:** importar `docs/TaskFlow.postman_collection.json` y ejecutar la colección completa (*Run collection*) con el servidor encendido. Contiene **26 peticiones y 36 verificaciones** en orden: token, permisos del anónimo, CRUD, validaciones, eliminación, proyectos / sprints / prioridad / responsables y permisos por dueño (403). Requiere los usuarios `ana` y `luis` (sección 9).

**Evidencias:** capturas de pantalla en `docs/evidencias/`:

| Archivo | Qué demuestra |
|---|---|
| `01_web_anonimo.png` | Visitante sin sesión: puede ver las tareas, pero no completarlas ni eliminarlas. |
| `02_web_sesion_ana.png` | Usuario `ana` con sesión iniciada: botones de completar, reabrir y eliminar. |
| `03_admin_tareas.png` | Panel de administración con filtros por estado y por autor. |
| `04_pagina_404.png` | Página de error 404 propia (con `DEBUG=False`). |
| `05_docker_compose_up.png` | Contenedor levantado con `docker compose up --build`. |
| `06_docker_app.png` | La aplicación funcionando desde el contenedor en `localhost:8000`. |
| `07_postman_coleccion.png` | Colección de Postman ejecutada completa, sin fallos. |
| `08_postman_token.png` | Obtención del token (`POST /api/token/` → 200). |
| `09_postman_crear_201.png` | Creación de tarea con token (201) y `creado_por` asignado automáticamente. |
| `10_postman_anonimo_401.png` | Intento de crear sin token rechazado (401). |
| `11_github_repo.png` | Repositorio publicado en GitHub. |
| `12_dockerhub_imagen.png` | Imagen publicada en Docker Hub. |

## 13. Seguridad
Resumen (detalle en `SEGURIDAD_CHECKLIST.md`):
- Autenticación por sesión (web) y por token (API). Autorización con `@login_required` e `IsAuthenticatedOrReadOnly`.
- **Permisos por dueño** (`tareas/permisos.py`, clase `EsDuenoDeLaTarea`): cualquier usuario puede ver todas las tareas, pero solo el creador, un responsable o un administrador puede completarlas, y solo el creador o un administrador puede eliminarlas. Un intento ajeno responde `403`.
- Secretos en `.env`, excluido de Git y de la imagen Docker. La `SECRET_KEY` original se rotó porque había quedado en el historial.
- `DEBUG` apagado por defecto y páginas de error propias, sin detalles internos.
- CSRF en todos los formularios POST y en las peticiones de JavaScript.
- Validaciones en la vista web, en los formularios, en el serializer y en el modelo (`Sprint.clean()`).
- Revisión con `python manage.py check --deploy`.

## 14. Decisiones técnicas
- **Vistas delgadas y capa de servicios:** la lógica vive en `servicios.py`. Al pasar de JSON (Módulo 2) a base de datos (Módulo 3) no fue necesario cambiar `views.py`.
- **Una sola fuente de verdad:** la web, el admin y la API usan el mismo modelo y la misma base de datos. La propia página `/tareas/` consume la API con JavaScript.
- **Web y API separadas:** rutas en `urls.py` (HTML) y `api_urls.py` (JSON).
- **`IsAuthenticatedOrReadOnly`:** el escenario es una herramienta interna donde consultar no es sensible, pero modificar sí.
- **`creado_por` lo asigna el servidor** (`perform_create` y `request.user`): un cliente no puede crear tareas a nombre de otro.
- **Ocultar botones no es la seguridad:** el listado oculta las acciones que el usuario no puede hacer (usando `puede_modificar` y `puede_eliminar`), pero la protección real está en `permisos.py`: si alguien fuerza la petición, la API responde 403.
- **Responsable puede completar, pero no eliminar:** quien trabaja en una tarea debe poder marcarla como hecha; borrarla es decisión de quien la creó.
- **El administrador puede todo:** permite corregir o limpiar tareas de personas que ya no están en el equipo.
- **Sprints y proyectos opcionales (`null=True`):** las tareas creadas antes de la versión 5.0 se conservaron sin sprint al migrar.
- **Responsables por nombre de usuario:** la API recibe y devuelve `["ana", "luis"]` (`SlugRelatedField`) en lugar de ids, más fácil de leer.
- **`ModelForm` para proyectos y sprints:** Django arma el formulario desde el modelo y reutiliza su validación (`Sprint.clean()`), sin repetir reglas.
- **`docker-compose.yml` lee el `.env`:** se corrigió el ejemplo de clase, que tenía la `SECRET_KEY` escrita dentro del archivo versionado.
- **Tipado y docstrings** en funciones y métodos, siguiendo la retroalimentación del Módulo 1.

## 15. Limitaciones conocidas
- **Datos del contenedor:** la base SQLite vive dentro del contenedor; `docker compose down` la elimina. En producción se usaría un volumen o una base de datos externa (PostgreSQL).
- **Servidor de desarrollo:** el contenedor usa `runserver`. En producción se usaría un servidor WSGI como Gunicorn.
- **HTTPS:** no se configuró certificado; por eso HSTS y las cookies seguras quedan apagadas (`USAR_HTTPS=False`).
- **Permisos de proyectos y sprints:** cualquier usuario autenticado puede crear, editar o eliminar proyectos y sprints; los permisos por dueño aplican solo a las tareas.
- **Tareas antiguas sin creador:** las tareas creadas antes de registrar `creado_por` solo pueden ser modificadas por un administrador.
- **Edición web:** la página permite crear, completar, reabrir y eliminar; editar una tarea existente (cambiar sprint, prioridad o responsables) se hace desde el admin o la API.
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
- **Verificación:** el funcionamiento fue comprobado por el autor con las 54 pruebas automáticas (`python manage.py test`) y la colección de Postman (36/36 verificaciones exitosas).

## 17. Fuentes y librerías
- Django Software Foundation. *Documentación de Django*. https://docs.djangoproject.com/
- Encode. *Django REST Framework*. https://www.django-rest-framework.org/
- Docker. *Docker Docs*. https://docs.docker.com/
- OWASP Foundation. *OWASP Top 10*. https://owasp.org/www-project-top-ten/
- Librerías: python-dotenv, WhiteNoise (ver `requirements.txt`).
- Material del curso de Desarrollo Back-End, Módulos 1 a 5.

## Autor
**Estibenson Mendez** – Proyecto integrador individual del curso de Desarrollo Back-End con Python.