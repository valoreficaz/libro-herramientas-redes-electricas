# Check-list de reproducibilidad

Este documento sirve como hoja de ruta verificable para que un lector
nuevo del libro y del repositorio reproduzca paso a paso todos los
resultados. Cada punto está formulado como una afirmación comprobable
con su criterio de éxito. Marcar las casillas a medida que avanzas es
la forma más eficaz de detectar dónde se rompe la cadena si algo
falla.

La reproducción mínima lleva menos de una hora. La completa lleva unas
horas, casi todas de entrenamiento de los agentes de aprendizaje por
refuerzo.

## Preliminares: instalación y verificación

### Entorno computacional

- [ ] Sistema operativo identificado: Windows 10/11 con Anaconda
      Prompt, Linux con bash, o Windows con WSL2.
- [ ] Miniconda o Anaconda instalado en versión 23.x o posterior. El
      comando `conda --version` responde sin error.
- [ ] Repositorio clonado en una ruta sin espacios ni caracteres
      especiales.
- [ ] Entorno conda `stack-libro` creado a partir de
      `environment.yml`. El comando `conda activate stack-libro` deja
      el prompt con el prefijo `(stack-libro)`.
- [ ] Python responde con versión 3.12.x. Verificación:
      `python3 --version`.

### Licencias académicas, opcionales

Ningún programa las necesita para ejecutarse. Solo hacen falta para los
ejemplos que comparan Gurobi y Mosek con los solvers libres.

- [ ] Gurobi instalado y licencia académica activa. Verificación:
      `python3 -c "import gurobipy as gp; gp.Model().optimize()"` sin error.
- [ ] Mosek instalado y archivo `mosek.lic` presente en la ruta
      esperada. Verificación: `python3 -c "import mosek; mosek.Env()"`
      sin error.
- [ ] MATLAB R2023a o posterior accesible si vas a ejecutar la
      optimización en su variante MATLAB. No imprescindible para la
      reproducción mínima.
- [ ] YALMIP y MATPOWER añadidos al path de MATLAB si procede.
      Verificación: `yalmip('version')` devuelve una fecha posterior
      a enero de 2023.
- [ ] SCIP instalado si vas a ejecutar el script
      `03_yalmip_scip.m`. Opcional.

### Verificación global

- [ ] El script `python3 verify_install.py` imprime el resumen final
      `Entorno del libro: N de N componentes obligatorios OK`. Si alguna línea
      reporta `FALTA` o `ERROR`, no avances hasta resolverlo
      consultando `install_guide.md`.

## Simulación (parte II del libro)

### Reproducción mínima

- [ ] `python3 parte1_simulacion/01_pandapower_powerflow.py` se
      ejecuta sin error y produce `figs/p1_pandapower_bus.csv`.
- [ ] El script reporta sobretensión en el nudo 3, con 1,060 pu,
      bajo el escenario nominal. Mensaje esperado: "AVISO:
      violaciones de tensión detectadas".
- [ ] `python3 parte1_simulacion/02_opendss_powerflow.py` se ejecuta
      sin error y produce `figs/p1_opendss_bus.csv`.
- [ ] Las tensiones medias trifásicas de OpenDSS coinciden con las
      de pandapower con discrepancia inferior a 5×10⁻³ pu.

### Reproducción extendida con MATLAB

- [ ] Desde MATLAB, `run('parte1_simulacion/03_matpower_powerflow.m')`
      produce `figs/p1_matpower_bus.csv`.
- [ ] `python3 parte1_simulacion/04_comparativa.py` consolida los
      tres CSV y genera `figs/p1_comparativa.png` con las tres
      curvas superpuestas y los límites normativos.

## Optimización (parte III del libro)

### Reproducción mínima en Python

- [ ] `python3 parte2_optimizacion/09_cvxpy_clarabel.py` resuelve el
      OPF cónico con Clarabel, sin licencias. Termina con condición
      `optimal` e imprime el valor objetivo.
- [ ] El óptimo despacha el BESS absorbiendo en torno a 13,6 kW y
      no recorta fotovoltaica. La tensión del nudo 3 queda en el
      límite de 1,05 pu y las demás, dentro del rango [0,95, 1,05] pu.
- [ ] `python3 parte2_optimizacion/06_pyomo_ipopt.py` resuelve las
      ecuaciones exactas en alterna y da la misma potencia de batería,
      13,6 kW, y las mismas pérdidas, 3,1 kW.
- [ ] `python3 parte2_optimizacion/10_pyomo_highs_lineal.py` resuelve la
      versión lineal, sin pérdidas, con HiGHS.
- [ ] `python3 parte2_optimizacion/11_bateria_un_dia.py` optimiza la
      batería durante las 24 horas del día con HiGHS.

### Variantes con licencia académica

- [ ] `04_pyomo_gurobi.py`, `05_pyomo_mosek.py` y `07_cvxpy_mosek.py`
      dan el mismo óptimo que Clarabel dentro de la tolerancia de cada
      solver.

### Reproducción extendida con MATLAB

- [ ] Desde MATLAB, `run('parte2_optimizacion/01_yalmip_gurobi.m')`
      reproduce el mismo óptimo desde el stack MATLAB.
- [ ] `run('parte2_optimizacion/02_yalmip_mosek.m')` y
      `run('parte2_optimizacion/03_yalmip_scip.m')` coinciden con
      las versiones Python con discrepancia inferior a 1×10⁻⁵.

### Comparativa global

- [ ] `python3 parte2_optimizacion/08_comparativa.py` tabula objetivo,
      tiempo y condición de las combinaciones de Python. Las que usan un
      solver no instalado aparecen como FAIL. La diferencia entre el
      mejor y el peor tiempo es informativa pero no concluyente en
      este caso pequeño.

## Diseño de casos y análisis de resultados (parte IV del libro)

- [ ] `python3 estudios/ej_muestreo.py`, `ej_cobertura.py`, `ej_pareto.py`
      y `ej_agregacion.py`, los cuatro en la carpeta `estudios/`,
      imprimen las cifras del capítulo y guardan su figura en `figs/`.
- [ ] `python3 estudios/ej_muestreo_rep.py` repite el muestreo semanal
      con 300 años sintéticos e imprime 0,65 y 0,16.

## Aprendizaje por refuerzo seguro (parte VI del libro)

### Reproducción mínima

- [ ] `python3 parte3_safedrl/env/env_5bus_curtailment.py` ejecuta la
      prueba de humo: un episodio de veinticuatro pasos con acción
      aleatoria. Imprime la recompensa total acumulada.
- [ ] `python3 parte3_safedrl/safety/sensibilidades.py` imprime la
      tabla de sensibilidades del capítulo y una diferencia entre
      diferencias finitas y jacobiano inferior a 1e-4.
- [ ] `python3 parte3_safedrl/safety/proyeccion.py` aplica la capa a
      las 13 h y a las 20 h del caso de estudio. A las 13 h la tensión
      del nudo 3 baja de 1,080 a 1,049 pu y a las 20 h la del nudo 5
      sube de 0,942 a 0,950 pu.
- [ ] `python3 parte3_safedrl/train.py --agent ppo --steps 20000` se
      ejecuta hasta completar 20 000 pasos sin error. El modelo se
      guarda en `parte3_safedrl/runs/ppo_baseline_s0.zip`.
- [ ] `python3 parte3_safedrl/train.py --agent safe_ppo --steps 20000`
      se ejecuta hasta completar 20 000 pasos sin error. El modelo
      se guarda en `parte3_safedrl/runs/safe_ppo_s0.zip`.

### Reproducción completa

- [ ] Entrenamientos largos con `--steps 200000` para PPO base y
      Safe PPO. Del orden de una a dos horas el primero y dos o tres
      veces más el segundo, en CPU.
- [ ] `python3 parte3_safedrl/evaluate.py --episodes 100` produce la
      tabla comparativa de los modelos que encuentre en `runs/`. Con
      `--model-seeds 0 1 2` evalúa varias semillas de entrenamiento. El agente Safe PPO presenta menos del cinco
      por ciento de las violaciones acumuladas del PPO base.

## Reproducción de figuras del libro

- [ ] Las figuras `figs/fig_exp_*.pdf` que escriben los programas de
      `estudios/` coinciden con las del libro.
- [ ] La gráfica `figs/p1_comparativa.png` y la tabla
      `figs/p2_comparativa.csv` dan las tensiones y los óptimos que cita
      el texto. No aparecen como figuras en el libro.
- [ ] Los resultados del agente dependen de la semilla de entrenamiento.
      Conviene comparar varias semillas antes de sacar conclusiones.

## Diagnóstico de problemas frecuentes

Si alguno de los pasos anteriores falla, conviene revisar en este
orden. Primero, que el entorno `stack-libro` esté activo. Segundo,
si el fallo es de un ejemplo con Gurobi o Mosek, que sus licencias estén activas.
Tercero, que no haya una versión vieja del entorno conda
interfiriendo. Cuarto, consultar la sección de problemas conocidos en
`install_guide.md`. Si tras estos cuatro pasos el fallo persiste,
abrir un issue en el repositorio con la traza completa del error y
la salida de `verify_install.py` es la vía más eficaz para
resolverlo.

## Trazabilidad de los resultados publicados

Cada figura, tabla o número concreto que aparece en el libro se ha
generado con la versión del repositorio etiquetada en el momento de
enviar el manuscrito a la editorial. Esa etiqueta es la que el
lector debe usar para reproducir exactamente los resultados
publicados. Las versiones posteriores del repositorio pueden mejorar
los métodos o añadir ejemplos, pero no rompen la trazabilidad de las
versiones etiquetadas previas.

La consulta de versiones etiquetadas se hace con:

```bash
git tag --list
git checkout v0.2.0   # o la versión del libro que se quiera reproducir
```

El listado de versiones y sus contenidos vive en
[`CHANGELOG.md`](CHANGELOG.md).
