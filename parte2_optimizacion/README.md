# Optimización con varias capas de modelado y solvers

Corresponde a la parte III del libro, Optimizar la operación y la planificación.

Esta carpeta resuelve el mismo flujo de potencia óptimo sobre la red de
cinco nudos con varias capas de modelado y varios solvers. La red
es la misma de `parte1_simulacion`, lo que permite contrastar la actuación
automática del optimizador con la actuación manual del flujo de potencia.

## Formulación

Se utiliza la formulación DistFlow de Baran y Wu en su relajación cónica
de segundo orden. La igualdad no convexa entre módulo de tensión y
módulo de corriente se sustituye por una desigualdad cónica que admite
solución eficiente. El objetivo combina tres términos: minimización de
pérdidas activas, minimización del recorte fotovoltaico y
minimización del ciclado del BESS. Los pesos relativos están en
`opf_model.py` y se ajustan a la importancia que el lector quiera dar a
cada componente.

## Combinaciones consideradas

| Programa | Capa | Solver | Formulación | Licencia |
|---|---|---|---|---|
| `01_yalmip_gurobi.m` | YALMIP | Gurobi | cónica convexa | académica |
| `02_yalmip_mosek.m` | YALMIP | Mosek | cónica convexa | académica |
| `03_yalmip_scip.m` | YALMIP | SCIP | no convexa, óptimo global | libre |
| `04_pyomo_gurobi.py` | Pyomo | Gurobi | cónica convexa | académica |
| `05_pyomo_mosek.py` | Pyomo | Mosek | cónica convexa | académica |
| `06_pyomo_ipopt.py` | Pyomo | Ipopt | alterna exacta en polares | libre |
| `07_cvxpy_mosek.py` | CVXPY | Mosek | cónica convexa | académica |
| `09_cvxpy_clarabel.py` | CVXPY | Clarabel | cónica convexa | libre |
| `10_pyomo_highs_lineal.py` | Pyomo | HiGHS | lineal, sin pérdidas | libre |
| `11_bateria_un_dia.py` | Pyomo | HiGHS | lineal, 24 horas de batería | libre |

`08_comparativa.py` reúne en una tabla las combinaciones de Python que
resuelven una sola hora. Los tres programas de YALMIP necesitan además
MATLAB.

La comparación tiene tres objetivos: ver que la misma formulación se
escribe con sintaxis distinta en cada capa y da el mismo óptimo, comparar
los tiempos y entender la elección entre la formulación cónica convexa y
la polar no convexa.

## Orden de ejecución

```bash
# Python con solvers libres
python3 parte2_optimizacion/10_pyomo_highs_lineal.py
python3 parte2_optimizacion/09_cvxpy_clarabel.py
python3 parte2_optimizacion/06_pyomo_ipopt.py
python3 parte2_optimizacion/11_bateria_un_dia.py

# Python con licencias academicas, opcional
python3 parte2_optimizacion/04_pyomo_gurobi.py
python3 parte2_optimizacion/05_pyomo_mosek.py
python3 parte2_optimizacion/07_cvxpy_mosek.py

# MATLAB (desde el prompt de MATLAB)
% run('parte2_optimizacion/01_yalmip_gurobi.m')
% run('parte2_optimizacion/02_yalmip_mosek.m')
% run('parte2_optimizacion/03_yalmip_scip.m')

# Comparativa unificada
python3 parte2_optimizacion/08_comparativa.py
```

## Qué esperar

En el óptimo la batería del nudo 4 absorbe 13,6 kW y no se recorta
fotovoltaica. La tensión del nudo 3, que en el caso base llega a
1,060 pu, queda justo en el límite de 1,05 pu.

Los programas cónicos convergen al mismo óptimo en milisegundos. Ipopt,
que resuelve las ecuaciones exactas en polares, da la misma potencia de
batería, las mismas pérdidas y las mismas tensiones que la relajación
cónica, lo que indica que en este caso la relajación es exacta. El modelo
lineal de `10_pyomo_highs_lineal.py` no representa las pérdidas y por eso
su resultado se aparta algo de los demás.

## Notas didácticas

La elección de la capa de modelado no es trivial. YALMIP es la elección
natural en MATLAB cuando ya existen toolboxes de control y simulación.
Pyomo es la opción más versátil en Python para problemas con muchas
restricciones y modelado algebraico complejo. CVXPY es la opción más
legible pero solo admite problemas convexos disciplinados, lo que la
hace inadecuada para formulaciones polares.

La elección del solver depende del tipo de problema. Para SOCP puro
sobre redes radiales, Mosek suele ser el más rápido y robusto. Gurobi
está cerca en rendimiento y aporta la ventaja de manejar también MILP y
MIP cuadráticos en un único motor. Ipopt es la opción de referencia
para NLP no convexos, con la salvedad de que solo garantiza óptimo
local.
