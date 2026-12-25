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
      `python --version`.

### Licencias académicas, opcionales

Ningún programa las necesita para ejecutarse. Solo hacen falta para los
ejemplos que comparan Gurobi y Mosek con los solvers libres.

- [ ] Gurobi instalado y licencia académica activa. Verificación:
      `python -c "import gurobipy; gp.Model().optimize()"` sin error.
- [ ] Mosek instalado y archivo `mosek.lic` presente en la ruta
      esperada. Verificación: `python -c "import mosek; mosek.Env()"`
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

- [ ] El script `python verify_install.py` imprime el resumen final
      `Stack del libro: N de N componentes OK`. Si alguna línea
      reporta `FALTA` o `ERROR`, no avances hasta resolverlo
      consultando `install_guide.md`.

## Simulación (parte II del libro)

### Reproducción mínima

- [ ] `python parte1_simulacion/01_pandapower_powerflow.py` se
      ejecuta sin error y produce `figs/p1_pandapower_bus.csv`.
- [ ] El script reporta sobretensión en al menos un nudo terminal
      bajo el escenario nominal. Mensaje esperado: "AVISO:
      violaciones de tensión detectadas".
- [ ] `python parte1_simulacion/02_opendss_powerflow.py` se ejecuta
      sin error y produce `figs/p1_opendss_bus.csv`.
- [ ] Las tensiones medias trifásicas de OpenDSS coinciden con las
      de pandapower con discrepancia inferior a 5×10⁻³ pu.

### Reproducción extendida con MATLAB

- [ ] Desde MATLAB, `run('parte1_simulacion/03_matpower_powerflow.m')`
      produce `figs/p1_matpower_bus.csv`.
- [ ] `python parte1_simulacion/04_comparativa.py` consolida los
      tres CSV y genera `figs/p1_comparativa.png` con las tres
      curvas superpuestas y los límites normativos.

## Optimización (parte III del libro)

### Reproducción mínima en Python

- [ ] `python parte2_optimizacion/04_pyomo_gurobi.py` resuelve el
      OPF SOCP DistFlow con Gurobi. Termina con condición `optimal`
      e imprime el valor objetivo.
- [ ] El óptimo despacha el BESS absorbiendo en torno a 30 kW y
      aplica curtailment marginal al PV grande del nudo 3. Las
      tensiones quedan dentro del rango [0,95, 1,05] pu.
- [ ] `python parte2_optimizacion/05_pyomo_mosek.py` produce el
      mismo óptimo con discrepancia inferior a 1×10⁻⁶ en el valor
      objetivo. Confirma que Gurobi y Mosek coinciden numéricamente.

### Reproducción extendida con MATLAB

- [ ] Desde MATLAB, `run('parte2_optimizacion/01_yalmip_gurobi.m')`
      reproduce el mismo óptimo desde el stack MATLAB.
- [ ] `run('parte2_optimizacion/02_yalmip_mosek.m')` y
      `run('parte2_optimizacion/03_yalmip_scip.m')` coinciden con
      las versiones Python con discrepancia inferior a 1×10⁻⁵.

### Comparativa global

- [ ] `python parte2_optimizacion/08_comparativa.py` tabula objetivo,
      tiempo y condición de cinco solvers Python. La diferencia entre
      el mejor y el peor tiempo es informativa pero no concluyente en
      este caso pequeño.

## Aprendizaje por refuerzo seguro (parte VI del libro)

### Reproducción mínima

- [ ] `python parte3_safedrl/env/env_5bus_curtailment.py` ejecuta la
      prueba de humo: un episodio de veinticuatro pasos con acción
      aleatoria. Imprime la recompensa total acumulada.
- [ ] `python parte3_safedrl/safety/sensibilidades.py` imprime la
      tabla de sensibilidades del capítulo y una diferencia entre
      diferencias finitas y jacobiano inferior a 1e-4.
- [ ] `python parte3_safedrl/safety/proyeccion.py` aplica la capa a
      las 13 h y a las 20 h del caso de estudio. A las 13 h la tensión
      del nudo 3 baja de 1,080 a 1,049 pu y a las 20 h la del nudo 5
      sube de 0,942 a 0,950 pu.
- [ ] `python parte3_safedrl/train.py --agent ppo --steps 20000` se
      ejecuta hasta completar 20\,000 pasos sin error. El modelo se
      guarda en `parte3_safedrl/runs/ppo_baseline_s0.zip`.
- [ ] `python parte3_safedrl/train.py --agent safe_ppo --steps 20000`
      se ejecuta hasta completar 20\,000 pasos sin error. El modelo
      se guarda en `parte3_safedrl/runs/safe_ppo_s0.zip`.

### Reproducción completa

- [ ] Entrenamientos largos con `--steps 200000` para PPO base y
      Safe PPO. Del orden de una a dos horas el primero y dos o tres
      veces más el segundo, en CPU.
- [ ] `python parte3_safedrl/evaluate.py --episodes 100` produce la
      tabla comparativa. El agente Safe PPO presenta menos del cinco
      por ciento de las violaciones acumuladas del PPO base.

## Reproducción de figuras del libro

- [ ] Las figuras `figs/p1_comparativa.png` y `figs/p2_comparativa.csv`
      del repositorio coinciden con las publicadas en el libro,
      salvo elementos estilísticos como leyendas o tipografía que
      pueden haberse ajustado en el manuscrito.
- [ ] Las trayectorias de SoC, curtailment y tensiones de un
      episodio de validación son cualitativamente las mostradas en
      el libro, aunque los valores numéricos exactos dependen de la
      semilla de entrenamiento.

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
git checkout v0.1.0   # o la versión del libro que se quiera reproducir
```

El listado de versiones y sus contenidos vive en
[`CHANGELOG.md`](CHANGELOG.md).
