import tkinter as tk
from tkinter import messagebox, ttk
import threading
import time
import sqlite3
from datetime import datetime

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Système de Gestion de Stock")
        self.root.geometry("1200x700")
        self.root.resizable(True, True)
        
        # Initialiser la base de données
        self.init_database()
        
        # Variables pour les widgets
        self.content_container = None
        self.stock_tree = None
        self.search_entry = None
        
        self.center_window()
        self.create_login_frame()
    
    def init_database(self):
        """Initialiser la base de données SQLite"""
        self.conn = sqlite3.connect('gestion_stock.db')
        self.cursor = self.conn.cursor()
        
        # Créer la table produits si elle n'existe pas
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS produits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reference TEXT UNIQUE NOT NULL,
                nom TEXT NOT NULL,
                description TEXT,
                quantite INTEGER NOT NULL,
                prix_unitaire REAL NOT NULL,
                emplacement TEXT,
                seuil_alerte INTEGER DEFAULT 10,
                date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                date_modification TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Insérer des données d'exemple si la table est vide
        self.cursor.execute("SELECT COUNT(*) FROM produits")
        if self.cursor.fetchone()[0] == 0:
            self.insert_sample_data()
        
        self.conn.commit()
    
    def insert_sample_data(self):
        """Insérer des données d'exemple"""
        sample_products = [
            ("REF-001", "Ordinateur Portable (i7)", "Ordinateur portable gaming i7 16GB RAM", 15, 1200.00, "Aisle A1", 5),
            ("REF-002", "Moniteur 27' 4K", "Moniteur 4K 27 pouces", 42, 350.50, "Aisle A2", 10),
            ("REF-003", "Clavier Mécanique RGB", "Clavier mécanique RGB rétroéclairé", 88, 85.99, "Aisle B1", 15),
            ("REF-004", "Souris Sans Fil", "Souris ergonomique sans fil", 205, 25.00, "Aisle B2", 20),
            ("REF-005", "Disque Dur SSD 1TB", "SSD NVMe 1TB haute vitesse", 3, 75.00, "Aisle C1", 5),
        ]
        
        self.cursor.executemany('''
            INSERT INTO produits (reference, nom, description, quantite, prix_unitaire, emplacement, seuil_alerte)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', sample_products)
    
    def center_window(self):
        """Centrer la fenêtre sur l'écran"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def clear_window(self):
        """Effacer tous les widgets de la fenêtre"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def create_login_frame(self):
        """Créer l'interface de login"""
        self.clear_window()
        
        center_frame = tk.Frame(self.root)
        center_frame.pack(expand=True)
        
        main_frame = tk.Frame(center_frame, padx=40, pady=40, bg="#ecf0f1", 
                              relief='raised', bd=1)
        main_frame.pack()
        
        title_label = tk.Label(main_frame, text="Connexion au Système", 
                              font=("Arial", 18, "bold"),
                              fg="#2c3e50", bg="#ecf0f1")
        title_label.pack(pady=(0, 30))
        
        user_frame = tk.Frame(main_frame, bg="#ecf0f1")
        user_frame.pack(fill='x', pady=5)
        
        tk.Label(user_frame, text="Nom d'utilisateur:", 
                font=("Arial", 10), bg="#ecf0f1").pack(anchor='w')
        
        self.entry_user = tk.Entry(user_frame, font=("Arial", 12), width=30)
        self.entry_user.pack(fill='x', pady=(5, 0))
        self.entry_user.bind('<Return>', lambda e: self.entry_pass.focus())
        
        pass_frame = tk.Frame(main_frame, bg="#ecf0f1")
        pass_frame.pack(fill='x', pady=10)
        
        tk.Label(pass_frame, text="Mot de passe:", 
                font=("Arial", 10), bg="#ecf0f1").pack(anchor='w')
        
        self.entry_pass = tk.Entry(pass_frame, font=("Arial", 12), 
                                 show="*", width=30)
        self.entry_pass.pack(fill='x', pady=(5, 0))
        self.entry_pass.bind('<Return>', lambda e: self.login())
        
        self.login_button = tk.Button(main_frame, text="Se Connecter", 
                                    font=("Arial", 12, "bold"),
                                    bg="#3498db", fg="white",
                                    activebackground="#2980b9", activeforeground="white",
                                    relief='flat',
                                    width=20, height=1,
                                    command=self.login)
        self.login_button.pack(pady=30)
        
        info_label = tk.Label(main_frame, 
                             text="Utilisateur: admin | Mot de passe: secret123",
                             font=("Arial", 8), fg="gray", bg="#ecf0f1")
        info_label.pack(side='bottom', pady=10)
        
        self.entry_user.focus()
    
    def create_loading_frame(self):
        """Créer l'interface de chargement"""
        self.clear_window()
        
        main_frame = tk.Frame(self.root, padx=20, pady=40)
        main_frame.pack(expand=True, fill='both')
        
        loading_label = tk.Label(main_frame, text="Connexion en cours...", 
                               font=("Arial", 14, "bold"),
                               fg="#2c3e50")
        loading_label.pack(pady=(0, 20))
        
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate',
                                      length=200)
        self.progress.pack(pady=10)
        self.progress.start(10)
        
        cancel_button = tk.Button(main_frame, text="Annuler",
                                font=("Arial", 10),
                                bg="#e74c3c", fg="white",
                                activebackground="#c0392b", activeforeground="white",
                                relief='flat',
                                command=self.cancel_login)
        cancel_button.pack(pady=10)
    
    def create_dashboard_frame(self):
        """Créer l'interface du dashboard"""
        self.clear_window()
        
        main_frame = tk.Frame(self.root)
        main_frame.pack(expand=True, fill='both')

        # HEADER
        header_frame = tk.Frame(main_frame, bg="#34495e", height=50)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="Système de Gestion de Stock",
                 font=("Arial", 16, "bold"), fg="white", bg="#34495e").pack(side='left', padx=20)

        welcome_label = tk.Label(header_frame, text="Bienvenue, admin!",
                                 font=("Arial", 10), fg="#ecf0f1", bg="#34495e")
        welcome_label.pack(side='left', padx=(50, 20))
        
        logout_button = tk.Button(header_frame, text="Déconnexion",
                                font=("Arial", 10, "bold"),
                                bg="#e74c3c", fg="white",
                                activebackground="#c0392b", activeforeground="white",
                                relief='flat',
                                command=self.logout)
        logout_button.pack(side='right', padx=20)

        # BODY
        body_frame = tk.Frame(main_frame)
        body_frame.pack(expand=True, fill='both')

        # SIDEBAR
        sidebar_frame = tk.Frame(body_frame, bg="#2c3e50", width=200, relief='flat')
        sidebar_frame.pack(side='left', fill='y')
        sidebar_frame.pack_propagate(False)

        menu_items = [
            "Tableau de Bord", 
            "Gestion des Produits", 
            "Commandes", 
            "Rapports", 
            "Paramètres"
        ]
        
        tk.Frame(sidebar_frame, height=2, bg="#34495e").pack(fill='x', pady=(10, 15), padx=10)

        for item in menu_items:
            tk.Button(sidebar_frame, text=item,
                      font=("Arial", 11), fg="white", bg="#2c3e50",
                      activebackground="#34495e", activeforeground="white",
                      relief='flat', borderwidth=0,
                      padx=15, pady=8,
                      anchor='w',
                      command=lambda i=item: self.show_content(i)).pack(fill='x', pady=2)
                      
        # CONTENT AREA
        self.content_container = tk.Frame(body_frame, bg="#ecf0f1")
        self.content_container.pack(side='right', expand=True, fill='both')

        self.show_content("Tableau de Bord")
    
    def _create_stock_content(self, parent_frame):
        """Construit l'interface de gestion des produits"""
        
        # 1. Panneau de Contrôle
        control_frame = tk.Frame(parent_frame, bg=parent_frame['bg'])
        control_frame.pack(fill='x', pady=(10, 20))
        
        # Boutons CRUD
        tk.Button(control_frame, text="➕ Ajouter Produit", 
                  font=("Arial", 10, "bold"), bg="#2ecc71", fg="white", 
                  activebackground="#27ae60", relief='flat', 
                  command=self.open_add_product_dialog).pack(side='left', padx=(0, 10))
        
        tk.Button(control_frame, text="✏️ Modifier", 
                  font=("Arial", 10), bg="#f39c12", fg="white", 
                  activebackground="#d35400", relief='flat', 
                  command=self.open_edit_product_dialog).pack(side='left', padx=10)

        tk.Button(control_frame, text="🗑️ Supprimer", 
                  font=("Arial", 10), bg="#e74c3c", fg="white", 
                  activebackground="#c0392b", relief='flat', 
                  command=self.delete_product).pack(side='left', padx=10)
        
        # Barre de recherche
        search_frame = tk.Frame(control_frame, bg=parent_frame['bg'])
        search_frame.pack(side='right')
        
        tk.Label(search_frame, text="Rechercher:", 
                font=("Arial", 10), bg=parent_frame['bg']).pack(side='left', padx=(0, 5))
        
        self.search_entry = tk.Entry(search_frame, font=("Arial", 10), width=20)
        self.search_entry.pack(side='left', padx=(0, 5))
        self.search_entry.bind('<KeyRelease>', self.search_products)
        
        tk.Button(search_frame, text="🔍", 
                 font=("Arial", 10), bg="#3498db", fg="white",
                 command=self.search_products).pack(side='left')

        # 2. Treeview (Tableau)
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview.Heading", font=('Arial', 10, 'bold'), background="#bdc3c7", foreground="#2c3e50")
        style.configure("Treeview", font=('Arial', 10), rowheight=25)
        
        columns = ("id", "reference", "nom", "description", "quantite", "prix", "emplacement", "seuil")
        self.stock_tree = ttk.Treeview(parent_frame, columns=columns, show='headings', height=15)

        # Définition des en-têtes
        self.stock_tree.heading("id", text="ID")
        self.stock_tree.heading("reference", text="Référence")
        self.stock_tree.heading("nom", text="Nom du Produit")
        self.stock_tree.heading("description", text="Description")
        self.stock_tree.heading("quantite", text="Stock")
        self.stock_tree.heading("prix", text="Prix (DH)")
        self.stock_tree.heading("emplacement", text="Emplacement")
        self.stock_tree.heading("seuil", text="Seuil Alerte")
        
        # Définition des largeurs
        self.stock_tree.column("id", width=50, anchor='center')
        self.stock_tree.column("reference", width=100, anchor='center')
        self.stock_tree.column("nom", width=200, anchor='w')
        self.stock_tree.column("description", width=250, anchor='w')
        self.stock_tree.column("quantite", width=80, anchor='center')
        self.stock_tree.column("prix", width=100, anchor='e')
        self.stock_tree.column("emplacement", width=120, anchor='center')
        self.stock_tree.column("seuil", width=100, anchor='center')

        # Barre de défilement
        scrollbar = ttk.Scrollbar(parent_frame, orient=tk.VERTICAL, command=self.stock_tree.yview)
        self.stock_tree.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side='right', fill='y')
        self.stock_tree.pack(fill='both', expand=True)

        # Charger les données
        self.load_products()
    
    def load_products(self, search_term=""):
        """Charger les produits depuis la base de données"""
        # Vider le treeview
        for item in self.stock_tree.get_children():
            self.stock_tree.delete(item)
        
        # Requête SQL avec recherche
        if search_term:
            query = """
                SELECT id, reference, nom, description, quantite, prix_unitaire, emplacement, seuil_alerte
                FROM produits 
                WHERE nom LIKE ? OR reference LIKE ? OR description LIKE ?
                ORDER BY nom
            """
            search_pattern = f'%{search_term}%'
            self.cursor.execute(query, (search_pattern, search_pattern, search_pattern))
        else:
            query = """
                SELECT id, reference, nom, description, quantite, prix_unitaire, emplacement, seuil_alerte
                FROM produits 
                ORDER BY nom
            """
            self.cursor.execute(query)
        
        products = self.cursor.fetchall()
        
        # Ajouter les produits au treeview avec coloration pour stock bas
        for product in products:
            product_id, ref, nom, desc, qty, prix, emp, seuil = product
            
            # Déterminer la couleur en fonction du stock
            tags = ()
            if qty <= seuil:
                tags = ('stock_bas',)
            elif qty == 0:
                tags = ('rupture',)
            
            self.stock_tree.insert('', tk.END, values=product, tags=tags)
        
        # Configurer les couleurs
        self.stock_tree.tag_configure('stock_bas', background='#fff3cd')  # Jaune clair
        self.stock_tree.tag_configure('rupture', background='#f8d7da')    # Rouge clair
    
    def search_products(self, event=None):
        """Rechercher des produits"""
        search_term = self.search_entry.get().strip()
        self.load_products(search_term)
    
    def open_add_product_dialog(self):
        """Ouvrir la boîte de dialogue pour ajouter un produit"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Ajouter un Produit")
        dialog.geometry("500x450")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Centrer la boîte de dialogue
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (500 // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (450 // 2)
        dialog.geometry(f"500x450+{x}+{y}")
        
        # Formulaire
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(expand=True, fill='both')
        
        tk.Label(form_frame, text="Ajouter un Nouveau Produit", 
                font=("Arial", 16, "bold"), fg="#2c3e50").pack(pady=(0, 20))
        
        # Champs du formulaire
        fields = [
            ("Référence*:", "reference"),
            ("Nom du Produit*:", "nom"),
            ("Description:", "description"),
            ("Quantité*:", "quantite"),
            ("Prix Unitaire (DH)*:", "prix"),
            ("Emplacement:", "emplacement"),
            ("Seuil d'Alerte:", "seuil")
        ]
        
        entries = {}
        
        for i, (label, key) in enumerate(fields):
            frame = tk.Frame(form_frame)
            frame.pack(fill='x', pady=5)
            
            tk.Label(frame, text=label, font=("Arial", 10)).pack(anchor='w')
            
            if key in ["quantite", "seuil"]:
                entry = tk.Spinbox(frame, from_=0, to=10000, width=30, font=("Arial", 10))
            elif key == "description":
                entry = tk.Text(frame, width=50, height=3, font=("Arial", 10))
            else:
                entry = tk.Entry(frame, width=50, font=("Arial", 10))
            
            entry.pack(fill='x', pady=2)
            entries[key] = entry
        
        # Valeur par défaut pour le seuil
        entries["seuil"].delete(0, tk.END)
        entries["seuil"].insert(0, "10")
        
        # Boutons
        button_frame = tk.Frame(form_frame)
        button_frame.pack(fill='x', pady=20)
        
        tk.Button(button_frame, text="Annuler", 
                 font=("Arial", 10), bg="#95a5a6", fg="white",
                 command=dialog.destroy).pack(side='left', padx=(0, 10))
        
        tk.Button(button_frame, text="Ajouter le Produit", 
                 font=("Arial", 10, "bold"), bg="#2ecc71", fg="white",
                 command=lambda: self.add_product(entries, dialog)).pack(side='left')
    
    def add_product(self, entries, dialog):
        """Ajouter un produit à la base de données"""
        try:
            # Récupérer les valeurs
            reference = entries["reference"].get().strip()
            nom = entries["nom"].get().strip()
            description = entries["description"].get("1.0", tk.END).strip() if hasattr(entries["description"], 'get') else entries["description"].get().strip()
            quantite = int(entries["quantite"].get())
            prix = float(entries["prix"].get())
            emplacement = entries["emplacement"].get().strip()
            seuil = int(entries["seuil"].get())
            
            # Validation
            if not reference or not nom:
                messagebox.showerror("Erreur", "Les champs marqués d'un * sont obligatoires")
                return
            
            if quantite < 0 or prix < 0 or seuil < 0:
                messagebox.showerror("Erreur", "Les valeurs numériques doivent être positives")
                return
            
            # Insérer dans la base de données
            self.cursor.execute('''
                INSERT INTO produits (reference, nom, description, quantite, prix_unitaire, emplacement, seuil_alerte)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (reference, nom, description, quantite, prix, emplacement, seuil))
            
            self.conn.commit()
            
            messagebox.showinfo("Succès", "Produit ajouté avec succès!")
            dialog.destroy()
            self.load_products()  # Recharger la liste
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erreur", "Cette référence existe déjà!")
        except ValueError:
            messagebox.showerror("Erreur", "Veuillez entrer des valeurs numériques valides")
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")
    
    def open_edit_product_dialog(self):
        """Ouvrir la boîte de dialogue pour modifier un produit"""
        selected = self.stock_tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un produit à modifier")
            return
        
        # Récupérer les données du produit sélectionné
        item = self.stock_tree.item(selected[0])
        product_data = item['values']
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Modifier le Produit")
        dialog.geometry("500x450")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Centrer la boîte de dialogue
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (500 // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (450 // 2)
        dialog.geometry(f"500x450+{x}+{y}")
        
        # Formulaire
        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(expand=True, fill='both')
        
        tk.Label(form_frame, text="Modifier le Produit", 
                font=("Arial", 16, "bold"), fg="#2c3e50").pack(pady=(0, 20))
        
        # Champs du formulaire avec données existantes
        fields = [
            ("Référence*:", "reference", product_data[1]),
            ("Nom du Produit*:", "nom", product_data[2]),
            ("Description:", "description", product_data[3]),
            ("Quantité*:", "quantite", product_data[4]),
            ("Prix Unitaire (DH)*:", "prix", product_data[5]),
            ("Emplacement:", "emplacement", product_data[6]),
            ("Seuil d'Alerte:", "seuil", product_data[7])
        ]
        
        entries = {}
        
        for i, (label, key, value) in enumerate(fields):
            frame = tk.Frame(form_frame)
            frame.pack(fill='x', pady=5)
            
            tk.Label(frame, text=label, font=("Arial", 10)).pack(anchor='w')
            
            if key in ["quantite", "seuil"]:
                entry = tk.Spinbox(frame, from_=0, to=10000, width=30, font=("Arial", 10))
                entry.delete(0, tk.END)
                entry.insert(0, str(value))
            elif key == "description":
                entry = tk.Text(frame, width=50, height=3, font=("Arial", 10))
                entry.insert("1.0", value)
            else:
                entry = tk.Entry(frame, width=50, font=("Arial", 10))
                entry.insert(0, str(value))
            
            entry.pack(fill='x', pady=2)
            entries[key] = entry
        
        # Boutons
        button_frame = tk.Frame(form_frame)
        button_frame.pack(fill='x', pady=20)
        
        tk.Button(button_frame, text="Annuler", 
                 font=("Arial", 10), bg="#95a5a6", fg="white",
                 command=dialog.destroy).pack(side='left', padx=(0, 10))
        
        tk.Button(button_frame, text="Modifier le Produit", 
                 font=("Arial", 10, "bold"), bg="#f39c12", fg="white",
                 command=lambda: self.update_product(product_data[0], entries, dialog)).pack(side='left')
    
    def update_product(self, product_id, entries, dialog):
        """Mettre à jour un produit dans la base de données"""
        try:
            # Récupérer les valeurs
            reference = entries["reference"].get().strip()
            nom = entries["nom"].get().strip()
            description = entries["description"].get("1.0", tk.END).strip() if hasattr(entries["description"], 'get') else entries["description"].get().strip()
            quantite = int(entries["quantite"].get())
            prix = float(entries["prix"].get())
            emplacement = entries["emplacement"].get().strip()
            seuil = int(entries["seuil"].get())
            
            # Validation
            if not reference or not nom:
                messagebox.showerror("Erreur", "Les champs marqués d'un * sont obligatoires")
                return
            
            if quantite < 0 or prix < 0 or seuil < 0:
                messagebox.showerror("Erreur", "Les valeurs numériques doivent être positives")
                return
            
            # Mettre à jour dans la base de données
            self.cursor.execute('''
                UPDATE produits 
                SET reference=?, nom=?, description=?, quantite=?, prix_unitaire=?, emplacement=?, seuil_alerte=?, date_modification=CURRENT_TIMESTAMP
                WHERE id=?
            ''', (reference, nom, description, quantite, prix, emplacement, seuil, product_id))
            
            self.conn.commit()
            
            messagebox.showinfo("Succès", "Produit modifié avec succès!")
            dialog.destroy()
            self.load_products()  # Recharger la liste
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erreur", "Cette référence existe déjà pour un autre produit!")
        except ValueError:
            messagebox.showerror("Erreur", "Veuillez entrer des valeurs numériques valides")
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")
    
    def delete_product(self):
        """Supprimer un produit sélectionné"""
        selected = self.stock_tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un produit à supprimer")
            return
        
        item = self.stock_tree.item(selected[0])
        product_name = item['values'][2]
        
        if messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer le produit '{product_name}' ?"):
            product_id = item['values'][0]
            
            try:
                self.cursor.execute("DELETE FROM produits WHERE id=?", (product_id,))
                self.conn.commit()
                
                messagebox.showinfo("Succès", "Produit supprimé avec succès!")
                self.load_products()  # Recharger la liste
                
            except Exception as e:
                messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")
    
    def show_content(self, title):
        """Afficher le contenu du panneau sélectionné"""
        if not self.content_container:
            return

        for widget in self.content_container.winfo_children():
            widget.destroy()
            
        content_pad_frame = tk.Frame(self.content_container, padx=25, pady=25, bg="#ecf0f1")
        content_pad_frame.pack(expand=True, fill='both')

        tk.Label(content_pad_frame, text=title,
                 font=("Arial", 20, "bold"), fg="#2c3e50", bg="#ecf0f1").pack(pady=(0, 20), anchor='w')

        if title == "Tableau de Bord":
            # Statistiques du tableau de bord
            self.cursor.execute("SELECT COUNT(*), SUM(quantite), SUM(quantite * prix_unitaire) FROM produits")
            stats = self.cursor.fetchone()
            
            total_produits = stats[0] or 0
            total_stock = stats[1] or 0
            valeur_stock = stats[2] or 0
            
            self.cursor.execute("SELECT COUNT(*) FROM produits WHERE quantite <= seuil_alerte")
            alertes = self.cursor.fetchone()[0]
            
            welcome_text = tk.Label(content_pad_frame,
                                   text=f"Bienvenue dans votre système de gestion. Vous avez {total_produits} produits en stock.",
                                   font=("Arial", 12), fg="#34495e", bg="#ecf0f1")
            welcome_text.pack(pady=(0, 30), anchor='w')

            cards_frame = tk.Frame(content_pad_frame, bg="#ecf0f1")
            cards_frame.pack(fill='x', pady=10)

            # Cartes de statistiques
            cards_data = [
                ("📦 Produits", str(total_produits), "#3498db"),
                ("📊 Stock Total", str(total_stock), "#2ecc71"),
                ("💰 Valeur Stock", f"{valeur_stock:,.2f}DH", "#e67e22"),
                ("⚠️ Alertes", str(alertes), "#e74c3c")
            ]
            
            for text, value, color in cards_data:
                card = tk.Frame(cards_frame, bg=color, padx=25, pady=20,
                              relief='raised', bd=1, highlightbackground="white", highlightthickness=1)
                card.pack(side='left', padx=10, expand=True, fill='both')

                tk.Label(card, text=text, font=("Arial", 12, "bold"),
                        bg=color, fg="white").pack(pady=(0, 5))
                tk.Label(card, text=value, font=("Arial", 24, "bold"),
                        bg=color, fg="white").pack()
        
        elif title == "Gestion des Produits":
            self._create_stock_content(content_pad_frame)
        
        else:
            tk.Label(content_pad_frame, 
                     text=f"Contenu de la section '{title}' en cours de développement.",
                     font=("Arial", 12), fg="#34495e", bg="#ecf0f1").pack(pady=50)
    
    def login(self):
        """Gérer la connexion"""
        username = self.entry_user.get().strip()
        password = self.entry_pass.get()
        
        if not username or not password:
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs")
            return
        
        self.login_button.config(state='disabled', text="Connexion...")
        self.create_loading_frame()
        
        threading.Thread(target=self.process_login, 
                        args=(username, password), 
                        daemon=True).start()
    
    def process_login(self, username, password):
        """Traiter la connexion en arrière-plan"""
        time.sleep(2)
        
        if username == "admin" and password == "secret123":
            self.root.after(0, self.login_successful)
        else:
            self.root.after(0, self.login_failed)
    
    def login_successful(self):
        """Appelé quand la connexion réussit"""
        self.create_dashboard_frame()
    
    def login_failed(self):
        """Appelé quand la connexion échoue"""
        self.create_login_frame()
        messagebox.showerror("Erreur", "Nom d'utilisateur ou mot de passe incorrect")
    
    def cancel_login(self):
        """Annuler la connexion en cours"""
        self.create_login_frame()
    
    def logout(self):
        """Déconnexion et retour au login"""
        if messagebox.askyesno("Déconnexion", "Êtes-vous sûr de vouloir vous déconnecter?"):
            self.create_login_frame()
    
    def __del__(self):
        """Fermer la connexion à la base de données"""
        if hasattr(self, 'conn'):
            self.conn.close()

def main():
    root = tk.Tk()
    app = LoginApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()