# Flujo de cargas con tres herramientas

Corresponde a la parte II del libro, Modelar y simular la red.

Esta carpeta resuelve el mismo flujo de potencia AC sobre la red de
cinco nudos con tres herramientas distintas y compara los resultados.
La finalidad pedagógica es triple. Mostrar que el mismo problema
admite tres puntos de vista metodológicos. Cuantificar las diferencias
que introduce cada uno. Y ejercitar el flujo completo de instalación
y uso de cada herramienta sobre un caso pequeño.

## Orden de ejecución

```bash
# Desde la raíz del repositorio
python3 parte1_simulacion/01_pandapower_powerflow.py
python3 parte1_simulacion/02_opendss_powerflow.py
# En MATLAB, prompt:
% run('parte1_simulacion/03_matpower_powerflow.m')
python3 parte1_simulacion/04_comparativa.py
```

Los tres primeros generan archivos CSV en `../figs/`. El cuarto los
fusiona y produce la tabla y el gráfico de comparativa.

## Qué esperar

Bajo el escenario nominal de mediodía soleado de verano, los tres
métodos coinciden en que la tensión del nudo 3, donde está la planta
grande, sube hasta 1,060 pu, por encima del límite de 1,05 pu. Las diferencias entre
herramientas son del orden de uno por mil en valores de tensión, lo
que ilustra que las tres son adecuadas para análisis estáticos en una
red radial sencilla. Las diferencias se amplían en redes más grandes
y especialmente desbalanceadas, donde OpenDSS conserva su precisión
trifásica completa frente al equivalente monofásico de MATPOWER.

## Comentario sobre cada herramienta

**pandapower** es la opción más natural para Python puro. La curva de
aprendizaje es la más suave y la integración con Pandas y Matplotlib es
inmediata. El precio es que internamente trabaja en equivalente
monofásico balanceado, lo que limita su uso en estudios de calidad de
suministro y armónicos.

**OpenDSS-Python** mantiene el motor original de EPRI con la potencia
del análisis cuasiestático trifásico desbalanceado, a costa de una API
basada en cadenas de comandos DSS que resulta menos pythonica. Es la
herramienta de referencia cuando importa el detalle eléctrico real.

**MATPOWER** es el estándar académico para sistemas de transmisión y
para flujo de potencia óptimo. En este ejemplo de baja tensión está
fuera de su nicho natural y se incluye con propósito comparativo. Su
fortaleza aparece en la optimización, carpeta `parte2_optimizacion`.

## Adaptación al lector

Dos cambios en `data/network_5bus.py` permiten experimentar con el
escenario base. El primero es subir a 120 kW la producción de la planta
del nudo 3, con `p_kw_now=120.0`: la sobretensión pasa de 1,060 a 1,068 pu.
El segundo es cargar la batería del nudo 4 a 30 kW. Estos programas no la
representan de forma explícita, así que basta con sumar 30 kW a la carga
de ese nudo, que pasa de 25 a 55 kW: la tensión del nudo 3 baja a
1,037 pu, dentro del rango admisible. La versión de pandapower lee los
datos de ese archivo; en `network_5bus.dss` y `network_5bus.m` hay que
repetir el cambio a mano. En la parte de optimización, la potencia que
debe absorber la batería la calcula el programa.
