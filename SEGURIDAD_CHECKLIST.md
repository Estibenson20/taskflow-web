# Checklist de seguridad – TaskFlow Secure 4.0

Revisión de las medidas básicas de seguridad del backend, siguiendo el checklist del Módulo 4.

| # | Medida | Estado | Dónde se aplica |
|---|---|---|---|
| 1 | `DEBUG` controlado por entorno (apagado por defecto) | ✅ | `config/settings.py` lee `DEBUG` del `.env`; si falta, queda en `False` |
| 2 | `SECRET_KEY` fuera del código versionado | ✅ | `.env` (ignorado por Git). La clave anterior se **rotó** porque estaba en el historial |
| 3 | `.env` ignorado y `.env.example` presente | ✅ | `.gitignore` y `.env.example` (plantilla sin valores reales) |
| 4 | `ALLOWED_HOSTS` explícito (nunca `["*"]`) | ✅ | Variable `ALLOWED_HOSTS` en el `.env` |
| 5 | Escritura web autenticada | ✅ | `@login_required` en `crear_tarea` (anónimo → redirige al login) |
| 6 | Escritura API autenticada | ✅ | `IsAuthenticatedOrReadOnly` en `TareaViewSet` y por defecto en `REST_FRAMEWORK` (anónimo → `401`) |
| 7 | Autenticación de API por sesión y por token | ✅ | `TokenAuthentication` + `SessionAuthentication`; token en `POST /api/token/` |
| 8 | Trazabilidad | ✅ | Cada tarea guarda `creado_por` (usuario autenticado); no se puede enviar desde el cliente |
| 9 | Validación de entradas | ✅ | Vista web (descripción vacía) y serializer (`choices` de estado, mínimo 3 caracteres) |
| 10 | CSRF en formularios POST | ✅ | `{% csrf_token %}` en crear, login y logout; `X-CSRFToken` en `tareas.js` |
| 11 | Logout solo por POST | ✅ | Formulario con CSRF (un enlace GET responde `405`) |
| 12 | Errores sin detalles internos | ✅ | Con `DEBUG=False` se muestran `404.html` y `500.html` propios, sin rutas ni trazas |
| 13 | Mensaje de login genérico | ✅ | "Usuario o contraseña incorrectos" (no revela qué dato falló) |
| 14 | Contraseñas protegidas | ✅ | Django guarda hashes (PBKDF2), nunca el texto de la contraseña |
| 15 | Inyección de HTML en la página | ✅ | Django escapa los templates; `tareas.js` pinta la descripción con `textContent` |
| 16 | Pruebas anónimo vs. autenticado | ✅ | `tareas/tests.py` (`PermisosApiTests` y `test_anonimo_es_enviado_al_login`) |

## Resultado de `python manage.py check --deploy`

Con `DEBUG=False` y la `SECRET_KEY` nueva, las advertencias restantes son de **HTTPS**:

| Advertencia | Motivo | Decisión |
|---|---|---|
| `W004` HSTS | Solo aplica con un sitio servido por HTTPS | Pendiente para un despliegue con certificado |
| `W008` `SECURE_SSL_REDIRECT` | Igual | Se activa con `USAR_HTTPS=True` |
| `W012` `SESSION_COOKIE_SECURE` | Igual | Se activa con `USAR_HTTPS=True` |
| `W016` `CSRF_COOKIE_SECURE` | Igual | Se activa con `USAR_HTTPS=True` |

En local y en el contenedor de demostración la aplicación corre por HTTP, así que estas opciones quedan apagadas (activarlas impediría iniciar sesión por HTTP).

## Fuera del alcance de esta versión
Pentesting, WAF, HSTS con certificado real, límites de intentos de login y auditoría completa de cambios.

| `mail.E001` backend de correo de consola | TaskFlow no envía correos | En producción se configuraría un backend SMTP con credenciales en el `.env` |