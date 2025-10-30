# models/purchase.py
from datetime import datetime

class PurchaseLine:
    def __init__(self, id=None, id_achat=None, id_produit=None, quantite=0, prix_achat=0.0):
        self.id = id
        self.id_achat = id_achat
        self.id_produit = id_produit
        self.quantite = quantite
        self.prix_achat = prix_achat
    
    @classmethod
    def from_dict(cls, data):
        """Crée une ligne d'achat à partir d'un dictionnaire"""
        return cls(
            id=data.get('id'),
            id_achat=data.get('id_achat'),
            id_produit=data.get('id_produit'),
            quantite=data.get('quantite', 0),
            prix_achat=float(data.get('prix_achat', 0))
        )
    
    def to_dict(self):
        """Convertit la ligne d'achat en dictionnaire"""
        return {
            'id': self.id,
            'id_achat': self.id_achat,
            'id_produit': self.id_produit,
            'quantite': self.quantite,
            'prix_achat': self.prix_achat
        }
    
    def get_total(self):
        """Calcule le total de la ligne"""
        return self.quantite * self.prix_achat
    
    def __str__(self):
        return f"PurchaseLine(Produit: {self.id_produit}, Qty: {self.quantite}, Prix: {self.prix_achat})"

class Purchase:
    def __init__(self, id=None, numero_bon="", id_fournisseur=None, date_achat=None,
                 montant_total=0.0, statut="en_cours", lignes=None):
        self.id = id
        self.numero_bon = numero_bon
        self.id_fournisseur = id_fournisseur
        self.date_achat = date_achat or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.montant_total = montant_total
        self.statut = statut  # en_cours, termine, annule
        self.lignes = lignes or []
    
    @classmethod
    def from_dict(cls, data):
        """Crée un achat à partir d'un dictionnaire"""
        return cls(
            id=data.get('id'),
            numero_bon=data.get('numero_bon', ''),
            id_fournisseur=data.get('id_fournisseur'),
            date_achat=data.get('date_achat'),
            montant_total=float(data.get('montant_total', 0)),
            statut=data.get('statut', 'en_cours')
        )
    
    def to_dict(self):
        """Convertit l'achat en dictionnaire"""
        return {
            'id': self.id,
            'numero_bon': self.numero_bon,
            'id_fournisseur': self.id_fournisseur,
            'date_achat': self.date_achat,
            'montant_total': self.montant_total,
            'statut': self.statut
        }
    
    def add_line(self, ligne):
        """Ajoute une ligne à l'achat"""
        self.lignes.append(ligne)
        self.calculate_total()
    
    def remove_line(self, ligne_id):
        """Supprime une ligne de l'achat"""
        self.lignes = [l for l in self.lignes if l.id != ligne_id]
        self.calculate_total()
    
    def calculate_total(self):
        """Calcule le montant total de l'achat"""
        self.montant_total = sum(ligne.get_total() for ligne in self.lignes)
    
    def get_status_display(self):
        """Retourne l'affichage du statut"""
        status_display = {
            'en_cours': '🟡 En Cours',
            'termine': '🟢 Terminé',
            'annule': '🔴 Annulé'
        }
        return status_display.get(self.statut, self.statut)
    
    def is_completed(self):
        """Vérifie si l'achat est terminé"""
        return self.statut == 'termine'
    
    def can_be_modified(self):
        """Vérifie si l'achat peut être modifié"""
        return self.statut in ['en_cours']
    
    def __str__(self):
        return f"Purchase({self.numero_bon}, Montant: {self.montant_total:.2f}DH, Statut: {self.statut})"