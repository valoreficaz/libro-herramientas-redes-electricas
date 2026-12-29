# Herramientas para redes eléctricas, código del libro: Remoto por HTTPS o SSH, y claves
# Enlazar el repositorio local con uno vacío creado en la web
git remote add origin https://github.com/<usuario>/mi_proyecto.git
git push -u origin main
git remote -v                    # https:// o git@ indica el protocolo

# Crear un par de claves y registrar la pública en la cuenta
ssh-keygen -t ed25519 -C "equipo-de-trabajo"
cat ~/.ssh/id_ed25519.pub        # copiar esta línea en la web del servidor
ssh -T git@github.com            # debe responder con el nombre de usuario

# Pasar el remoto de HTTPS a SSH
git remote set-url origin git@github.com:<usuario>/mi_proyecto.git
git remote -v
