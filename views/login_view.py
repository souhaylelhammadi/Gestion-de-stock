# views/login_view.py
import tkinter as tk
from tkinter import messagebox, ttk
import hashlib
from database import db

class LoginView:
    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success
        self.current_user = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configurer l'interface de connexion"""
        self.root.title("Système de Gestion de Stock - Connexion")
        self.root.geometry("400x300")
        self.root.resizable(False, False)
        self.center_window()

        # Frame principal
        self.main_frame = tk.Frame(self.root, bg="#ecf0f1", padx=30, pady=30)
        self.main_frame.pack(expand=True, fill='both')

        # Titre
        title_label = tk.Label(self.main_frame, text="Connexion", 
                              font=("Arial", 20, "bold"),
                              fg="#2c3e50", bg="#ecf0f1")
        title_label.pack(pady=(0, 30))

        # Formulaire
        form_frame = tk.Frame(self.main_frame, bg="#ecf0f1")
        form_frame.pack(fill='x', pady=10)

        # Nom d'utilisateur
        tk.Label(form_frame, text="Nom d'utilisateur:", 
                font=("Arial", 10), bg="#ecf0f1").pack(anchor='w')
        self.entry_username = tk.Entry(form_frame, font=("Arial", 12), width=25)
        self.entry_username.pack(fill='x', pady=(5, 15))
        self.entry_username.bind('<Return>', lambda e: self.entry_password.focus())

        # Mot de passe
        tk.Label(form_frame, text="Mot de passe:", 
                font=("Arial", 10), bg="#ecf0f1").pack(anchor='w')
        self.entry_password = tk.Entry(form_frame, font=("Arial", 12), 
                                     show="*", width=25)
        self.entry_password.pack(fill='x', pady=(5, 15))
        self.entry_password.bind('<Return>', lambda e: self.login())

        # Bouton connexion
        self.btn_login = tk.Button(form_frame, text="Se Connecter", 
                                  font=("Arial", 12, "bold"),
                                  bg="#3498db", fg="white",
                                  command=self.login)
        self.btn_login.pack(pady=20)

        # Info de test
        info_label = tk.Label(self.main_frame, 
                             text="Admin: admin / admin123",
                             font=("Arial", 8), fg="gray", bg="#ecf0f1")
        info_label.pack(side='bottom')

        self.entry_username.focus()
    
    def center_window(self):
        """Centrer la fenêtre"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def hash_password(self, password):
        """Hasher le mot de passe (basique)"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def login(self):
        """Gérer la connexion"""
        username = self.entry_username.get().strip()
        password = self.entry_password.get()
        
        if not username or not password:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs")
            return
        
        # Désactiver le bouton pendant la vérification
        self.btn_login.config(state='disabled', text="Connexion...")
        
        # Vérifier les identifiants
        conn = db.get_connection()
        cursor = conn.cursor()
        
        hashed_password = self.hash_password(password)
        cursor.execute('''
            SELECT id, username, role, nom, prenom 
            FROM users 
            WHERE username = ? AND password = ? AND actif = 1
        ''', (username, password))  # Note: Dans un vrai système, utiliser le hash
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            self.current_user = dict(user)
            self.on_login_success(self.current_user)
        else:
            messagebox.showerror("Erreur", "Nom d'utilisateur ou mot de passe incorrect")
            self.btn_login.config(state='normal', text="Se Connecter")