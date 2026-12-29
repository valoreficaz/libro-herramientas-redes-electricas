# Herramientas para redes eléctricas, código del libro: Ejemplo de .gitignore para un proyecto de redes con DRL
# Datos pesados y resultados regenerables
data/raw/*
data/processed/*
results/
experiments/*/checkpoints/
experiments/*/runs/
*.pt
*.h5
*.npz

# Salidas de LaTeX y compilaciones
*.aux
*.log
*.bbl
*.bcf
*.run.xml
*.synctex.gz

# Entornos virtuales locales
.venv/
__pycache__/
*.egg-info/
