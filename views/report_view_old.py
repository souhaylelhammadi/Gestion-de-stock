# views/report_view.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import sqlite3
from database import db
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
from tkinter import filedialog
import os

class ReportView:
    def __init__(self, parent_frame, user_role):
        self.parent_frame = parent_frame
        self.user_role = user_role
        self.date_debut_var = tk.StringVar()
        self.date_fin_var = tk.StringVar()
        self.report_type_var = tk.StringVar(value="ventes")
        
        # Définir les dates par défaut (mois en cours)
        today = datetime.now()
        first_day = today.replace(day=1)
        self.date_debut_var.set(first_day.strftime("%Y-%m-%d"))
        self.date_fin_var.set(today.strftime("%Y-%m-%d"))
        
        self.setup_ui()
        self.load_reports()
    
    def setup_ui(self):
        """Configurer l'interface des rapports"""
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        # Titre
        title_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        title_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(title_frame, text="Rapports et Statistiques", 
                font=("Arial", 20, "bold"), fg="#2c3e50", bg="#ecf0f1"
                ).pack(side='left')
        
        # Contrôles
        self.create_controls(title_frame)
        
        # Filtres
        self.create_filters()
        
        # Statistiques principales
        self.create_main_stats()
        
        # Graphiques et données
        self.create_content_area()
    
    def create_controls(self, parent):
        """Créer les contrôles (boutons)"""
        controls_frame = tk.Frame(parent, bg="#ecf0f1")
        controls_frame.pack(side='right')
        
        # Boutons d'action
        btn_frame = tk.Frame(controls_frame, bg="#ecf0f1")
        btn_frame.pack(side='left', padx=10)
        
        tk.Button(btn_frame, text="📈 Générer Rapport", 
                 command=self.generate_report,
                 font=("Arial", 10, "bold"), bg="#3498db", fg="white"
                 ).pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="📊 Actualiser", 
                 command=self.load_reports,
                 font=("Arial", 10), bg="#2ecc71", fg="white"
                 ).pack(side='left', padx=2)
        
        if self.user_role in ['admin', 'gerant']:
            tk.Button(btn_frame, text="📄 Export PDF", 
                     command=self.export_to_pdf,
                     font=("Arial", 10), bg="#e74c3c", fg="white"
                     ).pack(side='left', padx=2)
            
            tk.Button(btn_frame, text="📝 Export Excel", 
                     command=self.export_to_excel,
                     font=("Arial", 10), bg="#27ae60", fg="white"
                     ).pack(side='left', padx=2)
    
    def create_filters(self):
        """Créer les filtres"""
        filters_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        filters_frame.pack(fill='x', pady=10)
        
        # Type de rapport
        type_frame = tk.Frame(filters_frame, bg="#ecf0f1")
        type_frame.pack(side='left', padx=10)
        
        tk.Label(type_frame, text="Type de Rapport:", 
                font=("Arial", 10, "bold"), bg="#ecf0f1").pack(side='left')
        
        report_types = [
            ("📈 Ventes", "ventes"),
            ("📦 Achats", "achats"),
            ("💰 Chiffre d'Affaires", "ca"),
            ("📊 Performance Produits", "performance"),
            ("⚠️ Alertes Stock", "alertes")
        ]
        
        for text, value in report_types:
            tk.Radiobutton(type_frame, text=text, variable=self.report_type_var,
                          value=value, font=("Arial", 9), bg="#ecf0f1",
                          command=self.load_reports).pack(side='left', padx=5)
        
        # Période
        period_frame = tk.Frame(filters_frame, bg="#ecf0f1")
        period_frame.pack(side='left', padx=20)
        
        tk.Label(period_frame, text="Période:", 
                font=("Arial", 10, "bold"), bg="#ecf0f1").pack(side='left')
        
        # Dates
        date_frame = tk.Frame(period_frame, bg="#ecf0f1")
        date_frame.pack(side='left', padx=10)
        
        tk.Label(date_frame, text="Du:", font=("Arial", 9), bg="#ecf0f1").pack(side='left')
        tk.Entry(date_frame, textvariable=self.date_debut_var, width=12,
                font=("Arial", 9)).pack(side='left', padx=2)
        
        tk.Label(date_frame, text="Au:", font=("Arial", 9), bg="#ecf0f1").pack(side='left')
        tk.Entry(date_frame, textvariable=self.date_fin_var, width=12,
                font=("Arial", 9)).pack(side='left', padx=2)
        
        # Périodes rapides
        quick_frame = tk.Frame(period_frame, bg="#ecf0f1")
        quick_frame.pack(side='left', padx=10)
        
        periods = [
            ("Aujourd'hui", 0),
            ("7 jours", 7),
            ("30 jours", 30),
            ("Mois en cours", "month"),
            ("Trimestre", "quarter")
        ]
        
        for text, days in periods:
            tk.Button(quick_frame, text=text, font=("Arial", 8),
                     command=lambda d=days: self.set_period(d),
                     bg="#95a5a6", fg="white").pack(side='left', padx=2)
    
    def create_main_stats(self):
        """Créer les statistiques principales"""
        stats_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        stats_frame.pack(fill='x', pady=10)
        
        # Obtenir les stats globales
        stats = self.get_global_stats()
        
        # Cartes de statistiques
        cards_data = [
            ("💰 Chiffre d'Affaires", f"{stats['ca_total']:,.2f}DH", "#2ecc71"),
            ("📦 Ventes Total", str(stats['ventes_total']), "#3498db"),
            ("📊 Panier Moyen", f"{stats['panier_moyen']:,.2f}DH", "#e67e22"),
            ("📈 Croissance", f"{stats['croissance']:+.1f}%", "#9b59b6" if stats['croissance'] >= 0 else "#e74c3c"),
        ]
        
        for text, value, color in cards_data:
            card = self.create_stat_card(stats_frame, text, value, color)
            card.pack(side='left', padx=10, expand=True, fill='both')
    
    def create_stat_card(self, parent, title, value, color):
        """Créer une carte de statistique"""
        card = tk.Frame(parent, bg=color, padx=15, pady=12, relief='raised', bd=1)
        
        tk.Label(card, text=title, font=("Arial", 10, "bold"),
                bg=color, fg="white").pack()
        tk.Label(card, text=value, font=("Arial", 14, "bold"),
                bg=color, fg="white").pack()
        
        return card
    
    def create_content_area(self):
        """Créer la zone de contenu pour graphiques et données"""
        # Notebook pour onglets
        self.notebook = ttk.Notebook(self.parent_frame)
        self.notebook.pack(fill='both', expand=True, pady=10)
        
        # Onglet Graphiques avec scrollbar
        graph_container = tk.Frame(self.notebook)
        self.notebook.add(graph_container, text="📈 Graphiques")
        
        # Canvas avec scrollbar pour les graphiques
        graph_canvas = tk.Canvas(graph_container, bg="#ecf0f1")
        graph_scrollbar = ttk.Scrollbar(graph_container, orient="vertical", command=graph_canvas.yview)
        self.graph_frame = tk.Frame(graph_canvas, bg="#ecf0f1")
        
        # Configurer le scrolling
        self.graph_frame.bind("<Configure>", lambda e: graph_canvas.configure(scrollregion=graph_canvas.bbox("all")))
        graph_canvas.create_window((0, 0), window=self.graph_frame, anchor="nw", width=graph_canvas.winfo_width())
        graph_canvas.configure(yscrollcommand=graph_scrollbar.set)
        
        # Packing
        graph_scrollbar.pack(side="right", fill="y")
        graph_canvas.pack(side="left", fill="both", expand=True)
        
        # Onglet Données
        self.data_frame = tk.Frame(self.notebook, bg="#ecf0f1")
        self.notebook.add(self.data_frame, text="📊 Données Détailées")
        
        # Onglet Alertes avec scrollbar
        alert_container = tk.Frame(self.notebook)
        self.notebook.add(alert_container, text="⚠️ Alertes")
        
        # Canvas avec scrollbar pour les alertes
        alert_canvas = tk.Canvas(alert_container, bg="#ecf0f1")
        alert_scrollbar = ttk.Scrollbar(alert_container, orient="vertical", command=alert_canvas.yview)
        self.alert_frame = tk.Frame(alert_canvas, bg="#ecf0f1")
        
        # Configurer le scrolling
        self.alert_frame.bind("<Configure>", lambda e: alert_canvas.configure(scrollregion=alert_canvas.bbox("all")))
        alert_canvas.create_window((0, 0), window=self.alert_frame, anchor="nw", width=alert_canvas.winfo_width())
        alert_canvas.configure(yscrollcommand=alert_scrollbar.set)
        
        # Packing
        alert_scrollbar.pack(side="right", fill="y")
        alert_canvas.pack(side="left", fill="both", expand=True)
        
        # Configurer le redimensionnement des canvas
        graph_container.bind("<Configure>", lambda e: graph_canvas.configure(width=e.width-20))
        alert_container.bind("<Configure>", lambda e: alert_canvas.configure(width=e.width-20))
        
        # Configurer le scrolling avec la molette de la souris
        def _on_mousewheel(event, canvas):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        graph_canvas.bind_all("<MouseWheel>", lambda e: _on_mousewheel(e, graph_canvas))
        alert_canvas.bind_all("<MouseWheel>", lambda e: _on_mousewheel(e, alert_canvas))
    
    def set_period(self, period):
        """Définir une période rapide"""
        today = datetime.now()
        
        if period == 0:  # Aujourd'hui
            self.date_debut_var.set(today.strftime("%Y-%m-%d"))
            self.date_fin_var.set(today.strftime("%Y-%m-%d"))
        elif period == 7:  # 7 jours
            start_date = today - timedelta(days=7)
            self.date_debut_var.set(start_date.strftime("%Y-%m-%d"))
            self.date_fin_var.set(today.strftime("%Y-%m-%d"))
        elif period == 30:  # 30 jours
            start_date = today - timedelta(days=30)
            self.date_debut_var.set(start_date.strftime("%Y-%m-%d"))
            self.date_fin_var.set(today.strftime("%Y-%m-%d"))
        elif period == "month":  # Mois en cours
            first_day = today.replace(day=1)
            self.date_debut_var.set(first_day.strftime("%Y-%m-%d"))
            self.date_fin_var.set(today.strftime("%Y-%m-%d"))
        elif period == "quarter":  # Trimestre
            quarter_month = (today.month - 1) // 3 * 3 + 1
            first_day = today.replace(month=quarter_month, day=1)
            self.date_debut_var.set(first_day.strftime("%Y-%m-%d"))
            self.date_fin_var.set(today.strftime("%Y-%m-%d"))
        
        self.load_reports()
    
    def get_global_stats(self):
        """Obtenir les statistiques globales"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Chiffre d'affaires total
        cursor.execute("SELECT SUM(montant_total) FROM ventes WHERE statut = 'termine'")
        ca_total = cursor.fetchone()[0] or 0
        
        # Nombre total de ventes
        cursor.execute("SELECT COUNT(*) FROM ventes WHERE statut = 'termine'")
        ventes_total = cursor.fetchone()[0] or 0
        
        # Panier moyen
        panier_moyen = ca_total / ventes_total if ventes_total > 0 else 0
        
        # Croissance vs mois précédent
        cursor.execute('''
            SELECT 
                SUM(CASE WHEN strftime('%Y-%m', date_vente) = strftime('%Y-%m', 'now') THEN montant_total ELSE 0 END) as ca_mois,
                SUM(CASE WHEN strftime('%Y-%m', date_vente) = strftime('%Y-%m', 'now', '-1 month') THEN montant_total ELSE 0 END) as ca_mois_precedent
            FROM ventes 
            WHERE statut = 'termine'
        ''')
        croissance_data = cursor.fetchone()
        ca_mois = croissance_data['ca_mois'] or 0
        ca_mois_precedent = croissance_data['ca_mois_precedent'] or 0
        
        croissance = ((ca_mois - ca_mois_precedent) / ca_mois_precedent * 100) if ca_mois_precedent > 0 else 0
        
        conn.close()
        
        return {
            'ca_total': ca_total,
            'ventes_total': ventes_total,
            'panier_moyen': panier_moyen,
            'croissance': croissance
        }
    
    def load_reports(self):
        """Charger les rapports selon le type sélectionné"""
        report_type = self.report_type_var.get()
        date_debut = self.date_debut_var.get()
        date_fin = self.date_fin_var.get()
        
        try:
            if report_type == "ventes":
                self.load_sales_report(date_debut, date_fin)
            elif report_type == "achats":
                self.load_purchases_report(date_debut, date_fin)
            elif report_type == "ca":
                self.load_revenue_report(date_debut, date_fin)
            elif report_type == "performance":
                self.load_performance_report(date_debut, date_fin)
            elif report_type == "alertes":
                self.load_alerts_report()
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement du rapport: {str(e)}")
    
    def load_sales_report(self, date_debut, date_fin):
        """Charger le rapport des ventes"""
        # Nettoyer les frames
        self.clear_frames()
        
        # Créer un conteneur pour les graphiques avec scrolling
        chart_container = tk.Frame(self.graph_frame, bg='#ecf0f1')
        chart_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Données des ventes par jour
        cursor.execute('''
            SELECT DATE(date_vente) as jour, 
                   COUNT(*) as nb_ventes,
                   SUM(montant_total) as ca_jour,
                   AVG(montant_total) as panier_moyen
            FROM ventes 
            WHERE statut = 'termine'
            AND DATE(date_vente) BETWEEN ? AND ?
            GROUP BY DATE(date_vente)
            ORDER BY jour
        ''', (date_debut, date_fin))
        
        ventes_data = cursor.fetchall()
        
        if ventes_data:
            # Ajouter un titre au rapport
            title_label = tk.Label(chart_container, 
                                 text="Rapport des Ventes",
                                 font=("Arial", 16, "bold"),
                                 bg='#ecf0f1',
                                 fg='#2c3e50')
            title_label.pack(pady=(0, 20))
            
            # Préparer les données pour le graphique
            jours = [row['jour'][5:] for row in ventes_data]  # Format "MM-JJ"
            nb_ventes = [row['nb_ventes'] for row in ventes_data]
            ca_jour = [row['ca_jour'] for row in ventes_data]
            
            # Créer les graphiques
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
            
            # Graphique du nombre de ventes
            bars = ax1.bar(jours, nb_ventes, color='#3498db', alpha=0.7)
            ax1.set_title('Nombre de Ventes par Jour', fontsize=14, pad=20, fontweight='bold')
            ax1.set_ylabel('Nombre de Ventes', fontsize=12)
            ax1.grid(True, alpha=0.3)
            
            # Ajouter les valeurs sur les barres
            for bar in bars:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(height)}',
                        ha='center', va='bottom')
            
            # Graphique du chiffre d'affaires
            ax2.plot(jours, ca_jour, marker='o', color='#2ecc71', linewidth=2)
            ax2.set_title('Chiffre d\'Affaires par Jour', fontsize=14, pad=20, fontweight='bold')
            ax2.set_ylabel('Chiffre d\'Affaires (DH)', fontsize=12)
            ax2.grid(True, alpha=0.3)
            
            # Ajouter les valeurs sur les points
            for x, y in zip(jours, ca_jour):
                ax2.text(x, y, f'{y:,.0f}DH',
                        ha='center', va='bottom')
            
            # Rotation des étiquettes pour une meilleure lisibilité
            ax1.tick_params(axis='x', rotation=45)
            ax2.tick_params(axis='x', rotation=45)
            
            plt.tight_layout(pad=3.0)
            
            # Créer un frame pour le graphique avec une bordure
            graph_frame = tk.Frame(chart_container, bg='white', bd=2, relief='ridge')
            graph_frame.pack(fill='both', expand=True, padx=10, pady=10)
            
            # Intégrer dans Tkinter
            canvas = FigureCanvasTkAgg(fig, graph_frame)
            canvas.draw()
            canvas_widget = canvas.get_tk_widget()
            canvas_widget.pack(fill='both', expand=True, padx=10, pady=10)
            
            # Tableau détaillé
            self.create_sales_table(ventes_data)
        else:
            # Message si pas de données
            tk.Label(chart_container,
                    text="Aucune donnée disponible pour la période sélectionnée",
                    font=("Arial", 12),
                    bg='#ecf0f1',
                    fg='#e74c3c').pack(pady=20)
        
        conn.close()
    
    def load_purchases_report(self, date_debut, date_fin):
        """Charger le rapport des achats"""
        self.clear_frames()
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Achats par fournisseur
        cursor.execute('''
            SELECT f.nom as fournisseur,
                   COUNT(a.id) as nb_achats,
                   SUM(a.montant_total) as total_achats,
                   AVG(a.montant_total) as moyenne_achat
            FROM achats a
            LEFT JOIN fournisseurs f ON a.id_fournisseur = f.id
            WHERE a.statut = 'termine'
            AND DATE(a.date_achat) BETWEEN ? AND ?
            GROUP BY f.nom
            ORDER BY total_achats DESC
        ''', (date_debut, date_fin))
        
        achats_data = cursor.fetchall()
        
        if achats_data:
            fournisseurs = [row['fournisseur'] or 'Non spécifié' for row in achats_data]
            total_achats = [row['total_achats'] for row in achats_data]
            
            self.create_purchases_chart(fournisseurs, total_achats)
            self.create_purchases_table(achats_data)
        
        conn.close()
    
    def load_revenue_report(self, date_debut, date_fin):
        """Charger le rapport de chiffre d'affaires"""
        self.clear_frames()
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # CA par catégorie
        cursor.execute('''
            SELECT c.nom as categorie,
                   SUM(lv.quantite * lv.prix_vente) as ca_categorie,
                   COUNT(DISTINCT v.id) as nb_ventes
            FROM lignes_vente lv
            JOIN ventes v ON lv.id_vente = v.id
            JOIN produits p ON lv.id_produit = p.id
            LEFT JOIN categories c ON p.id_categorie = c.id
            WHERE v.statut = 'termine'
            AND DATE(v.date_vente) BETWEEN ? AND ?
            GROUP BY c.nom
            ORDER BY ca_categorie DESC
        ''', (date_debut, date_fin))
        
        ca_data = cursor.fetchall()
        
        if ca_data:
            categories = [row['categorie'] or 'Non catégorisé' for row in ca_data]
            ca_categories = [row['ca_categorie'] for row in ca_data]
            
            self.create_revenue_chart(categories, ca_categories)
            self.create_revenue_table(ca_data)
        
        conn.close()
    
    def load_performance_report(self, date_debut, date_fin):
        """Charger le rapport de performance des produits"""
        self.clear_frames()
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Top 10 produits les plus vendus
        cursor.execute('''
            SELECT p.nom, p.reference,
                   SUM(lv.quantite) as quantite_vendue,
                   SUM(lv.quantite * lv.prix_vente) as ca_produit,
                   c.nom as categorie
            FROM lignes_vente lv
            JOIN ventes v ON lv.id_vente = v.id
            JOIN produits p ON lv.id_produit = p.id
            LEFT JOIN categories c ON p.id_categorie = c.id
            WHERE v.statut = 'termine'
            AND DATE(v.date_vente) BETWEEN ? AND ?
            GROUP BY p.id
            ORDER BY quantite_vendue DESC
            LIMIT 10
        ''', (date_debut, date_fin))
        
        performance_data = cursor.fetchall()
        
        if performance_data:
            produits = [f"{row['nom']} ({row['reference']})" for row in performance_data]
            quantites = [row['quantite_vendue'] for row in performance_data]
            
            self.create_performance_chart(produits, quantites)
            self.create_performance_table(performance_data)
        
        conn.close()
    
    def load_alerts_report(self):
        """Charger le rapport des alertes"""
        self.clear_frames()
        
        # Créer un conteneur principal avec padding
        main_container = tk.Frame(self.alert_frame, bg='#ecf0f1')
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Titre du rapport
        title_label = tk.Label(main_container, 
                             text="⚠️ Rapport des Alertes de Stock",
                             font=("Arial", 16, "bold"),
                             bg='#ecf0f1',
                             fg='#e67e22')
        title_label.pack(pady=(0, 20))
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Statistiques des alertes en premier
        cursor.execute('''
            SELECT 
                COUNT(CASE WHEN quantite = 0 THEN 1 END) as rupture_stock,
                COUNT(CASE WHEN quantite > 0 AND quantite <= seuil_alerte THEN 1 END) as stock_bas,
                SUM(quantite * prix_achat) as valeur_stock_alerte
            FROM produits 
            WHERE quantite <= seuil_alerte
        ''')
        
        stats_alertes = cursor.fetchone()
        self.create_alerts_stats(stats_alertes)
        
        # Produits avec stock bas
        cursor.execute('''
            SELECT p.reference, p.nom, p.quantite, p.seuil_alerte,
                   c.nom as categorie, f.nom as fournisseur,
                   CASE 
                       WHEN p.quantite = 0 THEN 'RUPTURE'
                       WHEN p.quantite <= p.seuil_alerte THEN 'STOCK BAS'
                   END as niveau_alerte
            FROM produits p
            LEFT JOIN categories c ON p.id_categorie = c.id
            LEFT JOIN fournisseurs f ON p.id_fournisseur = f.id
            WHERE p.quantite <= p.seuil_alerte
            ORDER BY p.quantite ASC, p.nom
        ''')
        
        alertes_data = cursor.fetchall()
        
        if alertes_data:
            # Sous-titre pour la liste des produits
            subtitle_label = tk.Label(main_container,
                                    text="Liste des Produits en Alerte",
                                    font=("Arial", 12, "bold"),
                                    bg='#ecf0f1',
                                    fg='#2c3e50')
            subtitle_label.pack(pady=(20, 10))
            
            # Créer un cadre pour la table avec une bordure
            table_frame = tk.Frame(main_container, bg='white', bd=2, relief='ridge')
            table_frame.pack(fill='both', expand=True, pady=10)
            
            self.create_alerts_table(alertes_data, table_frame)
        else:
            # Message si pas d'alertes
            tk.Label(main_container,
                    text="Aucune alerte de stock à signaler",
                    font=("Arial", 12),
                    bg='#ecf0f1',
                    fg='#27ae60').pack(pady=20)
        
        conn.close()
    
    def clear_frames(self):
        """Nettoyer tous les frames de contenu"""
        for widget in self.graph_frame.winfo_children():
            widget.destroy()
        for widget in self.data_frame.winfo_children():
            widget.destroy()
        for widget in self.alert_frame.winfo_children():
            widget.destroy()
    
    def create_sales_chart(self, jours, nb_ventes, ca_jour):
        """Créer le graphique des ventes"""
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
        
        # Graphique du nombre de ventes
        ax1.bar(jours, nb_ventes, color='#3498db', alpha=0.7)
        ax1.set_title('Nombre de Ventes par Jour', fontweight='bold')
        ax1.set_ylabel('Nombre de Ventes')
        ax1.grid(True, alpha=0.3)
        
        # Graphique du chiffre d'affaires
        ax2.plot(jours, ca_jour, marker='o', color='#2ecc71', linewidth=2)
        ax2.set_title('Chiffre d\'Affaires par Jour', fontweight='bold')
        ax2.set_ylabel('Chiffre d\'Affaires (DH)')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Créer un frame conteneur pour le graphique
        graph_container = tk.Frame(self.graph_frame)
        graph_container.pack(fill='x', pady=10, padx=10)
        
        # Intégrer dans Tkinter
        canvas = FigureCanvasTkAgg(fig, graph_container)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both')
    
    def create_purchases_chart(self, fournisseurs, total_achats):
        """Créer le graphique des achats"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        colors = plt.cm.Set3(range(len(fournisseurs)))
        ax.pie(total_achats, labels=fournisseurs, autopct='%1.1f%%', colors=colors)
        ax.set_title('Répartition des Achats par Fournisseur', fontweight='bold')
        
        canvas = FigureCanvasTkAgg(fig, self.graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def create_revenue_chart(self, categories, ca_categories):
        """Créer le graphique du chiffre d'affaires par catégorie"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        bars = ax.barh(categories, ca_categories, color='#e67e22')
        ax.set_title('Chiffre d\'Affaires par Catégorie', fontweight='bold')
        ax.set_xlabel('Chiffre d\'Affaires (DH)')
        
        # Ajouter les valeurs sur les barres
        for bar in bars:
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2, f'{width:,.0f}DH', 
                   ha='left', va='center')
        
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, self.graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def create_performance_chart(self, produits, quantites):
        """Créer le graphique de performance des produits"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        bars = ax.barh(produits, quantites, color='#9b59b6')
        ax.set_title('Top 10 des Produits les Plus Vendus', fontweight='bold')
        ax.set_xlabel('Quantité Vendue')
        
        for bar in bars:
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2, f'{width:.0f}', 
                   ha='left', va='center')
        
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, self.graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def create_sales_table(self, data):
        """Créer le tableau détaillé des ventes"""
        columns = ("jour", "nb_ventes", "ca_jour", "panier_moyen")
        tree = ttk.Treeview(self.data_frame, columns=columns, show='headings', height=15)
        
        tree.heading("jour", text="Date")
        tree.heading("nb_ventes", text="Nb Ventes")
        tree.heading("ca_jour", text="CA Jour (DH)")
        tree.heading("panier_moyen", text="Panier Moyen (DH)")
        
        tree.column("jour", width=100)
        tree.column("nb_ventes", width=100)
        tree.column("ca_jour", width=120)
        tree.column("panier_moyen", width=120)
        
        for row in data:
            tree.insert('', tk.END, values=(
                row['jour'],
                row['nb_ventes'],
                f"{row['ca_jour']:,.2f}",
                f"{row['panier_moyen']:,.2f}"
            ))
        
        scrollbar = ttk.Scrollbar(self.data_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def create_purchases_table(self, data):
        """Créer le tableau détaillé des achats"""
        columns = ("fournisseur", "nb_achats", "total_achats", "moyenne_achat")
        tree = ttk.Treeview(self.data_frame, columns=columns, show='headings', height=15)
        
        tree.heading("fournisseur", text="Fournisseur")
        tree.heading("nb_achats", text="Nb Achats")
        tree.heading("total_achats", text="Total Achats (DH)")
        tree.heading("moyenne_achat", text="Moyenne/Achat (DH)")
        
        for row in data:
            tree.insert('', tk.END, values=(
                row['fournisseur'] or 'Non spécifié',
                row['nb_achats'],
                f"{row['total_achats']:,.2f}",
                f"{row['moyenne_achat']:,.2f}"
            ))
        
        scrollbar = ttk.Scrollbar(self.data_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def create_revenue_table(self, data):
        """Créer le tableau détaillé du CA"""
        columns = ("categorie", "ca_categorie", "nb_ventes")
        tree = ttk.Treeview(self.data_frame, columns=columns, show='headings', height=15)
        
        tree.heading("categorie", text="Catégorie")
        tree.heading("ca_categorie", text="CA Catégorie (DH)")
        tree.heading("nb_ventes", text="Nb Ventes")
        
        for row in data:
            tree.insert('', tk.END, values=(
                row['categorie'] or 'Non catégorisé',
                f"{row['ca_categorie']:,.2f}",
                row['nb_ventes']
            ))
        
        scrollbar = ttk.Scrollbar(self.data_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def create_performance_table(self, data):
        """Créer le tableau de performance des produits"""
        columns = ("produit", "reference", "categorie", "quantite_vendue", "ca_produit")
        tree = ttk.Treeview(self.data_frame, columns=columns, show='headings', height=15)
        
        tree.heading("produit", text="Produit")
        tree.heading("reference", text="Référence")
        tree.heading("categorie", text="Catégorie")
        tree.heading("quantite_vendue", text="Quantité Vendue")
        tree.heading("ca_produit", text="CA Produit (DH)")
        
        for row in data:
            tree.insert('', tk.END, values=(
                row['nom'],
                row['reference'],
                row['categorie'] or 'Non catégorisé',
                row['quantite_vendue'],
                f"{row['ca_produit']:,.2f}"
            ))
        
        scrollbar = ttk.Scrollbar(self.data_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def create_alerts_table(self, data):
        """Créer le tableau des alertes"""
        columns = ("reference", "nom", "categorie", "fournisseur", "quantite", "seuil", "niveau_alerte")
        tree = ttk.Treeview(self.alert_frame, columns=columns, show='headings', height=15)
        
        tree.heading("reference", text="Référence")
        tree.heading("nom", text="Nom du Produit")
        tree.heading("categorie", text="Catégorie")
        tree.heading("fournisseur", text="Fournisseur")
        tree.heading("quantite", text="Stock Actuel")
        tree.heading("seuil", text="Seuil Alerte")
        tree.heading("niveau_alerte", text="Niveau Alerte")
        
        tree.column("reference", width=100)
        tree.column("nom", width=200)
        tree.column("categorie", width=120)
        tree.column("fournisseur", width=150)
        tree.column("quantite", width=100)
        tree.column("seuil", width=100)
        tree.column("niveau_alerte", width=100)
        
        # Configurer les tags pour le style
        tree.tag_configure('RUPTURE', background='#f8d7da')
        tree.tag_configure('STOCK BAS', background='#fff3cd')
        
        for row in data:
            tree.insert('', tk.END, values=(
                row['reference'],
                row['nom'],
                row['categorie'] or 'Non catégorisé',
                row['fournisseur'] or 'Non spécifié',
                row['quantite'],
                row['seuil_alerte'],
                row['niveau_alerte']
            ), tags=(row['niveau_alerte'],))
        
        scrollbar = ttk.Scrollbar(self.alert_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def create_alerts_stats(self, stats):
        """Créer les statistiques des alertes"""
        stats_frame = tk.Frame(self.alert_frame, bg="#ecf0f1", pady=15, padx=10)
        stats_frame.pack(fill='x')
        
        # Titre des alertes
        title_label = tk.Label(stats_frame, text="⚠️ État des Stocks", 
                             font=("Arial", 14, "bold"), bg="#ecf0f1", fg="#e67e22")
        title_label.pack(pady=(0, 10))
        
        # Container pour les cartes d'alerte
        cards_frame = tk.Frame(stats_frame, bg="#ecf0f1")
        cards_frame.pack(fill='x')
        
        cards_data = [
            ("🔴 Rupture Stock", str(stats['rupture_stock']), "#e74c3c"),
            ("🟡 Stock Bas", str(stats['stock_bas']), "#f39c12"),
            ("💰 Valeur Stock Alert", f"{stats['valeur_stock_alerte']:,.2f}DH", "#3498db"),
        ]
        
        for text, value, color in cards_data:
            card = self.create_stat_card(cards_frame, text, value, color)
            card.pack(side='left', padx=10, expand=True, fill='both')
    
    def generate_report(self):
        """Générer un rapport complet"""
        self.load_reports()
        messagebox.showinfo("Rapport", "Rapport généré avec succès!")
    
    def export_to_pdf(self):
        """Exporter le rapport en PDF"""
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
            from reportlab.lib.units import inch
            from io import BytesIO
            import matplotlib.pyplot as plt
            
            # Demander le nom du fichier
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
                title="Exporter le rapport en PDF"
            )
            
            if not filename:
                return
                
            # Créer le document PDF
            doc = SimpleDocTemplate(filename, pagesize=A4)
            story = []
            styles = getSampleStyleSheet()
            
            # Ajouter le titre
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30
            )
            story.append(Paragraph("Rapport - " + self.report_type_var.get().title(), title_style))
            
            # Ajouter la période
            period_style = ParagraphStyle(
                'Period',
                parent=styles['Normal'],
                fontSize=12,
                spaceAfter=20
            )
            period_text = f"Période du {self.date_debut_var.get()} au {self.date_fin_var.get()}"
            story.append(Paragraph(period_text, period_style))
            
            # Sauvegarder le graphique actuel dans un buffer
            if hasattr(self, 'graph_frame') and self.graph_frame.winfo_children():
                plt.figure(figsize=(8, 6))
                
                # Récupérer les données selon le type de rapport
                if self.report_type_var.get() == "ventes":
                    self._create_sales_chart_for_pdf(story)
                elif self.report_type_var.get() == "achats":
                    self._create_purchases_chart_for_pdf(story)
                elif self.report_type_var.get() == "ca":
                    self._create_revenue_chart_for_pdf(story)
                elif self.report_type_var.get() == "performance":
                    self._create_performance_chart_for_pdf(story)
                elif self.report_type_var.get() == "alertes":
                    self._create_alerts_table_for_pdf(story)
            
            # Ajouter les données tabulaires
            self._add_table_data_to_pdf(story)
            
            # Générer le PDF
            doc.build(story)
            
            messagebox.showinfo("Export Réussi", f"Rapport exporté vers:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export PDF: {str(e)}")
            
    def _create_sales_chart_for_pdf(self, story):
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT DATE(date_vente) as jour, 
                   COUNT(*) as nb_ventes,
                   SUM(montant_total) as ca_jour
            FROM ventes 
            WHERE statut = 'termine'
            AND DATE(date_vente) BETWEEN ? AND ?
            GROUP BY DATE(date_vente)
            ORDER BY jour
        ''', (self.date_debut_var.get(), self.date_fin_var.get()))
        
        data = cursor.fetchall()
        if data:
            jours = [row['jour'][5:] for row in data]
            nb_ventes = [row['nb_ventes'] for row in data]
            ca_jour = [row['ca_jour'] for row in data]
            
            plt.figure(figsize=(8, 4))
            plt.subplot(211)
            plt.bar(jours, nb_ventes, color='#3498db')
            plt.title('Nombre de Ventes par Jour')
            plt.xticks(rotation=45)
            
            plt.subplot(212)
            plt.plot(jours, ca_jour, marker='o', color='#2ecc71')
            plt.title("Chiffre d'Affaires par Jour")
            plt.xticks(rotation=45)
            
            plt.tight_layout()
            
            # Sauvegarder le graphique
            img_data = BytesIO()
            plt.savefig(img_data, format='png', bbox_inches='tight')
            img_data.seek(0)
            
            story.append(Image(img_data, width=500, height=300))
            story.append(Spacer(1, 20))
        
        conn.close()
        
    def _add_table_data_to_pdf(self, story):
        """Ajouter les données tabulaires au PDF"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # En-têtes selon le type de rapport
        if self.report_type_var.get() == "ventes":
            cursor.execute('''
                SELECT DATE(date_vente) as jour, 
                       COUNT(*) as nb_ventes,
                       SUM(montant_total) as ca_jour,
                       AVG(montant_total) as panier_moyen
                FROM ventes 
                WHERE statut = 'termine'
                AND DATE(date_vente) BETWEEN ? AND ?
                GROUP BY DATE(date_vente)
                ORDER BY jour
            ''', (self.date_debut_var.get(), self.date_fin_var.get()))
            
            headers = ['Date', 'Nb Ventes', 'CA Jour (DH)', 'Panier Moyen (DH)']
            data = [[row['jour'], row['nb_ventes'], 
                    f"{row['ca_jour']:,.2f}", 
                    f"{row['panier_moyen']:,.2f}"] for row in cursor.fetchall()]
            
        elif self.report_type_var.get() == "alertes":
            cursor.execute('''
                SELECT p.reference, p.nom, p.quantite, p.seuil_alerte,
                       c.nom as categorie, f.nom as fournisseur,
                       CASE 
                           WHEN p.quantite = 0 THEN 'RUPTURE'
                           WHEN p.quantite <= p.seuil_alerte THEN 'STOCK BAS'
                       END as niveau_alerte
                FROM produits p
                LEFT JOIN categories c ON p.id_categorie = c.id
                LEFT JOIN fournisseurs f ON p.id_fournisseur = f.id
                WHERE p.quantite <= p.seuil_alerte
                ORDER BY p.quantite ASC, p.nom
            ''')
            
            headers = ['Référence', 'Produit', 'Stock', 'Seuil', 'Catégorie', 'Fournisseur', 'Niveau']
            data = [[row['reference'], row['nom'], row['quantite'], 
                    row['seuil_alerte'], row['categorie'] or 'N/A',
                    row['fournisseur'] or 'N/A', row['niveau_alerte']] 
                   for row in cursor.fetchall()]
        
        if data:
            # Créer le tableau
            table = Table([headers] + data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BOX', (0, 0), (-1, -1), 2, colors.black),
                ('LINEBELOW', (0, 0), (-1, 0), 2, colors.black),
            ]))
            story.append(table)
        
        conn.close()
    
    def export_to_excel(self):
        """Exporter le rapport en Excel"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="Exporter le rapport en Excel"
            )
            
            if filename:
                # Créer un DataFrame avec les données principales
                conn = db.get_connection()
                
                # Récupérer les données selon le type de rapport
                report_type = self.report_type_var.get()
                date_debut = self.date_debut_var.get()
                date_fin = self.date_fin_var.get()
                
                if report_type == "ventes":
                    query = '''
                        SELECT DATE(date_vente) as Date, 
                               COUNT(*) as "Nb Ventes",
                               SUM(montant_total) as "CA Total",
                               AVG(montant_total) as "Panier Moyen"
                        FROM ventes 
                        WHERE statut = 'termine'
                        AND DATE(date_vente) BETWEEN ? AND ?
                        GROUP BY DATE(date_vente)
                        ORDER BY Date
                    '''
                    df = pd.read_sql_query(query, conn, params=(date_debut, date_fin))
                    
                elif report_type == "performance":
                    query = '''
                        SELECT p.nom as Produit, p.reference as Reference,
                               SUM(lv.quantite) as "Quantité Vendue",
                               SUM(lv.quantite * lv.prix_vente) as "CA Produit",
                               c.nom as Catégorie
                        FROM lignes_vente lv
                        JOIN ventes v ON lv.id_vente = v.id
                        JOIN produits p ON lv.id_produit = p.id
                        LEFT JOIN categories c ON p.id_categorie = c.id
                        WHERE v.statut = 'termine'
                        AND DATE(v.date_vente) BETWEEN ? AND ?
                        GROUP BY p.id
                        ORDER BY "Quantité Vendue" DESC
                    '''
                    df = pd.read_sql_query(query, conn, params=(date_debut, date_fin))
                
                # Exporter vers Excel
                with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='Rapport', index=False)
                    
                    # Ajuster la largeur des colonnes
                    worksheet = writer.sheets['Rapport']
                    for column in worksheet.columns:
                        max_length = 0
                        column_letter = column[0].column_letter
                        for cell in column:
                            try:
                                if len(str(cell.value)) > max_length:
                                    max_length = len(str(cell.value))
                            except:
                                pass
                        adjusted_width = min(max_length + 2, 50)
                        worksheet.column_dimensions[column_letter].width = adjusted_width
                
                conn.close()
                messagebox.showinfo("Export Réussi", f"Rapport exporté vers:\n{filename}")
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de l'export Excel: {str(e)}")
    
    def export_to_html(self, filename):
        """Exporter le rapport en HTML (version simplifiée)"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Récupérer les données de base
        cursor.execute("SELECT strftime('%Y-%m-%d %H:%M:%S', 'now') as date_rapport")
        date_rapport = cursor.fetchone()['date_rapport']
        
        # Statistiques globales
        stats = self.get_global_stats()
        
        # Générer le HTML
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Rapport de Gestion - {date_rapport}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background: #2c3e50; color: white; padding: 20px; text-align: center; }}
                .stats {{ display: flex; justify-content: space-around; margin: 20px 0; }}
                .stat-card {{ background: #3498db; color: white; padding: 15px; border-radius: 5px; text-align: center; }}
                table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Rapport de Gestion de Stock</h1>
                <p>Généré le {date_rapport}</p>
            </div>
            
            <div class="stats">
                <div class="stat-card">
                    <h3>Chiffre d'Affaires Total</h3>
                    <p>{stats['ca_total']:,.2f}DH</p>
                </div>
                <div class="stat-card">
                    <h3>Nombre de Ventes</h3>
                    <p>{stats['ventes_total']}</p>
                </div>
                <div class="stat-card">
                    <h3>Panier Moyen</h3>
                    <p>{stats['panier_moyen']:,.2f}DH</p>
                </div>
            </div>
            
            <h2>Détails du Rapport</h2>
            <p>Type de rapport: {self.report_type_var.get().upper()}</p>
            <p>Période: {self.date_debut_var.get()} à {self.date_fin_var.get()}</p>
            
            <p><em>Pour des données plus détaillées, veuillez utiliser l'export Excel.</em></p>
        </body>
        </html>
        """
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        conn.close()