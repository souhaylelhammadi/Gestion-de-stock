# database.py
import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self, db_name='gestion_stock.db'):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        """Obtenir une connexion à la base de données"""
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialiser toutes les tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Table des utilisateurs
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'employe',
                nom TEXT NOT NULL,
                prenom TEXT NOT NULL,
                email TEXT,
                tel TEXT,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                actif INTEGER DEFAULT 1
            )
        ''')
        
        # Table des catégories
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT UNIQUE NOT NULL,
                description TEXT,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table des fournisseurs
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fournisseurs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                contact TEXT,
                tel TEXT,
                email TEXT,
                adresse TEXT,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Table des produits
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS produits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reference TEXT UNIQUE NOT NULL,
                nom TEXT NOT NULL,
                description TEXT,
                quantite INTEGER NOT NULL DEFAULT 0,
                prix_achat REAL NOT NULL,
                prix_vente REAL NOT NULL,
                seuil_alerte INTEGER DEFAULT 5,
                id_categorie INTEGER,
                id_fournisseur INTEGER,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date_modification TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_categorie) REFERENCES categories (id),
                FOREIGN KEY (id_fournisseur) REFERENCES fournisseurs (id)
            )
        ''')
        # Ensure backward-compatible columns exist (for older DB files)
        self.ensure_table_columns(cursor, 'produits', {
            'quantite': 'INTEGER NOT NULL DEFAULT 0',
            'prix_achat': 'REAL NOT NULL DEFAULT 0.0',
            'prix_vente': 'REAL NOT NULL DEFAULT 0.0',
            'seuil_alerte': 'INTEGER DEFAULT 5',
            'id_categorie': 'INTEGER',
            'id_fournisseur': 'INTEGER',
            'date_modification': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP'
        })
        
        # Table des achats
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS achats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_bon TEXT UNIQUE NOT NULL,
                id_fournisseur INTEGER,
                date_achat TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                montant_total REAL DEFAULT 0,
                statut TEXT DEFAULT 'en_cours',
                FOREIGN KEY (id_fournisseur) REFERENCES fournisseurs (id)
            )
        ''')
        
        # Table des lignes d'achat
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS lignes_achat (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_achat INTEGER,
                id_produit INTEGER,
                quantite INTEGER NOT NULL,
                prix_achat REAL NOT NULL,
                FOREIGN KEY (id_achat) REFERENCES achats (id),
                FOREIGN KEY (id_produit) REFERENCES produits (id)
            )
        ''')
        
        # Table des ventes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ventes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_facture TEXT UNIQUE NOT NULL,
                date_vente TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                montant_total REAL DEFAULT 0,
                client_nom TEXT,
                client_tel TEXT,
                statut TEXT DEFAULT 'termine'
            )
        ''')
        
        # Table des lignes de vente
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS lignes_vente (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_vente INTEGER,
                id_produit INTEGER,
                quantite INTEGER NOT NULL,
                prix_vente REAL NOT NULL,
                FOREIGN KEY (id_vente) REFERENCES ventes (id),
                FOREIGN KEY (id_produit) REFERENCES produits (id)
            )
        ''')
        
        # Table des logs
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_user INTEGER,
                action TEXT NOT NULL,
                details TEXT,
                date_action TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_user) REFERENCES users (id)
            )
        ''')
        
        # Insérer les données par défaut
        self.insert_default_data(cursor)
        
        conn.commit()
        conn.close()
    
    def insert_default_data(self, cursor):
        """Insérer les données par défaut"""
        # Vérifier si l'admin existe déjà
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO users (username, password, role, nom, prenom, email)
                VALUES ('admin', 'admin123', 'admin', 'Admin', 'System', 'admin@system.com')
            ''')
        
        # Catégories par défaut
        default_categories = [
            ('Électronique', 'Produits électroniques'),
            ('Informatique', 'Ordinateurs et accessoires'),
            ('Bureau', 'Fournitures de bureau'),
            ('Divers', 'Autres produits')
        ]
        
        for nom, description in default_categories:
            cursor.execute('''
                INSERT OR IGNORE INTO categories (nom, description)
                VALUES (?, ?)
            ''', (nom, description))
        
        # Fournisseurs par défaut
        
        
       
    def ensure_table_columns(self, cursor, table_name, columns):
        """Ensure the given columns exist in table; add them if missing.

        columns: dict mapping column_name -> column_definition (used after ADD COLUMN)
        """
        # Get existing columns
        cursor.execute(f"PRAGMA table_info({table_name})")
        existing = {row[1] for row in cursor.fetchall()}  # row[1] is column name

        for col, definition in columns.items():
            if col not in existing:
                # SQLite supports simple ALTER TABLE ADD COLUMN
                cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {col} {definition}")

# Singleton pour la base de données
db = Database()