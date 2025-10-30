# models/product.py
from datetime import datetime

class Product:
    def __init__(self, id=None, reference="", nom="", description="", quantite=0,
                 prix_achat=0.0, prix_vente=0.0, seuil_alerte=5, id_categorie=None,
                 id_fournisseur=None, date_creation=None, date_modification=None):
        self.id = id
        self.reference = reference
        self.nom = nom
        self.description = description
        self.quantite = quantite
        self.prix_achat = prix_achat
        self.prix_vente = prix_vente
        self.seuil_alerte = seuil_alerte
        self.id_categorie = id_categorie
        self.id_fournisseur = id_fournisseur
        self.date_creation = date_creation or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.date_modification = date_modification or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    @classmethod
    def from_dict(cls, data):
        """Crée un produit à partir d'un dictionnaire"""
        return cls(
            id=data.get('id'),
            reference=data.get('reference', ''),
            nom=data.get('nom', ''),
            description=data.get('description', ''),
            quantite=data.get('quantite', 0),
            prix_achat=float(data.get('prix_achat', 0)),
            prix_vente=float(data.get('prix_vente', 0)),
            seuil_alerte=data.get('seuil_alerte', 5),
            id_categorie=data.get('id_categorie'),
            id_fournisseur=data.get('id_fournisseur'),
            date_creation=data.get('date_creation'),
            date_modification=data.get('date_modification')
        )
    
    def to_dict(self):
        """Convertit le produit en dictionnaire"""
        return {
            'id': self.id,
            'reference': self.reference,
            'nom': self.nom,
            'description': self.description,
            'quantite': self.quantite,
            'prix_achat': self.prix_achat,
            'prix_vente': self.prix_vente,
            'seuil_alerte': self.seuil_alerte,
            'id_categorie': self.id_categorie,
            'id_fournisseur': self.id_fournisseur,
            'date_creation': self.date_creation,
            'date_modification': self.date_modification
        }
    
    def get_stock_status(self):
        """Retourne le statut du stock"""
        if self.quantite == 0:
            return "rupture", "🔴 Rupture de stock"
        elif self.quantite <= self.seuil_alerte:
            return "alerte", "🟡 Stock faible"
        else:
            return "normal", "🟢 Stock normal"
    
    def get_valeur_stock(self):
        """Calcule la valeur du stock en prix d'achat"""
        return self.quantite * self.prix_achat
    
    def update_quantity(self, new_quantity, reason=""):
        """Met à jour la quantité et la date de modification"""
        self.quantite = new_quantity
        self.date_modification = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def is_low_stock(self):
        """Vérifie si le stock est faible"""
        return self.quantite <= self.seuil_alerte
    
    def __str__(self):
        return f"Product({self.reference}, {self.nom}, Stock: {self.quantite})"