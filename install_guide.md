# Guía de instalación

Este documento recoge los pasos necesarios para reproducir todos los
ejemplos del libro. La guía está pensada para Windows 10 u 11 con
Miniconda; las indicaciones para Linux y
WSL2 se incluyen donde difieren. MATLAB R2023a o posterior solo hace
falta para las variantes en MATLAB. Las secciones 2 a 5 son opcionales:
todos los programas de Python que no llevan Gurobi o Mosek en el nombre
funcionan con lo que instala la sección 1.

## 1. Python y entorno conda

Se recomienda partir de Miniconda. Una vez instalado, desde la terminal
de Anaconda Prompt en la raíz del repositorio se ejecuta:

```bash
conda env create -f environment.yml
conda activate stack-libro
```

El archivo `environment.yml` crea un entorno con Python 3.12 y las
librerías científicas básicas, las librerías de dominio (pandapower,
OpenDSSDirect), las de optimización (Pyomo y CVXPY, con los solvers
Ipopt, HiGHS y Clarabel) y las de aprendizaje (Gymnasium,
Stable-Baselines3, PyTorch). El proceso
descarga aproximadamente tres gigabytes y tarda alrededor de quince
minutos en una conexión doméstica.

Para usuarios que prefieran pip directo, `requirements.txt` contiene las
mismas dependencias salvo Ipopt, que se instala aparte. En este caso conviene crear
primero un entorno virtual con `python3 -m venv .venv`, activarlo e
instalar dentro de él con `python3 -m pip install -r requirements.txt`.

Las órdenes de esta guía usan `python3`, el nombre del intérprete en
Linux y macOS. En Windows se escribe `python` con el entorno activado, y
sin conda el entorno virtual se crea con `py -m venv .venv`.

## 2. MATLAB, YALMIP y MATPOWER, opcionales

MATLAB se obtiene a través de la licencia institucional. Se requiere la
instalación base sin toolboxes adicionales. YALMIP se descarga desde
github.com/yalmip/YALMIP y se añade al path con
`addpath(genpath('ruta/a/yalmip'))`. MATPOWER se descarga desde
matpower.org y se instala con `install_matpower` desde el prompt de
MATLAB, eligiendo la opción de añadir permanentemente al path.

Para verificar que YALMIP está accesible, en MATLAB se ejecuta
`yalmip('version')` y debe devolver una fecha posterior a enero de 2023.
Para verificar MATPOWER se ejecuta `test_matpower`.

## 3. Gurobi con licencia académica, opcional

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
hace con `python3 -m pip install gurobipy` dentro del entorno conda, que comparte
la licencia del sistema. La integración con Pyomo no requiere ningún
paso adicional.

Si la licencia Named-User no fuera viable por estar trabajando en
docencia con varios doctorandos, conviene solicitar la licencia
Academic WLS, que requiere conexión a internet pero permite cualquier
máquina.

## 4. Mosek con licencia académica, opcional

Mosek ofrece también licencia académica gratuita. El procedimiento es
más simple que el de Gurobi:

1. Solicitar la licencia personal académica en
   mosek.com/license/request/personal-academic con correo institucional.
2. La licencia llega por correo en pocos minutos en forma de archivo
   `mosek.lic`.
3. Colocar el archivo en `%USERPROFILE%\mosek\mosek.lic` en Windows o
   en `~/mosek/mosek.lic` en Linux.
4. Instalar el paquete Python con `python3 -m pip install Mosek` dentro del
   entorno conda.

Mosek se integra con YALMIP, CVXPY y Pyomo sin configuración adicional
una vez que el archivo de licencia está colocado.

## 5. SCIP, opcional

SCIP solo lo usa `03_yalmip_scip.m`, desde MATLAB. Es libre y se obtiene
en scipopt.org. Para que YALMIP lo encuentre hace falta su interfaz para
MATLAB, que se distribuye con la suite o con OPTI Toolbox. No forma parte
del entorno conda.

## 6. Ipopt, HiGHS y Clarabel

Los tres solvers libres quedan instalados con `environment.yml`. Ipopt es
un ejecutable y viene de conda-forge; si se ha preferido pip, se instala
con `conda install -c conda-forge ipopt`. HiGHS viene en el paquete
`highspy`. Clarabel, OSQP y SCS se instalan con CVXPY.

## 7. OpenDSS

OpenDSS se distribuye como ejecutable Windows y como paquete Python
multiplataforma `OpenDSSDirect.py`. Para los ejemplos basta con el
paquete Python, que ya está en `environment.yml`. Para uso interactivo
desde la GUI se descarga el ejecutable desde
sourceforge.net/projects/electricdss/.

## 8. Verificación rápida

Una vez instalado todo, desde la raíz del repositorio se ejecuta:

```bash
python3 verify_install.py
```

Este script comprueba que cada librería está disponible y que las
licencias de Gurobi y Mosek están activas, e imprime una tabla resumen
con el estado de cada componente. Si alguno aparece como no disponible,
la guía remite a la sección correspondiente para corregirlo.

## 9. Tiempos típicos

En una máquina con CPU de cuatro núcleos modernos y dieciséis gigabytes
de memoria, sin GPU, los tiempos aproximados de los ejemplos son:

- Flujo de cargas, parte II del libro: unos segundos por programa.
- Flujo óptimo, parte III: menos de dos segundos por programa, casi todos
  de arranque de Python.
- Diseño y análisis de estudios, parte IV: menos de un minuto por
  programa, salvo `ej_muestreo_rep.py`, que tarda algo más.
- Entrenamiento de PPO, parte VI: del orden de una a dos horas para
  doscientos mil pasos.
- Entrenamiento de PPO con capa de seguridad: dos o tres veces más, porque
  cada paso recalcula las sensibilidades y resuelve un programa cuadrático
  con Clarabel.

Para acortar el entrenamiento en validación rápida, ambos scripts admiten
el argumento `--steps 20000`.

## 10. Problemas conocidos

- `verify_install.py` marca Ipopt como FALTA: el ejecutable no está en el
  entorno activo. Ejecutar `conda install -c conda-forge ipopt` con
  `stack-libro` activado.
- `08_comparativa.py` muestra FAIL en Gurobi o Mosek: el solver no está
  instalado o su licencia no está activa. El resto de la tabla es válido.
- Un modelo de `parte3_safedrl/runs/` entrenado con una versión anterior
  del entorno no sirve si ha cambiado la observación. Hay que volver a
  entrenarlo.
- En Windows, una ruta con espacios o acentos puede impedir que Pyomo
  encuentre el solver. Conviene clonar el repositorio en una ruta corta.
