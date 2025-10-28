#!/bin/bash
echo "🚀 Lancement du serveur Django + React..."

# --- BACKEND (Django) ---
echo "⚙️  Activation de l'environnement virtuel..."
cd backend
source env/bin/activate

echo "▶️  Démarrage du backend Django..."
python manage.py runserver &

# --- FRONTEND (React) ---
echo "▶️  Démarrage du frontend React..."
cd ../front
npm run dev 
