# Gregal Trace

Aplicación web con Django para **Instalaciones Gregal** (Gregal Ingeniería de Instalaciones SL), desarrollada como Proyecto Integrado de 2.º DAW en el IES Polígono Sur por David Ríos Valencia.

Sirve para que los trabajadores apunten las horas, notas y albaranes de cada obra, intervención o mantenimiento, y para que la oficina apunte el material y controle lo que cuesta cada trabajo.

## Estado: Versión final (Hito 5)

Apuntes de horas y material, notas, citas y albaranes en cada proyecto, catálogo de materiales para Oficina y despliegue con Docker (Django + Gunicorn + PostgreSQL + Nginx). Versión pública: https://leul.pythonanywhere.com

## Hitos

| Hito | Rama | Contenido |
|---|---|---|
| 0 | `hito-0` | Propuesta del proyecto |
| 1 | `hito-1` | Esqueleto: modelo de datos, inicio, listados y detalle de proyectos |
| 2 | `hito-2` | Login, registro, permisos por rol, sesión, gestión de proyectos y urgencias |
| 3 | `hito-3` | Apuntes, notas, citas, albaranes, catálogo de materiales y Docker |
| 4 | `hito-4` | Empleados gestionados por Oficina, calendario de Outlook, gráficas de gasto y tests automáticos |
| 5 | `hito-5` | Versión final: menú agrupado como la app de la empresa, modo oscuro, aviso «No tienes permiso» y albaranes de ejemplo |

## Tecnologías

- Python 3.12 y Django 5.1
- SQLite en desarrollo y en PythonAnywhere; PostgreSQL 16 en Docker
- django-environ para leer la configuración del archivo `.env`
- Docker y Docker Compose, con Gunicorn como servidor de la aplicación y Nginx delante
- HTML, CSS y JavaScript propios, con diseño adaptado a móvil

## Hito 1 — Esqueleto del proyecto

- Modelo de datos completo: usuarios con rol (`AbstractUser`), Operario y Oficina, proyectos, materiales, apuntes (consumos) y albaranes, con sus migraciones.
- Panel de administración con todos los modelos.
- Plantilla base con menú, cabecera, pie y diseño adaptado a móvil.
- Inicio con las secciones Obras, Intervenciones y Mantenimientos y sus contadores.
- Listado de cada sección con buscador y filtro por estado, y detalle de cada proyecto con sus apuntes y el total de horas.

## Hito 2 — Primera versión funcional

- Inicio de sesión obligatorio y registro de operarios.
- Roles Operario y Oficina con los grupos y permisos de Django (`grupos.json`).
- Sesión: hora de entrada en el menú y «Seguir con» el último proyecto abierto.
- Oficina crea, edita y borra proyectos y los marca como terminados o en proceso.
- Urgencias: cualquier trabajador abre un trabajo que no está dado de alta; al terminarla pasa a obra, intervención o mantenimiento con sus apuntes.
- Familias (`Categoria`) y tipos (`Tipo`) de material como modelos propios.
- La `SECRET_KEY` y el modo `DEBUG` se leen del archivo `.env` (django-environ).

## Hito 3 — Segunda versión funcional

### Apuntes de horas y material
- Desde el detalle del proyecto: los operarios apuntan sus horas con un selector de horas y minutos; el material lo apunta Oficina eligiendo familia, tipo y material del catálogo.
- El precio se guarda en el apunte al crearlo: si después cambia el catálogo, los apuntes antiguos no cambian.
- Editar, eliminar y **repetir** un apunte (lo vuelve a apuntar con fecha de hoy). El operario solo toca sus apuntes de horas; Oficina, todos.
- El coste del proyecto solo lo ve Oficina. En un proyecto terminado ya no se apunta nada.

### Notas, citas y albaranes
- **Notas** de texto en cada proyecto: las escribe cualquiera; cada uno borra las suyas y Oficina, todas.
- **Citas** (visita, entrega, revisión…) con fecha, hora opcional y motivo. Sustituyen a la fecha de entrega del Hito 2 (la migración convierte las fechas que había en citas). Los listados se ordenan por la próxima cita y avisan en ámbar si es hoy o mañana.
- **Albaranes** en PDF: los sube cualquiera y los borra Oficina. Se abren a través de una vista con permiso, nunca desde una URL pública de `/media/`. Oficina tiene un apartado Albaranes con todos los proyectos que tienen alguno.

### Catálogo de materiales (Oficina)
- Listado con buscador que no distingue tildes ni mayúsculas, filtros por familia, tipo y clase (principal, accesorio, soporte) y orden por columnas.
- Crear, editar y eliminar materiales, familias y tipos. No se puede borrar un material con apuntes ni una familia con materiales (`on_delete=PROTECT`).

### Otros cambios
- Datos nuevos: cliente del proyecto, proveedor y clase del material y descripción del albarán, con sugerencias de los valores ya escritos (`<datalist>`).
- La configuración de hosts y base de datos también se lee del `.env` (`ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `DATABASE_URL`).
- Datos de prueba ampliados con catálogo, apuntes, notas y citas.

## Hito 4 — Versión final

### Empleados (Oficina)
- Se quita el registro abierto del Hito 2 («Crea tu cuenta de operario»): servía para probar la aplicación, pero en la empresa las cuentas las da Oficina.
- Nuevo apartado **Empleados**, solo para Oficina: listado con buscador y filtro por rol, alta, edición y eliminación de empleados de los dos roles (Operario y Oficina).
- El alta y el cambio de rol guardan el usuario, su perfil (Operario u Oficina) y su grupo de permisos dentro de una **transacción** (`transaction.atomic`): si falla un paso, no se guarda nada y no se queda un usuario a medias.
- No se puede eliminar a quien tiene apuntes o albaranes (`on_delete=PROTECT`): se le da de baja desmarcando «Puede entrar en la aplicación». Nadie puede eliminarse ni quitarse el acceso a sí mismo.

### Calendario (Oficina)
- El calendario de Outlook de la empresa junto a las citas de los proyectos, de 14 en 14 días, con filtro Todo / Outlook / Citas.
- Outlook publica el calendario como un enlace `.ics` (formato iCalendar). `gestion/calendario.py` lo descarga con `urllib`, lo lee línea a línea y lo guarda 10 minutos en la caché de Django.
- El enlace va en el `.env` (`OUTLOOK_ICS_URL`) porque quien lo tiene ve el calendario. Si falta o no responde, la página avisa y sigue mostrando las citas.

### Gráficas de gasto (Oficina)
- Con **Chart.js** (librería de gráficos cargada desde su CDN solo en las páginas que la usan; `gestion/static/js/graficas.js`).
- En el detalle de cada proyecto: reparto del gasto entre material y horas, y gasto de cada semana.
- Apartado **Estadísticas**: cifras del año, gasto de cada mes (material y horas) y los cinco proyectos que más han gastado.
- Los datos se calculan en el servidor con `aggregate` y `annotate` (cantidad × precio guardado en el apunte) y llegan a JavaScript con `json_script`. Debajo de cada gráfica hay una tabla con los mismos datos.

### Tests
- Tests automáticos de Empleados, Calendario y Gráficas: `python manage.py test gestion`.

## Usuarios y permisos

| Rol | Grupo | Qué puede hacer |
|---|---|---|
| Operario | `Operarios` | Ver los proyectos, apuntar sus horas, escribir notas, subir albaranes y abrir urgencias |
| Oficina | `Oficina` | Todo lo anterior y además gestionar proyectos, material, citas, albaranes, el catálogo y los empleados, y ver el calendario y las estadísticas |
| Administrador | superusuario | Panel de administración de Django (`/admin/`) |

Cada vista lleva `@permission_required` y las plantillas solo muestran los botones que el usuario puede usar (`perms`).

## Puesta en marcha (en local, sin Docker)

    python -m venv myvenv
    myvenv\Scripts\activate          (Linux: source myvenv/bin/activate)
    pip install -r requirements.txt
    copy .env.example .env           (Linux: cp .env.example .env)

Pon una `SECRET_KEY` propia en el `.env` y después:

    python manage.py migrate
    python manage.py loaddata grupos datos_prueba
    python manage.py albaranes_prueba
    python manage.py runserver

- `grupos` crea los grupos `Operarios` y `Oficina` con sus permisos. Sin ellos no se pueden dar de alta empleados. Si ya los tenías cargados de un hito anterior, vuelve a ejecutar `loaddata grupos` para que Oficina tenga los permisos de Empleados.
- `albaranes_prueba` sube unos albaranes en PDF de ejemplo a varios proyectos (los PDF van a `media/`, por eso no están en el fixture).
- `datos_prueba` carga un catálogo de ejemplo, proyectos, apuntes, notas y citas inventados, y estos usuarios:

| Rol | Usuario | Contraseña |
|---|---|---|
| Oficina | `oficina` | `Gregal-Oficina-26` |
| Operarios | `joan`, `miquel`, `aina`, `tomeu`, `xisco`, `laura` | `Prueba2026` |

Los datos reales de la empresa no se publican: todo lo de `datos_prueba` es inventado.

Variables opcionales del `.env`:

| Variable | Para qué | Por defecto |
|---|---|---|
| `ALLOWED_HOSTS` | Direcciones desde las que se abre la web, separadas por comas | `127.0.0.1,localhost,leul.pythonanywhere.com` |
| `CSRF_TRUSTED_ORIGINS` | Webs de confianza para los formularios cuando hay Nginx o HTTPS | vacío |
| `DATABASE_URL` | Base de datos | `sqlite:///db.sqlite3` |
| `OUTLOOK_ICS_URL` | Enlace `.ics` del calendario de Outlook (secreto) | vacío |

## Despliegue con Docker

Tres contenedores, con la misma arquitectura del despliegue en la nube (PostgreSQL + Gunicorn + Nginx), pero cada pieza en su contenedor:

    Navegador ──► nginx (puerto 8080) ──► web: Django + Gunicorn (puerto 8000) ──► db: PostgreSQL 16
                    └─ sirve /static/ directamente

| Archivo | Contenido |
|---|---|
| `Dockerfile` | Imagen de la web: Python 3.12, instala `requirements.txt`, copia el proyecto y arranca Gunicorn |
| `docker-compose.yml` | Los contenedores `db`, `web` y `nginx`, sus volúmenes (`datos_db`, `estaticos`, `media`) y el orden de arranque |
| `docker/nginx.conf` | Nginx como proxy inverso |
| `.dockerignore` | Lo que no entra en la imagen: entorno virtual, `.env`, base de datos local y datos reales |
| `.env.docker.example` | Plantilla de las variables de Docker |

### Pasos

Requisito: [Docker Desktop](https://www.docker.com/products/docker-desktop/) (en Windows, con WSL 2).

    git clone https://github.com/DavidRiosV/TFG-Gregal-Trace-Entregable.git
    cd TFG-Gregal-Trace-Entregable
    copy .env.docker.example .env.docker
    docker compose up -d --build
    docker compose exec web python manage.py loaddata grupos datos_prueba
    docker compose exec web python manage.py albaranes_prueba

Antes de `docker compose up`, cambia en `.env.docker` la `SECRET_KEY` y la contraseña de PostgreSQL (la misma en `POSTGRES_PASSWORD` y en `DATABASE_URL`). Después abre **http://localhost:8080**.

| Comando | Para qué |
|---|---|
| `docker compose ps` | Estado de los contenedores (`db` debe salir *healthy*) |
| `docker compose logs web` | Registro de Django y Gunicorn |
| `docker compose down` | Parar (los datos se conservan en los volúmenes) |
| `docker compose down -v` | Parar y borrar también los datos |

- En Docker la web funciona con `DEBUG=False` y los estáticos los sirve Nginx.
- `.env.docker` tiene claves y no se sube a GitHub.
- Los albaranes se guardan en el volumen `media` y Nginx no los publica: solo se abren desde la aplicación con la sesión iniciada.
- La versión pública está en PythonAnywhere (https://leul.pythonanywhere.com), que no ejecuta contenedores.

## Historial

Este repositorio reúne la versión de entrega. El desarrollo original, con todo su historial de commits, está en https://github.com/DavidRiosV/TFG-Gregal_Trace
