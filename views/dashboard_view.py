# views/dashboard_view.py
import tkinter as tk
from tkinter import ttk
from database import db
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime, timedelta
import calendar
import numpy as np
from collections import defaultdict

class DashboardView:
    def __init__(self, root, user, on_logout, show_section):
        self.root = root
        self.user = user
        self.on_logout = on_logout
        self.show_section = show_section
        
        self.setup_ui()
        self.load_stats()
    
    def setup_ui(self):
        self.root.title(f"Système de Gestion de Stock - Bienvenue {self.user['prenom']}")
        self.root.geometry("1200x700")
        self.root.state('zoomed')
        
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(expand=True, fill='both')
        
        self.create_header()
        self.create_body()
    
    def create_header(self):
        header_frame = tk.Frame(self.main_frame, bg="#34495e", height=60)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="Système de Gestion de Stock", 
                font=("Arial", 18, "bold"), fg="white", bg="#34495e").pack(side='left', padx=20)
        
        tk.Label(header_frame, 
                text=f"{self.user['prenom']} {self.user['nom']} ({self.user['role']})",
                font=("Arial", 11), fg="#ecf0f1", bg="#34495e").pack(side='left', padx=20)
        
        btn_frame = tk.Frame(header_frame, bg="#34495e")
        btn_frame.pack(side='right', padx=20)
        
        if self.user['role'] == 'admin':
            tk.Button(btn_frame, text="Gestion Utilisateurs", font=("Arial", 10), bg="#9b59b6", fg="white",
                     command=lambda: self.show_section("utilisateurs")).pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="Déconnexion", font=("Arial", 10), bg="#e74c3c", fg="white",
                 command=self.on_logout).pack(side='left', padx=5)
    
    def create_body(self):
        body_frame = tk.Frame(self.main_frame)
        body_frame.pack(expand=True, fill='both')
        
        self.create_sidebar(body_frame)
        
        self.content_frame = tk.Frame(body_frame, bg="#ecf0f1")
        self.content_frame.pack(side='right', expand=True, fill='both')
        
        self.show_dashboard()
    
    def create_sidebar(self, parent):
        sidebar_frame = tk.Frame(parent, bg="#2c3e50", width=230)
        sidebar_frame.pack(side='left', fill='y')
        sidebar_frame.pack_propagate(False)
        
        tk.Label(sidebar_frame, text="MENU PRINCIPAL", font=("Arial", 12, "bold"), fg="#bdc3c7", bg="#2c3e50").pack(pady=20)
        
        menu_items = [
            ("Tableau de Bord", "dashboard"),
            ("Produits", "produits"),
            ("Catégories", "categories"),
            ("Fournisseurs", "fournisseurs"),
            ("Achats", "achats"),
            ("Ventes", "ventes"),
            ("Rapports", "rapports"),
        ]
        
        for text, section in menu_items:
            tk.Button(sidebar_frame, text=text, font=("Arial", 11), fg="white", bg="#2c3e50",
                     relief='flat', anchor='w',
                     command=lambda s=section: self.show_section(s)).pack(fill='x', padx=8, pady=2)
    
    def show_dashboard(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        content_pad = tk.Frame(self.content_frame, padx=20, pady=20, bg="#ecf0f1")
        content_pad.pack(expand=True, fill='both')
        
        tk.Label(content_pad, text="Tableau de Bord", font=("Arial", 24, "bold"), fg="#2c3e50", bg="#ecf0f1"
                ).pack(anchor='w', pady=(0, 20))
        
        self.create_stat_cards(content_pad)
        self.create_timeseries_graph(content_pad)
    
    def create_stat_cards(self, parent):
        cards_frame = tk.Frame(parent, bg="#ecf0f1")
        cards_frame.pack(fill='x', pady=10)
        
        stats = self.get_stats()
        cards_data = [
            ("Produits", stats['total_produits'], "#3498db"),
            ("Valeur Stock", f"{stats['valeur_stock']:,.2f}€", "#2ecc71"),
            ("Ventes du Mois", stats['ventes_mois'], "#e67e22"),
        ]
        
        for text, value, color in cards_data:
            card = tk.Frame(cards_frame, bg=color, padx=20, pady=15, relief='raised', bd=1)
            tk.Label(card, text=text, font=("Arial", 12, "bold"), bg=color, fg="white").pack()
            tk.Label(card, text=str(value), font=("Arial", 24, "bold"), bg=color, fg="white").pack()
            card.pack(side='left', padx=10, expand=True, fill='both')
    
    def create_timeseries_graph(self, parent):
        """Deux graphiques côte à côte, 2 courbes chacun: (Produits vs Fournisseurs) et (Achats vs Ventes)."""
        frame = tk.Frame(parent, bg="#ecf0f1")
        frame.pack(fill='both', expand=True, pady=20)

        # Get timeseries for current month by default (adapts to 28-31 days)
        labels, series = self.get_dashboard_timeseries_data()
        tk.Label(frame, text=f"Évolution sur {len(labels)} jours", font=("Arial", 16, "bold"), fg="#2c3e50", bg="#ecf0f1").pack(anchor='w', pady=(0, 10))

        # Indices pour x et espacement des ticks
        x_idx = list(range(len(labels)))
        tick_step = max(1, len(labels) // 10)  # ~10 labels max

        # Créer 2 graphes côte à côte
        fig, axes = plt.subplots(1, 2, figsize=(12, 4), dpi=100)
        fig.patch.set_facecolor('#ecf0f1')

        color_map = {
            'Produits ajoutés': '#1f77b4',
            'Fournisseurs ajoutés': '#9467bd',
            'Achats': '#2ca02c',
            'Ventes': '#ff7f0e',
        }

        # Gauche: Produits vs Fournisseurs
        ax_left = axes[0]
        ax_left.set_facecolor('#ffffff')
        ax_left.grid(True, linestyle='--', alpha=0.5)
        ax_left.plot(x_idx, series.get('Produits ajoutés', []), label='Produits ajoutés', marker='o', linewidth=2, color=color_map['Produits ajoutés'])
        ax_left.plot(x_idx, series.get('Fournisseurs ajoutés', []), label='Fournisseurs ajoutés', marker='o', linewidth=2, color=color_map['Fournisseurs ajoutés'])
        ax_left.set_title('Produits vs Fournisseurs', fontweight='bold')
        ax_left.set_xlabel('Date')
        ax_left.set_ylabel('Nombre')
        ax_left.set_xticks(x_idx[::tick_step])
        ax_left.set_xticklabels(labels[::tick_step], rotation=45)
        ax_left.legend(loc='upper left')

        # Droite: Achats vs Ventes
        ax_right = axes[1]
        ax_right.set_facecolor('#ffffff')
        ax_right.grid(True, linestyle='--', alpha=0.5)
        ax_right.plot(x_idx, series.get('Achats', []), label='Achats', marker='o', linewidth=2, color=color_map['Achats'])
        ax_right.plot(x_idx, series.get('Ventes', []), label='Ventes', marker='o', linewidth=2, color=color_map['Ventes'])
        ax_right.set_title('Achats vs Ventes', fontweight='bold')
        ax_right.set_xlabel('Date')
        ax_right.set_ylabel('Nombre')
        ax_right.set_xticks(x_idx[::tick_step])
        ax_right.set_xticklabels(labels[::tick_step], rotation=45)
        ax_right.legend(loc='upper left')

        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def get_stock_evolution_data(self):
        """Récupère l'historique des produits en alerte sur 30 jours"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # 1. Produits en alerte
        cursor.execute("""
            SELECT id, nom FROM produits
            WHERE quantite <= seuil_alerte
            ORDER BY quantite ASC
        """)
        alertes = cursor.fetchall()
        if not alertes:
            conn.close()
            return {}
        
        produit_ids = [p[0] for p in alertes]
        noms = {p[0]: p[1] for p in alertes}
        
        # 2. Historique
        placeholders = ','.join('?' for _ in produit_ids)
        cursor.execute(f"""
            SELECT produit_id, date_change, quantite_apres
            FROM stock_history
            WHERE produit_id IN ({placeholders})
              AND date_change >= date('now', '-30 days')
            ORDER BY date_change
        """, produit_ids)
        
        rows = cursor.fetchall()
        conn.close()
        
        # 3. Construire les données
        data = defaultdict(lambda: [None] * 30)
        for prod_id, date_str, qty in rows:
            try:
                dt = datetime.strptime(date_str.split('.')[0], "%Y-%m-%d %H:%M:%S")
                days_ago = (datetime.now() - dt).days
                if 0 <= days_ago < 30:
                    data[prod_id][29 - days_ago] = qty
            except:
                continue
        
        # Remplir les trous
        result = {}
        for prod_id, values in data.items():
            filled = []
            last = None
            for v in values:
                if v is not None:
                    last = v
                filled.append(last if last is not None else 0)
            result[noms[prod_id]] = filled
        
        return result

    def get_dashboard_timeseries_data(self, days=None):
        """Retourne labels (dates) et séries (dict name -> liste de valeurs).

        Par défaut (days=None) on affiche les jours du mois courant (28/29/30/31)
        afin que les courbes s'adaptent à la longueur du mois en cours. Si `days`
        est fourni, on affiche les derniers `days` jours comme avant.
        """
        now = datetime.now()
        if days is None:
            # Use full current month length
            year = now.year
            month = now.month
            month_days = calendar.monthrange(year, month)[1]
            start_dt = datetime(year, month, 1)
            end_dt = datetime(year, month, month_days)
            days = month_days
        else:
            end_dt = now
            start_dt = end_dt - timedelta(days=days - 1)

        # labels are day/month for each day in the range
        labels = [(start_dt + timedelta(days=i)).strftime('%d/%m') for i in range(days)]

        # Préparer les bacs par date ISO (YYYY-MM-DD)
        date_keys = [(start_dt + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(days)]
        produits_map = {k: 0 for k in date_keys}
        fournisseurs_map = {k: 0 for k in date_keys}
        achats_map = {k: 0 for k in date_keys}
        ventes_map = {k: 0 for k in date_keys}

        conn = db.get_connection()
        c = conn.cursor()

        # Produits ajoutés
        c.execute(
            """
            SELECT strftime('%Y-%m-%d', date_creation) as d, COUNT(*)
            FROM produits
            WHERE date_creation >= date(?) AND date_creation <= date(?)
            GROUP BY d
            """,
            (start_dt.strftime('%Y-%m-%d'), end_dt.strftime('%Y-%m-%d')),
        )
        for d, count in c.fetchall():
            if d in produits_map:
                produits_map[d] = count

        # Fournisseurs ajoutés
        c.execute(
            """
            SELECT strftime('%Y-%m-%d', date_creation) as d, COUNT(*)
            FROM fournisseurs
            WHERE date_creation >= date(?) AND date_creation <= date(?)
            GROUP BY d
            """,
            (start_dt.strftime('%Y-%m-%d'), end_dt.strftime('%Y-%m-%d')),
        )
        for d, count in c.fetchall():
            if d in fournisseurs_map:
                fournisseurs_map[d] = count

        # Achats terminés
        # Prefer using mouvements_stock (if present) because some projects record
        # purchases/sales as stock movements. Fall back to table `achats`/`ventes`.
        c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='mouvements_stock'")
        if c.fetchone():
            c.execute(
                """
                SELECT strftime('%Y-%m-%d', date_mouvement) as d, COUNT(*)
                FROM mouvements_stock
                WHERE type_operation='achat' AND date_mouvement >= date(?) AND date_mouvement <= date(?)
                GROUP BY d
                """,
                (start_dt.strftime('%Y-%m-%d'), end_dt.strftime('%Y-%m-%d')),
            )
        else:
            c.execute(
                """
                SELECT strftime('%Y-%m-%d', date_achat) as d, COUNT(*)
                FROM achats
                WHERE statut='termine' AND date_achat >= date(?) AND date_achat <= date(?)
                GROUP BY d
                """,
                (start_dt.strftime('%Y-%m-%d'), end_dt.strftime('%Y-%m-%d')),
            )
        for d, count in c.fetchall():
            if d in achats_map:
                achats_map[d] = count

        # Ventes terminées
        # Use mouvements_stock for ventes if available, else fall back to ventes table
        c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='mouvements_stock'")
        if c.fetchone():
            c.execute(
                """
                SELECT strftime('%Y-%m-%d', date_mouvement) as d, COUNT(*)
                FROM mouvements_stock
                WHERE type_operation='vente' AND date_mouvement >= date(?) AND date_mouvement <= date(?)
                GROUP BY d
                """,
                (start_dt.strftime('%Y-%m-%d'), end_dt.strftime('%Y-%m-%d')),
            )
        else:
            c.execute(
                """
                SELECT strftime('%Y-%m-%d', date_vente) as d, COUNT(*)
                FROM ventes
                WHERE statut='termine' AND date_vente >= date(?) AND date_vente <= date(?)
                GROUP BY d
                """,
                (start_dt.strftime('%Y-%m-%d'), end_dt.strftime('%Y-%m-%d')),
            )
        for d, count in c.fetchall():
            if d in ventes_map:
                ventes_map[d] = count

        conn.close()

        # Ordonner selon labels
        to_values = lambda m: [m[dk] for dk in date_keys]
        series = {
            'Produits ajoutés': to_values(produits_map),
            'Achats': to_values(achats_map),
            'Fournisseurs ajoutés': to_values(fournisseurs_map),
            'Ventes': to_values(ventes_map),
        }

        return labels, series
    
    def get_stats(self):
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM produits")
        total_produits = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(quantite * prix_achat) FROM produits")
        valeur_stock = cursor.fetchone()[0] or 0
        
        cursor.execute("""
            SELECT COUNT(*) FROM ventes 
            WHERE strftime('%Y-%m', date_vente) = strftime('%Y-%m', 'now')
        """)
        ventes_mois = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_produits': total_produits,
            'valeur_stock': valeur_stock,
            'ventes_mois': ventes_mois
        }
    
    def load_stats(self):
        pass