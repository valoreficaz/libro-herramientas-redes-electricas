# Herramientas para redes eléctricas, código del libro: Etiquetar la versión que sostiene una publicación
# Versión del código que acompaña al artículo enviado
git tag -a articulo-2026-safedrl -m "Versión enviada con el artículo, mayo 2026"

git push                                 # envía los commits, no la etiqueta
git push origin articulo-2026-safedrl    # envía la etiqueta

git tag --list                           # etiquetas locales
git ls-remote --tags origin              # etiquetas que ya están en el remoto
