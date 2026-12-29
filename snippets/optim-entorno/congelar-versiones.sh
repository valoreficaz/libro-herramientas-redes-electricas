# Herramientas para redes eléctricas, código del libro: Congelar las versiones exactas del entorno
# Lo que se pidió, sin versiones resueltas: portable entre sistemas
conda env export --from-history > environment.yml

# Todo lo instalado, con versión y compilación exactas: solo vale
# para el mismo sistema operativo
conda env export > environment.lock.yml

# Archivo de bloqueo para varias plataformas con conda-lock
conda-lock -f environment.yml -p linux-64 -p win-64 -p osx-arm64
conda-lock install -n stack-libro conda-lock.yml

# Paquetes de pip con su versión exacta
python3 -m pip freeze > requirements.lock.txt
