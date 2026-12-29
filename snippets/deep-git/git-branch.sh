# Herramientas para redes eléctricas, código del libro: Trabajo con ramas
# Crear una rama para probar una idea
git switch -c exp-recorte-fijo
# ... trabajar, hacer commits ...

# Poner la rama al día con main, si main ha avanzado
git rebase main

# Si la idea funciona, integrarla en main
git switch main
git merge --no-ff exp-recorte-fijo
git branch -d exp-recorte-fijo

# Si la idea no funciona, descartar la rama
git switch main
git branch -D exp-recorte-fijo
