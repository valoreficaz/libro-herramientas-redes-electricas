# Herramientas para redes eléctricas, código del libro: Instalación paso a paso del entorno del libro
# Paso 1. Entorno con Python y el solver no lineal Ipopt
conda create -n stack-libro -c conda-forge python=3.12 ipopt
conda activate stack-libro
python --version

# Paso 2. Calculo cientifico
python -m pip install numpy scipy pandas matplotlib jupyterlab

# Paso 3. Redes electricas
python -m pip install pandapower OpenDSSDirect.py networkx

# Paso 4. Modelado de optimizacion y solvers libres
python -m pip install pyomo cvxpy highspy

# Paso 5. Aprendizaje por refuerzo, PyTorch para procesador
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install gymnasium stable-baselines3 tensorboard

# Paso 6. Capas de optimizacion diferenciables
python -m pip install cvxpylayers

# Paso 7. Utilidades
python -m pip install tqdm pyyaml pytest

# Paso 8. Comprobacion
python verify_install.py
