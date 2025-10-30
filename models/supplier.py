# models/supplier.py
from datetime import datetime

class Supplier:
    def __init__(self, id=None, nom="", contact="", tel="", email="", 
                 adresse="", date_creation=None):
        self.id = id
        self.nom = nom
        self.contact = contact
        self.tel = tel
        self.email = email
        self.adresse = adresse
        self.date_creation = date_creation or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    @classmethod
    def from_dict(cls, data):
        """Crée un fournisseur à partir d'un dictionnaire"""
        return cls(
            id=data.get('id'),
            nom=data.get('nom', ''),
            contact=data.get('contact', ''),
            tel=data.get('tel', ''),
            email=data.get('email', ''),
            adresse=data.get('adresse', ''),
            date_creation=data.get('date_creation')
        )
    
    def to_dict(self):
        """Convertit le fournisseur en dictionnaire"""
        return {
            'id': self.id,
            'nom': self.nom,
            'contact': self.contact,
            'tel': self.tel,
            'email': self.email,
            'adresse': self.adresse,
            'date_creation': self.date_creation
        }
    
    def get_contact_info(self):
        """Retourne les informations de contact formatées"""
        info = []
        if self.contact:
            info.append(f"Contact: {self.contact}")
        if self.tel:
            info.append(f"Tél: {self.tel}")
        if self.email:
            info.append(f"Email: {self.email}")
        return "\n".join(info)
    
    def __str__(self):
        return f"Supplier({self.nom})"