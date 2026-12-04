# Diccionario analítico

Los CSV usan UTF-8, coma como separador, fechas ISO y punto decimal. Los importes están en pesos mexicanos. Los volúmenes están en litros.

| Tabla y frecuencia | Clave y categorías | Medidas y significado |
|---|---|---|
| electoral · un distrito por elección | anio, distrito_demo. La entidad agrupa cuatro distritos sintéticos. | lista_nominal, votos_emitidos, casillas_aprobadas y casillas_instaladas son conteos por distrito. |
| capacitacion · cohorte mensual | mes, entidad, modalidad. mes representa el primer día del mes. | convocados = plazas convocadas, asistentes = asistencias registradas, acreditados = acreditaciones. La semilla 804 fija el escenario. |
| combustible · venta diaria evaluable | fecha, estacion, producto. Hay 12 estaciones y tres productos. | litros_reales = ventas observadas, pronostico_7d = venta registrada siete días antes para la misma serie, error_absoluto = valor absoluto de la diferencia, ingresos_mxn = ingreso reportado en la fuente. |
| pronostico_siguiente · día futuro | fecha, estacion, producto | pronostico_7d contiene únicamente la demanda prevista. Se reservan 7 fechas posteriores a la última observación. |
| cartera · crédito en un corte | fecha_corte, credito_id. entidad y segmento permiten explorar la cartera. | saldo_pendiente = saldo total del crédito, dias_mora = días de atraso al corte, saldo_30 = saldo pendiente si el atraso es de al menos 30 días y cero en caso contrario. |
| auditoria · fuente y control | fuente, regla | evaluados = filas en la copia de prueba para la regla, incidencias = número de filas que fallaron. |
| incidencias · hallazgo | fuente, fila, regla. clave es el identificador de negocio observado en la copia. | fila cuenta desde 1 sin encabezado. Clave repetida registra únicamente apariciones posteriores a la primera. |

## Decisiones de modelado

- Las tres fuentes originales se preservan. El combustible incluye una columna de pronóstico del generador. El análisis calcula una predicción independiente a partir de la historia disponible y usa esa predicción en todas las métricas.
- Capacitación simula tasas distintas por modalidad. La diferencia observada describe el diseño del ejemplo. Los registros agregados no permiten deduplicar participantes ni inferir causalidad.
- El saldo en mora es exposición contable al corte. El indicador no estima una probabilidad de impago ni una pérdida esperada.
- Auditoría prueba tres controles en copias con defectos intencionales. Los resultados detallan fallos de validación, sin alterar las fuentes de los demás tableros.
