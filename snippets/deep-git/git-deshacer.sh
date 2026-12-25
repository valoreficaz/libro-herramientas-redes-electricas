# Herramientas para redes eléctricas, código del libro: Deshacer en Git
git restore archivo.py           # descartar cambios no preparados
git restore --staged archivo.py  # sacar de la preparación, sin perder cambios
git commit --amend               # corregir el último commit, si no se ha subido
git reset --soft HEAD~1          # deshacer el último commit local, conservando cambios
git revert <hash>                # anular un commit ya subido con un commit nuevo
git reflog                       # recuperar un commit que parecía perdido
