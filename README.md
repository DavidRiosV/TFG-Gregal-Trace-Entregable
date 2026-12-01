# Gregal Trace

Aplicación web con Django para **Instalaciones Gregal** (Gregal Ingeniería de Instalaciones SL), desarrollada como Proyecto Integrado de 2.º DAW en el IES Polígono Sur por David Ríos Valencia.

Sirve para que los trabajadores registren el material y las horas que gastan en cada obra, intervención o mantenimiento, y para que la oficina controle lo que cuesta cada trabajo.

## Estado: Hito 1 — Esqueleto del proyecto

Proyecto Django con el modelo de datos completo y la consulta de proyectos (inicio, listados y detalle). Los documentos de cada hito están en `docs/`.

## Hitos

| Hito | Rama | Contenido |
|---|---|---|
| 0 | `hito-0` | Propuesta del proyecto |
| 1 | `hito-1` | Esqueleto: modelo de datos, inicio, listados y detalle de proyectos |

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

## Historial

Este repositorio reúne la versión de entrega. El desarrollo original, con todo su historial de commits, está en https://github.com/DavidRiosV/TFG-Gregal_Trace