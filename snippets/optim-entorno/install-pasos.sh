# Herramientas para redes eléctricas, código del libro: Instalación paso a paso del entorno del libro
# En Windows, con el entorno activado, se escribe python en lugar de python3

# Paso 1. Entorno con Python y el solver no lineal Ipopt
conda create -n stack-libro -c conda-forge python=3.12 ipopt
conda activate stack-libro
python3 --version

# Paso 2. Calculo cientifico
python3 -m pip install numpy scipy pandas matplotlib jupyterlab

# Paso 3. Redes electricas
python3 -m pip install pandapower OpenDSSDirect.py networkx

# Paso 4. Modelado de optimizacion y solvers libres
python3 -m pip install pyomo cvxpy highspy

# Paso 5. Aprendizaje por refuerzo, PyTorch para procesador
python3 -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python3 -m pip install gymnasium stable-baselines3 tensorboard

# Paso 6. Capas de optimizacion diferenciables
python3 -m pip install cvxpylayers

# Paso 7. Utilidades
python3 -m pip install tqdm pyyaml pytest

# Paso 8. Comprobacion
python3 verify_install.py
