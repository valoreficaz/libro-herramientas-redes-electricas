# Códigos del libro

Cada archivo de esta carpeta es uno de los códigos numerados del libro
*Herramientas para redes eléctricas*. El libro no los reproduce: en su
lugar muestra una caja con el número y el título del código y la ruta de
su archivo desde la raíz del repositorio. La página del libro es
<https://valoreficaz.com/stacking/>.

Las subcarpetas agrupan los códigos por tema, y el nombre de cada archivo
es la etiqueta del código en el libro. La primera línea de cada archivo describe lo que hace; en el libro el título
es más corto.

Son fragmentos pensados para leerse junto al texto, y algunos no se
ejecutan solos porque continúan otro código del mismo capítulo. Los que
leen los datos comunes se lanzan desde la raíz del repositorio, con esa
carpeta en la ruta de Python: `PYTHONPATH=. python3 snippets/...` en Linux
y macOS, o `$env:PYTHONPATH='.'` antes de la orden en PowerShell. Los
programas completos están en `parte1_simulacion/`,
`parte2_optimizacion/`, `estudios/` y `parte3_safedrl/`.
