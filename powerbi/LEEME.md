# Portafolio en Power BI Desktop

Abre `Portafolio.pbip` en Power BI Desktop para Windows después de extraer todo el ZIP. Conserva juntas las carpetas `Portafolio.Report` y `Portafolio.SemanticModel`. Elige **Inicio > Actualizar** para cargar los datos simulados la primera vez. Las cinco consultas incluyen sus datos comprimidos. Puedes trabajar sin instalar SQL Server ni configurar rutas o credenciales de origen.

Cambia de caso con las pestañas inferiores. Cada página incluye un selector, dos indicadores, una gráfica y una tabla de detalle. Para observar un subconjunto, elige una opción en el selector. Para regresar al total, borra la selección.

## Comprobación rápida

Primera actualización con los CSV incluidos, sin filtros. Los porcentajes siguientes están redondeados a un decimal.

| Página | Indicador que debe aparecer | Lectura |
|---|---:|---|
| Participación electoral | 59.6 % | Votos emitidos entre personas en lista nominal, agregados a través de las jornadas incluidas. |
| Cobertura de capacitación | 73.8 % | Acreditaciones entre convocatorias. La unidad es una convocatoria y una persona puede aparecer en varias. |
| Pronóstico de demanda | 11.4 % | WAPE del pronóstico a siete días. Suma de errores absolutos dividida por la suma de litros observados en las fechas evaluables. |
| Exposición crediticia | 25.6 % | Fracción del saldo pendiente en créditos con 30 o más días de mora al último corte visible. |
| Calidad de datos | 0.8 % | Incidencias entre evaluaciones de regla. Una fila que recibe dos controles aporta dos evaluaciones. |

## Modificar los datos

1. Cierra el proyecto en Power BI Desktop.
2. Regenera los cinco CSV con el proceso ETL del portafolio.
3. Ejecuta `python powerbi/actualizar_datos.py` desde la carpeta principal del paquete. El script verifica las columnas y reemplaza los datos incrustados de las cinco consultas.
4. Abre el proyecto, pulsa **Inicio > Actualizar**, revisa los indicadores y guarda los cambios. Para entregar una copia con los datos ya importados, usa **Guardar como** y elige el formato PBIX.

El modelo contiene cinco tablas independientes y veinte medidas DAX. Cada página calcula sus métricas dentro de su propio caso. Para ver la fórmula de un indicador, selecciónalo en el panel Datos. Las consultas M y medidas también pueden inspeccionarse en `Portafolio.SemanticModel/model.bim`.

Los archivos se generan por código y se validaron de forma estructural: los 43 archivos JSON son válidos, las veinte medidas existen y cada visual referencia medidas y columnas del modelo, y los datos incrustados coinciden byte por byte con los CSV. El renderizado en Power BI Desktop se confirma con la tabla de comprobación rápida.

El ZIP descargable conserva las carpetas `powerbi/` y `data/` juntas: `actualizar_datos.py` busca los CSV en `../data`.

Documentación de formato: [proyectos de informe](https://learn.microsoft.com/power-bi/developer/projects/projects-report) y [modelos semánticos](https://learn.microsoft.com/power-bi/developer/projects/projects-dataset).
