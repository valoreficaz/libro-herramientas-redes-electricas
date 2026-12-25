# Herramientas para redes eléctricas, código del libro: Uso diario del entorno conda
# Al empezar: activar y comprobar que python es el del entorno
conda activate stack-libro
which python            # Linux y macOS; en Windows: where python
python --version

# Instalar un paquete nuevo: primero conda-forge si lo tiene, si no pip
conda install -c conda-forge networkx
python -m pip install windpowerlib

# Ver qué hay instalado y de dónde viene cada paquete
conda list
python -m pip list

# Al terminar
conda deactivate
