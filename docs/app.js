'use strict';
const $ = id => document.getElementById(id);
const tables = Object.fromEntries(Object.entries(DATOS).map(([name,[fields,...values]]) =>
  [name,values.map(row=>Object.fromEntries(fields.map((f,i)=>[f,row[i]])))]));
const sum = (rows,key) => rows.reduce((total,row)=>total+row[key],0);
const number = (n,digits=0) => n.toLocaleString('es-MX',{minimumFractionDigits:digits,maximumFractionDigits:digits});
const percent = n => Number.isFinite(n) ? number(n*100,2)+' %' : 'Sin base';
const million = (n,unit) => number(n/1e6,2)+' M'+(unit?' '+unit:'');
const grouped = (rows,key) => {
  const groups = new Map();
  for(const r of rows){if(!groups.has(r[key]))groups.set(r[key],[]);groups.get(r[key]).push(r);}
  return [...groups];
};
const rate = (rows,a,b) => sum(rows,a)/sum(rows,b);
const cases = {
 electoral:{tab:'Electoral',context:'Análisis territorial',title:'Participación e instalación de casillas',
 question:'¿Cómo varía la participación entre entidades y elecciones?',filters:[['anio','Elección'],['entidad','Entidad']],
 group:'entidad',plot:'Participación por entidad',direction:1,a:'votos_emitidos',b:'lista_nominal',
 metrics:r=>[['Participación',percent(rate(r,'votos_emitidos','lista_nominal'))],['Votos emitidos',number(sum(r,'votos_emitidos'))],['Casillas instaladas',percent(rate(r,'casillas_instaladas','casillas_aprobadas'))]],
 read:(g)=>g[0][0]+' registra '+percent(g[0][1])+' de participación en el corte seleccionado. Conviene revisar sus distritos antes de priorizar trabajo de campo.',
 insight:'Dónde revisar la participación',method:'Se dividen los votos emitidos entre la lista nominal acumulada. Al seleccionar varios años, el denominador reúne registros de cada elección.'},
 capacitacion:{tab:'Capacitación',context:'Seguimiento institucional',title:'Cobertura de la capacitación',
 question:'¿En qué entidades y modalidades se pierde mayor cobertura entre la convocatoria y la acreditación?',filters:[['mes','Mes'],['modalidad','Modalidad'],['entidad','Entidad']],
 group:'entidad',plot:'Cobertura por entidad',direction:1,a:'acreditados',b:'convocados',
 metrics:r=>[['Cobertura final',percent(rate(r,'acreditados','convocados'))],['Asistencia',percent(rate(r,'asistentes','convocados'))],['Acreditaciones',number(sum(r,'acreditados'))]],
 read:(g,r)=>number(sum(r,'convocados')-sum(r,'asistentes'))+' convocatorias quedaron sin asistencia y '+number(sum(r,'asistentes')-sum(r,'acreditados'))+' asistencias quedaron sin acreditación. Esta separación orienta el seguimiento.',
 insight:'Las dos etapas de pérdida',method:'Cobertura = acreditados / convocados. Asistencia = asistentes / convocados. La unidad es una plaza de capacitación y una persona podría ocupar varias plazas.'},
 combustible:{tab:'Combustible',context:'Pronóstico de demanda',title:'Venta real frente al pronóstico base (mismo día, semana anterior)',
 question:'¿Dónde se acumula el error al usar el mismo día de la semana anterior para anticipar las ventas?',filters:[['periodo','Mes observado'],['estacion','Estación'],['producto','Producto']],
 group:'estacion',plot:'Error ponderado por estación',direction:-1,a:'error_absoluto',b:'litros_reales',
 metrics:r=>[['Error WAPE',percent(rate(r,'error_absoluto','litros_reales'))],['Venta observada',million(sum(r,'litros_reales'),'L')],['Error medio por fila',number(sum(r,'error_absoluto')/r.length,0)+' L']],
 read:(g,r)=>g[0][0]+' tiene el mayor error relativo del corte ('+percent(g[0][1])+'). La diferencia neta entre pronóstico y venta fue de '+number(sum(r,'pronostico_7d')-sum(r,'litros_reales'))+' L.',
 insight:'Qué estación revisar primero',method:'Para cada estación y producto se proyectan los litros observados siete días antes. WAPE = suma de errores absolutos / suma de litros reales. Se excluyen los días sin dato previo o sin venta observada. Es un modelo base para medir mejoras: metodologia/Baseline.md lo compara con otros dos métodos.'},
 cartera:{tab:'Cartera',context:'Riesgo crediticio',title:'Exposición del saldo a mora de 30 días',
 question:'¿Qué segmento concentra la mayor proporción de saldo con al menos 30 días de atraso?',filters:[['segmento','Segmento'],['entidad','Entidad']],
 group:'segmento',plot:'Saldo en mora por segmento',direction:-1,a:'saldo_30',b:'saldo_pendiente',
 metrics:r=>[['Saldo en mora ≥30 días',percent(rate(r,'saldo_30','saldo_pendiente'))],['Saldo expuesto',million(sum(r,'saldo_30'),'MXN')],['Créditos del corte',number(r.length)]],
 read:(g,r)=>g[0][0]+' presenta la mayor proporción de exposición del corte ('+percent(g[0][1])+'). Hay '+number(r.filter(x=>x.dias_mora>=30).length)+' créditos con al menos 30 días de atraso.',
 insight:'Prioridad para seguimiento',method:'Se suma el saldo pendiente completo de cada crédito con al menos 30 días de atraso y se divide entre el saldo pendiente total. Corte simulado del 30 de noviembre de 2026.'},
 auditoria:{tab:'Calidad de datos',context:'Auditoría de procesos',title:'Controles de calidad y trazabilidad',
 question:'¿Los controles detectan los defectos sembrados y cada hallazgo se puede rastrear hasta su fila de origen?',filters:[['fuente','Fuente'],['regla','Control']],
 group:'regla',plot:'Incidencias por regla',direction:-1,a:'incidencias',b:'evaluados',
 metrics:r=>[['Tasa de fallo',percent(rate(r,'incidencias','evaluados'))],['Incidencias',number(sum(r,'incidencias'))],['Pruebas fila-regla',number(sum(r,'evaluados'))]],
 read:(g)=>'El control «'+g[0][0]+'» reporta la mayor tasa ('+percent(g[0][1])+'). Los defectos se siembran a propósito: la tasa refleja la inyección y no la calidad de datos reales. El archivo incidencias.csv permite rastrear cada hallazgo hasta la fuente, la fila y la clave.',
 insight:'Qué controles reportan más',method:'Se ejecutan tres controles sobre copias con defectos sembrados. Cada combinación fila-regla cuenta como una prueba. Una misma fila puede generar varias incidencias.'}
};
const names={anio:'Elección',entidad:'Entidad',distrito_demo:'Distrito',lista_nominal:'Lista nominal',votos_emitidos:'Votos',casillas_aprobadas:'Casillas aprobadas',casillas_instaladas:'Instaladas',mes:'Mes',modalidad:'Modalidad',convocados:'Convocados',asistentes:'Asistentes',acreditados:'Acreditados',fecha:'Fecha',estacion:'Estación',producto:'Producto',litros_reales:'Venta (L)',pronostico_7d:'Pronóstico (L)',error_absoluto:'Error absoluto (L)',ingresos_mxn:'Ingreso (MXN)',credito_id:'Crédito',fecha_corte:'Corte',segmento:'Segmento',saldo_pendiente:'Saldo (MXN)',dias_mora:'Días de mora',saldo_30:'Saldo en mora (MXN)',fuente:'Fuente',regla:'Regla',evaluados:'Pruebas',incidencias:'Incidencias'};
const pretty = v=>({Microcredito:'Microcrédito',Diesel:'Diésel',electoral:'Electoral',capacitacion:'Capacitación',combustible:'Combustible',cartera:'Cartera'})[v] || String(v);
const node = (tag,txt,cls)=>{const el=document.createElement(tag);if(txt!==undefined)el.textContent=txt;if(cls)el.className=cls;return el;};
let active='electoral', filtered=[],page=0;
const value = (r,k)=>k==='periodo'?r.fecha.slice(0,7):String(r[k]);
function choose(id){
 active=id;page=0;const spec=cases[id];$('filters').replaceChildren();$('detail').open=false;
 for(const b of $('tabs').children)b.setAttribute('aria-pressed',String(b.dataset.id===id));
 for(const key of ['context','title','question','method','insight'])$(key).textContent=spec[key];
 for(const [key,label] of spec.filters){
  const lab=node('label',label),select=node('select');
  select.dataset.key=key;select.append(new Option('Todos',''));
  for(const v of [...new Set(tables[id].map(r=>value(r,key)))].sort((a,b)=>a.localeCompare(b,'es')))select.append(new Option(pretty(v),v));
  select.onchange=()=>{page=0;refresh()};lab.append(select);$('filters').append(lab);
 }
 const reset=node('button','Restablecer','reset');reset.onclick=()=>{for(const s of $('filters').querySelectorAll('select'))s.value='';page=0;refresh()};$('filters').append(reset);refresh();
}
function refresh(){
 const spec=cases[active];const selected=[...$('filters').querySelectorAll('select')].filter(s=>s.value);
 filtered=tables[active].filter(r=>selected.every(s=>value(r,s.dataset.key)===s.value));
 $('metrics').replaceChildren();$('bars').replaceChildren();$('extra').replaceChildren();
 const groups=grouped(filtered,spec.group).map(([k,r])=>[k,rate(r,spec.a,spec.b)]).sort((a,b)=>spec.direction*(a[1]-b[1])||String(a[0]).localeCompare(String(b[0]),'es'));
 $('plotTitle').textContent=spec.plot;
 $('plotNote').textContent=groups.length>8 ? (spec.direction>0?'Ocho tasas más bajas':'Ocho tasas más altas')+' del corte. Escala desde cero.' : 'Comparación dentro del corte. Escala desde cero.';
 if(filtered.length){
  for(const [k,v] of spec.metrics(filtered)){const box=node('div',undefined,'metric');box.append(node('span',k),node('strong',v));$('metrics').append(box);}
  $('readout').textContent=spec.read(groups,filtered)+(active==='auditoria'?'':' Base: '+number(filtered.length)+' registros. Con datos simulados, las diferencias pequeñas entre grupos reflejan el azar del generador.');
  const shown=groups.slice(0,8);const max=Math.max(.001,...shown.map(g=>g[1]));
  for(const [k,v] of shown){const row=node('div',undefined,'barrow'),rail=node('div',undefined,'rail'),fill=node('div',undefined,'fill');fill.style.width=(v/max*100)+'%';rail.append(fill);row.append(node('span',pretty(k)),rail,node('b',percent(v)));$('bars').append(row);}
 }else{$('readout').textContent='Cambia los filtros para consultar otra combinación.';$('metrics').append(node('p','Sin registros para esta selección.'));}
 if(active==='combustible'){
  const future=tables.futuro.filter(r=>selected.filter(s=>s.dataset.key!=='periodo').every(s=>value(r,s.dataset.key)===s.value));
  $('extra').append(node('h4','Siguiente semana · '+number(sum(future,'pronostico_7d'))+' L'),node('p','Del 28 de noviembre al 4 de diciembre de 2026. Proyección con los filtros de estación y producto. El mes observado solo afecta la evaluación histórica.','sub'));
 }
 drawRows();
}
function drawRows(){
 const box=$('rows');box.replaceChildren();if(!filtered.length)return;
 const keys=Object.keys(filtered[0]);const w=node('div',undefined,'tablewrap'),t=node('table'),head=t.createTHead().insertRow();
 for(const key of keys)head.append(node('th',names[key]||key));
 const body=t.createTBody();
 for(const r of filtered.slice(page*10,page*10+10)){const tr=body.insertRow();for(const k of keys)tr.insertCell().textContent=typeof r[k]==='number'&&k!=='anio'?r[k].toLocaleString('es-MX',{maximumFractionDigits:2}):pretty(r[k]);}
 w.append(t);box.append(w);const pager=node('div',undefined,'pager'),pages=Math.ceil(filtered.length/10);
 const prev=node('button','Anterior'),next=node('button','Siguiente');prev.disabled=page===0;next.disabled=page>=pages-1;
 prev.onclick=()=>{page--;drawRows()};next.onclick=()=>{page++;drawRows()};
 pager.append(prev,node('span','Página '+(page+1)+' de '+pages+' · '+number(filtered.length)+' registros'),next);box.append(pager);
}
for(const [id,s] of Object.entries(cases)){
 const b=node('button',s.tab);b.dataset.id=id;b.onclick=()=>{history.replaceState(null,'','#caso-'+id);choose(id);};$('tabs').append(b);
}
for(const [year,rows] of grouped(tables.electoral,'anio').sort((a,b)=>a[0]-b[0])){
 const v=rate(rows,'votos_emitidos','lista_nominal');const box=node('div',undefined,'colwrap'),bar=node('span');bar.style.height=v*119+'px';box.append(node('b',percent(v)),bar,node('small',String(year)));$('featurechart').append(box);
}
function route(){const id=location.hash.replace('#caso-','');if(Object.hasOwn(cases,id)){choose(id);$('proyectos').scrollIntoView();}else if(!$('filters').children.length){choose('electoral');}}
window.addEventListener('hashchange',route);route();
