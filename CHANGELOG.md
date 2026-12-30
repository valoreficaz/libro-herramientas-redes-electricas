# Historial de versiones

Este documento sigue el formato [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y el versionado [Semantic Versioning 2.0.0](https://semver.org/lang/es/).

Cada release pública del repositorio se etiqueta con `git tag` y, una
vez activada la integración con Zenodo, recibe un DOI persistente.
Las versiones intermedias de trabajo viven en la rama `main` sin
etiqueta.

## Criterio de versionado

El criterio para incrementar el número de versión es el siguiente.
Incrementamos el número mayor cuando cambia la estructura de
directorios o la API pública de algún módulo. Incrementamos el menor
cuando se añaden ejemplos o se reorganizan secciones manteniendo
compatibilidad. Incrementamos el parche cuando se corrigen errores
puntuales sin afectar a la estructura ni a los resultados de los
ejemplos.

## [Sin publicar]

Cambios sobre la rama `main` que aún no se han etiquetado como
release pública.

### Añadido

- `snippets/deep-git/git-remoto.sh`: remoto por HTTPS o SSH, creación de
  claves y cambio de protocolo.

### Cambiado

- Tres archivos de `snippets/` cambian de nombre:
  `deep-librerias/perdidas-linea.py`, `deep-python/bateria-energia.py` y
  `deep-librerias/numpy-tensiones.py`. Este último se llamaba `numpy.py`
  y ocultaba la librería NumPy a los scripts de su carpeta.
- `snippets/optim-herramientas/`: `opendss-com.m`, `opendssdirect-5bus.py`,
  `matpower-5bus.m` y `pandapower-build-5bus.py` resuelven la red de cinco
  nudos completa desde la raíz del repositorio.
- `snippets/deep-librerias/`: `pandas-profile.py` lee `data/profiles_24h.csv`,
  `perdidas-linea.py` incluye sus datos, y `numpy-tensiones.py` y
  `matplotlib-bus.py` usan las tensiones de la red de cinco nudos.
- `cvxpylayer.py` y `yaml-safeppo.yaml` se ajustan al agente del libro: tres
  acciones, sin multiplicador de Lagrange y con el número de pasos.
- `profiles-load.py`, `bess-dataclass-canonico.py`, `an-sobol.py` y
  `gymanm.py` declaran lo que les faltaba para ejecutarse o lo indican.
- `snippets/deep-git/`: `git-flow.sh` añade `git status` y el
  `.gitignore` antes del primer commit, `git-branch.sh` usa `git switch`
  y muestra el rebase, `git-tag.sh` distingue el envío de commits y de
  etiquetas, y `gitignore.sh` excluye `results/`.

### Corregido

- Comentarios de `data/network_5bus.m`, `data/network_5bus.dss` y
  `parte1_simulacion/04_comparativa.py` sobre el modelo de cada herramienta.

### Eliminado

- `snippets/optim-herramientas/matpower-pf.m`, que resolvía una red ajena
  al capítulo.

## [0.2.0] - 2026-12-29

### Cambiado

- Todas las órdenes de la documentación y de los programas se escriben
  con `python3` y `python3 -m pip`.
- `evaluate.py` separa las horas corregidas por las cotas de la acción
  de las corregidas por la banda de tensión, en las columnas
  `horas_cotas` y `horas_tension`, que sustituyen a `projections`.
- La lista de reproducibilidad sigue el orden actual de las partes del
  libro.
- `parte3_safedrl/README.md` explica cada columna de la evaluación y da
  los resultados con cinco semillas de entrenamiento.
- `snippets/optim-entorno/install-comerciales.sh` activa el entorno
  antes de instalar Gurobi y Mosek.
- El entorno devuelve la observación normalizada, con potencias en por
  unidad de la potencia del transformador, y el recorte acumulado como
  fracción de la energía fotovoltaica del día. Los modelos entrenados
  antes de este cambio no sirven.
- `evaluate.py` usa la política determinista, evalúa también la variante
  de matriz aproximada y admite varias semillas con `--model-seeds`.
- `08_comparativa.py` incluye los solvers libres.

### Añadido

- Carpeta `estudios/` con los programas de la parte IV del libro:
  muestreo de semanas, cobertura de márgenes, frente de Pareto y
  agregación de subíndices.
- `snippets/optim-entorno/vector-trabajos.sh`, vector de trabajos para
  un supercomputador con Slurm.

### Corregido

- `06_pyomo_ipopt.py` calcula los flujos en los dos extremos de cada
  línea e incluye las pérdidas en el objetivo y el límite térmico. Da el
  mismo óptimo que la relajación cónica.
- `01_pandapower_powerflow.py` ya no termina con código de error cuando
  avisa de una sobretensión.

### Eliminado

- `snippets/deep-librerias/grb-pip.sh` y `mosek-pip.sh`, que repetían
  `snippets/optim-entorno/install-comerciales.sh`.
- `snippets/deep-librerias/06-comprobacin-global-del-entorno.sh` y
  `snippets/deep-python/verif-python-base.py`, que el libro ya no usa.

## [0.1.1] - 2026-12-25

### Cambiado

- La capa de seguridad sigue ahora el capítulo de aprendizaje por
  refuerzo seguro: `safety/proyeccion.py` sustituye a
  `safety/projection_mosek.py`, usa las tensiones de la hora que se va a
  decidir con la acción de referencia, la matriz de sensibilidades
  exacta de esa hora y las cotas de la batería según su estado de
  carga, y relaja las restricciones con holguras cuando no hay acción
  segura. Se resuelve con Clarabel.
- Nuevo `safety/sensibilidades.py`, con la matriz por diferencias
  finitas, por el jacobiano y en su forma aproximada; reproduce la tabla
  del capítulo.
- El entorno fija las condiciones de cada hora al empezarla y ofrece a
  la capa la red de referencia, las cotas de la acción y la matriz D.
- `evaluate.py` añade las horas no garantizadas y el error del modelo
  lineal. `safe_ppo_projection.py` admite `--matriz aproximada`.
- Documentación actualizada al título y a la estructura del libro;
  ningún programa necesita ya licencias comerciales.

## [0.1.0] - 2026-05-20

Primera versión pública del repositorio, sincronizada con el primer
borrador del libro. Cubre la cadena completa desde el flujo de
potencia hasta el control con aprendizaje por refuerzo seguro sobre
la red de prueba canónica de cinco nudos.

### Añadido

- Red de prueba canónica de cinco nudos en tres formatos
  (`network_5bus.py`, `network_5bus.dss`, `network_5bus.m`) con
  fuente única de verdad en el archivo Python.
- Perfiles de carga y generación fotovoltaica de veinticuatro horas
  (`profiles_24h.csv`) con factores normalizados.
- Parte I, simulación: tres scripts de flujo de potencia
  (pandapower, OpenDSS-Python, MATPOWER) sobre el mismo caso, más
  script de comparativa que tabula y grafica las discrepancias.
- Parte II, optimización: formulación canónica del OPF SOCP
  DistFlow en `opf_model.py`, más siete scripts que resuelven el
  mismo problema con seis combinaciones de capa de modelado y
  solver (YALMIP+Gurobi, YALMIP+Mosek, YALMIP+SCIP, Pyomo+Gurobi,
  Pyomo+Mosek, Pyomo+IPOPT, CVXPY+Mosek/ECOS).
- Parte III, Safe Deep RL: entorno Gymnasium personalizado para la
  red de cinco nudos con dinámica de veinticuatro horas y perfiles
  estocásticos; capa de proyección de seguridad CVXPY+Mosek;
  agentes PPO base y Safe PPO con proyección entrenables vía
  Stable-Baselines3; script de evaluación comparativa.
- Configuración de entorno conda (`environment.yml`) y pip
  (`requirements.txt`) con versiones fijadas.
- Script de verificación global del stack (`verify_install.py`)
  que comprueba todas las librerías y las licencias de Gurobi y
  Mosek.
- Documentación de instalación (`install_guide.md`) paso a paso,
  con cobertura específica para licencias académicas.
- Doble licencia: MIT para el código (`LICENSE-CODE`) y CC BY 4.0
  para la documentación (`LICENSE-DOCS`), con resumen en
  `LICENSE.md`.
- Metadatos de citación (`CITATION.cff`) y de Zenodo
  (`.zenodo.json`).
- Check-list de reproducibilidad por parte (`REPRODUCIBILITY.md`).
- Guía de contribución (`CONTRIBUTING.md`).

### Limitaciones conocidas

- La capa de proyección utiliza una matriz de sensibilidad fija
  calibrada offline. Es suficiente para el ejemplo de cinco nudos
  pero requeriría recalibración en redes mayores.
- La integración con Zenodo está preparada en el archivo
  `.zenodo.json` pero el DOI se asigna en el momento de la primera
  release etiquetada con `git tag` y subida pública.
- El entrenamiento Safe PPO completo requiere alrededor de
  cincuenta minutos en una máquina sin GPU. Para validación rápida
  se admite el argumento `--steps 20000`.

## Hoja de ruta

Las siguientes mejoras están contempladas para versiones posteriores
del repositorio, sin compromiso de plazo:

- Ampliación a redes de prueba intermedias como CIGRE LV completa o
  IEEE 33-bus para discutir cómo escala el método.
- Implementación opcional de la capa de proyección con
  `cvxpylayers` totalmente diferenciable, calibrando la
  sensibilidad como parámetro aprendido.
- Soporte para entrenamiento distribuido con varias semillas en
  paralelo.
- Notebooks Jupyter de exploración interactiva que complementen los
  scripts de la Parte I.
- Workflow de GitHub Actions opcional para verificar el stack libre
  en cada push, manteniendo las pruebas con licencias comerciales
  fuera del CI público.
