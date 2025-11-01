from pathlib import Path
from PyInstaller.__main__ import run

block_cipher = None

# Chemin du projet
project_path = Path(__file__).parent
main_script = str(project_path / 'main.py')

# Fichiers et dossiers à inclure
datas = [
    ('views', 'views'),
    ('models', 'models'),
    ('utils', 'utils'),
    ('gestion_stock.db', '.')  # Inclure la base de données si elle existe
]

# Configuration de l'exécutable
run([
    main_script,
    '--name=Gestion de Stock',  # Nom de l'exécutable
    '--onefile',  # Créer un seul fichier exe
    '--windowed',  # Mode fenêtré (pas de console)
    '--clean',  # Nettoyer les fichiers temporaires
    '--add-data=' + ';'.join(str(src) + ';' + dst for src, dst in datas),  # Ajouter les fichiers
    '--icon=NONE',  # Pas d'icône pour l'instant
    '--noconfirm',  # Ne pas demander de confirmation pour écraser les fichiers
])