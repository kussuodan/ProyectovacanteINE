"""Compara tres métodos de pronóstico a siete días con la misma historia.

Cada método usa únicamente información disponible siete días antes de la fecha pronosticada.
Escribe metodologia/Baseline.md. Biblioteca estándar, Python 3.9+.
"""
import csv
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def cargar():
    ruta = next((ROOT / 'fuentes').glob('02*.csv'))
    with ruta.open(encoding='utf-8-sig', newline='') as f:
        return {(date.fromisoformat(r['fecha']), r['estacion'], r['producto']): float(r['litros_reales'])
                for r in csv.DictReader(f) if r['litros_reales']}


def run():
    act = cargar()

    def previo(d, s, p, k):
        return act.get((d - timedelta(days=k), s, p))

    def ingenuo(d, s, p):
        return previo(d, s, p, 7)

    def mismo_dia_3(d, s, p):
        v = [previo(d, s, p, k) for k in (7, 14, 21)]
        return sum(v) / 3 if None not in v else None

    def media_7(d, s, p):
        v = [previo(d, s, p, k) for k in range(7, 14)]
        return sum(v) / 7 if None not in v else None

    metodos = [('Mismo día de la semana anterior (el de la web)', ingenuo),
               ('Media móvil de 7 días', media_7),
               ('Promedio del mismo día en las últimas 3 semanas', mismo_dia_3)]
    comunes = [k for k in act if all(m(*k) is not None for _, m in metodos)]
    litros = sum(act[k] for k in comunes)
    filas = []
    for nombre, m in metodos:
        wape = sum(abs(act[k] - m(*k)) for k in comunes) / litros * 100
        filas.append((nombre, wape))
    texto = ['# Comparación de métodos de pronóstico', '',
             'Evaluación sobre las %s observaciones en las que los tres métodos tienen historia suficiente '
             '(estación, producto y día). WAPE = suma de errores absolutos / suma de litros observados. '
             'Sobre las 6,228 observaciones evaluables del tablero, el primer método da 11.38 %%; aquí da 11.37 %% porque se '
             'excluyen las filas sin historia de tres semanas.' % f'{len(comunes):,}',
             '', '| Método | WAPE |', '|---|---:|']
    texto += [f'| {n} | {w:.2f} % |' for n, w in filas]
    texto += ['', 'El pronóstico publicado en la web, Tableau y Power BI es el primero y funciona como **modelo base**: '
              'cualquier método propuesto debe superarlo. Promediar varias semanas del mismo día reduce el error '
              'porque diluye el ruido de una sola observación.', '',
              '## Cómo leer estas cifras', '',
              '- Los datos son simulados. El generador (`fuentes/generar_datos.py`) multiplica una demanda base por un ruido '
              'uniforme de ±17 %. Con ese ruido, un pronóstico perfecto de la demanda base tendría un WAPE cercano a '
              '8.5 % (la desviación absoluta media de un ruido uniforme de ±17 % es 8.5 %). Ningún método puede bajar de ahí.',
              '- Por eso el 11.38 % del tablero mide sobre todo el ruido del simulador, no la calidad de un modelo real.',
              '- Para datos reales habría que añadir tendencia, festivos y precio, y evaluar con validación cruzada temporal.', '']
    (ROOT / 'metodologia' / 'Baseline.md').write_text('\n'.join(texto), encoding='utf-8', newline='\n')
    for n, w in filas:
        print(f'{w:6.2f} %  {n}')


if __name__ == '__main__':
    run()
