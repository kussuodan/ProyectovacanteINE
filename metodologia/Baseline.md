# Comparación de métodos de pronóstico

Evaluación sobre las 5,724 observaciones en las que los tres métodos tienen historia suficiente (estación, producto y día). WAPE = suma de errores absolutos / suma de litros observados. Sobre las 6,228 observaciones evaluables del tablero, el primer método da 11.38 %; aquí da 11.37 % porque se excluyen las filas sin historia de tres semanas.

| Método | WAPE |
|---|---:|
| Mismo día de la semana anterior (el de la web) | 11.37 % |
| Media móvil de 7 días | 10.36 % |
| Promedio del mismo día en las últimas 3 semanas | 9.49 % |

El pronóstico publicado en la web, Tableau y Power BI es el primero y funciona como **modelo base**: cualquier método propuesto debe superarlo. Promediar varias semanas del mismo día reduce el error porque diluye el ruido de una sola observación.

## Cómo leer estas cifras

- Los datos son simulados. El generador (`fuentes/generar_datos.py`) multiplica una demanda base por un ruido uniforme de ±17 %. Con ese ruido, un pronóstico perfecto de la demanda base tendría un WAPE cercano a 8.5 % (la desviación absoluta media de un ruido uniforme de ±17 % es 8.5 %). Ningún método puede bajar de ahí.
- Por eso el 11.38 % del tablero mide sobre todo el ruido del simulador, no la calidad de un modelo real.
- Para datos reales habría que añadir tendencia, festivos y precio, y evaluar con validación cruzada temporal.
