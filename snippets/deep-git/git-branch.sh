# Herramientas para redes eléctricas, código del libro: Trabajo con ramas
# Crear una rama para probar una idea
git checkout -b exp-cvxpylayers-double-clipping
# ... trabajar, hacer commits ...
# Si la idea no funciona, descartar la rama
git checkout main
git branch -D exp-cvxpylayers-double-clipping
# Si la idea funciona, integrarla en main
git checkout main
git merge --no-ff exp-cvxpylayers-double-clipping
