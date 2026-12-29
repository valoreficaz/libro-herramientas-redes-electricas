# Herramientas para redes eléctricas, código del libro: Primer repositorio
cd mi_proyecto
git init                         # crea la carpeta oculta .git
git status                       # archivos que Git aún no sigue
# Escribir .gitignore antes del primer commit
git add .gitignore network_5bus.py README.md
git status                       # lo que entrará en el commit
git commit -m "Estructura inicial del caso de cinco nudos"
git log --oneline
