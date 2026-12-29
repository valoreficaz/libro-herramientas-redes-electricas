# Herramientas para redes eléctricas, código del libro: Entorno .venv en Linux
# En Debian y Ubuntu, venv viene en un paquete aparte
sudo apt install python3-venv

# Crear el entorno dentro de la carpeta del proyecto y activarlo
cd mi_proyecto
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate

# Instalar y comprobar
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
which python3                    # debe terminar en .venv/bin/python3

# Salir; para borrarlo basta eliminar la carpeta .venv
deactivate
echo ".venv/" >> .gitignore
