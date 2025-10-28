#!/bin/bash

# Activer l'environnement virtuel
source env/bin/activate

# Configuration du mode offline
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export HF_HUB_OFFLINE=1
export TORCH_HOME="./models/torch"
export XDG_CACHE_HOME="./models/cache"

# Démarrer le serveur Django
echo "Démarrage du serveur en mode 100% offline..."
python manage.py runserver