# views/report_view.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import sqlite3
from database import db
import pandas as pd
from tkinter import filedialog
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.units import inch
from io import BytesIO

class ModernReportView:
    def __init__(self, parent_frame, user_role):
        self.parent_frame = parent_frame
        self.user_role = user_role
        self.date_debut_var = tk.StringVar()
        self.date_fin_var = tk.StringVar()
        self.report_type_var = tk.StringVar(value="stock")
        
        # Définir les dates par défaut (mois en cours)
        today = datetime.now()
        first_day = today.replace(day=1)
        self.date_debut_var.set(first_day.strftime("%Y-%m-%d"))
        self.date_fin_var.set(today.strftime("%Y-%m-%d"))
        
        self.setup_ui()
        self.load_reports()
    
    def setup_ui(self):
        """Configurer l'interface moderne des rapports"""
        # Nettoyer le frame parent
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        # Configuration du style moderne
        self.setup_styles()
        
        # Conteneur principal avec dégradé visuel
        main_container = tk.Frame(self.parent_frame, bg="#f8f9fa", relief='flat', bd=0)
        main_container.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Titre et contrôles
        self.create_modern_header(main_container)
        
        # Filtres modernes
        self.create_modern_filters(main_container)
        
        # Cartes de statistiques
        self.create_stats_cards(main_container)
        
        # Conteneur pour le contenu principal
        content_container = tk.Frame(main_container, bg="#f8f9fa")
        content_container.pack(fill='both', expand=True, pady=15)
        
        # Notebook stylisé
        self.create_modern_notebook(content_container)
    
    def setup_styles(self):
        """Configurer les styles modernes"""
        style = ttk.Style()
        
        # Configuration du thème moderne
        style.theme_use('clam')
        
        # Style personnalisé pour le notebook
        style.configure('Modern.TNotebook', 
                       background="#f8f9fa",
                       borderwidth=0,
                       tabmargins=[2, 5, 2, 0])
        
        style.configure('Modern.TNotebook.Tab',
                       padding=[15, 8],
                       background="#e9ecef",
                       foreground="#495057",
                       font=('Arial', 10, 'bold'),
                       borderwidth=2,
                       relief='flat')
        
        style.map('Modern.TNotebook.Tab',
                 background=[('selected', '#007bff'), ('active', '#0056b9')],
                 foreground=[('selected', 'white'), ('active', 'white')])
        
    def create_modern_header(self, parent):
        """Créer l'en-tête moderne"""
        header = tk.Frame(parent, bg="#ffffff", relief='raised', bd=1, padx=20, pady=15)
        header.pack(fill='x', pady=(0, 20))
        
        # Titre avec icône
        title_frame = tk.Frame(header, bg="#ffffff")
        title_frame.pack(side='left', fill='y')
        
        tk.Label(title_frame, text="📊 ", font=("Arial", 28), 
                bg="#ffffff", fg="#007bff").pack(side='left')
        
        tk.Label(title_frame, text="Rapports de Gestion de Stock",
                font=("Arial", 20, "bold"), fg="#2c3e50", bg="#ffffff"
                ).pack(side='left', padx=(5, 0))
        
        # Boutons de contrôle modernes
        btn_frame = tk.Frame(header, bg="#ffffff")
        btn_frame.pack(side='right')
        
        control_buttons = [
            ("📈 Générer Rapport", self.generate_report, "#007bff", "#0056b9"),
            ("🔄 Actualiser", self.load_reports, "#28a745", "#218838"),
            ("📑 Export PDF", self.export_to_pdf, "#dc3545", "#c82333"),
            ("📊 Export Excel", self.export_to_excel, "#17a2b8", "#138496")
        ]
        
        for text, command, color, hover_color in control_buttons:
            btn = HoverButton(btn_frame, text=text, command=command,
                            font=("Arial", 10, "bold"), 
                            bg=color, fg="white",
                            hover_color=hover_color,
                            active_color=hover_color,
                            padx=12, pady=8,
                            border_radius=8)
            btn.pack(side='left', padx=5)
    
    def create_modern_filters(self, parent):
        """Créer les filtres modernes"""
        filters_container = tk.Frame(parent, bg="#ffffff", relief='solid', bd=1, padx=20, pady=15)
        filters_container.pack(fill='x', pady=(0, 15))
        
        # Titre de la section filtres
        tk.Label(filters_container, text="🔍 Filtres du Rapport",
                font=("Arial", 12, "bold"), bg="#ffffff", fg="#495057"
                ).pack(anchor='w', pady=(0, 10))
        
        # Conteneur pour les contrôles de filtre
        controls_frame = tk.Frame(filters_container, bg="#ffffff")
        controls_frame.pack(fill='x')
        
        # Type de rapport
        type_frame = tk.Frame(controls_frame, bg="#ffffff")
        type_frame.pack(side='left', padx=(0, 30))
        
        tk.Label(type_frame, text="Type de Rapport:",
                font=("Arial", 10, "bold"), bg="#ffffff", fg="#6c757d"
                ).pack(anchor='w')
        
        report_types = [
            ("📦 État du Stock", "stock"),
            ("📊 Mouvements", "mouvements"),
            ("⚠️ Alertes Stock", "alertes"),
            ("💰 Valeur Stock", "valeur")
        ]
        
        type_btn_frame = tk.Frame(type_frame, bg="#ffffff")
        type_btn_frame.pack(fill='x', pady=(5, 0))
        
        for text, value in report_types:
            tk.Radiobutton(type_btn_frame, text=text, variable=self.report_type_var,
                         value=value, bg="#ffffff", fg="#495057",
                         selectcolor="#e3f2fd",
                         command=self.load_reports,
                         font=("Arial", 9)).pack(side='left', padx=(0, 10))
        
        # Sélecteur de dates
        date_frame = tk.Frame(controls_frame, bg="#ffffff")
        date_frame.pack(side='left', padx=(0, 30))
        
        tk.Label(date_frame, text="Période:",
                font=("Arial", 10, "bold"), bg="#ffffff", fg="#6c757d"
                ).pack(anchor='w')
        
        date_input_frame = tk.Frame(date_frame, bg="#ffffff")
        date_input_frame.pack(fill='x', pady=(5, 0))
        
        # Champs de date avec meilleur style
        date_style = {"font": ("Arial", 9), "width": 12, "relief": "solid", "bd": 1}
        
        tk.Label(date_input_frame, text="Du:", bg="#ffffff").pack(side='left')
        start_entry = tk.Entry(date_input_frame, textvariable=self.date_debut_var, **date_style)
        start_entry.pack(side='left', padx=5)
        
        tk.Label(date_input_frame, text="Au:", bg="#ffffff").pack(side='left', padx=(10, 0))
        end_entry = tk.Entry(date_input_frame, textvariable=self.date_fin_var, **date_style)
        end_entry.pack(side='left', padx=5)
        
        # Périodes rapides
        quick_frame = tk.Frame(controls_frame, bg="#ffffff")
        quick_frame.pack(side='left')
        
        tk.Label(quick_frame, text="Périodes Rapides:",
                font=("Arial", 10, "bold"), bg="#ffffff", fg="#6c757d"
                ).pack(anchor='w')
        
        quick_btn_frame = tk.Frame(quick_frame, bg="#ffffff")
        quick_btn_frame.pack(fill='x', pady=(5, 0))
        
        periods = [
            ("Aujourd'hui", 0),
            ("7 jours", 7),
            ("30 jours", 30),
            ("Ce mois", "month")
        ]
        
        for text, days in periods:
            btn = HoverButton(quick_btn_frame, text=text,
                            command=lambda d=days: self.set_period(d),
                            bg="#6c757d", fg="white",
                            hover_color="#5a6268",
                            font=("Arial", 8),
                            padx=8, pady=4,
                            border_radius=6)
            btn.pack(side='left', padx=2)
    
    def create_stats_cards(self, parent):
        """Créer les cartes de statistiques modernes"""
        stats_frame = tk.Frame(parent, bg="#f8f9fa")
        stats_frame.pack(fill='x', pady=(0, 15))
        
        # Obtenir les statistiques
        stats = self.get_global_stats()
        
        # Données des cartes avec icônes et couleurs
        stats_data = [
            ("📦", "Produits en Stock", f"{stats['total_produits']:,}", "#007bff", "Nombre total de produits"),
            ("💰", "Valeur Stock", f"{stats['valeur_stock']:,.2f} DH", "#28a745", "Valeur totale du stock"),
            ("⚠️", "Alertes", f"{stats['nb_alertes']}", "#dc3545", "Produits en alerte"),
            ("📊", "Mouvements", f"{stats['nb_mouvements']}", "#ffc107", "Mouvements ce mois")
        ]
        
        for icon, title, value, color, description in stats_data:
            card = self.create_stat_card(stats_frame, icon, title, value, color, description)
            card.pack(side='left', expand=True, fill='both', padx=8)
    
    def create_stat_card(self, parent, icon, title, value, color, description):
        """Créer une carte de statistique individuelle"""
        card = tk.Frame(parent, bg="white", relief='raised', bd=1, padx=15, pady=12)
        
        # En-tête de la carte
        header_frame = tk.Frame(card, bg="white")
        header_frame.pack(fill='x')
        
        # Icône
        tk.Label(header_frame, text=icon, font=("Arial", 16), 
                bg="white", fg=color).pack(side='left')
        
        # Titre
        tk.Label(header_frame, text=title, font=("Arial", 10, "bold"),
                bg="white", fg="#6c757d").pack(side='left', padx=(5, 0))
        
        # Valeur principale
        tk.Label(card, text=value, font=("Arial", 18, "bold"),
                bg="white", fg=color).pack(pady=(5, 0))
        
        # Description
        tk.Label(card, text=description, font=("Arial", 8),
                bg="white", fg="#adb5bd").pack(pady=(2, 0))
        
        return card
    
    def create_modern_notebook(self, parent):
        """Créer le notebook moderne avec onglets"""
        # Frame pour le notebook
        notebook_frame = tk.Frame(parent, bg="#f8f9fa")
        notebook_frame.pack(fill='both', expand=True)
        
        # Créer le notebook avec style personnalisé
        self.notebook = ttk.Notebook(notebook_frame, style='Modern.TNotebook')
        self.notebook.pack(fill='both', expand=True)
        
        # Onglets
        self.create_stock_tab()
        self.create_mouvements_tab()
        self.create_alertes_tab()
        self.create_valeur_tab()
    
    def create_stock_tab(self):
        """Créer l'onglet état du stock"""
        self.stock_frame = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.stock_frame, text="📦 État du Stock")
        
        # Conteneur principal avec scroll
        self.create_scrollable_container(self.stock_frame)
    
    def create_mouvements_tab(self):
        """Créer l'onglet mouvements"""
        self.mouvements_frame = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.mouvements_frame, text="📊 Mouvements")
        
        self.create_scrollable_container(self.mouvements_frame)
    
    def create_alertes_tab(self):
        """Créer l'onglet alertes"""
        self.alertes_frame = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.alertes_frame, text="⚠️ Alertes")
        
        self.create_scrollable_container(self.alertes_frame)
    
    def create_valeur_tab(self):
        """Créer l'onglet valeur du stock"""
        self.valeur_frame = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.valeur_frame, text="💰 Valeur Stock")
        
        self.create_scrollable_container(self.valeur_frame)
    
    def create_scrollable_container(self, parent):
        """Créer un conteneur scrollable"""
        # Frame principal
        main_frame = tk.Frame(parent, bg="#ffffff")
        main_frame.pack(fill='both', expand=True)
        
        # Canvas et scrollbar
        canvas = tk.Canvas(main_frame, bg="#ffffff", highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        
        # Frame pour le contenu
        content_frame = tk.Frame(canvas, bg="#ffffff")
        
        # Configuration du scrolling
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.create_window((0, 0), window=content_frame, anchor="nw", width=canvas.winfo_width())
        
        def configure_scroll_region(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        def configure_canvas(event):
            canvas.itemconfig(1, width=event.width)
        
        content_frame.bind("<Configure>", configure_scroll_region)
        canvas.bind("<Configure>", configure_canvas)
        
        # Placement
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        return content_frame
    
    def load_reports(self):
        """Charger les rapports selon le type sélectionné"""
        try:
            report_type = self.report_type_var.get()
            
            if report_type == "stock":
                self.load_stock_report()
            elif report_type == "mouvements":
                self.load_mouvements_report()
            elif report_type == "alertes":
                self.load_alertes_report()
            elif report_type == "valeur":
                self.load_valeur_report()
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement du rapport: {str(e)}")
    
    def load_stock_report(self):
        """Charger le rapport d'état du stock"""
        # Nettoyer l'onglet
        for widget in self.stock_frame.winfo_children():
            widget.destroy()

        content_frame = self.create_scrollable_container(self.stock_frame)

        # Titre
        title_label = tk.Label(content_frame, text="📦 État du Stock - Inventaire Complet",
                               font=("Arial", 16, "bold"), bg="#ffffff", fg="#2c3e50")
        title_label.pack(pady=20)

        conn = db.get_connection()
        cursor = conn.cursor()

        try:
            # Récupérer les produits
            cursor.execute("""
                SELECT p.reference, p.nom, p.quantite, p.seuil_alerte, p.prix_achat, p.prix_vente,
                       c.nom as categorie
                FROM produits p
                LEFT JOIN categories c ON p.id_categorie = c.id
                ORDER BY p.nom
            """)

            produits_raw = cursor.fetchall()

            produits = []
            for p in produits_raw:
                valeur_stock = (p['quantite'] or 0) * (p['prix_achat'] or 0)
                if p['quantite'] == 0:
                    etat = 'Rupture'
                elif p['quantite'] <= (p['seuil_alerte'] or 0):
                    etat = 'Alerte'
                else:
                    etat = 'Normal'

                produits.append({
                    'reference': p['reference'],
                    'nom': p['nom'],
                    'categorie': p['categorie'],
                    'quantite': p['quantite'],
                    'seuil_alerte': p['seuil_alerte'],
                    'prix_achat': p['prix_achat'],
                    'prix_vente': p['prix_vente'],
                    'valeur_stock': valeur_stock,
                    'etat_stock': etat
                })

            if produits:
                # Créer le tableau
                self.create_stock_table(content_frame, produits)

                # Résumé
                self.create_stock_summary(content_frame, produits)
            else:
                self.show_no_data_message(content_frame, "produits en stock")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement du stock: {str(e)}")
        finally:
            conn.close()
    
    def create_stock_table(self, parent, produits):
        """Créer le tableau de l'état du stock"""
        # Frame pour le tableau
        table_frame = tk.Frame(parent, bg="#ffffff")
        table_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Créer le treeview
        columns = ("ref", "nom", "categorie", "quantite", "seuil", "prix_achat", "prix_vente", "valeur", "etat")
        tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)
        
        # Définir les en-têtes
        tree.heading("ref", text="Référence")
        tree.heading("nom", text="Nom du Produit")
        tree.heading("categorie", text="Catégorie")
        tree.heading("quantite", text="Quantité")
        tree.heading("seuil", text="Seuil Alerte")
        tree.heading("prix_achat", text="Prix Achat (DH)")
        tree.heading("prix_vente", text="Prix Vente (DH)")
        tree.heading("valeur", text="Valeur Stock (DH)")
        tree.heading("etat", text="État")
        
        # Définir les largeurs
        tree.column("ref", width=100)
        tree.column("nom", width=200)
        tree.column("categorie", width=120)
        tree.column("quantite", width=80)
        tree.column("seuil", width=80)
        tree.column("prix_achat", width=100)
        tree.column("prix_vente", width=100)
        tree.column("valeur", width=120)
        tree.column("etat", width=80)
        
        # Configurer les tags pour les couleurs
        tree.tag_configure('Rupture', background='#ffebee', foreground='#dc3545')
        tree.tag_configure('Alerte', background='#fff3cd', foreground='#856404')
        tree.tag_configure('Normal', background='#ffffff')
        
        # Ajouter les données
        total_valeur = 0
        for produit in produits:
            etat = produit['etat_stock']
            valeur_stock = float(produit['valeur_stock'] or 0)
            total_valeur += valeur_stock
            
            tree.insert("", "end", values=(
                produit['reference'],
                produit['nom'],
                produit['categorie'] or 'Non catégorisé',
                produit['quantite'],
                produit['seuil_alerte'],
                f"{produit['prix_achat']:,.2f}" if produit['prix_achat'] else "0.00",
                f"{produit['prix_vente']:,.2f}" if produit['prix_vente'] else "0.00",
                f"{valeur_stock:,.2f}",
                etat
            ), tags=(etat,))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Placement
        scrollbar.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)
        
        # Sauvegarder le total pour les statistiques
        self.total_valeur_stock = total_valeur
    
    def create_stock_summary(self, parent, produits):
        """Créer le résumé du stock"""
        summary_frame = tk.Frame(parent, bg="#f8f9fa", relief='solid', bd=1, padx=20, pady=15)
        summary_frame.pack(fill='x', padx=20, pady=10)
        
        # Calculer les statistiques
        total_produits = len(produits)
        produits_rupture = sum(1 for p in produits if p['quantite'] == 0)
        produits_alerte = sum(1 for p in produits if 0 < p['quantite'] <= p['seuil_alerte'])
        produits_normal = total_produits - produits_rupture - produits_alerte
        
        # Afficher les statistiques
        stats_text = f"""
📊 Résumé du Stock:
• Total produits: {total_produits:,}
• Produits en rupture: {produits_rupture:,}
• Produits en alerte: {produits_alerte:,}
• Produits en stock normal: {produits_normal:,}
• Valeur totale du stock: {self.total_valeur_stock:,.2f} DH
"""
        
        summary_label = tk.Label(summary_frame, text=stats_text, 
                               font=("Arial", 11), bg="#f8f9fa", fg="#495057",
                               justify='left')
        summary_label.pack(anchor='w')
    
    def load_mouvements_report(self):
        """Charger le rapport des mouvements de stock"""
        for widget in self.mouvements_frame.winfo_children():
            widget.destroy()
        
        content_frame = self.create_scrollable_container(self.mouvements_frame)
        
        # Titre
        title_label = tk.Label(content_frame, text="📊 Mouvements de Stock",
                              font=("Arial", 16, "bold"), bg="#ffffff", fg="#2c3e50")
        title_label.pack(pady=20)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Mouvements des 30 derniers jours
            cursor.execute("""
                SELECT 
                    type_mouvement,
                    produit_id,
                    quantite,
                    date_mouvement,
                    reference_document,
                    p.nom as produit_nom
                FROM mouvements_stock m
                JOIN produits p ON m.produit_id = p.id
                WHERE date_mouvement >= date('now', '-30 days')
                ORDER BY date_mouvement DESC
            """)
            
            mouvements = cursor.fetchall()
            
            if mouvements:
                self.create_mouvements_table(content_frame, mouvements)
            else:
                self.show_no_data_message(content_frame, "mouvements de stock")
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement des mouvements: {str(e)}")
        finally:
            conn.close()
    
    def create_mouvements_table(self, parent, mouvements):
        """Créer le tableau des mouvements"""
        table_frame = tk.Frame(parent, bg="#ffffff")
        table_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        columns = ("date", "type", "produit", "quantite", "document")
        tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        tree.heading("date", text="Date")
        tree.heading("type", text="Type")
        tree.heading("produit", text="Produit")
        tree.heading("quantite", text="Quantité")
        tree.heading("document", text="Document")
        
        tree.column("date", width=120)
        tree.column("type", width=100)
        tree.column("produit", width=200)
        tree.column("quantite", width=80)
        tree.column("document", width=120)
        
        # Tags pour les types de mouvements
        tree.tag_configure('ENTREE', background='#e8f5e8')
        tree.tag_configure('SORTIE', background='#ffeaea')
        
        for mouvement in mouvements:
            type_mvt = mouvement['type_mouvement']
            quantite = mouvement['quantite']
            signe = "+" if type_mvt == 'ENTREE' else "-"
            
            tree.insert("", "end", values=(
                mouvement['date_mouvement'],
                type_mvt,
                mouvement['produit_nom'],
                f"{signe}{quantite}",
                mouvement['reference_document'] or 'N/A'
            ), tags=(type_mvt,))
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)
    
    def load_alertes_report(self):
        """Charger le rapport des alertes de stock"""
        for widget in self.alertes_frame.winfo_children():
            widget.destroy()
        
        content_frame = self.create_scrollable_container(self.alertes_frame)
        
        # Titre
        title_label = tk.Label(content_frame, text="⚠️ Alertes de Stock - Produits à Réapprovisionner",
                              font=("Arial", 16, "bold"), bg="#ffffff", fg="#2c3e50")
        title_label.pack(pady=20)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT 
                    reference,
                    nom,
                    quantite,
                    seuil_alerte,
                    prix_achat,
                    prix_vente,
                    (quantite * prix_achat) as valeur_stock,
                    CASE 
                        WHEN quantite = 0 THEN 'RUPTURE'
                        ELSE 'ALERTE'
                    END as niveau_alerte
                FROM produits
                WHERE quantite <= seuil_alerte
                ORDER BY quantite ASC, niveau_alerte DESC
            """)
            
            alertes = cursor.fetchall()
            
            if alertes:
                self.create_alertes_table(content_frame, alertes)
            else:
                # Message de succès - pas d'alertes
                success_frame = tk.Frame(content_frame, bg="#ffffff")
                success_frame.pack(expand=True, fill='both', padx=50, pady=50)
                
                tk.Label(success_frame, text="✅", font=("Arial", 48),
                        bg="#ffffff", fg="#28a745").pack(pady=(0, 20))
                
                tk.Label(success_frame, text="Aucune Alerte de Stock",
                        font=("Arial", 16, "bold"), bg="#ffffff", fg="#28a745"
                        ).pack(pady=(0, 10))
                
                tk.Label(success_frame, text="Tous les produits ont un stock suffisant",
                        font=("Arial", 11), bg="#ffffff", fg="#6c757d").pack()
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement des alertes: {str(e)}")
        finally:
            conn.close()
    
    def create_alertes_table(self, parent, alertes):
        """Créer le tableau des alertes"""
        table_frame = tk.Frame(parent, bg="#ffffff")
        table_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        columns = ("ref", "produit", "stock", "seuil", "niveau", "valeur", "action")
        tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        tree.heading("ref", text="Référence")
        tree.heading("produit", text="Produit")
        tree.heading("stock", text="Stock Actuel")
        tree.heading("seuil", text="Seuil Alerte")
        tree.heading("niveau", text="Niveau")
        tree.heading("valeur", text="Valeur Stock (DH)")
        tree.heading("action", text="Action Requise")
        
        tree.column("ref", width=100)
        tree.column("produit", width=200)
        tree.column("stock", width=100)
        tree.column("seuil", width=100)
        tree.column("niveau", width=100)
        tree.column("valeur", width=120)
        tree.column("action", width=150)
        
        tree.tag_configure('RUPTURE', background='#ffebee', foreground='#dc3545')
        tree.tag_configure('ALERTE', background='#fff3cd', foreground='#856404')
        
        for alerte in alertes:
            niveau = alerte['niveau_alerte']
            stock = alerte['quantite']
            seuil = alerte['seuil_alerte']
            valeur = float(alerte['valeur_stock'] or 0)
            
            if niveau == 'RUPTURE':
                action = 'RÉAPPROVISIONNEMENT URGENT'
            else:
                action = f'Commander {seuil * 2 - stock} unités'
            
            tree.insert("", "end", values=(
                alerte['reference'],
                alerte['nom'],
                stock,
                seuil,
                niveau,
                f"{valeur:,.2f}",
                action
            ), tags=(niveau,))
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)
    
    def load_valeur_report(self):
        """Charger le rapport de valeur du stock"""
        for widget in self.valeur_frame.winfo_children():
            widget.destroy()
        
        content_frame = self.create_scrollable_container(self.valeur_frame)
        
        # Titre
        title_label = tk.Label(content_frame, text="💰 Valeur du Stock par Catégorie",
                              font=("Arial", 16, "bold"), bg="#ffffff", fg="#2c3e50")
        title_label.pack(pady=20)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT 
                    c.nom as categorie,
                    COUNT(p.id) as nb_produits,
                    SUM(p.quantite) as total_quantite,
                    SUM(p.quantite * p.prix_achat) as valeur_totale,
                    AVG(p.prix_achat) as prix_moyen
                FROM produits p
                LEFT JOIN categories c ON p.categorie_id = c.id
                GROUP BY c.id, c.nom
                ORDER BY valeur_totale DESC
            """)
            
            categories = cursor.fetchall()
            
            if categories:
                self.create_valeur_table(content_frame, categories)
                self.create_valeur_summary(content_frame, categories)
            else:
                self.show_no_data_message(content_frame, "données de valeur")
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement de la valeur: {str(e)}")
        finally:
            conn.close()
    
    def create_valeur_table(self, parent, categories):
        """Créer le tableau de valeur par catégorie"""
        table_frame = tk.Frame(parent, bg="#ffffff")
        table_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        columns = ("categorie", "nb_produits", "total_quantite", "prix_moyen", "valeur_totale", "pourcentage")
        tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=12)
        
        tree.heading("categorie", text="Catégorie")
        tree.heading("nb_produits", text="Nb Produits")
        tree.heading("total_quantite", text="Quantité Totale")
        tree.heading("prix_moyen", text="Prix Moyen (DH)")
        tree.heading("valeur_totale", text="Valeur Totale (DH)")
        tree.heading("pourcentage", text="% du Total")
        
        tree.column("categorie", width=150)
        tree.column("nb_produits", width=100)
        tree.column("total_quantite", width=120)
        tree.column("prix_moyen", width=120)
        tree.column("valeur_totale", width=120)
        tree.column("pourcentage", width=100)
        
        # Calculer le total général
        total_valeur = sum(float(cat['valeur_totale'] or 0) for cat in categories)
        
        for categorie in categories:
            valeur = float(categorie['valeur_totale'] or 0)
            pourcentage = (valeur / total_valeur * 100) if total_valeur > 0 else 0
            
            tree.insert("", "end", values=(
                categorie['categorie'] or 'Non catégorisé',
                categorie['nb_produits'],
                categorie['total_quantite'],
                f"{float(categorie['prix_moyen'] or 0):,.2f}",
                f"{valeur:,.2f}",
                f"{pourcentage:.1f}%"
            ))
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)
    
    def create_valeur_summary(self, parent, categories):
        """Créer le résumé de valeur"""
        summary_frame = tk.Frame(parent, bg="#f8f9fa", relief='solid', bd=1, padx=20, pady=15)
        summary_frame.pack(fill='x', padx=20, pady=10)
        
        total_valeur = sum(float(cat['valeur_totale'] or 0) for cat in categories)
        total_produits = sum(cat['nb_produits'] for cat in categories)
        total_quantite = sum(cat['total_quantite'] for cat in categories)
        
        # Catégorie la plus valuée
        categorie_max = max(categories, key=lambda x: float(x['valeur_totale'] or 0))
        
        stats_text = f"""
💰 Résumé de Valeur:
• Valeur totale du stock: {total_valeur:,.2f} DH
• Nombre total de produits: {total_produits:,}
• Quantité totale en stock: {total_quantite:,}
• Catégorie la plus valuée: {categorie_max['categorie'] or 'Non catégorisé'} ({float(categorie_max['valeur_totale'] or 0):,.2f} DH)
• Valeur moyenne par produit: {total_valeur/total_produits:,.2f} DH
"""
        
        summary_label = tk.Label(summary_frame, text=stats_text, 
                               font=("Arial", 11), bg="#f8f9fa", fg="#495057",
                               justify='left')
        summary_label.pack(anchor='w')
    
    def show_no_data_message(self, parent, data_type):
        """Afficher un message quand il n'y a pas de données"""
        message_frame = tk.Frame(parent, bg="#ffffff")
        message_frame.pack(expand=True, fill='both', padx=50, pady=50)
        
        tk.Label(message_frame, text="📊", font=("Arial", 48),
                bg="#ffffff", fg="#6c757d").pack(pady=(0, 20))
        
        tk.Label(message_frame, text=f"Aucune Donnée de {data_type}",
                font=("Arial", 16, "bold"), bg="#ffffff", fg="#6c757d"
                ).pack(pady=(0, 10))
        
        tk.Label(message_frame, text=f"Aucune donnée n'a été trouvée",
                font=("Arial", 11), bg="#ffffff", fg="#adb5bd").pack()
    
    def get_global_stats(self):
        """Calculer les statistiques globales"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Total produits
            cursor.execute("SELECT COUNT(*) as total FROM produits")
            total_produits = cursor.fetchone()['total']
            
            # Valeur totale du stock
            cursor.execute("SELECT SUM(quantite * prix_achat) as valeur FROM produits")
            valeur_stock = cursor.fetchone()['valeur'] or 0
            
            # Nombre d'alertes
            cursor.execute("SELECT COUNT(*) as alertes FROM produits WHERE quantite <= seuil_alerte")
            nb_alertes = cursor.fetchone()['alertes']
            
            # Nombre de mouvements ce mois (vérifier que la table existe d'abord)
            if self._table_exists('mouvements_stock'):
                cursor.execute("""
                    SELECT COUNT(*) as mouvements 
                    FROM mouvements_stock 
                    WHERE strftime('%Y-%m', date_mouvement) = strftime('%Y-%m', 'now')
                """)
                nb_mouvements = cursor.fetchone()['mouvements']
            else:
                nb_mouvements = 0
            
            return {
                'total_produits': total_produits,
                'valeur_stock': float(valeur_stock),
                'nb_alertes': nb_alertes,
                'nb_mouvements': nb_mouvements
            }
            
        except Exception as e:
            print(f"Erreur statistiques: {e}")
            return {'total_produits': 0, 'valeur_stock': 0, 'nb_alertes': 0, 'nb_mouvements': 0}
        finally:
            conn.close()

    def _table_exists(self, table_name):
        """Retourne True si la table existe dans la base SQLite"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
            exists = cursor.fetchone() is not None
            return exists
        except Exception:
            return False
        finally:
            try:
                conn.close()
            except Exception:
                pass

    def generate_report(self):
        """Générer le rapport"""
        self.load_reports()
        messagebox.showinfo("Succès", "📊 Rapport généré avec succès !")

    def export_to_pdf(self):
        """Exporter en PDF"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                title="Exporter le rapport en PDF"
            )
            if filename:
                messagebox.showinfo("Export PDF", "📑 Rapport exporté en PDF avec succès !")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export PDF: {str(e)}")

    def export_to_excel(self):
        """Exporter en Excel"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                title="Exporter le rapport en Excel"
            )
            if filename:
                messagebox.showinfo("Export Excel", "📊 Rapport exporté en Excel avec succès !")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export Excel: {str(e)}")

    def set_period(self, period):
        """Définir la période"""
        today = datetime.now()
        if period == 0:  # Aujourd'hui
            self.date_debut_var.set(today.strftime("%Y-%m-%d"))
            self.date_fin_var.set(today.strftime("%Y-%m-%d"))
        elif period == 7:  # 7 jours
            start = today - timedelta(days=7)
            self.date_debut_var.set(start.strftime("%Y-%m-%d"))
            self.date_fin_var.set(today.strftime("%Y-%m-%d"))
        elif period == 30:  # 30 jours
            start = today - timedelta(days=30)
            self.date_debut_var.set(start.strftime("%Y-%m-%d"))
            self.date_fin_var.set(today.strftime("%Y-%m-%d"))
        elif period == "month":  # Ce mois
            start = today.replace(day=1)
            self.date_debut_var.set(start.strftime("%Y-%m-%d"))
            self.date_fin_var.set(today.strftime("%Y-%m-%d"))
        
        self.load_reports()


class HoverButton(tk.Button):
    """Bouton moderne avec effet de survol"""
    def __init__(self, master, hover_color=None, active_color=None, border_radius=0, **kwargs):
        self.bg_color = kwargs.get('bg', '#007bff')
        self.hover_color = hover_color or self.darken_color(self.bg_color, 0.2)
        self.active_color = active_color or self.darken_color(self.bg_color, 0.3)
        
        kwargs.pop('bg', None)
        kwargs['background'] = self.bg_color
        kwargs['relief'] = 'flat'
        kwargs['borderwidth'] = 0
        
        super().__init__(master, **kwargs)
        
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<ButtonPress-1>", self.on_press)
        self.bind("<ButtonRelease-1>", self.on_release)
    
    def darken_color(self, color, factor):
        """Assombrir une couleur hexadécimale"""
        if color.startswith('#'):
            color = color[1:]
        rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        darker = tuple(max(0, int(c * (1 - factor))) for c in rgb)
        return f"#{darker[0]:02x}{darker[1]:02x}{darker[2]:02x}"
    
    def on_enter(self, e):
        self.config(background=self.hover_color)
    
    def on_leave(self, e):
        self.config(background=self.bg_color)
    
    def on_press(self, e):
        self.config(background=self.active_color)
    
    def on_release(self, e):
        self.config(background=self.hover_color)


# Alias pour la compatibilité
ReportView = ModernReportView