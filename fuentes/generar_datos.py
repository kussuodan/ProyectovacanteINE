import csv, random, datetime as dt, math
from pathlib import Path
r=random.Random(2026); p=Path(__file__).parent

def save(name, rows):
    with (p/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerows(rows)

states=['Aguascalientes','Baja California','Baja California Sur','Campeche','Chiapas','Chihuahua','Ciudad de México','Coahuila','Colima','Durango','Estado de México','Guanajuato','Guerrero','Hidalgo','Jalisco','Michoacán','Morelos','Nayarit','Nuevo León','Oaxaca','Puebla','Querétaro','Quintana Roo','San Luis Potosí','Sinaloa','Sonora','Tabasco','Tamaulipas','Tlaxcala','Veracruz','Yucatán','Zacatecas']
a=[['anio','pais','entidad','distrito_demo','lista_nominal','votos_emitidos','casillas_aprobadas','casillas_instaladas']]
for year in [2018,2021,2024]:
 for i,s in enumerate(states):
  for d in range(1,5):
   n=r.randint(65000,180000); c=math.ceil(n/750); v=round(n*r.uniform(.43,.76)); a.append([year,'México',s,f'{i+1:02d}-{d:02d}',n,v,c,c-r.randint(0,2)])
save('01_electoral_simulado.csv',a)
b=[['fecha','estacion','producto','litros_reales','litros_pronosticados','precio_mxn','ingresos_mxn']]
for day in range(187):
 date=dt.date(2026,6,1)+dt.timedelta(days=day)
 for st in range(1,13):
  for prod,base,price in [('Regular',8500,23.5),('Premium',2600,25.9),('Diesel',1800,25.4)]:
   pred=round(base*(.8+st/30)*(1+.10*math.sin(day*2*math.pi/7)),2); real=round(pred*r.uniform(.83,1.17),2) if day<180 else ''; pr=round(price+r.uniform(-.4,.4),2); b.append([date,f'E{st:02d}',prod,real,pred,pr,round(real*pr,2) if real!='' else ''])
save('02_combustible_simulado.csv',b)
c=[['credito_id','fecha_corte','entidad','segmento','monto_original','saldo_pendiente','pago_periodo','dias_mora','estatus']]
for i in range(1,3501):
 monto=r.randint(5,120)*500; saldo=round(monto*r.uniform(.05,1),2); mora=r.choices([0,15,45,75,105],[60,14,12,8,6])[0]; pago=round(min(saldo,monto*r.uniform(0,.12)),2) if mora<30 else 0; c.append([f'C{i:05d}','2026-11-30',r.choice(states),r.choice(['Personal','Microcredito','Consumo']),monto,saldo,pago,mora,'Vencido' if mora>=30 else 'Vigente'])
save('03_cartera_simulada.csv',c)
