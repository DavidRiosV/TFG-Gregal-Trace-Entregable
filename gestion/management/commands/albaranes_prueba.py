# Albaranes de ejemplo para la demo: crea unos PDF sencillos y los sube a varios proyectos de
# datos_prueba, como si los hubieran subido los operarios y Oficina.
# Uso (después de «loaddata grupos datos_prueba»):  python manage.py albaranes_prueba
# Los PDF van a media/, que no se sube a git; por eso se generan aquí y no van en el fixture.
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from gestion.models import Albaran, Proyecto, Usuario

# (código del proyecto, usuario que lo sube, proveedor, número, líneas de material)
ALBARANES = [
    ('OBR26001', 'joan', 'Saltoki', 'A-26/1184', ['12 x Panel solar 450 W', '1 x Inversor híbrido 5 kW', '40 m Cable solar 6 mm²']),
    ('OBR26001', 'oficina', 'Comercial Balear de Fontanería', 'CB-77215', ['6 x Soporte coplanar aluminio', '2 x Fusible gPV 15 A']),
    ('OBR26003', 'miquel', 'Salvador Escoda', 'SE-904331', ['1 x Bomba de calor aerotermia 8 kW', '120 m Tubo PEX 16 mm']),
    ('OBR26004', 'aina', 'Saltoki', 'A-26/1302', ['8 x Batería litio 2,4 kWh', '1 x Regulador MPPT 60 A']),
    ('INT26009', 'tomeu', 'Comercial Balear de Fontanería', 'CB-77390', ['1 x Termo eléctrico 80 L', '2 x Latiguillo 1/2" 40 cm']),
    ('INT26011', 'xisco', 'Salvador Escoda', 'SE-904512', ['1 x Placa electrónica caldera', '1 x Sonda NTC']),
    ('MAN26017', 'laura', 'Salvador Escoda', 'SE-904600', ['1 x Kit de juntas caldera', '1 x Filtro magnético']),
    ('URG0001', 'joan', 'Saltoki', 'A-26/1350', ['1 x Diferencial 40 A 30 mA', '2 x Magnetotérmico 16 A']),
]


def pdf_albaran(proveedor, numero, proyecto, lineas):
    """PDF de una página escrito a mano (sin librerías): título, datos y líneas de material."""
    textos = [(16, 760, f'ALBARÁN DE ENTREGA · {proveedor}'), (11, 735, f'Nº {numero}'),
              (11, 715, f'Obra: {proyecto}'), (11, 680, 'Material entregado:')]
    textos += [(11, 660 - 20 * i, f'   {linea}') for i, linea in enumerate(lineas)]
    textos.append((9, 80, 'Documento de ejemplo para la demostración de Gregal Trace.'))

    def escapar(texto):
        return texto.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
    contenido = ''.join(f'BT /F1 {t} Tf 60 {y} Td ({escapar(texto)}) Tj ET\n' for t, y, texto in textos)
    contenido = contenido.encode('cp1252', errors='replace')

    objetos = [
        b'<< /Type /Catalog /Pages 2 0 R >>',
        b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
        b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>',
        b'<< /Length ' + str(len(contenido)).encode() + b' >>\nstream\n' + contenido + b'endstream',
        b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>',
    ]
    pdf = b'%PDF-1.4\n'
    posiciones = []
    for numero_objeto, objeto in enumerate(objetos, start=1):
        posiciones.append(len(pdf))
        pdf += f'{numero_objeto} 0 obj\n'.encode() + objeto + b'\nendobj\n'
    inicio_xref = len(pdf)
    pdf += f'xref\n0 {len(objetos) + 1}\n0000000000 65535 f \n'.encode()
    pdf += b''.join(f'{posicion:010d} 00000 n \n'.encode() for posicion in posiciones)
    pdf += f'trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\nstartxref\n{inicio_xref}\n%%EOF\n'.encode()
    return pdf


class Command(BaseCommand):
    help = 'Sube albaranes de ejemplo (PDF) a varios proyectos de datos_prueba'

    def handle(self, *args, **opciones):
        creados = 0
        urgencias = list(Proyecto.objects.filter(tipo='URG').order_by('pk'))
        for codigo, usuario, proveedor, numero, lineas in ALBARANES:
            if codigo.startswith('URG'):
                proyecto = urgencias[0] if urgencias else None
            else:
                proyecto = Proyecto.objects.filter(nombre__startswith=codigo).first()
            autor = Usuario.objects.filter(username=usuario).first()
            if not proyecto or not autor:
                self.stdout.write(f'Se salta {numero}: falta el proyecto {codigo} o el usuario {usuario}')
                continue
            descripcion = f'{proveedor} · {numero}'
            # Si ya se ha ejecutado antes, no lo repite
            if Albaran.objects.filter(proyecto=proyecto, descripcion=descripcion).exists():
                continue
            albaran = Albaran(proyecto=proyecto, descripcion=descripcion, subido_por=autor)
            nombre = f'albaran_{numero.replace("/", "-")}.pdf'
            albaran.archivo.save(nombre, ContentFile(pdf_albaran(proveedor, numero, proyecto.nombre, lineas)), save=True)
            creados += 1
        self.stdout.write(self.style.SUCCESS(f'Albaranes de ejemplo creados: {creados}'))
