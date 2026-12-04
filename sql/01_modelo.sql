-- Ejecutar en SSMS o sqlcmd. SQL Server 2016 SP1 o posterior.
USE master;
GO
IF DB_ID(N'PortfolioBI') IS NULL CREATE DATABASE PortfolioBI;
GO
USE PortfolioBI;
GO
IF SCHEMA_ID('dim') IS NULL EXEC('CREATE SCHEMA dim');
IF SCHEMA_ID('electoral') IS NULL EXEC('CREATE SCHEMA electoral');
IF SCHEMA_ID('capacitacion') IS NULL EXEC('CREATE SCHEMA capacitacion');
IF SCHEMA_ID('combustible') IS NULL EXEC('CREATE SCHEMA combustible');
IF SCHEMA_ID('cartera') IS NULL EXEC('CREATE SCHEMA cartera');
IF SCHEMA_ID('auditoria') IS NULL EXEC('CREATE SCHEMA auditoria');
GO
IF OBJECT_ID('dim.Entidad') IS NULL CREATE TABLE dim.Entidad(entidad nvarchar(80) PRIMARY KEY);
IF OBJECT_ID('dim.Fecha') IS NULL CREATE TABLE dim.Fecha(fecha date PRIMARY KEY, anio AS YEAR(fecha), mes AS MONTH(fecha));
IF OBJECT_ID('electoral.Resultado') IS NULL CREATE TABLE electoral.Resultado(
 anio smallint NOT NULL, entidad nvarchar(80) NOT NULL REFERENCES dim.Entidad, distrito_demo varchar(10) NOT NULL,
 lista_nominal int NOT NULL CHECK(lista_nominal>0), votos_emitidos int NOT NULL CHECK(votos_emitidos>=0),
 casillas_aprobadas int NOT NULL, casillas_instaladas int NOT NULL,
 PRIMARY KEY(anio,distrito_demo), CHECK(votos_emitidos<=lista_nominal), CHECK(casillas_instaladas BETWEEN 0 AND casillas_aprobadas));
IF OBJECT_ID('capacitacion.Cohorte') IS NULL CREATE TABLE capacitacion.Cohorte(
 mes date NOT NULL REFERENCES dim.Fecha, entidad nvarchar(80) NOT NULL REFERENCES dim.Entidad, modalidad nvarchar(40) NOT NULL,
 convocados int NOT NULL, asistentes int NOT NULL, acreditados int NOT NULL,
 PRIMARY KEY(mes,entidad,modalidad), CHECK(acreditados BETWEEN 0 AND asistentes AND asistentes<=convocados));
IF OBJECT_ID('combustible.Venta') IS NULL CREATE TABLE combustible.Venta(
 fecha date NOT NULL REFERENCES dim.Fecha, estacion varchar(10) NOT NULL, producto nvarchar(30) NOT NULL,
 litros_reales decimal(16,2) NOT NULL CHECK(litros_reales>=0), pronostico_7d decimal(16,2) NOT NULL,
 error_absoluto decimal(16,2) NOT NULL, ingresos_mxn decimal(18,2) NOT NULL,
 PRIMARY KEY(fecha,estacion,producto), CHECK(error_absoluto=ABS(litros_reales-pronostico_7d)));
IF OBJECT_ID('combustible.Pronostico') IS NULL CREATE TABLE combustible.Pronostico(
 fecha date NOT NULL REFERENCES dim.Fecha, estacion varchar(10) NOT NULL, producto nvarchar(30) NOT NULL,
 pronostico_7d decimal(16,2) NOT NULL, PRIMARY KEY(fecha,estacion,producto));
IF OBJECT_ID('cartera.Corte') IS NULL CREATE TABLE cartera.Corte(
 credito_id varchar(20) NOT NULL, fecha_corte date NOT NULL REFERENCES dim.Fecha, entidad nvarchar(80) NOT NULL REFERENCES dim.Entidad,
 segmento nvarchar(40) NOT NULL, saldo_pendiente decimal(18,2) NOT NULL, dias_mora int NOT NULL,
 saldo_30 decimal(18,2) NOT NULL, PRIMARY KEY(fecha_corte,credito_id),
 CHECK(saldo_30=CASE WHEN dias_mora>=30 THEN saldo_pendiente ELSE 0 END));
IF OBJECT_ID('auditoria.Control') IS NULL CREATE TABLE auditoria.Control(
 fuente nvarchar(40) NOT NULL, regla nvarchar(60) NOT NULL, evaluados int NOT NULL, incidencias int NOT NULL,
 PRIMARY KEY(fuente,regla), CHECK(incidencias BETWEEN 0 AND evaluados));
IF OBJECT_ID('auditoria.Incidencia') IS NULL CREATE TABLE auditoria.Incidencia(
 fuente nvarchar(40) NOT NULL, fila int NOT NULL, clave nvarchar(160) NOT NULL, regla nvarchar(60) NOT NULL,
 PRIMARY KEY(fuente,fila,regla), FOREIGN KEY(fuente,regla) REFERENCES auditoria.Control(fuente,regla));
GO
CREATE OR ALTER VIEW electoral.vParticipacion AS
SELECT anio,entidad,SUM(votos_emitidos) AS votos,SUM(lista_nominal) AS lista,
 1.0*SUM(votos_emitidos)/NULLIF(SUM(lista_nominal),0) AS participacion
FROM electoral.Resultado GROUP BY anio,entidad;
GO
CREATE OR ALTER VIEW capacitacion.vCobertura AS
SELECT mes,modalidad,SUM(convocados) AS convocados, SUM(acreditados) AS acreditados,
 1.0*SUM(acreditados)/NULLIF(SUM(convocados),0) AS cobertura FROM capacitacion.Cohorte GROUP BY mes,modalidad;
GO
CREATE OR ALTER VIEW combustible.vPrecision AS
SELECT estacion,producto,SUM(litros_reales) AS litros,SUM(error_absoluto)/NULLIF(SUM(litros_reales),0) AS wape
FROM combustible.Venta GROUP BY estacion,producto;
GO
CREATE OR ALTER VIEW cartera.vExposicion AS
SELECT fecha_corte,segmento,SUM(saldo_pendiente) AS saldo,SUM(saldo_30) AS saldo_mora,
 SUM(saldo_30)/NULLIF(SUM(saldo_pendiente),0) AS tasa_mora FROM cartera.Corte GROUP BY fecha_corte,segmento;
GO
CREATE OR ALTER VIEW auditoria.vCalidad AS
SELECT fuente,regla,evaluados,incidencias,1.0*incidencias/NULLIF(evaluados,0) AS tasa_fallo FROM auditoria.Control;
GO
CREATE OR ALTER PROCEDURE combustible.usp_PlanSemanal @desde date, @estacion varchar(10)=NULL AS
BEGIN
 SET NOCOUNT ON;
 SELECT estacion,producto,SUM(pronostico_7d) AS litros_previstos,COUNT(*) AS dias_con_pronostico
 FROM combustible.Pronostico WHERE fecha>=@desde AND fecha<DATEADD(day,7,@desde) AND (@estacion IS NULL OR estacion=@estacion)
 GROUP BY estacion,producto ORDER BY estacion,producto;
END;
GO
