# Guía de instalación del stack

Este documento recoge los pasos necesarios para reproducir todos los
ejemplos del libro. La guía está pensada para Windows 10 u 11 con
Anaconda y MATLAB R2024b o posterior; las indicaciones para Linux y
WSL2 se incluyen al final de cada sección.

## 1. Python y entorno conda

Se recomienda partir de Miniconda. Una vez instalado, desde la terminal
de Anaconda Prompt en la raíz del repositorio se ejecuta:

```bash
conda env create -f environment.yml
conda activate stack-libro
```

El archivo `environment.yml` crea un entorno con Python 3.12 y las
librerías científicas básicas, las librerías de dominio (pandapower,
OpenDSSDirect, PYPOWER), las de optimización (Pyomo, CVXPY) y las de
aprendizaje (Gymnasium, Stable-Baselines3, PyTorch). El proceso
descarga aproximadamente tres gigabytes y tarda alrededor de quince
minutos en una conexión doméstica.

Para usuarios que prefieran pip directo, `requirements.txt` contiene las
mismas dependencias en formato equivalente. En este caso conviene crear
primero un entorno virtual con `python -m venv .venv` y activarlo
antes de instalar.

## 2. MATLAB, YALMIP y MATPOWER

MATLAB se obtiene a través de la licencia institucional. Se requiere la
instalación base sin toolboxes adicionales. YALMIP se descarga desde
github.com/yalmip/YALMIP y se añade al path con
`addpath(genpath('ruta/a/yalmip'))`. MATPOWER se descarga desde
matpower.org y se instala con `install_matpower` desde el prompt de
MATLAB, eligiendo la opción de añadir permanentemente al path.

Para verificar que YALMIP está accesible, en MATLAB se ejecuta
`yalmip('version')` y debe devolver una fecha posterior a enero de 2023.
Para verificar MATPOWER se ejecuta `test_matpower`.

## 3. Gurobi con licencia académica

Gurobi ofrece licencia académica gratuita para uso individual en redes
no comerciales. El procedimiento de obtención es:

1. Registrar cuenta en gurobi.com con el correo institucional de la
   universidad.
2. Descargar Gurobi Optimizer para la plataforma correspondiente y
   ejecutar el instalador.
3. Solicitar la licencia Named-User Academic en
   portal.gurobi.com/iam/licenses/request/?type=academic. La validación
   tarda entre uno y dos días laborables.
4. Una vez aprobada la licencia, ejecutar `grbgetkey` con el código
   recibido desde una red dentro de la universidad o por VPN.

La integración con YALMIP es automática; basta con que el ejecutable
`gurobi.exe` esté en el PATH del sistema. La integración con Python se
hace con `pip install gurobipy` dentro del entorno conda, que comparte
la licencia del sistema. La integración con Pyomo no requiere paso
extra adicional.

Si la licencia Named-User no fuera viable por estar trabajando en
docencia con varios doctorandos, conviene solicitar la licencia
Academic WLS, que requiere conexión a internet pero permite cualquier
máquina.

## 4. Mosek con licencia académica

Mosek ofrece también licencia académica gratuita. El procedimiento es
más simple que el de Gurobi:

1. Solicitar la licencia personal académica en
   mosek.com/license/request/personal-academic con correo institucional.
2. La licencia llega por correo en pocos minutos en forma de archivo
   `mosek.lic`.
3. Colocar el archivo en `%USERPROFILE%\mosek\mosek.lic` en Windows o
   en `~/mosek/mosek.lic` en Linux.
4. Instalar el paquete Python con `pip install mosek` dentro del
   entorno conda.

Mosek se integra con YALMIP, CVXPY y Pyomo sin configuración adicional
una vez que el archivo de licencia está colocado.

## 5. SCIP

SCIP se obtiene desde scipopt.org como ejecutable precompilado.
La interfaz para Python se instala con `pip install pyscipopt`. La
integración con YALMIP requiere descargar la versión de la suite que
incluye una mexed interface o usar SCIP a través de OPTI Toolbox. Para
los ejemplos del libro se utiliza SCIP únicamente como solver alternativo
de MISOCP y MILP, y los scripts ya están adaptados.

## 6. IPOPT y solvers continuos auxiliares

IPOPT se obtiene a través del proyecto COIN-OR. La forma más sencilla es
instalarlo a través de conda con `conda install -c conda-forge ipopt`,
que también instala las librerías HSL básicas necesarias para muchos
problemas medianos. ECOS y SCS vienen ya incluidos con CVXPY.

## 7. OpenDSS

OpenDSS se distribuye como ejecutable Windows y como paquete Python
multiplataforma `OpenDSSDirect.py`. Para los ejemplos basta con el
paquete Python, que ya está en `environment.yml`. Para uso interactivo
desde la GUI se descarga el ejecutable desde
sourceforge.net/projects/electricdss/.

## 8. Verificación rápida

Una vez instalado todo, desde la raíz del repositorio se ejecuta:

```bash
python verify_install.py
```

Este script comprueba que cada librería está disponible y que las
licencias de Gurobi y Mosek están activas, e imprime una tabla resumen
con el estado de cada componente. Si alguno aparece como no disponible,
la guía remite a la sección correspondiente para corregirlo.

## 9. Tiempos típicos

En una máquina con CPU de cuatro núcleos modernos y dieciséis gigabytes
de memoria, sin GPU, los tiempos aproximados de los ejemplos son:

- Flujo de potencia parte I, los tres scripts: menos de cinco segundos.
- OPF parte II, cualquier combinación de solver: menos de dos segundos
  por escenario individual; menos de diez segundos para el set completo
  de veinticuatro escenarios.
- Entrenamiento PPO base parte III: alrededor de quince minutos para
  doscientos mil pasos.
- Entrenamiento Safe PPO con capa de proyección: alrededor de cincuenta
  minutos para los mismos doscientos mil pasos, porque cada paso invoca
  una resolución de OPF de pequeño tamaño en Mosek.

Para acortar el entrenamiento en validación rápida, ambos scripts admiten
el argumento `--steps 20000`.
