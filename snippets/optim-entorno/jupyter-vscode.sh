# Herramientas para redes eléctricas, código del libro: Entorno del libro en Jupyter y en VS Code
# Registrar el entorno como núcleo de Jupyter, una sola vez
conda activate stack-libro
python3 -m pip install ipykernel
python3 -m ipykernel install --user --name stack-libro --display-name "Python (stack-libro)"

# Ver y borrar núcleos registrados
jupyter kernelspec list
jupyter kernelspec uninstall stack-libro

# VS Code: fijar el intérprete del proyecto en .vscode/settings.json
# {
#   "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python"
# }
