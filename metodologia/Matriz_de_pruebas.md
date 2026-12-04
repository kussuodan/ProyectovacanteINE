# Matriz de comprobación · corte diciembre 2026

| Prueba | Procedimiento | Resultado esperado |
|---|---|---|
| Conteos de casos | Contar los registros de electoral, capacitación, combustible y cartera | 384, 704, 6,228 y 3,500 filas |
| Participación general | Dividir votos entre lista nominal, sin filtros | 59.59 % |
| Capacitación | Sumar acreditaciones y dividir entre convocatorias | 75,583 / 102,402 = 73.81 % |
| Retrospectiva | Buscar cada pronóstico en el histórico original usando la misma estación y producto y fecha menos siete días | Coincidencia para las 6,228 observaciones evaluables |
| WAPE | Sumar los errores absolutos a granularidad de estación, producto y día y dividir entre litros observados | 11.38 % |
| Proyección | Sumar los 252 pronósticos futuros. Buscar coincidencias de clave con ventas observadas | 1,098,145.09 L y cero coincidencias |
| Cartera | Recalcular saldo_30 crédito por crédito, sumar y dividir por saldo total | 14,671,199.40 MXN de 57,313,368.52 MXN = 25.60 % |
| Auditoría | Recontar los hallazgos por fuente y regla | 274 incidencias en 32,643 pruebas. Las 12 agrupaciones concilian |
| Repetición del ETL | Ejecutar preparar.py dos veces con las mismas fuentes y comparar hashes de los siete CSV | Sin cambios |
| Baselines | Ejecutar python/baseline.py y comparar con metodologia/Baseline.md | 11.37 %, 10.36 % y 9.49 % en las 5,724 observaciones comunes |
| Consultas SQL analíticas | Ejecutar las cinco consultas de sql/03_consultas.sql sobre los mismos datos (probadas en SQLite; el motor de SQL Server no se ejecutó) | 96, 32, 22, 9 y 32 filas. El acumulado de la última consulta termina en 100 % |
| Tableau | Abrir el TWBX, aplicar las cinco selecciones de GUIA.md y contrastar sus lecturas | Cinco indicadores con redondeo a un decimal |
| Power BI | Abrir el PBIP, actualizar y recorrer cinco páginas | Los porcentajes coinciden con powerbi/LEEME.md |
| SQL Server | Ejecutar los tres scripts y repetir la carga | Mismas claves y conteos. La última consulta de discrepancias devuelve cero filas |

Las comprobaciones de datos se ejecutan con python/verificar.py. El motor de SQL Server y las aplicaciones de escritorio Tableau y Power BI requieren la comprobación de apertura y ejecución en un equipo que las tenga instaladas.
