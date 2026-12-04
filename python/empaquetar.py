"""Regenera las copias descargables de docs/descargas a partir del repositorio.

Los ZIP usan marcas de tiempo fijas para que el resultado sea reproducible. Python 3.9+.
"""
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESTINO = ROOT / 'docs' / 'descargas'
FECHA = (2026, 12, 4, 0, 0, 0)
OMITIR = {'configurar.py', 'empaquetar.py'}


def archivos(carpeta, patron='*'):
    return sorted(p for p in (ROOT / carpeta).rglob(patron)
                  if p.is_file() and '__pycache__' not in p.parts and p.name not in OMITIR
                  and not p.name.endswith('.tmp') and '.pbi' not in p.parts)


def comprimir(nombre, lista):
    with zipfile.ZipFile(DESTINO / nombre, 'w', zipfile.ZIP_DEFLATED) as z:
        for ruta in lista:
            info = zipfile.ZipInfo(ruta.relative_to(ROOT).as_posix(), FECHA)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, ruta.read_bytes())


def run():
    DESTINO.mkdir(parents=True, exist_ok=True)
    codigo = [ROOT / 'LICENSE', ROOT / 'README.md']
    for carpeta in ('data', 'fuentes', 'metodologia', 'python', 'sql'):
        codigo += archivos(carpeta)
    comprimir('Fuentes_y_codigo.zip', codigo)
    # El script actualizar_datos.py busca los CSV en ../data, por eso el ZIP conserva ambas carpetas.
    comprimir('Proyecto_Power_BI.zip', archivos('powerbi') + archivos('data', '*.csv'))
    shutil.copyfile(ROOT / 'tableau' / 'Portafolio_Daniel_Flores.twbx', DESTINO / 'Portafolio_Tableau.twbx')
    print('Descargas actualizadas en', DESTINO)


if __name__ == '__main__':
    run()
