"""Prepara un único lote transaccional T-SQL sin rutas de archivo del servidor."""
import csv
from datetime import date,timedelta
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLES = {'electoral':'electoral.Resultado','capacitacion':'capacitacion.Cohorte','combustible':'combustible.Venta',
          'pronostico_siguiente':'combustible.Pronostico','cartera':'cartera.Corte','auditoria':'auditoria.Control',
          'incidencias':'auditoria.Incidencia'}
TEXT = {'entidad','distrito_demo','modalidad','estacion','producto','credito_id','segmento','fuente','regla','clave','fecha','mes','fecha_corte'}


def literal(key,value):
    if key in TEXT:
        return "N'" + value.replace("'","''") + "'"
    return str(Decimal(value))


def inserts(table,rows):
    cols = list(rows[0])
    for start in range(0,len(rows),250):
        values = [ '(' + ','.join(literal(k,r[k]) for k in cols) + ')' for r in rows[start:start+250]]
        yield 'INSERT INTO '+table+' ('+','.join(cols)+') VALUES\n'+',\n'.join(values)+';'


def run():
    dataset = {}
    for name in TABLES:
        with (ROOT/'data'/(name+'.csv')).open(encoding='utf-8') as stream:
            dataset[name] = list(csv.DictReader(stream))
    states = sorted({r['entidad'] for rows in dataset.values() for r in rows if 'entidad' in r})
    dates = sorted(date.fromisoformat(r[k]) for rows in dataset.values() for r in rows for k in ['fecha','fecha_corte','mes'] if k in r)
    calendar = [dict(fecha=(dates[0]+timedelta(days=i)).isoformat()) for i in range((dates[-1]-dates[0]).days+1)]
    lines = ['USE PortfolioBI;','GO','SET XACT_ABORT ON;','BEGIN TRY','BEGIN TRAN;',
             "DECLARE @bloqueo int; EXEC @bloqueo=sys.sp_getapplock @Resource='PortfolioBI.corte', @LockMode='Exclusive', @LockOwner='Transaction', @LockTimeout=15000;",
             "IF @bloqueo < 0 THROW 51000, 'No se pudo reservar la carga.', 1;"]
    for table in [*reversed(TABLES.values()),'dim.Fecha','dim.Entidad']:
        lines.append('DELETE FROM '+table+';')
    lines.extend(inserts('dim.Entidad',[dict(entidad=s) for s in states]))
    lines.extend(inserts('dim.Fecha',calendar))
    for name,table in TABLES.items():
        lines.extend(inserts(table,dataset[name]))
    lines += ['COMMIT;', 'END TRY', 'BEGIN CATCH','IF XACT_STATE()<>0 ROLLBACK;', 'THROW;', 'END CATCH;', 'GO']
    (ROOT/'sql/02_carga.sql').write_text('\n'.join(lines),encoding='utf-8-sig')


if __name__ == '__main__':
    run()
