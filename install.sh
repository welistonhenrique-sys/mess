#!/bin/bash

echo "[+] Instalando MESS..."

python3 -m venv mess_env
source mess_env/bin/activate

pip install -r requirements.txt

echo '#!/bin/bash
source '"$(pwd)"'/mess_env/bin/activate
python3 '"$(pwd)"'/recon6.py "$@"' > mess

chmod +x mess
sudo mv mess /usr/local/bin/

echo "[+] Instalado! Use: mess"
