import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import sqlite3
from database import db
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import cm
import logging

class ReportView:
    def __init__(self, parent_frame, user_role="admin"):
        self.parent_frame = parent_frame
        self.user_role = user_role
        self.date_debut_var = tk.StringVar(value=(datetime.now().replace(day=1)).strftime("%Y-%m-%d"))
        self.date_fin_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.report_type_var = tk.StringVar(value="dashboard")

        self.setup_ui()
        self.load_dashboard()

    def setup_ui(self):
        for widget in self.parent_frame.winfo_children():
            widget.destroy()

        main = tk.Frame(self.parent_frame, bg="#f8f9fa")
        main.pack(fill="both", expand=True, padx=20, pady=20)

        # === HEADER ===
        header = tk.Frame(main, bg="white", relief="raised", bd=1)
        header.pack(fill="x", pady=(0, 15))
        tk.Label(header, text="Rapports & Analyses", font=("Arial", 20, "bold"), bg="white", fg="#2c3e50").pack(side="left", padx=20, pady=15)
        tk.Button(header, text="Actualiser", bg="#28a745", fg="white", font=("Arial", 9, "bold"),
                  command=self.refresh).pack(side="right", padx=10, pady=10)

        # === FILTRES ===
        filters = tk.LabelFrame(main, text="Filtres", bg="white", fg="#495057", font=("Arial", 10, "bold"))
        filters.pack(fill="x", pady=(0, 15))

        row = tk.Frame(filters, bg="white")
        row.pack(fill="x", padx=15, pady=10)

        # Type de rapport
        tk.Label(row, text="Rapport :", bg="white", fg="#6c757d").pack(side="left")
        types = [
            ("Tableau de bord", "dashboard"),
            ("Produits", "produits"),
            ("Ventes", "ventes"),
            ("Achats", "achats"),
            ("Mouvements", "mouvements"),
            ("Utilisateurs", "utilisateurs")
        ]
        for text, val in types:
            tk.Radiobutton(row, text=text, variable=self.report_type_var, value=val, bg="white",
                           command=self.on_report_change).pack(side="left", padx=5)

        # Période
        tk.Label(row, text=" | Période :", bg="white", fg="#6c757d").pack(side="left", padx=(20, 5))
        tk.Entry(row, textvariable=self.date_debut_var, width=12).pack(side="left", padx=2)
        tk.Label(row, text="→", bg="white").pack(side="left")
        tk.Entry(row, textvariable=self.date_fin_var, width=12).pack(side="left", padx=2)

        # Boutons rapides
        for txt, days in [("Aujourd'hui", 0), ("7j", 7), ("30j", 30), ("Mois", "month")]:
            tk.Button(row, text=txt, width=5, command=lambda d=days: self.set_period(d)).pack(side="left", padx=2)

        # === ACTIONS ===
        actions = tk.Frame(main, bg="#f8f9fa")
        actions.pack(fill="x", pady=(0, 15))
        tk.Button(actions, text="PDF", bg="#dc3545", fg="white", font=("Arial", 10, "bold"),
                  command=self.export_pdf).pack(side="right", padx=5)
        tk.Button(actions, text="Excel", bg="#17a2b8", fg="white", font=("Arial", 10, "bold"),
                  command=self.export_excel).pack(side="right", padx=5)

        # === CONTENU ===
        self.content = tk.Frame(main, bg="white", relief="sunken", bd=1)
        self.content.pack(fill="both", expand=True)

    def on_report_change(self):
        self.load_content()

    def refresh(self):
        self.load_content()

    def set_period(self, period):
        today = datetime.now()
        if period == 0:
            start = end = today
        elif period == 7:
            start = today - timedelta(days=7)
            end = today
        elif period == 30:
            start = today - timedelta(days=30)
            end = today
        elif period == "month":
            start = today.replace(day=1)
            end = today
        self.date_debut_var.set(start.strftime("%Y-%m-%d"))
        self.date_fin_var.set(end.strftime("%Y-%m-%d"))
        self.load_content()

    def load_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

        report = self.report_type_var.get()
        if report == "dashboard":
            self.load_dashboard()
        elif report == "produits":
            self.load_produits()
        elif report == "ventes":
            self.load_ventes()
        elif report == "achats":
            self.load_achats()
        elif report == "mouvements":
            self.load_mouvements()
        # section alertes supprimée
        elif report == "utilisateurs":
            self.load_utilisateurs()

    # ==================== RAPPORTS ====================

    def load_dashboard(self):
        """Rapport dashboard moderne avec KPIs et sous-tableaux sous forme analytics."""
        for widget in self.content.winfo_children():
            widget.destroy()

        frame = tk.Frame(self.content, bg="white")
        frame.pack(fill="both", expand=True, padx=20, pady=16)

        # ==== KPI CARDS ==== #
        kpis = self.get_kpis()
        kpi_defs = [
            ("Total Produits", f"{kpis['total_produits']}", "#007bff"),
            ("Valeur Stock", f"{kpis['valeur_stock']:.2f} DH", "#28a745"),
            ("Ventes", f"{kpis['nb_ventes']} | {kpis['montant_ventes']:.2f} DH", "#17a2b8"),
            ("Achats", f"{kpis['nb_achats']} | {kpis['montant_achats']:.2f} DH", "#6f42c1"),
        ]
        kpi_frame = tk.Frame(frame, bg="white")
        kpi_frame.pack(fill="x", pady=12)
        for i, (title, value, color) in enumerate(kpi_defs):
            card = tk.Frame(kpi_frame, bg=color, padx=18, pady=10, bd=0, relief="flat")
            tk.Label(card, text=title, font=("Arial", 11, "bold"), bg=color, fg="white").pack()
            tk.Label(card, text=value, font=("Arial", 14, "bold"), bg=color, fg="white").pack()
            card.pack(side='left', padx=10, anchor='n')

        # ==== SOUS-SECTION TABLES ====
        content2 = tk.Frame(frame, bg="white")
        content2.pack(fill="both", expand=True, pady=(8, 0))

        # Ventes par jour
        tk.Label(content2, text="Ventes par Jour", font=("Arial", 13, "bold"), fg="#007bff", bg="white").pack(anchor='w', pady=(14, 0))
        self.create_table(content2, self.get_sales_by_day(), "")
        # Achats par jour
        tk.Label(content2, text="Achats par Jour", font=("Arial", 13, "bold"), fg="#28a745", bg="white").pack(anchor='w', pady=(14, 0))
        self.create_table(content2, self.get_purchases_by_day(), "")
        # Top produits
        tk.Label(content2, text="Top Produits Vendus (Qté)", font=("Arial", 13, "bold"), fg="#6f42c1", bg="white").pack(anchor='w', pady=(14, 0))
        self.create_table(content2, self.get_top_products_sales(), "")
        # Top fournisseurs
        tk.Label(content2, text="Top Fournisseurs (Achats)", font=("Arial", 13, "bold"), fg="#17a2b8", bg="white").pack(anchor='w', pady=(14, 0))
        self.create_table(content2, self.get_top_suppliers_purchases(), "")
        
        

    def load_produits(self):
        self.create_table(self.content, self.get_produits_data(), "Liste des Produits")

    def load_ventes(self):
        frame = tk.Frame(self.content, bg="white")
        frame.pack(fill='both', expand=True)

        # Liste des ventes
        tk.Label(frame, text="Ventes réalisées", font=("Arial", 13, "bold"), fg="#2c3e50", bg="white").pack(anchor='w', padx=20, pady=(20, 0))
        self.create_table(frame, self.get_sales_list(), "")

        # Quantité vendue par produit
        tk.Label(frame, text="Quantité vendue par produit", font=("Arial", 13, "bold"), fg="#2c3e50", bg="white").pack(anchor='w', padx=20, pady=(18, 0))
        self.create_table(frame, self.get_sales_by_product(), "")

        # Top produits / Moins vendus
        tk.Label(frame, text="Top produits vendus", font=("Arial", 13, "bold"), fg="#2c3e50", bg="white").pack(anchor='w', padx=20, pady=(18, 0))
        self.create_table(frame, self.get_top_products_sales(), "")
        tk.Label(frame, text="Produits les moins vendus", font=("Arial", 13, "bold"), fg="#2c3e50", bg="white").pack(anchor='w', padx=20, pady=(18, 0))
        self.create_table(frame, self.get_least_products_sales(), "")

        # Bénéfices (estimation)
        tk.Label(frame, text="Bénéfices réalisés (estimation)", font=("Arial", 13, "bold"), fg="#2c3e50", bg="white").pack(anchor='w', padx=20, pady=(18, 0))
        self.create_table(frame, self.get_sales_profit_summary(), "")

    def load_achats(self):
        frame = tk.Frame(self.content, bg="white")
        frame.pack(fill='both', expand=True)

        # Liste des achats
        tk.Label(frame, text="Achats effectués", font=("Arial", 13, "bold"), fg="#2c3e50", bg="white").pack(anchor='w', padx=20, pady=(20, 0))
        self.create_table(frame, self.get_purchases_list(), "")

        # Comparatif Achats / Ventes
        tk.Label(frame, text="Comparatif Achats / Ventes (période)", font=("Arial", 13, "bold"), fg="#2c3e50", bg="white").pack(anchor='w', padx=20, pady=(18, 0))
        self.create_table(frame, self.get_purchases_vs_sales(), "")

    def load_mouvements(self):
        frame = tk.Frame(self.content, bg="white")
        frame.pack(fill='both', expand=True)
        tk.Label(frame, text="Traçabilité des mouvements", font=("Arial", 13, "bold"), fg="#2c3e50", bg="white").pack(anchor='w', padx=20, pady=(20, 0))
        self.create_table(frame, self.get_mouvements_data(), "")

    # section alertes supprimée

    def load_utilisateurs(self):
        frame = tk.Frame(self.content, bg="white")
        frame.pack(fill='both', expand=True)
        tk.Label(frame, text="Utilisateurs", font=("Arial", 13, "bold"), fg="#2c3e50", bg="white").pack(anchor='w', padx=20, pady=(20, 0))
        self.create_table(frame, self.get_utilisateurs_data(), "")
        tk.Label(frame, text="Activités récentes (30 jours)", font=("Arial", 13, "bold"), fg="#2c3e50", bg="white").pack(anchor='w', padx=20, pady=(18, 0))
        self.create_table(frame, self.get_user_activity_data(), "")

    # ==================== DONNÉES ====================

    def get_dashboard_stats(self):
        conn = db.get_connection()
        c = conn.cursor()
        debut = self.date_debut_var.get()
        fin = self.date_fin_var.get()

        try:
            c.execute("SELECT SUM(quantite) FROM produits")
            total_stock = c.fetchone()[0] or 0

            c.execute("SELECT SUM(quantite * prix_achat) FROM produits")
            valeur_stock = c.fetchone()[0] or 0

            c.execute("SELECT COUNT(*) FROM produits WHERE quantite = 0")
            rupture = c.fetchone()[0]

            c.execute("SELECT COUNT(*) FROM produits WHERE quantite > 0 AND quantite <= seuil_alerte")
            alerte = c.fetchone()[0]

            c.execute("SELECT COUNT(*) FROM ventes WHERE date_vente BETWEEN ? AND ?", (debut, fin))
            nb_ventes = c.fetchone()[0]

            c.execute("SELECT COUNT(*) FROM achats WHERE date_achat BETWEEN ? AND ?", (debut, fin))
            nb_achats = c.fetchone()[0]

            return {
                'total_stock': int(total_stock),
                'valeur_stock': float(valeur_stock),
                'rupture': rupture,
                'alerte': alerte,
                'nb_ventes': nb_ventes,
                'nb_achats': nb_achats
            }
        finally:
            conn.close()

    def get_produits_data(self):
        conn = db.get_connection()
        c = conn.cursor()
        c.execute("""
            SELECT p.reference, p.nom, p.quantite, p.seuil_alerte, p.prix_achat, p.prix_vente,
                   (p.quantite * p.prix_achat) as valeur, c.nom as categorie
            FROM produits p
            LEFT JOIN categories c ON p.id_categorie = c.id
            ORDER BY p.nom
        """)
        rows = c.fetchall()
        conn.close()

        headers = ["Ref", "Produit", "Qté", "Seuil", "P.Achat", "P.Vente", "Valeur", "Catégorie"]
        data = [headers]
        for r in rows:
            data.append([
                r[0], r[1], r[2], r[3],
                f"{r[4]:.2f}", f"{r[5]:.2f}", f"{r[6]:.2f}", r[7] or "—"
            ])
        return data

    def get_kpis(self):
        """KPIs globaux pour la période sélectionnée."""
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()

        # Valeurs de base
        c.execute("SELECT COUNT(*), SUM(quantite * prix_achat) FROM produits")
        row = c.fetchone()
        total_produits = row[0] or 0
        valeur_stock = float(row[1] or 0)

        # Ventes de la période
        c.execute("""
            SELECT COUNT(*), SUM(montant_total)
            FROM ventes
            WHERE DATE(date_vente) BETWEEN DATE(?) AND DATE(?)
        """, (debut, fin))
        row = c.fetchone()
        nb_ventes = row[0] or 0
        montant_ventes = float(row[1] or 0)

        # Achats de la période
        c.execute("""
            SELECT COUNT(*), SUM(montant_total)
            FROM achats
            WHERE DATE(date_achat) BETWEEN DATE(?) AND DATE(?)
        """, (debut, fin))
        row = c.fetchone()
        nb_achats = row[0] or 0
        montant_achats = float(row[1] or 0)

        # Alerte / Rupture
        c.execute("SELECT COUNT(*) FROM produits WHERE quantite = 0")
        rupture = c.fetchone()[0] or 0
        c.execute("SELECT COUNT(*) FROM produits WHERE quantite > 0 AND quantite <= seuil_alerte")
        alerte = c.fetchone()[0] or 0

        conn.close()
        return {
            'total_produits': total_produits,
            'valeur_stock': valeur_stock,
            'nb_ventes': nb_ventes,
            'montant_ventes': montant_ventes,
            'nb_achats': nb_achats,
            'montant_achats': montant_achats,
            'rupture': rupture,
            'alerte': alerte,
        }

    def get_sales_by_day(self):
        """Nombre de ventes terminées par jour dans la période."""
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT strftime('%Y-%m-%d', date_vente) as d, COUNT(*), SUM(montant_total)
            FROM ventes
            WHERE DATE(date_vente) BETWEEN DATE(?) AND DATE(?)
            GROUP BY d ORDER BY d
        """, (debut, fin))
        rows = c.fetchall()
        conn.close()
        data = [["Date", "Ventes", "Montant"]]
        for r in rows:
            data.append([r[0], r[1], f"{(r[2] or 0):.2f}"])
        return data

    def get_purchases_by_day(self):
        """Nombre d'achats terminés par jour dans la période."""
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT strftime('%Y-%m-%d', date_achat) as d, COUNT(*), SUM(montant_total)
            FROM achats
            WHERE DATE(date_achat) BETWEEN DATE(?) AND DATE(?)
            GROUP BY d ORDER BY d
        """, (debut, fin))
        rows = c.fetchall()
        conn.close()
        data = [["Date", "Achats", "Montant"]]
        for r in rows:
            data.append([r[0], r[1], f"{(r[2] or 0):.2f}"])
        return data

    def get_top_products_sales(self, limit=10):
        """Top produits vendus (quantité) sur la période."""
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT p.reference, p.nom, SUM(lv.quantite) as qte, SUM(lv.quantite*lv.prix_vente) as total
            FROM lignes_vente lv
            JOIN ventes v ON lv.id_vente = v.id
            JOIN produits p ON lv.id_produit = p.id
            WHERE DATE(v.date_vente) BETWEEN DATE(?) AND DATE(?)
            GROUP BY p.id
            ORDER BY qte DESC
            LIMIT ?
        """, (debut, fin, limit))
        rows = c.fetchall()
        conn.close()
        data = [["Réf", "Produit", "Qté", "CA"]]
        for r in rows:
            data.append([r[0], r[1], r[2], f"{(r[3] or 0):.2f}"])
        return data

    def get_least_products_sales(self, limit=10):
        """Produits les moins vendus (dans la période) parmi ceux vendus."""
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT p.reference, p.nom, SUM(lv.quantite) as qte, SUM(lv.quantite*lv.prix_vente) as total
            FROM lignes_vente lv
            JOIN ventes v ON lv.id_vente = v.id
            JOIN produits p ON lv.id_produit = p.id
            WHERE DATE(v.date_vente) BETWEEN DATE(?) AND DATE(?)
            GROUP BY p.id
            HAVING qte IS NOT NULL
            ORDER BY qte ASC
            LIMIT ?
        """, (debut, fin, limit))
        rows = c.fetchall()
        conn.close()
        data = [["Réf", "Produit", "Qté", "CA"]]
        for r in rows:
            data.append([r[0], r[1], r[2] or 0, f"{(r[3] or 0):.2f}"])
        return data if len(data) > 1 else [["Réf", "Produit", "Qté", "CA"], ["—", "Aucune donnée", "", ""]]

    def get_sales_list(self):
        """Liste des ventes réalisées (période)."""
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT numero_facture, date_vente, client_nom, montant_total, statut
            FROM ventes
            WHERE DATE(date_vente) BETWEEN DATE(?) AND DATE(?)
            ORDER BY date_vente DESC
        """, (debut, fin))
        rows = c.fetchall()
        conn.close()
        data = [["Facture", "Date", "Client", "Montant", "Statut"]]
        for r in rows:
            data.append([r[0], r[1], r[2] or "—", f"{(r[3] or 0):.2f}", r[4]])
        return data

    def get_sales_by_product(self):
        """Quantité et CA par produit (période)."""
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT p.reference, p.nom, SUM(lv.quantite) as qte, SUM(lv.quantite*lv.prix_vente) as ca
            FROM lignes_vente lv
            JOIN ventes v ON lv.id_vente = v.id
            JOIN produits p ON lv.id_produit = p.id
            WHERE DATE(v.date_vente) BETWEEN DATE(?) AND DATE(?)
            GROUP BY p.id
            ORDER BY ca DESC
        """, (debut, fin))
        rows = c.fetchall()
        conn.close()
        data = [["Réf", "Produit", "Qté", "CA"]]
        for r in rows:
            data.append([r[0], r[1], r[2] or 0, f"{(r[3] or 0):.2f}"])
        return data

    def get_sales_profit_summary(self):
        """Estimation des bénéfices: CA, coût estimé, marge (utilise prix_achat actuel)."""
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT SUM(lv.quantite*lv.prix_vente) as ca,
                   SUM(lv.quantite * p.prix_achat) as cout,
                   SUM(lv.quantite*lv.prix_vente) - SUM(lv.quantite * p.prix_achat) as marge
            FROM lignes_vente lv
            JOIN ventes v ON lv.id_vente = v.id
            JOIN produits p ON lv.id_produit = p.id
            WHERE DATE(v.date_vente) BETWEEN DATE(?) AND DATE(?)
        """, (debut, fin))
        row = c.fetchone()
        conn.close()
        ca = float((row[0] or 0))
        cout = float((row[1] or 0))
        marge = float((row[2] or 0))
        data = [["Indicateur", "Montant"]]
        data.append(["Chiffre d'Affaires", f"{ca:.2f} DH"])
        data.append(["Coût estimé", f"{cout:.2f} DH"])
        data.append(["Marge estimée", f"{marge:.2f} DH"])
        return data

    def get_purchases_list(self):
        """Liste des achats (période)."""
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT a.numero_bon, a.date_achat, f.nom as fournisseur, a.montant_total, a.statut
            FROM achats a
            LEFT JOIN fournisseurs f ON a.id_fournisseur = f.id
            WHERE DATE(a.date_achat) BETWEEN DATE(?) AND DATE(?)
            ORDER BY a.date_achat DESC
        """, (debut, fin))
        rows = c.fetchall()
        conn.close()
        data = [["Bon", "Date", "Fournisseur", "Montant", "Statut"]]
        for r in rows:
            data.append([r[0], r[1], r[2] or "—", f"{(r[3] or 0):.2f}", r[4]])
        return data

    def get_purchases_vs_sales(self):
        """Comparatif achats vs ventes (période)."""
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT SUM(montant_total) FROM achats WHERE DATE(date_achat) BETWEEN DATE(?) AND DATE(?)
        """, (debut, fin))
        total_achats = float((c.fetchone()[0] or 0))
        c.execute("""
            SELECT SUM(montant_total) FROM ventes WHERE DATE(date_vente) BETWEEN DATE(?) AND DATE(?)
        """, (debut, fin))
        total_ventes = float((c.fetchone()[0] or 0))
        conn.close()
        data = [["Type", "Montant"]]
        data.append(["Achats (terminés)", f"{total_achats:.2f} DH"])
        data.append(["Ventes (terminées)", f"{total_ventes:.2f} DH"])
        data.append(["Solde (Ventes - Achats)", f"{(total_ventes - total_achats):.2f} DH"])
        return data

    def get_user_activity_data(self, days=30):
        """Activités récentes depuis la table logs (si disponibles)."""
        conn = db.get_connection()
        c = conn.cursor()
        c.execute("""
            SELECT u.username, l.action, l.details, l.date_action
            FROM logs l
            LEFT JOIN users u ON l.id_user = u.id
            WHERE l.date_action >= datetime('now', ?)
            ORDER BY l.date_action DESC
        """, (f'-{days} days',))
        rows = c.fetchall()
        conn.close()
        data = [["Utilisateur", "Action", "Détails", "Date"]]
        for r in rows:
            data.append([r[0] or "—", r[1], r[2] or "", r[3]])
        return data

    def get_top_suppliers_purchases(self, limit=10):
        """Top fournisseurs (montant achats) sur la période."""
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT f.nom, COUNT(a.id) as nb, SUM(a.montant_total) as total
            FROM achats a
            LEFT JOIN fournisseurs f ON a.id_fournisseur = f.id
            WHERE a.statut='termine' AND a.date_achat BETWEEN ? AND ?
            GROUP BY f.id
            ORDER BY total DESC
            LIMIT ?
        """, (debut, fin, limit))
        rows = c.fetchall()
        conn.close()
        data = [["Fournisseur", "Achats", "Montant"]]
        for r in rows:
            data.append([r[0] or "—", r[1], f"{(r[2] or 0):.2f}"])
        return data

    def get_low_stock(self, limit=20):
        """Produits en alerte ou rupture (les plus critiques d'abord)."""
        conn = db.get_connection()
        c = conn.cursor()
        c.execute("""
            SELECT reference, nom, quantite, seuil_alerte
            FROM produits
            WHERE quantite <= seuil_alerte
            ORDER BY quantite ASC, seuil_alerte ASC
            LIMIT ?
        """, (limit,))
        rows = c.fetchall()
        conn.close()
        data = [["Réf", "Produit", "Stock", "Seuil"]]
        for r in rows:
            data.append([r[0], r[1], r[2], r[3]])
        return data if len(data) > 1 else [["Réf", "Produit", "Stock", "Seuil"], ["—", "Aucune alerte", "", ""]]

    def get_ventes_data(self):
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT v.date_vente, p.nom, lv.quantite, lv.prix_vente, (lv.quantite * lv.prix_vente) as total
            FROM ventes v
            JOIN lignes_vente lv ON v.id = lv.id_vente
            JOIN produits p ON lv.id_produit = p.id
            WHERE DATE(v.date_vente) BETWEEN DATE(?) AND DATE(?)
            ORDER BY v.date_vente DESC
        """, (debut, fin))
        rows = c.fetchall()
        conn.close()

        headers = ["Date", "Produit", "Qté", "P.U", "Total"]
        data = [headers]
        for r in rows:
            data.append([r[0], r[1], r[2], f"{r[3]:.2f}", f"{r[4]:.2f}"])
        return data

    def get_achats_data(self):
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT a.date_achat, p.nom, la.quantite, la.prix_achat, (la.quantite * la.prix_achat) as total
            FROM achats a
            JOIN lignes_achat la ON a.id = la.id_achat
            JOIN produits p ON la.id_produit = p.id
            WHERE a.date_achat BETWEEN ? AND ?
            ORDER BY a.date_achat DESC
        """, (debut, fin))
        rows = c.fetchall()
        conn.close()

        headers = ["Date", "Produit", "Qté", "P.U", "Total"]
        data = [headers]
        for r in rows:
            data.append([r[0], r[1], r[2], f"{r[3]:.2f}", f"{r[4]:.2f}"])
        return data

    def get_mouvements_data(self):
        conn = db.get_connection()
        c = conn.cursor()
        debut, fin = self.date_debut_var.get(), self.date_fin_var.get()
        c.execute("""
            SELECT date_mouvement, type_mouvement, p.nom, m.quantite,
                   (m.type_operation || ' #' || COALESCE(m.id_operation, '')) as reference_document
            FROM mouvements_stock m
            JOIN produits p ON m.id_produit = p.id
            WHERE date_mouvement BETWEEN ? AND ?
            ORDER BY date_mouvement DESC
        """, (debut, fin))
        rows = c.fetchall()
        conn.close()

        headers = ["Date", "Type", "Produit", "Qté", "Document"]
        data = [headers]
        for r in rows:
            signe = "+" if r[1] == "ENTREE" else "-"
            data.append([r[0], r[1], r[2], f"{signe}{r[3]}", r[4] or "—"])
        return data

    # section alertes supprimée

    def get_utilisateurs_data(self):
        conn = db.get_connection()
        c = conn.cursor()
        c.execute("SELECT prenom || ' ' || nom as nom, role, date_creation FROM users ORDER BY nom")
        rows = c.fetchall()
        conn.close()

        headers = ["Nom", "Rôle", "Dernière Connexion"]
        data = [headers]
        for r in rows:
            data.append([r[0], r[1], r[2] or "Jamais"])
        return data

    # ==================== AFFICHAGE TABLEAU ====================

    def create_table(self, parent, data, title):
        frame = tk.Frame(parent)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(frame, text=title, font=("Arial", 14, "bold"), fg="#2c3e50").pack(pady=(0, 10))

        tree = ttk.Treeview(frame, columns=data[0], show="headings", height=15)
        for col in data[0]:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")

        for row in data[1:]:
            tree.insert("", "end", values=row)

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True)

    # ==================== EXPORT PDF ====================

    def export_pdf(self):
        filename = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not filename:
            return

        doc = SimpleDocTemplate(filename, pagesize=A4, topMargin=2*cm)
        elements = []
        styles = getSampleStyleSheet()
        # En-tête
        elements.append(Paragraph("Rapport de Gestion de Stock", styles['Title']))
        elements.append(Paragraph(f"Période: {self.date_debut_var.get()} → {self.date_fin_var.get()}", styles['Normal']))
        elements.append(Spacer(1, 12))

        # KPIs
        kpis = self.get_kpis()
        kpi_rows = [
            ["Total Produits", f"{kpis['total_produits']}", "Valeur Stock", f"{kpis['valeur_stock']:.2f} DH"],
            ["Ventes (nb)", f"{kpis['nb_ventes']}", "Ventes (montant)", f"{kpis['montant_ventes']:.2f} DH"],
            ["Achats (nb)", f"{kpis['nb_achats']}", "Achats (montant)", f"{kpis['montant_achats']:.2f} DH"],
        ]
        kpi_table = Table([["KPI", "Valeur", "KPI", "Valeur"]] + kpi_rows, colWidths=[90, 110, 90, 110])
        kpi_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#343a40')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8f9fa')),
        ]))
        elements.append(kpi_table)
        elements.append(Spacer(1, 16))

        # Ventes par jour
        elements.append(Paragraph("Ventes par Jour", styles['Heading2']))
        ventes_jour = self.get_sales_by_day()
        table_vj = Table(ventes_jour)
        table_vj.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#007bff')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ]))
        elements.append(table_vj)
        elements.append(Spacer(1, 12))

        # Achats par jour
        elements.append(Paragraph("Achats par Jour", styles['Heading2']))
        achats_jour = self.get_purchases_by_day()
        table_aj = Table(achats_jour)
        table_aj.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#28a745')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ]))
        elements.append(table_aj)
        elements.append(Spacer(1, 12))

        # Top produits (ventes)
        elements.append(Paragraph("Top Produits Vendus", styles['Heading2']))
        top_products = self.get_top_products_sales()
        table_tp = Table(top_products, colWidths=[70, 200, 50, 70])
        table_tp.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6f42c1')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ]))
        elements.append(table_tp)
        elements.append(Spacer(1, 12))

        # Top fournisseurs (achats)
        elements.append(Paragraph("Top Fournisseurs (Achats)", styles['Heading2']))
        top_suppliers = self.get_top_suppliers_purchases()
        table_ts = Table(top_suppliers, colWidths=[200, 70, 90])
        table_ts.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#17a2b8')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ]))
        elements.append(table_ts)
        elements.append(Spacer(1, 12))

        # section alertes supprimée

        doc.build(elements)
        messagebox.showinfo("PDF", f"Exporté : {filename}")

    # ==================== EXPORT EXCEL ====================

    def export_excel(self):
        filename = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")])
        if not filename:
            return

        report = self.report_type_var.get()
        data = {
            "produits": self.get_produits_data(),
            "ventes": self.get_ventes_data(),
            "achats": self.get_achats_data(),
            "mouvements": self.get_mouvements_data(),
            "utilisateurs": self.get_utilisateurs_data()
        }.get(report)

        if data:
            df = pd.DataFrame(data[1:], columns=data[0])
            df.to_excel(filename, index=False)
            messagebox.showinfo("Excel", f"Exporté : {filename}")
        else:
            messagebox.showwarning("Attention", "Aucune donnée à exporter.")