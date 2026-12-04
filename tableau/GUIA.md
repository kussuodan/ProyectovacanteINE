# Explorar el libro en Tableau

Abre **Portafolio_Daniel_Flores.twbx** con Tableau Desktop Public Edition o Tableau Desktop Professional. Los cinco tableros se abren desde las pestañas inferiores. Cada uno incluye un selector en la esquina superior derecha y permite consultar las marcas al pasar el cursor. Las fuentes CSV están dentro del libro.

## Comprobar los resultados

Prueba primero el indicador global. Después elige el valor indicado en el selector y vuelve a seleccionar «Todos» para restaurar la vista. Los porcentajes se recalculan como cocientes de sumas.

| Tablero | Indicador principal | Todos | Selección de prueba | Con selección |
|---|---|---:|---|---:|
| Inteligencia electoral | Votos emitidos / lista nominal | 59.6 % | Ciudad de México | 60.6 % |
| Capacitación institucional | Acreditados / convocados | 73.8 % | Ciudad de México | 73.9 % |
| Demanda de combustible | Suma del error absoluto / litros observados | 11.4 % | E01 | 11.2 % |
| Riesgo de cartera | Saldo con mora de al menos 30 días / saldo pendiente | 25.6 % | Oaxaca | 18.3 % |
| Calidad de datos | Pruebas con incidencia / pruebas ejecutadas | 0.8 % | electoral | 0.9 % |

En combustible, la serie inferior corresponde a los siete días posteriores al último dato observado. El total previsto de las estaciones y productos es **1,098,145.09 L**. El WAPE sólo usa filas con dato observado y pronóstico retrospectivo.

## Publicar desde tu cuenta

1. Abre el libro y comprueba los filtros con la tabla anterior.
2. En Tableau Desktop Public Edition o Professional, usa **Servidor → Tableau Public → Guardar en Tableau Public**. Si Tableau solicita generar un extracto, acepta la creación para las cinco fuentes incluidas.
3. Inicia sesión en tu perfil de Tableau Public y asigna un título que identifique a Daniel y los datos simulados.
4. En la vista publicada, usa **Compartir** y copia el vínculo. Ábrelo en una ventana privada y recorre las pestañas antes de añadirlo a tu candidatura.

La publicación crea los extractos en Tableau Public. Para actualizar cifras, vuelve a ejecutar el proceso de datos del paquete y, desde la raíz del proyecto, ejecuta `python tableau/reconstruir.py`. Abre el libro regenerado y publica la nueva versión desde tu cuenta.

Se comprobaron el XML, las referencias de las hojas, los filtros y los archivos empaquetados, y las cinco lecturas de la tabla se recalcularon desde los CSV (60.6 %, 73.9 %, 11.2 %, 18.3 % y 0.9 %). El renderizado en Tableau Desktop se confirma con esa misma tabla.

[Ayuda de Tableau para publicar un libro](https://help.tableau.com/current/pro/desktop/es-es/publish_workbooks_tableaupublic.htm) · [Libros empaquetados](https://help.tableau.com/current/pro/desktop/es-es/save_savework_packagedworkbooks.htm)
