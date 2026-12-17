from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from django.urls import NoReverseMatch, reverse

from .models import Oficina, Operario, Usuario


class EmpleadosTest(TestCase):
    """Apartado Empleados (Hito 4): solo Oficina crea, edita y elimina cuentas,
    y el alta guarda usuario, perfil y grupo en una sola transacción."""

    def setUp(self):
        # Los grupos Operarios y Oficina con sus permisos, igual que en producción
        call_command('loaddata', 'grupos', verbosity=0)
        self.oficina = Usuario.objects.create_user('jefa', password='Clave-de-prueba-1', first_name='Marta', rol=Usuario.OFICINA)
        Oficina.objects.create(usuario=self.oficina)
        self.oficina.groups.add(Group.objects.get(name='Oficina'))
        self.operario = Usuario.objects.create_user('pep', password='Clave-de-prueba-1', first_name='Pep', rol=Usuario.OPERARIO)
        Operario.objects.create(usuario=self.operario)
        self.operario.groups.add(Group.objects.get(name='Operarios'))

    def datos_alta(self, **cambios):
        datos = {'first_name': 'Joan', 'last_name': 'Pons', 'username': 'joanp', 'email': 'joan@ejemplo.com',
                 'rol': Usuario.OPERARIO, 'is_active': 'on',
                 'password1': 'Gregal-Prueba-2026', 'password2': 'Gregal-Prueba-2026'}
        datos.update(cambios)
        return datos

    def test_ya_no_hay_registro_abierto(self):
        with self.assertRaises(NoReverseMatch):
            reverse('registrar_usuario')
        self.assertEqual(self.client.get('/registrar/').status_code, 404)

    def test_operario_no_entra_en_empleados(self):
        self.client.force_login(self.operario)
        for url in [reverse('lista_empleados'), reverse('empleado_crear'), reverse('empleado_editar', args=[self.oficina.pk])]:
            # Con sesión pero sin permiso: aviso «No tienes permiso» (403), no vuelve al login
            respuesta = self.client.get(url)
            self.assertContains(respuesta, 'No tienes permiso', status_code=403)

    def test_sin_sesion_va_al_login(self):
        respuesta = self.client.get(reverse('lista_empleados'))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse('login'), respuesta.url)

    def test_oficina_crea_un_operario_con_perfil_y_grupo(self):
        self.client.force_login(self.oficina)
        respuesta = self.client.post(reverse('empleado_crear'), self.datos_alta())
        self.assertRedirects(respuesta, reverse('lista_empleados'))
        nuevo = Usuario.objects.get(username='joanp')
        self.assertTrue(nuevo.check_password('Gregal-Prueba-2026'))
        self.assertTrue(Operario.objects.filter(usuario=nuevo).exists())
        self.assertEqual(list(nuevo.groups.values_list('name', flat=True)), ['Operarios'])

    def test_oficina_crea_otro_de_oficina(self):
        self.client.force_login(self.oficina)
        self.client.post(reverse('empleado_crear'), self.datos_alta(username='ana', rol=Usuario.OFICINA))
        nueva = Usuario.objects.get(username='ana')
        self.assertTrue(Oficina.objects.filter(usuario=nueva).exists())
        self.assertTrue(nueva.has_perm('gestion.add_usuario'))

    def test_transaccion_sin_grupo_no_deja_usuario_a_medias(self):
        # Si falla el último paso (no existe el grupo), no se guarda nada: ni usuario ni perfil
        Group.objects.filter(name='Operarios').delete()
        self.client.force_login(self.oficina)
        self.client.post(reverse('empleado_crear'), self.datos_alta())
        self.assertFalse(Usuario.objects.filter(username='joanp').exists())
        self.assertEqual(Operario.objects.count(), 1)

    def test_validacion_de_contrasenas(self):
        self.client.force_login(self.oficina)
        respuesta = self.client.post(reverse('empleado_crear'), self.datos_alta(password2='Otra-distinta-99'))
        self.assertContains(respuesta, 'Las dos contraseñas no coinciden.')
        self.assertFalse(Usuario.objects.filter(username='joanp').exists())

    def test_cambiar_de_rol_cambia_perfil_y_grupo(self):
        self.client.force_login(self.oficina)
        datos = self.datos_alta(username='pep', first_name='Pep', rol=Usuario.OFICINA, password1='', password2='')
        self.client.post(reverse('empleado_editar', args=[self.operario.pk]), datos)
        self.operario.refresh_from_db()
        self.assertEqual(self.operario.rol, Usuario.OFICINA)
        self.assertFalse(Operario.objects.filter(usuario=self.operario).exists())
        self.assertEqual(list(self.operario.groups.values_list('name', flat=True)), ['Oficina'])
        # Sin escribir contraseña nueva, se queda la de antes
        self.assertTrue(self.operario.check_password('Clave-de-prueba-1'))

    def test_no_puede_quitarse_el_acceso_a_si_mismo(self):
        self.client.force_login(self.oficina)
        datos = self.datos_alta(username='jefa', first_name='Marta', rol=Usuario.OFICINA, password1='', password2='')
        del datos['is_active']
        respuesta = self.client.post(reverse('empleado_editar', args=[self.oficina.pk]), datos)
        self.assertContains(respuesta, 'No puedes quitarte el acceso a ti mismo.')
        self.oficina.refresh_from_db()
        self.assertTrue(self.oficina.is_active)

    def test_eliminar(self):
        self.client.force_login(self.oficina)
        self.client.post(reverse('empleado_eliminar', args=[self.operario.pk]))
        self.assertFalse(Usuario.objects.filter(pk=self.operario.pk).exists())
        # A uno mismo, no
        self.client.post(reverse('empleado_eliminar', args=[self.oficina.pk]))
        self.assertTrue(Usuario.objects.filter(pk=self.oficina.pk).exists())


ICS_PRUEBA = (
    'BEGIN:VCALENDAR\r\n'
    'BEGIN:VEVENT\r\nSUMMARY:Reunión con\\, el cliente\r\nLOCATION:Palma\r\n'
    'DTSTART;TZID=Romance Standard Time:20261215T093000\r\nDTEND;TZID=Romance Standard Time:20261215T103000\r\nEND:VEVENT\r\n'
    'BEGIN:VEVENT\r\nSUMMARY:Vacaciones\r\nDTSTART;VALUE=DATE:20261224\r\nDTEND;VALUE=DATE:20261227\r\nEND:VEVENT\r\n'
    'BEGIN:VEVENT\r\nSUMMARY:Cancelada\r\nSTATUS:CANCELLED\r\nDTSTART:20261216T080000Z\r\nEND:VEVENT\r\n'
    'END:VCALENDAR\r\n'
)


class CalendarioTest(TestCase):
    """Calendario de Outlook (.ics) junto a las citas de los proyectos (Hito 4)."""

    def setUp(self):
        call_command('loaddata', 'grupos', verbosity=0)
        self.oficina = Usuario.objects.create_user('jefa', password='x', rol=Usuario.OFICINA)
        self.oficina.groups.add(Group.objects.get(name='Oficina'))
        self.operario = Usuario.objects.create_user('pep', password='x')
        self.operario.groups.add(Group.objects.get(name='Operarios'))

    def tearDown(self):
        from django.core.cache import cache
        cache.clear()

    def test_leer_eventos_del_ics(self):
        from datetime import date, datetime
        from .calendario import dias_del_evento, leer_eventos
        eventos = leer_eventos(ICS_PRUEBA)
        # El cancelado no sale; el texto se desescapa («\\,» -> «,»)
        self.assertEqual([e['titulo'] for e in eventos], ['Reunión con, el cliente', 'Vacaciones'])
        self.assertEqual(eventos[0]['inicio'], datetime(2026, 12, 15, 9, 30))
        # Un evento de día completo termina el día anterior a su DTEND: 24, 25 y 26
        self.assertEqual(list(dias_del_evento(eventos[1])), [date(2026, 12, 24), date(2026, 12, 25), date(2026, 12, 26)])

    def test_solo_oficina(self):
        self.client.force_login(self.operario)
        self.assertEqual(self.client.get(reverse('calendario')).status_code, 403)

    def test_sin_enlace_avisa_y_enseña_las_citas(self):
        from datetime import date
        from .models import Cita, Proyecto
        proyecto = Proyecto.objects.create(nombre='Obra de prueba', tipo='OBR')
        Cita.objects.create(proyecto=proyecto, fecha=date.today(), motivo='Visita de obra')
        self.client.force_login(self.oficina)
        with self.settings(OUTLOOK_ICS_URL=''):
            respuesta = self.client.get(reverse('calendario'))
        self.assertContains(respuesta, 'no se puede leer el calendario de Outlook')
        self.assertContains(respuesta, 'Visita de obra')

    def test_enseña_los_eventos_de_outlook(self):
        from django.core.cache import cache
        # Se guarda el .ics en la caché como si se hubiera descargado
        cache.set('calendario_outlook', ICS_PRUEBA, 60)
        self.client.force_login(self.oficina)
        respuesta = self.client.get(reverse('calendario') + '?desde=2026-12-14')
        self.assertContains(respuesta, 'Reunión con, el cliente')
        self.assertContains(respuesta, '09:30')
        self.assertNotContains(respuesta, 'Cancelada')


class GraficasTest(TestCase):
    """Gráficas de gasto (Hito 4): los importes salen de cantidad × precio guardado en el apunte."""

    def setUp(self):
        from datetime import date
        from .models import Consumo, Material, Proyecto
        call_command('loaddata', 'grupos', verbosity=0)
        self.oficina = Usuario.objects.create_user('jefa', password='x', rol=Usuario.OFICINA)
        self.oficina.groups.add(Group.objects.get(name='Oficina'))
        self.operario = Usuario.objects.create_user('pep', password='x')
        self.operario.groups.add(Group.objects.get(name='Operarios'))
        self.proyecto = Proyecto.objects.create(nombre='Obra con gasto', tipo='OBR')
        tubo = Material.objects.create(nombre='Tubo', unidad='M', precio=2)
        hora = Material.objects.create(nombre='Hora Oficial', unidad='H', precio=30)
        self.anio = date.today().year
        # 10 m × 2 € = 20 € de material y 3 h × 30 € = 90 € de horas
        Consumo.objects.create(proyecto=self.proyecto, material=tubo, trabajador=self.oficina, cantidad=10, precio_unitario=2, fecha=date(self.anio, 3, 2))
        Consumo.objects.create(proyecto=self.proyecto, material=hora, trabajador=self.operario, cantidad=3, precio_unitario=30, fecha=date(self.anio, 3, 4))

    def test_reparto_y_semanas_del_proyecto(self):
        from .views import graficos_proyecto
        datos = graficos_proyecto(self.proyecto)
        self.assertEqual(datos['reparto'], {'material': 20.0, 'horas': 90.0})
        self.assertEqual(len(datos['semanas']), 1)

    def test_estadisticas_por_mes(self):
        self.client.force_login(self.oficina)
        respuesta = self.client.get(reverse('estadisticas') + f'?anio={self.anio}')
        marzo = respuesta.context['meses'][2]
        self.assertEqual((marzo['material'], marzo['horas'], marzo['total']), (20.0, 90.0, 110.0))
        self.assertEqual(respuesta.context['proyectos'][0]['gasto'], 110.0)
        self.assertContains(respuesta, 'datos-graficos')

    def test_operario_no_ve_estadisticas_ni_graficas(self):
        self.client.force_login(self.operario)
        self.assertEqual(self.client.get(reverse('estadisticas')).status_code, 403)
        respuesta = self.client.get(reverse('detalle_proyecto', args=[self.proyecto.pk]))
        self.assertNotContains(respuesta, 'datos-graficos')
