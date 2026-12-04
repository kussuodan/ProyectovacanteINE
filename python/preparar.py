"""Reconstruye los CSV y el corte web con la biblioteca estándar (Python 3.9+)."""
import csv
import json
import random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'


def read(name):
    path = next((ROOT / 'fuentes').glob(name + '*.csv'))
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def write(name, rows):
    with (DATA / (name + '.csv')).open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def electoral():
    rows = []
    for item in read('01'):
        r = {k: int(v) if k in ('anio','lista_nominal','votos_emitidos','casillas_aprobadas','casillas_instaladas') else v
             for k,v in item.items() if k != 'pais'}
        if not (0 <= r['votos_emitidos'] <= r['lista_nominal'] and 0 <= r['casillas_instaladas'] <= r['casillas_aprobadas']):
            raise ValueError(f"Conteo electoral inválido en {r['distrito_demo']}")
        rows.append(r)
    return rows


def capacitacion(states):
    rng = random.Random(804)
    rows = []
    for month in range(1,12):
        for i,state in enumerate(states):
            for mode in ['Presencial','En línea']:
                invited = rng.randint(70,220)
                attendance = round(invited * (0.74 + rng.random() * .17 + (i % 4)*.012))
                passed = round(attendance * (.79 + rng.random() * .13 + (mode == 'Presencial') * .045))
                rows.append(dict(mes=f'2026-{month:02d}-01', entidad=state, modalidad=mode,
                                 convocados=invited, asistentes=attendance, acreditados=passed))
    return rows


def combustible():
    raw = read('02')
    actual = {(date.fromisoformat(r['fecha']),r['estacion'],r['producto']):float(r['litros_reales'])
              for r in raw if r['litros_reales'] != ''}
    measured, future = [], []
    last = max(k[0] for k in actual)
    for r in raw:
        day = date.fromisoformat(r['fecha'])
        place = r['estacion'], r['producto']
        prediction = actual.get((day - timedelta(days=7), *place))
        if prediction is None:
            continue
        label = dict(fecha=r['fecha'], estacion=place[0], producto=place[1])
        if r['litros_reales'] != '':
            real = float(r['litros_reales'])
            measured.append(dict(**label, litros_reales=real, pronostico_7d=prediction,
                                 error_absoluto=round(abs(real-prediction),2), ingresos_mxn=float(r['ingresos_mxn'])))
        elif last < day <= last + timedelta(days=7):
            future.append(dict(**label, pronostico_7d=prediction))
    return measured, future


def cartera():
    rows = []
    for r in read('03'):
        balance, days = float(r['saldo_pendiente']), int(r['dias_mora'])
        if not 0 <= balance <= float(r['monto_original']) or days < 0:
            raise ValueError(f"Crédito inválido {r['credito_id']}")
        rows.append(dict(credito_id=r['credito_id'],fecha_corte=r['fecha_corte'],entidad=r['entidad'],
                         segmento=r['segmento'],saldo_pendiente=balance,dias_mora=days,
                         saldo_30=balance if days >= 30 else 0))
    return rows


def auditar(name, rows, key, field, metric):
    """Inyecta defectos reproducibles en una copia y verifica cada fila. Una fila puede fallar varias reglas."""
    staged = [r.copy() for r in rows]
    for i,r in enumerate(staged):
        if i % 89 == 4:
            r[field] = ''
        if i % 137 == 7:
            r[metric] = -1
    staged += [r.copy() for r in staged[::173]]
    rules = ['Clave repetida','Categoría vacía','Cantidad negativa']
    errors, detail, seen = Counter(), [], set()
    for i,r in enumerate(staged, start=1):
        k = tuple(r[f] for f in key)
        for bad,rule in zip([k in seen, not r[field], r[metric] < 0], rules):
            if bad:
                errors[rule] += 1
                detail.append(dict(fuente=name,fila=i,clave=' / '.join(map(str,k)),regla=rule))
        seen.add(k)
    return [dict(fuente=name, regla=s, evaluados=len(staged), incidencias=errors[s]) for s in rules], detail


def run():
    DATA.mkdir(exist_ok=True)
    cases = {'electoral': electoral()}
    cases['capacitacion'] = capacitacion(sorted({r['entidad'] for r in cases['electoral']}))
    cases['combustible'], next_week = combustible()
    cases['cartera'] = cartera()
    configs = {'electoral': (['anio','distrito_demo'],'entidad','votos_emitidos'),
               'capacitacion': (['mes','entidad','modalidad'],'modalidad','asistentes'),
               'combustible': (['fecha','estacion','producto'],'producto','litros_reales'),
               'cartera': (['fecha_corte','credito_id'],'segmento','saldo_pendiente')}
    audits, details = [], []
    for name,(keys,field,metric) in configs.items():
        rows = cases[name]
        if len({tuple(r[k] for k in keys) for r in rows}) != len(rows):
            raise ValueError(f'Clave duplicada en {name}')
        summary, detail = auditar(name, rows, keys, field, metric)
        audits.extend(summary)
        details.extend(detail)
    cases['auditoria'] = audits
    for name,rows in cases.items():
        write(name, rows)
    write('pronostico_siguiente', next_week)
    write('incidencias', details)
    web = ROOT / 'docs'
    web.mkdir(exist_ok=True)
    # Matrices compactas para que la web funcione también al abrir index.html con doble clic.
    compact = {k:[list(v[0]),*[list(r.values()) for r in v]] for k,v in {**cases,'futuro':next_week}.items()}
    (web/'datos.js').write_text('const DATOS='+json.dumps(compact,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    print({k:len(v) for k,v in cases.items()}, 'Pronósticos:',len(next_week), 'Hallazgos:',len(details))


if __name__ == '__main__':
    run()
