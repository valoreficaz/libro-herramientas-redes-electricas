# Herramientas para redes eléctricas, código del libro: Actualizar, recrear y borrar el entorno
# Aplicar los cambios de environment.yml al entorno existente;
# --prune retira lo que ya no figura en el archivo
conda env update -n stack-libro -f environment.yml --prune

# Recrear desde cero cuando el entorno se ha roto
conda deactivate
conda env remove -n stack-libro
conda env create -f environment.yml

# Liberar espacio de paquetes descargados que ya no se usan
conda clean --all
