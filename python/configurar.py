"""Completa los datos de contacto y los enlaces del portafolio. Ejecutar una vez antes de publicar.

Uso:
    python python/configurar.py --usuario MI_USUARIO --repo MI_REPO --correo yo@correo.com --linkedin https://www.linkedin.com/in/mi-perfil
    python python/configurar.py --comprobar        # lista marcadores {{...}} pendientes

Requiere `pip install pypdf` para actualizar los enlaces del PDF.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVOS = ['README.md', 'docs/index.html']
MARCADOR = re.compile(r'\{\{[A-Z_]+\}\}')


def pendientes():
    hallados = []
    for nombre in ARCHIVOS:
        for n, linea in enumerate((ROOT / nombre).read_text(encoding='utf-8').splitlines(), 1):
            if MARCADOR.search(linea):
                hallados.append(f'{nombre}:{n}')
    return hallados


def actualizar_pdf(base):
    try:
        from pypdf import PdfReader, PdfWriter
        from pypdf.generic import NameObject, TextStringObject
    except ImportError:
        sys.exit('Falta pypdf. Instala con: pip install pypdf')
    ruta = ROOT / 'docs' / 'descargas' / 'Resumen_ejecutivo_Daniel_Flores.pdf'
    escritor = PdfWriter(clone_from=str(ruta))
    cambios = 0
    for pagina in escritor.pages:
        for ref in pagina.get('/Annots', []):
            anotacion = ref.get_object()
            accion = anotacion.get('/A')
            if accion is not None and '/URI' in accion.get_object():
                uri = str(accion.get_object()['/URI'])
                fragmento = uri[uri.index('#'):] if '#' in uri else ''
                accion.get_object()[NameObject('/URI')] = TextStringObject(base + fragmento)
                cambios += 1
    with ruta.open('wb') as f:
        escritor.write(f)
    print(f'PDF: {cambios} enlaces apuntan a {base}')


def run():
    ap = argparse.ArgumentParser()
    ap.add_argument('--usuario'); ap.add_argument('--repo'); ap.add_argument('--correo'); ap.add_argument('--linkedin')
    ap.add_argument('--comprobar', action='store_true')
    a = ap.parse_args()
    if a.comprobar:
        faltan = pendientes()
        print('\n'.join(faltan) if faltan else 'Sin marcadores pendientes.')
        sys.exit(1 if faltan else 0)
    if not all([a.usuario, a.repo, a.correo, a.linkedin]):
        sys.exit('Indica --usuario, --repo, --correo y --linkedin (o usa --comprobar).')
    if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', a.correo) or not a.linkedin.startswith('https://'):
        sys.exit('Revisa el formato del correo y que el enlace de LinkedIn empiece con https://')
    valores = {'{{GITHUB_USUARIO}}': a.usuario, '{{REPO}}': a.repo, '{{CORREO}}': a.correo, '{{LINKEDIN}}': a.linkedin}
    for nombre in ARCHIVOS:
        ruta = ROOT / nombre
        texto = ruta.read_text(encoding='utf-8')
        for marcador, valor in valores.items():
            texto = texto.replace(marcador, valor)
        ruta.write_text(texto, encoding='utf-8', newline='\n')
    actualizar_pdf(f'https://{a.usuario}.github.io/{a.repo}/')
    import empaquetar
    empaquetar.run()
    resto = pendientes()
    print('Marcadores pendientes:', resto or 'ninguno')


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    run()
