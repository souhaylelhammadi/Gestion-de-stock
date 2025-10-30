# utils/helpers.py
import re
import hashlib
import pandas as pd
from datetime import datetime
from datetime import datetime
import sqlite3
from database import db

# Validation
def validate_email(email):
    """Valide une adresse email"""
    if not email:
        return True
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Valide un numéro de téléphone"""
    if not phone:
        return True
    # Accepte les formats internationaux et français
    pattern = r'^(\+33|0)[1-9](\d{2}){4}$'
    return re.match(pattern, phone.replace(' ', '')) is not None

def validate_quantity(quantity):
    """Valide une quantité"""
    try:
        qty = int(quantity)
        return qty >= 0
    except (ValueError, TypeError):
        return False

def validate_price(price):
    """Valide un prix"""
    try:
        p = float(price)
        return p >= 0
    except (ValueError, TypeError):
        return False

# Formatage
def format_currency(amount):
    """Formate un montant en currency"""
    try:
        return f"{float(amount):,.2f}DH"
    except (ValueError, TypeError):
        return "0.00DH"

def format_date(date_string, format_from="%Y-%m-%d %H:%M:%S", format_to="%d/%m/%Y"):
    """Formate une date"""
    try:
        if not date_string:
            return ""
        date_obj = datetime.strptime(date_string[:19], format_from)
        return date_obj.strftime(format_to)
    except (ValueError, TypeError):
        return date_string

def format_datetime(date_string, format_from="%Y-%m-%d %H:%M:%S"):
    """Formate une date avec heure"""
    try:
        if not date_string:
            return ""
        date_obj = datetime.strptime(date_string[:19], format_from)
        return date_obj.strftime("%d/%m/%Y %H:%M")
    except (ValueError, TypeError):
        return date_string

# Génération de numéros
def generate_invoice_number():
    """Génère un numéro de facture unique"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"FACT-{timestamp}"

def generate_purchase_number():
    """Génère un numéro de bon d'achat unique"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"ACHAT-{timestamp}"

# Calculs
def calculate_tva(amount_ht, taux_tva=0.20):
    """Calcule la TVA"""
    try:
        montant_ht = float(amount_ht)
        tva = montant_ht * taux_tva
        montant_ttc = montant_ht + tva
        return {
            'ht': montant_ht,
            'tva': tva,
            'ttc': montant_ttc,
            'taux': taux_tva * 100
        }
    except (ValueError, TypeError):
        return {'ht': 0, 'tva': 0, 'ttc': 0, 'taux': taux_tva * 100}

def calculate_margin(prix_achat, prix_vente):
    """Calcule la marge"""
    try:
        achat = float(prix_achat)
        vente = float(prix_vente)
        if achat == 0:
            return 0
        marge = vente - achat
        marge_pourcentage = (marge / achat) * 100
        return {
            'marge_absolue': marge,
            'marge_pourcentage': marge_pourcentage
        }
    except (ValueError, TypeError):
        return {'marge_absolue': 0, 'marge_pourcentage': 0}

# Export de données
def export_to_excel(data, filename, sheet_name="Données"):
    """Exporte des données vers Excel"""
    try:
        if isinstance(data, list) and data:
            # Si c'est une liste de dictionnaires
            df = pd.DataFrame(data)
        else:
            df = pd.DataFrame([data])
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name=sheet_name, index=False)
            
            # Ajuster la largeur des colonnes
            worksheet = writer.sheets[sheet_name]
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        return True
    except Exception as e:
        print(f"Erreur lors de l'export Excel: {e}")
        return False

def export_to_pdf(data, filename):
    """Exporte des données vers PDF (version simplifiée)"""
    try:
        # Dans une version complète, on utiliserait reportlab
        # Pour l'instant, on crée un fichier texte formaté
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("RAPPORT D'EXPORT\n")
            f.write("=" * 50 + "\n")
            f.write(f"Généré le: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n")
            
            if isinstance(data, list):
                for i, item in enumerate(data, 1):
                    f.write(f"Élément {i}:\n")
                    for key, value in item.items():
                        f.write(f"  {key}: {value}\n")
                    f.write("\n")
            else:
                for key, value in data.items():
                    f.write(f"{key}: {value}\n")
        
        return True
    except Exception as e:
        print(f"Erreur lors de l'export PDF: {e}")
        return False

# Sécurité
def hash_password(password):
    """Hache un mot de passe (version simplifiée)"""
    # Dans un vrai système, utiliser bcrypt ou argon2
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    """Vérifie un mot de passe haché"""
    return hash_password(password) == hashed

# Logging
def log_action(user_id, action, details=None):
    """Log une action utilisateur"""
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO logs (id_user, action, details, date_action)
            VALUES (?, ?, ?, ?)
        ''', (user_id, action, details, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Erreur lors du logging: {e}")
        return False

def get_user_actions(user_id, days=30):
    """Récupère les actions d'un utilisateur"""
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT action, details, date_action
            FROM logs 
            WHERE id_user = ? 
            AND date_action >= datetime('now', ?)
            ORDER BY date_action DESC
        '''
        cursor.execute(query, (user_id, f'-{days} days'))
        actions = cursor.fetchall()
        conn.close()
        
        return [dict(action) for action in actions]
    except Exception as e:
        print(f"Erreur lors de la récupération des logs: {e}")
        return []

# Utilitaires métier
def check_stock_alert(produit_id=None, quantite=None):
    """Vérifie les alertes de stock"""
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        if produit_id:
            # Vérifier un produit spécifique
            cursor.execute('''
                SELECT nom, quantite, seuil_alerte
                FROM produits 
                WHERE id = ? AND quantite <= seuil_alerte
            ''', (produit_id,))
        else:
            # Vérifier tous les produits
            cursor.execute('''
                SELECT nom, quantite, seuil_alerte
                FROM produits 
                WHERE quantite <= seuil_alerte
                ORDER BY quantite ASC
            ''')
        
        alertes = cursor.fetchall()
        conn.close()
        
        return [dict(alerte) for alerte in alertes]
    except Exception as e:
        print(f"Erreur lors de la vérification du stock: {e}")
        return []

def get_monthly_stats(month=None, year=None):
    """Récupère les statistiques mensuelles"""
    try:
        target_month = month or datetime.now().month
        target_year = year or datetime.now().year
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Statistiques des ventes
        cursor.execute('''
            SELECT 
                COUNT(*) as nb_ventes,
                SUM(montant_total) as ca_total,
                AVG(montant_total) as panier_moyen,
                COUNT(DISTINCT client_nom) as nb_clients
            FROM ventes 
            WHERE strftime('%Y-%m', date_vente) = ?
            AND statut = 'termine'
        ''', (f"{target_year}-{target_month:02d}",))
        
        stats_ventes = cursor.fetchone()
        
        # Statistiques des achats
        cursor.execute('''
            SELECT 
                COUNT(*) as nb_achats,
                SUM(montant_total) as total_achats
            FROM achats 
            WHERE strftime('%Y-%m', date_achat) = ?
            AND statut = 'termine'
        ''', (f"{target_year}-{target_month:02d}",))
        
        stats_achats = cursor.fetchone()
        
        conn.close()
        
        return {
            'ventes': dict(stats_ventes) if stats_ventes else {},
            'achats': dict(stats_achats) if stats_achats else {}
        }
    except Exception as e:
        print(f"Erreur lors de la récupération des stats: {e}")
        return {'ventes': {}, 'achats': {}}

# Validation des données métier
def validate_product_data(data):
    """Valide les données d'un produit"""
    errors = []
    
    if not data.get('reference'):
        errors.append("La référence est obligatoire")
    
    if not data.get('nom'):
        errors.append("Le nom est obligatoire")
    
    if not validate_quantity(data.get('quantite', 0)):
        errors.append("La quantité doit être un nombre positif")
    
    if not validate_price(data.get('prix_achat', 0)):
        errors.append("Le prix d'achat doit être un nombre positif")
    
    if not validate_price(data.get('prix_vente', 0)):
        errors.append("Le prix de vente doit être un nombre positif")
    
    return errors

def validate_sale_data(data):
    """Valide les données d'une vente"""
    errors = []
    
    if not data.get('numero_facture'):
        errors.append("Le numéro de facture est obligatoire")
    
    if not data.get('lignes') or len(data['lignes']) == 0:
        errors.append("Au moins un produit doit être ajouté à la vente")
    
    return errors