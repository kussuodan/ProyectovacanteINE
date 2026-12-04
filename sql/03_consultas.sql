USE PortfolioBI;
GO
SELECT * FROM electoral.vParticipacion ORDER BY anio DESC, participacion;
SELECT * FROM capacitacion.vCobertura ORDER BY mes,modalidad;
SELECT TOP (10) * FROM combustible.vPrecision ORDER BY wape DESC;
EXEC combustible.usp_PlanSemanal @desde='20261128', @estacion='E01';
SELECT * FROM cartera.vExposicion ORDER BY tasa_mora DESC;
SELECT * FROM auditoria.vCalidad ORDER BY tasa_fallo DESC;
-- ===== Consultas analíticas con CTE y funciones de ventana =====
-- 1) Cambio de participación respecto de la elección anterior (LAG).
WITH p AS (
  SELECT anio, entidad, 1.0*SUM(votos_emitidos)/NULLIF(SUM(lista_nominal),0) AS participacion
  FROM electoral.Resultado GROUP BY anio, entidad)
SELECT anio, entidad, participacion,
       participacion - LAG(participacion) OVER (PARTITION BY entidad ORDER BY anio) AS cambio_vs_anterior
FROM p ORDER BY entidad, anio;

-- 2) Posición de cada entidad por participación en 2024 (RANK).
WITH p AS (
  SELECT entidad, 1.0*SUM(votos_emitidos)/NULLIF(SUM(lista_nominal),0) AS participacion
  FROM electoral.Resultado WHERE anio = 2024 GROUP BY entidad)
SELECT RANK() OVER (ORDER BY participacion DESC) AS lugar, entidad, participacion
FROM p ORDER BY lugar, entidad;

-- 3) Cobertura mensual y acumulada de capacitación por modalidad (suma acumulada).
WITH m AS (
  SELECT mes, modalidad, SUM(convocados) AS conv, SUM(acreditados) AS acre
  FROM capacitacion.Cohorte GROUP BY mes, modalidad)
SELECT mes, modalidad, 1.0*acre/NULLIF(conv,0) AS cobertura_mes,
       1.0*SUM(acre) OVER (PARTITION BY modalidad ORDER BY mes ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
       / NULLIF(SUM(conv) OVER (PARTITION BY modalidad ORDER BY mes ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW),0) AS cobertura_acumulada
FROM m ORDER BY modalidad, mes;

-- 4) Las tres estaciones con mayor WAPE en cada producto (ROW_NUMBER).
WITH w AS (
  SELECT producto, estacion, SUM(error_absoluto)/NULLIF(SUM(litros_reales),0) AS wape
  FROM combustible.Venta GROUP BY producto, estacion),
r AS (
  SELECT producto, estacion, wape, ROW_NUMBER() OVER (PARTITION BY producto ORDER BY wape DESC, estacion) AS puesto FROM w)
SELECT producto, puesto, estacion, wape FROM r WHERE puesto <= 3 ORDER BY producto, puesto;

-- 5) Concentración del saldo en mora por entidad y porcentaje acumulado (Pareto).
WITH e AS (
  SELECT entidad, SUM(saldo_30) AS mora FROM cartera.Corte GROUP BY entidad)
SELECT entidad, mora,
       1.0*mora/SUM(mora) OVER () AS pct_total,
       1.0*SUM(mora) OVER (ORDER BY mora DESC, entidad ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)/SUM(mora) OVER () AS pct_acumulado
FROM e ORDER BY mora DESC, entidad;

-- Resultado esperado: cero discrepancias entre el control y los hallazgos trazables.
SELECT c.fuente,c.regla FROM auditoria.Control c LEFT JOIN auditoria.Incidencia i
 ON i.fuente=c.fuente AND i.regla=c.regla GROUP BY c.fuente,c.regla,c.incidencias HAVING COUNT(i.fila)<>c.incidencias;
