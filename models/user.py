# models/user.py
from datetime import datetime

class User:
    def __init__(self, id=None, username="", password="", role="employe", 
                 nom="", prenom="", email="", tel="", date_creation=None, actif=True):
        self.id = id
        self.username = username
        self.password = password
        self.role = role
        self.nom = nom
        self.prenom = prenom
        self.email = email
        self.tel = tel
        self.date_creation = date_creation or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.actif = actif
    
    @classmethod
    def from_dict(cls, data):
        """Crée un utilisateur à partir d'un dictionnaire (comme une ligne SQLite)"""
        return cls(
            id=data.get('id'),
            username=data.get('username', ''),
            password=data.get('password', ''),
            role=data.get('role', 'employe'),
            nom=data.get('nom', ''),
            prenom=data.get('prenom', ''),
            email=data.get('email', ''),
            tel=data.get('tel', ''),
            date_creation=data.get('date_creation'),
            actif=bool(data.get('actif', True))
        )
    
    def to_dict(self):
        """Convertit l'utilisateur en dictionnaire pour la base de données"""
        return {
            'id': self.id,
            'username': self.username,
            'password': self.password,
            'role': self.role,
            'nom': self.nom,
            'prenom': self.prenom,
            'email': self.email,
            'tel': self.tel,
            'date_creation': self.date_creation,
            'actif': 1 if self.actif else 0
        }
    
    def get_full_name(self):
        """Retourne le nom complet"""
        return f"{self.prenom} {self.nom}".strip()
    
    def has_permission(self, required_role):
        """Vérifie si l'utilisateur a la permission requise"""
        role_hierarchy = {
            'invite': 0,
            'employe': 1,
            'gerant': 2,
            'admin': 3
        }
        user_level = role_hierarchy.get(self.role, 0)
        required_level = role_hierarchy.get(required_role, 0)
        return user_level >= required_level
    
    def is_active(self):
        """Vérifie si l'utilisateur est actif"""
        return self.actif
    
    def __str__(self):
        return f"User({self.username}, {self.get_full_name()}, {self.role})"