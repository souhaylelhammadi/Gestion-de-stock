# models/sale.py
from datetime import datetime

class SaleLine:
    def __init__(self, id=None, id_vente=None, id_produit=None, quantite=0, prix_vente=0.0):
        self.id = id
        self.id_vente = id_vente
        self.id_produit = id_produit
        self.quantite = quantite
        self.prix_vente = prix_vente
    
    @classmethod
    def from_dict(cls, data):
        """Crée une ligne de vente à partir d'un dictionnaire"""
        return cls(
            id=data.get('id'),
            id_vente=data.get('id_vente'),
            id_produit=data.get('id_produit'),
            quantite=data.get('quantite', 0),
            prix_vente=float(data.get('prix_vente', 0))
        )
    
    def to_dict(self):
        """Convertit la ligne de vente en dictionnaire"""
        return {
            'id': self.id,
            'id_vente': self.id_vente,
            'id_produit': self.id_produit,
            'quantite': self.quantite,
            'prix_vente': self.prix_vente
        }
    
    def get_total(self):
        """Calcule le total de la ligne"""
        return self.quantite * self.prix_vente
    
    def __str__(self):
        return f"SaleLine(Produit: {self.id_produit}, Qty: {self.quantite}, Prix: {self.prix_vente})"

class Sale:
    def __init__(self, id=None, numero_facture="", date_vente=None, montant_total=0.0,
                 client_nom="", client_tel="", statut="en_cours", lignes=None):
        self.id = id
        self.numero_facture = numero_facture
        self.date_vente = date_vente or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.montant_total = montant_total
        self.client_nom = client_nom
        self.client_tel = client_tel
        self.statut = statut  # en_cours, termine, annule
        self.lignes = lignes or []
    
    @classmethod
    def from_dict(cls, data):
        """Crée une vente à partir d'un dictionnaire"""
        return cls(
            id=data.get('id'),
            numero_facture=data.get('numero_facture', ''),
            date_vente=data.get('date_vente'),
            montant_total=float(data.get('montant_total', 0)),
            client_nom=data.get('client_nom', ''),
            client_tel=data.get('client_tel', ''),
            statut=data.get('statut', 'en_cours')
        )
    
    def to_dict(self):
        """Convertit la vente en dictionnaire"""
        return {
            'id': self.id,
            'numero_facture': self.numero_facture,
            'date_vente': self.date_vente,
            'montant_total': self.montant_total,
            'client_nom': self.client_nom,
            'client_tel': self.client_tel,
            'statut': self.statut
        }
    
    def add_line(self, ligne):
        """Ajoute une ligne à la vente"""
        self.lignes.append(ligne)
        self.calculate_total()
    
    def remove_line(self, ligne_id):
        """Supprime une ligne de la vente"""
        self.lignes = [l for l in self.lignes if l.id != ligne_id]
        self.calculate_total()
    
    def calculate_total(self):
        """Calcule le montant total de la vente"""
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
        """Vérifie si la vente est terminée"""
        return self.statut == 'termine'
    
    def can_be_modified(self):
        """Vérifie si la vente peut être modifiée"""
        return self.statut in ['en_cours']
    
    def get_client_info(self):
        """Retourne les informations client formatées"""
        info = []
        if self.client_nom:
            info.append(f"Client: {self.client_nom}")
        if self.client_tel:
            info.append(f"Tél: {self.client_tel}")
        return "\n".join(info) if info else "Client non spécifié"
    
    def __str__(self):
        return f"Sale({self.numero_facture}, Client: {self.client_nom}, Montant: {self.montant_total:.2f}DH)"