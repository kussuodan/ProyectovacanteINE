"""Pruebas independientes del corte entregado. Ejecutar sin la opción -O."""
import csv
from collections import Counter
from datetime import date,timedelta
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(file):
    with file.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def total(items,k):
    return sum(D(r[k]) for r in items)


def run():
    data = {p.stem:rows(p) for p in (ROOT/'data').glob('*.csv')}
    for name,size in {'electoral':384,'capacitacion':704,'combustible':6228,'cartera':3500,
                      'auditoria':12,'incidencias':274,'pronostico_siguiente':252}.items():
        assert len(data[name])==size, name
    assert all(0<=int(r['acreditados'])<=int(r['asistentes'])<=int(r['convocados']) for r in data['capacitacion'])
    assert all(0<=int(r['votos_emitidos'])<=int(r['lista_nominal']) for r in data['electoral'])
    actual = {(date.fromisoformat(r['fecha']),r['estacion'],r['producto']):D(r['litros_reales'])
              for r in rows(next((ROOT/'fuentes').glob('02*.csv'))) if r['litros_reales']}
    for r in data['combustible']+data['pronostico_siguiente']:
        d=date.fromisoformat(r['fecha'])
        assert D(r['pronostico_7d'])==actual[(d-timedelta(days=7),r['estacion'],r['producto'])]
        if 'error_absoluto' in r:
            assert abs(D(r['litros_reales'])-D(r['pronostico_7d']))==D(r['error_absoluto'])
        else:
            assert (d,r['estacion'],r['producto']) not in actual
    assert total(data['pronostico_siguiente'],'pronostico_7d')==D('1098145.09')
    assert all(D(r['saldo_30'])==(D(r['saldo_pendiente']) if int(r['dias_mora'])>=30 else 0) for r in data['cartera'])
    issues=Counter((r['fuente'],r['regla']) for r in data['incidencias'])
    assert issues=={(r['fuente'],r['regla']):int(r['incidencias']) for r in data['auditoria']}
    for name,num,den,expected in [('electoral','votos_emitidos','lista_nominal','59.59'),
                                  ('capacitacion','acreditados','convocados','73.81'),
                                  ('combustible','error_absoluto','litros_reales','11.38'),
                                  ('cartera','saldo_30','saldo_pendiente','25.60'),
                                  ('auditoria','incidencias','evaluados','0.84')]:
        r=data[name]
        assert round(total(r,num)*100/total(r,den),2)==D(expected),name
    print('Verificados los conteos, cinco tasas, pronóstico, mora y conciliación de incidencias.')


if __name__=='__main__':
    run()
