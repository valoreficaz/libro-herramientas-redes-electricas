# Optimización con varias capas de modelado y solvers

Corresponde a la parte III del libro, Optimizar la operación y la planificación.

Esta carpeta resuelve el mismo flujo de potencia óptimo sobre la red de
cinco nudos con seis combinaciones de capa de modelado y solver. La red
es la misma de `parte1_simulacion`, lo que permite contrastar la actuación
automática del optimizador con la actuación manual del flujo de potencia.

## Formulación

Se utiliza la formulación DistFlow de Baran y Wu en su relajación cónica
de segundo orden. La igualdad no convexa entre módulo de tensión y
módulo de corriente se sustituye por una desigualdad cónica que admite
solución eficiente. El objetivo combina tres términos: minimización de
pérdidas activas, minimización del curtailment fotovoltaico y
minimización del ciclado del BESS. Los pesos relativos están en
`opf_model.py` y se ajustan a la importancia que el lector quiera dar a
cada componente.

## Combinaciones consideradas

El libro estudia seis combinaciones representativas del espectro de
combinaciones de capa de modelado y solver. En MATLAB con YALMIP como capa de modelado, se
prueban Gurobi como QCP convexo, Mosek como SOCP nativo y SCIP como
MISOCP no convexo. En Python se prueban Pyomo con Gurobi, Pyomo con
Mosek, Pyomo con IPOPT como NLP polar exacto y CVXPY con Mosek. El
contraste pedagógico que se persigue es triple. Primero, mostrar que la
misma formulación matemática se escribe con sintaxis distinta en cada
capa pero produce el mismo óptimo numérico. Segundo, comparar tiempos.
Tercero, exponer al lector la decisión entre formulación SOCP convexa y
formulación polar no convexa.

## Orden de ejecución

```bash
# Python con licencias academicas
python parte2_optimizacion/04_pyomo_gurobi.py
python parte2_optimizacion/05_pyomo_mosek.py
python parte2_optimizacion/06_pyomo_ipopt.py
python parte2_optimizacion/07_cvxpy_mosek.py

# MATLAB (desde el prompt de MATLAB)
% run('parte2_optimizacion/01_yalmip_gurobi.m')
% run('parte2_optimizacion/02_yalmip_mosek.m')
% run('parte2_optimizacion/03_yalmip_scip.m')

# Comparativa unificada
python parte2_optimizacion/08_comparativa.py
```

## Qué esperar

El óptimo se alcanza inyectando aproximadamente cuarenta y cinco
kilovatios desde el BESS en absorción (es decir, almacenando energía
local) y aplicando curtailment marginal a los inversores fotovoltaicos
del nudo 3. La sobretensión del caso base queda dentro de
límites normativos sin necesidad de actuar manualmente.

Los seis solvers convergen a la misma solución numérica en milisegundos,
con discrepancias del orden de 1e-6 en el valor objetivo entre Mosek y
Gurobi. IPOPT, al resolver el problema polar exacto, produce una
solución cualitativamente igual con tensiones que coinciden con la
relajación SOCP, lo que indica que la relajación es exacta para esta
red radial.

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
MIP cuadráticos en un único motor. IPOPT es la opción de referencia
para NLP no convexos, con la salvedad de que solo garantiza óptimo
local.
