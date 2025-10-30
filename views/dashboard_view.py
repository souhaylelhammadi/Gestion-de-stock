# views/dashboard_view.py
import tkinter as tk
from tkinter import ttk
from database import db
from views.category_view import CategoryView
class DashboardView:
    def __init__(self, root, user, on_logout, show_section):
        self.root = root
        self.user = user
        self.on_logout = on_logout
        self.show_section = show_section
        
        self.setup_ui()
        self.load_stats()
    
    def setup_ui(self):
        """Configurer l'interface du dashboard"""
        self.root.title(f"Système de Gestion de Stock - Bienvenue {self.user['prenom']}")
        self.root.geometry("1200x700")
        self.root.state('zoomed')  # Plein écran
        
        # Frame principal
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(expand=True, fill='both')
        
        # Header
        self.create_header()
        
        # Body
        self.create_body()
    
    def create_header(self):
        """Créer l'en-tête"""
        header_frame = tk.Frame(self.main_frame, bg="#34495e", height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        # Titre
        title_label = tk.Label(header_frame, text="Système de Gestion de Stock", 
                              font=("Arial", 18, "bold"), fg="white", bg="#34495e")
        title_label.pack(side='left', padx=20)
        
        # Info utilisateur
        user_info = tk.Label(header_frame, 
                           text=f"{self.user['prenom']} {self.user['nom']} ({self.user['role']})",
                           font=("Arial", 11), fg="#ecf0f1", bg="#34495e")
        user_info.pack(side='left', padx=20)
        
        # Boutons header
        btn_frame = tk.Frame(header_frame, bg="#34495e")
        btn_frame.pack(side='right', padx=20)
        
        if self.user['role'] == 'admin':
            tk.Button(btn_frame, text="Gestion Utilisateurs", 
                     font=("Arial", 10), bg="#9b59b6", fg="white",
                     command=lambda: self.show_section("utilisateurs")).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="Déconnexion", 
                 font=("Arial", 10), bg="#e74c3c", fg="white",
                 command=self.on_logout).pack(side='left', padx=5)
    
    def create_body(self):
        """Créer le corps avec sidebar et content"""
        body_frame = tk.Frame(self.main_frame)
        body_frame.pack(expand=True, fill='both')
        
        # Sidebar
        self.create_sidebar(body_frame)
        
        # Content area
        self.content_frame = tk.Frame(body_frame, bg="#ecf0f1")
        self.content_frame.pack(side='right', expand=True, fill='both')
        
        # Afficher le tableau de bord par défaut
        self.show_dashboard()
    
    def create_sidebar(self, parent):
        """Créer la barre latérale"""
        sidebar_frame = tk.Frame(parent, bg="#2c3e50", width=250)
        sidebar_frame.pack(side='left', fill='y')
        sidebar_frame.pack_propagate(False)
        
        # Menu items
        menu_items = [
            ("📊 Tableau de Bord", "dashboard"),
            ("📦 Produits", "produits"),
            ("📁 Catégories", "categories"),
            ("🚚 Fournisseurs", "fournisseurs"),
            ("💰 Achats", "achats"),
            ("🛒 Ventes", "ventes"),
            ("📈 Rapports", "rapports"),
        ]
        
        # Titre sidebar
        tk.Label(sidebar_frame, text="MENU PRINCIPAL", 
                font=("Arial", 12, "bold"), fg="#bdc3c7", bg="#2c3e50"
                ).pack(pady=20)
        
        # Boutons menu
        for text, section in menu_items:
            btn = tk.Button(sidebar_frame, text=text, 
                          font=("Arial", 11), fg="white", bg="#2c3e50",
                          relief='flat', anchor='w',
                          command=lambda s=section: self.show_section(s))
            btn.pack(fill='x', padx=10, pady=2)
    
    def show_dashboard(self):
        """Afficher le tableau de bord"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        content_pad = tk.Frame(self.content_frame, padx=20, pady=20, bg="#ecf0f1")
        content_pad.pack(expand=True, fill='both')
        
        # Titre
        tk.Label(content_pad, text="Tableau de Bord", 
                font=("Arial", 24, "bold"), fg="#2c3e50", bg="#ecf0f1"
                ).pack(anchor='w', pady=(0, 20))
        
        # Cartes de statistiques
        self.create_stat_cards(content_pad)
        
        # Alertes stock bas
        self.create_alerts(content_pad)
    
    def create_stat_cards(self, parent):
        """Créer les cartes de statistiques"""
        cards_frame = tk.Frame(parent, bg="#ecf0f1")
        cards_frame.pack(fill='x', pady=10)
        
        stats = self.get_stats()
        cards_data = [
            ("📦 Produits", stats['total_produits'], "#3498db"),
            ("💰 Valeur Stock", f"{stats['valeur_stock']:,.2f}DH", "#2ecc71"),
            ("⚠️ Alertes Stock", stats['alertes_stock'], "#e74c3c"),
            ("🛒 Ventes du Mois", stats['ventes_mois'], "#e67e22"),
        ]
        
        for text, value, color in cards_data:
            card = self.create_stat_card(cards_frame, text, value, color)
            card.pack(side='left', padx=10, expand=True, fill='both')
    
    def create_stat_card(self, parent, title, value, color):
        """Créer une carte de statistique"""
        card = tk.Frame(parent, bg=color, padx=20, pady=15, relief='raised', bd=1)
        
        tk.Label(card, text=title, font=("Arial", 12, "bold"),
                bg=color, fg="white").pack()
        tk.Label(card, text=str(value), font=("Arial", 24, "bold"),
                bg=color, fg="white").pack()
        
        return card
    
    def create_alerts(self, parent):
        """Créer la section des alertes"""
        alert_frame = tk.Frame(parent, bg="#ecf0f1")
        alert_frame.pack(fill='both', expand=True, pady=20)
        
        tk.Label(alert_frame, text="📢 Alertes Stock Bas", 
                font=("Arial", 16, "bold"), fg="#2c3e50", bg="#ecf0f1"
                ).pack(anchor='w', pady=(0, 10))
        
        # Treeview pour les alertes
        columns = ("produit", "quantite", "seuil", "statut")
        tree = ttk.Treeview(alert_frame, columns=columns, show='headings', height=8)
        
        tree.heading("produit", text="Produit")
        tree.heading("quantite", text="Quantité")
        tree.heading("seuil", text="Seuil Alerte")
        tree.heading("statut", text="Statut")
        
        tree.column("produit", width=300)
        tree.column("quantite", width=100)
        tree.column("seuil", width=100)
        tree.column("statut", width=150)
        
        # Remplir avec les données
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.nom, p.quantite, p.seuil_alerte,
                   CASE 
                       WHEN p.quantite = 0 THEN 'RUPTURE'
                       WHEN p.quantite <= p.seuil_alerte THEN 'STOCK BAS'
                   END as statut
            FROM produits p
            WHERE p.quantite <= p.seuil_alerte
            ORDER BY p.quantite ASC
        ''')
        
        for row in cursor.fetchall():
            tree.insert('', tk.END, values=row)
        
        conn.close()
        
        scrollbar = ttk.Scrollbar(alert_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def get_stats(self):
        """Obtenir les statistiques"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Total produits
        cursor.execute("SELECT COUNT(*) FROM produits")
        total_produits = cursor.fetchone()[0]
        
        # Valeur du stock
        cursor.execute("SELECT SUM(quantite * prix_achat) FROM produits")
        valeur_stock = cursor.fetchone()[0] or 0
        
        # Alertes stock
        cursor.execute("SELECT COUNT(*) FROM produits WHERE quantite <= seuil_alerte")
        alertes_stock = cursor.fetchone()[0]
        
        # Ventes du mois
        cursor.execute('''
            SELECT COUNT(*) FROM ventes 
            WHERE strftime('%Y-%m', date_vente) = strftime('%Y-%m', 'now')
        ''')
        ventes_mois = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_produits': total_produits,
            'valeur_stock': valeur_stock,
            'alertes_stock': alertes_stock,
            'ventes_mois': ventes_mois
        }
    
    def load_stats(self):
        """Charger les statistiques (pour mise à jour)"""
        # Peut être utilisé pour rafraîchir les stats
        pass