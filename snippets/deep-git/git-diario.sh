# Herramientas para redes eléctricas, código del libro: Una jornada con Git
# Al empezar: ponerse al día con el remoto
git switch main
git pull --rebase

# Mientras se trabaja: qué ha cambiado y qué se va a guardar
git status
git diff                         # cambios aún no preparados
git add -p archivo.py            # preparar por trozos, revisando cada uno
git diff --staged                # lo que entrará en el commit
git commit -m "Añade el barrido horario de tensiones"

# Interrupción: guardar el trabajo a medias sin hacer commit
git stash push -m "pruebas de la batería"
git stash list
git stash pop

# Revisar la historia
git log --oneline --graph -15
git show HEAD
git blame archivo.py

# Al terminar
git push
