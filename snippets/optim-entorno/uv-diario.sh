# Herramientas para redes eléctricas, código del libro: Entornos con uv
# Como sustituto rápido de venv y pip
uv venv --python 3.12             # crea .venv con esa versión de Python
source .venv/bin/activate
uv pip install -r requirements.txt

# Como gestor de proyecto, con pyproject.toml y uv.lock
uv init mi_proyecto && cd mi_proyecto
uv add pandapower cvxpy           # añade, resuelve y actualiza uv.lock
uv sync                           # deja .venv igual que uv.lock
uv run python flujo.py            # ejecuta dentro del entorno sin activarlo
