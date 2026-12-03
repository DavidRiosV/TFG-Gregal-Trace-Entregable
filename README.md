# Gregal Trace

Aplicación web con Django para **Instalaciones Gregal** (Gregal Ingeniería de Instalaciones SL), desarrollada como Proyecto Integrado de 2.º DAW en el IES Polígono Sur por David Ríos Valencia.

Sirve para que los trabajadores registren el material y las horas que gastan en cada obra, intervención o mantenimiento, y para que la oficina controle lo que cuesta cada trabajo.

## Estado: Hito 2 — Primera versión funcional

Inicio de sesión obligatorio, registro, permisos por rol, sesión, gestión de proyectos y urgencias. Los documentos de cada hito están en `docs/`.

## Hitos

| Hito | Rama | Contenido |
|---|---|---|
| 0 | `hito-0` | Propuesta del proyecto |
| 1 | `hito-1` | Esqueleto: modelo de datos, inicio, listados y detalle de proyectos |
| 2 | `hito-2` | Login, registro, permisos por rol, sesión, gestión de proyectos y urgencias |

## Hito 1 — Esqueleto del proyecto

- Modelo de datos completo: usuarios con rol (`AbstractUser`), Operario y Oficina, proyectos, materiales, apuntes (consumos) y albaranes, con sus migraciones.
- Panel de administración con todos los modelos.
- Plantilla base con menú, cabecera, pie y diseño adaptado a móvil.
- Inicio con las secciones Obras, Intervenciones y Mantenimientos y sus contadores.
- Listado de cada sección con buscador y filtro por estado, y detalle de cada proyecto con sus apuntes y el total de horas.

### Puesta en marcha

    python -m venv myvenv
    myvenv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py loaddata grupos datos_prueba
    python manage.py runserver

Los datos de `datos_prueba` son inventados; los datos reales de la empresa no se publican.

## Hito 2 — Primera versión funcional

- Inicio de sesión obligatorio y registro de operarios.
- Roles Operario y Oficina con los grupos y permisos de Django (`grupos.json`).
- Sesión: hora de entrada en el menú y «Seguir con» el último proyecto abierto.
- Oficina crea, edita y borra proyectos, con fecha de entrega, y los marca como terminados o en proceso.
- Urgencias: cualquier trabajador abre un trabajo que no está dado de alta; al terminarla pasa a obra, intervención o mantenimiento con sus apuntes.
- Familias (`Categoria`) y tipos (`Tipo`) de material como modelos propios.
- La `SECRET_KEY` y el modo `DEBUG` se leen del archivo `.env` (django-environ).

### Puesta en marcha

Igual que en el Hito 1, pero antes de `migrate` hay que copiar `.env.example` como `.env` y poner una `SECRET_KEY` propia:

    copy .env.example .env

Usuarios de prueba: `oficina` / `Gregal-Oficina-26` (Oficina) y `joan` / `Prueba2026` (Operario).

## Historial

Este repositorio reúne la versión de entrega. El desarrollo original, con todo su historial de commits, está en https://github.com/DavidRiosV/TFG-Gregal_Trace
