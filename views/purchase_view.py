# views/purchase_view.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sqlite3
from database import db

# PDF generation
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

class PurchaseView:
    def __init__(self, parent_frame, user_role):
        self.parent_frame = parent_frame
        self.user_role = user_role
        self.tree = None
        self.search_var = tk.StringVar()
        self.date_debut_var = tk.StringVar()
        self.date_fin_var = tk.StringVar()
        self.statut_var = tk.StringVar(value="Tous")
        
        self.setup_ui()
        self.load_purchases()
    
    def setup_ui(self):
        """Configurer l'interface des achats"""
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        # Titre
        title_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        title_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(title_frame, text="Gestion des Achats", 
                font=("Arial", 20, "bold"), fg="#2c3e50", bg="#ecf0f1"
                ).pack(side='left')
        
        # Contrôles
        self.create_controls(title_frame)
        
        # Filtres
        self.create_filters()
        
        # Treeview
        self.create_treeview()
        
        # Statistiques
        self.create_stats()
    
    def create_controls(self, parent):
        """Créer les contrôles (boutons)"""
        controls_frame = tk.Frame(parent, bg="#ecf0f1")
        controls_frame.pack(side='right')

        # Boutons d'action
        btn_frame = tk.Frame(controls_frame, bg="#ecf0f1")
        btn_frame.pack(side='left', padx=10)

        if self.user_role in ['admin', 'gerant']:
            tk.Button(btn_frame, text="➕ Nouvel Achat", 
                     command=self.open_new_purchase_dialog,
                     font=("Arial", 10, "bold"), bg="#27ae60", fg="white"
                     ).pack(side='left', padx=2)

        tk.Button(btn_frame, text="👁️ Voir Détails", 
                 command=self.view_purchase_details,
                 font=("Arial", 10), bg="#3498db", fg="white"
                 ).pack(side='left', padx=2)

        # Générer bon (PDF)
        tk.Button(btn_frame, text="🧾 Générer Bon",
                 command=self.generate_invoice,
                 font=("Arial", 10), bg="#9b59b6", fg="white"
                 ).pack(side='left', padx=2)

        if self.user_role in ['admin', 'gerant']:
            tk.Button(btn_frame, text="✏️ Modifier", 
                     command=self.open_edit_purchase_dialog,
                     font=("Arial", 10), bg="#f39c12", fg="white"
                     ).pack(side='left', padx=2)
            
            tk.Button(btn_frame, text="🗑️ Supprimer", 
                     command=self.delete_purchase,
                     font=("Arial", 10), bg="#e74c3c", fg="white"
                     ).pack(side='left', padx=2)

        tk.Button(btn_frame, text="🔄 Actualiser", 
                 command=self.load_purchases,
                 font=("Arial", 10), bg="#95a5a6", fg="white"
                 ).pack(side='left', padx=2)
    
    def create_filters(self):
        """Créer les filtres"""
        filters_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        filters_frame.pack(fill='x', pady=10)
        
        # Recherche
        search_frame = tk.Frame(filters_frame, bg="#ecf0f1")
        search_frame.pack(side='left', padx=10)
        
        tk.Label(search_frame, text="Rechercher:", 
                font=("Arial", 10), bg="#ecf0f1").pack(side='left')
        tk.Entry(search_frame, textvariable=self.search_var, width=20,
                font=("Arial", 10)).pack(side='left', padx=5)
        tk.Button(search_frame, text="🔍", 
                 command=self.search_purchases).pack(side='left')
        
        self.search_var.trace('w', self.on_search_change)
        
        # Filtre par date
        date_frame = tk.Frame(filters_frame, bg="#ecf0f1")
        date_frame.pack(side='left', padx=20)
        
        tk.Label(date_frame, text="Du:", font=("Arial", 10), bg="#ecf0f1").pack(side='left')
        tk.Entry(date_frame, textvariable=self.date_debut_var, width=12,
                font=("Arial", 10)).pack(side='left', padx=5)
        tk.Label(date_frame, text="Au:", font=("Arial", 10), bg="#ecf0f1").pack(side='left')
        tk.Entry(date_frame, textvariable=self.date_fin_var, width=12,
                font=("Arial", 10)).pack(side='left', padx=5)
        tk.Button(date_frame, text="Filtrer", 
                 command=self.filter_by_date).pack(side='left', padx=5)
        
        # Filtre par statut
        statut_frame = tk.Frame(filters_frame, bg="#ecf0f1")
        statut_frame.pack(side='left', padx=20)
        
        tk.Label(statut_frame, text="Statut:", font=("Arial", 10), bg="#ecf0f1").pack(side='left')
        statut_combo = ttk.Combobox(statut_frame, textvariable=self.statut_var, 
                                   values=["Tous", "en_cours", "termine", "annule"], 
                                   state="readonly", width=12)
        statut_combo.pack(side='left', padx=5)
        statut_combo.bind('<<ComboboxSelected>>', lambda e: self.filter_by_status())
    
    def create_treeview(self):
        """Créer le treeview des achats"""
        # Frame pour le treeview et scrollbar
        tree_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        # Configuration du style
        style = ttk.Style()
        style.configure("Treeview", font=('Arial', 10), rowheight=25)
        style.configure("Treeview.Heading", font=('Arial', 11, 'bold'))
        
        # Colonnes
        columns = ("id", "numero_bon", "fournisseur", "date_achat", "montant_total", "statut", "nb_produits")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # En-têtes
        self.tree.heading("id", text="ID")
        self.tree.heading("numero_bon", text="N° Bon")
        self.tree.heading("fournisseur", text="Fournisseur")
        self.tree.heading("date_achat", text="Date Achat")
        self.tree.heading("montant_total", text="Montant Total")
        self.tree.heading("statut", text="Statut")
        self.tree.heading("nb_produits", text="Nb Produits")
        
        # Largeurs
        self.tree.column("id", width=60)
        self.tree.column("numero_bon", width=120)
        self.tree.column("fournisseur", width=200)
        self.tree.column("date_achat", width=120)
        self.tree.column("montant_total", width=120)
        self.tree.column("statut", width=100)
        self.tree.column("nb_produits", width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Double-click pour voir les détails
        self.tree.bind('<Double-1>', lambda e: self.view_purchase_details())
        
        # Configurer les tags pour le style
        self.tree.tag_configure('en_cours', background='#fff3cd')
        self.tree.tag_configure('termine', background='#d4edda')
        self.tree.tag_configure('annule', background='#f8d7da')
    
    def create_stats(self):
        """Créer la section des statistiques"""
        stats_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        stats_frame.pack(fill='x', pady=10)
        
        # Obtenir les statistiques
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Statistiques générales
        cursor.execute('''
            SELECT 
                COUNT(*) as total_achats,
                SUM(montant_total) as total_montant,
                AVG(montant_total) as moyenne_montant
            FROM achats 
            WHERE statut = 'termine'
        ''')
        
        stats = cursor.fetchone()
        
        # Achats du mois
        cursor.execute('''
            SELECT COUNT(*), SUM(montant_total)
            FROM achats 
            WHERE strftime('%Y-%m', date_achat) = strftime('%Y-%m', 'now')
            AND statut = 'termine'
        ''')
        
        stats_mois = cursor.fetchone()
        conn.close()
        
        # Cartes de statistiques
        cards_data = [
            ("📦 Achats Total", str(stats['total_achats'] or 0), "#3498db"),
            ("💰 Montant Total", f"{stats['total_montant'] or 0:,.2f}DH", "#2ecc71"),
            ("📊 Moyenne/Achat", f"{stats['moyenne_montant'] or 0:,.2f}DH", "#e67e22"),
            ("📅 Ce Mois", f"{stats_mois[1] or 0:,.2f}DH", "#9b59b6"),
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
    
    def load_purchases(self, search_term="", date_debut="", date_fin="", statut="Tous"):
        """Charger les achats depuis la base"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Construction de la requête avec filtres
        query = '''
            SELECT a.id, a.numero_bon, f.nom as fournisseur, a.date_achat, 
                   a.montant_total, a.statut,
                   COUNT(la.id) as nb_produits
            FROM achats a
            LEFT JOIN fournisseurs f ON a.id_fournisseur = f.id
            LEFT JOIN lignes_achat la ON a.id = la.id_achat
            WHERE 1=1
        '''
        params = []
        
        if search_term:
            query += " AND (a.numero_bon LIKE ? OR f.nom LIKE ?)"
            params.extend([f'%{search_term}%', f'%{search_term}%'])
        
        if date_debut:
            query += " AND DATE(a.date_achat) >= ?"
            params.append(date_debut)
        
        if date_fin:
            query += " AND DATE(a.date_achat) <= ?"
            params.append(date_fin)
        
        if statut != "Tous":
            query += " AND a.statut = ?"
            params.append(statut)
        
        query += " GROUP BY a.id ORDER BY a.date_achat DESC"
        
        cursor.execute(query, params)
        purchases = cursor.fetchall()
        
        for purchase in purchases:
            # Formater la date
            date_achat = purchase['date_achat'][:10] if purchase['date_achat'] else ""
            
            # Formater le montant
            montant = f"{purchase['montant_total']:,.2f}DH" if purchase['montant_total'] else "0.00DH"
            
            # Formater le statut
            statut_text = {
                'en_cours': '🟡 En Cours',
                'termine': '🟢 Terminé',
                'annule': '🔴 Annulé'
            }.get(purchase['statut'], purchase['statut'])
            
            self.tree.insert('', tk.END, values=(
                purchase['id'],
                purchase['numero_bon'],
                purchase['fournisseur'] or "Non spécifié",
                date_achat,
                montant,
                statut_text,
                purchase['nb_produits']
            ), tags=(purchase['statut'],))
        
        conn.close()
    
    def search_purchases(self):
        """Rechercher des achats"""
        search_term = self.search_var.get().strip()
        date_debut = self.date_debut_var.get().strip()
        date_fin = self.date_fin_var.get().strip()
        statut = self.statut_var.get()
        
        self.load_purchases(search_term, date_debut, date_fin, statut)
    
    def on_search_change(self, *args):
        """Recherche en temps réel"""
        if len(self.search_var.get()) > 2 or self.search_var.get() == "":
            self.search_purchases()
    
    def filter_by_date(self):
        """Filtrer par date"""
        self.search_purchases()
    
    def filter_by_status(self):
        """Filtrer par statut"""
        self.search_purchases()
    
    def open_new_purchase_dialog(self):
        """Ouvrir le dialogue de nouvel achat"""
        PurchaseDialog(self.parent_frame, "Nouvel Achat", self.load_purchases)
    
    def open_edit_purchase_dialog(self):
        """Ouvrir le dialogue de modification d'achat"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un achat à modifier")
            return
        
        item = self.tree.item(selected[0])
        purchase_id = item['values'][0]
        
        PurchaseDialog(self.parent_frame, "Modifier l'Achat", self.load_purchases, purchase_id)
    
    def view_purchase_details(self):
        """Voir les détails d'un achat"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un achat à visualiser")
            return
        
        item = self.tree.item(selected[0])
        purchase_id = item['values'][0]
        purchase_number = item['values'][1]
        
        PurchaseDetailsDialog(self.parent_frame, purchase_id, purchase_number)

    def generate_invoice(self):
        """Générer un bon PDF pour l'achat sélectionné"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un achat pour générer le bon")
            return

        item = self.tree.item(selected[0])
        purchase_id = item['values'][0]
        purchase_number = item['values'][1]

        # Vérifier si l'achat est terminé
        if item['values'][5] != "🟢 Terminé":
            messagebox.showwarning("Attention", "Seuls les achats terminés peuvent générer un bon")
            return

        self.generate_invoice_pdf(purchase_id, purchase_number)

    def generate_invoice_pdf(self, purchase_id, purchase_number):
        """Générer un vrai PDF du bon d'achat en utilisant ReportLab."""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                SELECT a.numero_bon, a.date_achat, a.montant_total, a.statut
                FROM achats a
                WHERE a.id = ?
            ''', (purchase_id,))
            purchase = cursor.fetchone()

            cursor.execute('''
                SELECT p.nom, p.reference, la.quantite, la.prix_achat
                FROM lignes_achat la
                JOIN produits p ON la.id_produit = p.id
                WHERE la.id_achat = ?
            ''', (purchase_id,))
            lignes = cursor.fetchall()

            if not purchase:
                messagebox.showerror("Erreur", "Achat introuvable pour générer le bon.")
                conn.close()
                return

            filename = f"bon_{purchase[0]}.pdf"

            doc = SimpleDocTemplate(filename, pagesize=A4)
            styles = getSampleStyleSheet()
            elements = []

            elements.append(Paragraph(f"BON D'ACHAT N° {purchase[0]}", styles['Title']))
            elements.append(Spacer(1, 12))

            infos = f"Date: {purchase[1][:19] if purchase[1] else ''}<br/>"
            elements.append(Paragraph(infos, styles['Normal']))
            elements.append(Spacer(1, 12))

            table_data = [["Produit", "Réf", "Quantité", "Prix Unitaire", "Total"]]
            total_ht = 0
            for ligne in lignes:
                nom = ligne[0]
                ref = ligne[1] or '—'
                qte = ligne[2]
                prix = ligne[3]
                total_ligne = qte * prix
                total_ht += total_ligne
                table_data.append([nom, ref, str(qte), f"{prix:.2f}DH", f"{total_ligne:.2f}DH"])

            t = Table(table_data, colWidths=[180, 80, 60, 80, 80])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),
            ]))
            elements.append(t)
            elements.append(Spacer(1, 12))

            elements.append(Paragraph(f"SOUS-TOTAL: {total_ht:.2f}DH", styles['Normal']))
            elements.append(Paragraph(f"TOTAL: {purchase[2] if purchase[2] is not None else total_ht:.2f}DH", styles['Heading2']))

            doc.build(elements)

            conn.close()
            messagebox.showinfo("Bon Généré", f"Bon PDF généré avec succès:\n{filename}")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la génération du bon: {str(e)}")

    def delete_purchase(self):
        """Supprimer l'achat sélectionné"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un achat à supprimer")
            return
        
        item = self.tree.item(selected[0])
        purchase_number = item['values'][1]
        purchase_id = item['values'][0]
        
        # Vérifier si l'achat a des lignes
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM lignes_achat WHERE id_achat = ?", (purchase_id,))
        ligne_count = cursor.fetchone()[0]
        conn.close()
        
        if ligne_count > 0:
            messagebox.showerror("Erreur", 
                               "Impossible de supprimer cet achat car il contient des produits.\n"
                               "Veuillez d'abord supprimer les lignes associées.")
            return
        
        if messagebox.askyesno("Confirmation", 
                             f"Êtes-vous sûr de vouloir supprimer l'achat '{purchase_number}' ?"):
            conn = db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute("DELETE FROM achats WHERE id = ?", (purchase_id,))
                conn.commit()
                messagebox.showinfo("Succès", "Achat supprimé avec succès")
                self.load_purchases()
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de la suppression: {str(e)}")
            finally:
                conn.close()

class PurchaseDialog:
    def __init__(self, parent, title, callback, purchase_id=None):
        self.parent = parent
        self.title = title
        self.callback = callback
        self.purchase_id = purchase_id
        self.lignes_achat = []  # Liste des produits dans l'achat
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("800x600")
        self.dialog.resizable(True, True)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.center_dialog()
        self.setup_form()
        self.load_suppliers()
        self.load_products()
        
        if purchase_id:
            self.load_purchase_data()
    
    def center_dialog(self):
        """Centrer la boîte de dialogue"""
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (800 // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (600 // 2)
        self.dialog.geometry(f"800x600+{x}+{y}")
    
    def setup_form(self):
        """Configurer le formulaire avec scroll et boutons fixes"""
        # Titre en haut
        title_frame = tk.Frame(self.dialog, bg='white')
        title_frame.pack(fill='x', padx=20, pady=10)
        tk.Label(title_frame, text=self.title, font=("Arial", 16, "bold"), fg="#2c3e50", bg='white').pack()

        # Conteneur principal pour le formulaire
        main_container = tk.Frame(self.dialog)
        main_container.pack(expand=True, fill='both', padx=20, pady=(0, 10))

        # Canvas et scrollbar
        canvas_frame = tk.Frame(main_container)
        canvas_frame.pack(fill='both', expand=True)
        canvas = tk.Canvas(canvas_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient='vertical', command=canvas.yview)
        form_frame = tk.Frame(canvas)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        canvas_window = canvas.create_window((0, 0), window=form_frame, anchor='nw')

        def on_frame_configure(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(canvas_window, width=canvas.winfo_width())
        def on_canvas_configure(event):
            canvas.itemconfig(canvas_window, width=event.width)
        form_frame.bind('<Configure>', on_frame_configure)
        canvas.bind('<Configure>', on_canvas_configure)

        def on_mousewheel(event):
            if canvas.winfo_exists():
                canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        def bind_mousewheel(event=None):
            canvas.bind_all("<MouseWheel>", on_mousewheel)
        def unbind_mousewheel(event=None):
            canvas.unbind_all("<MouseWheel>")
        canvas.bind("<Enter>", bind_mousewheel)
        canvas.bind("<Leave>", unbind_mousewheel)
        self.dialog.protocol("WM_DELETE_WINDOW", lambda: [unbind_mousewheel(), self.dialog.destroy()])

        # ...existing code...
        # Frame pour informations de base
        info_frame = tk.LabelFrame(form_frame, text="Informations de l'Achat", font=("Arial", 11, "bold"), padx=10, pady=10)
        info_frame.pack(fill='x', pady=10)
        top_frame = tk.Frame(info_frame)
        top_frame.pack(fill='x', pady=5)
        tk.Label(top_frame, text="N° Bon*:", font=("Arial", 10)).pack(side='left')
        self.numero_bon_var = tk.StringVar()
        tk.Entry(top_frame, textvariable=self.numero_bon_var, font=("Arial", 10), width=20).pack(side='left', padx=10)
        tk.Label(top_frame, text="Fournisseur:", font=("Arial", 10)).pack(side='left', padx=(20,0))
        self.fournisseur_var = tk.StringVar()
        self.fournisseur_combo = ttk.Combobox(top_frame, textvariable=self.fournisseur_var, state="readonly", width=25)
        self.fournisseur_combo.pack(side='left', padx=10)
        statut_frame = tk.Frame(info_frame)
        statut_frame.pack(fill='x', pady=5)
        tk.Label(statut_frame, text="Statut:", font=("Arial", 10)).pack(side='left')
        self.statut_var = tk.StringVar(value="en_cours")
        statut_combo = ttk.Combobox(statut_frame, textvariable=self.statut_var, values=["en_cours", "termine", "annule"], state="readonly", width=15)
        statut_combo.pack(side='left', padx=10)
        # Frame pour ajouter des produits
        products_frame = tk.LabelFrame(form_frame, text="Produits à Ajouter", font=("Arial", 11, "bold"), padx=10, pady=10)
        products_frame.pack(fill='x', pady=10)
        select_frame = tk.Frame(products_frame)
        select_frame.pack(fill='x', pady=5)
        tk.Label(select_frame, text="Produit:", font=("Arial", 10)).pack(side='left')
        self.produit_var = tk.StringVar()
        self.produit_combo = ttk.Combobox(select_frame, textvariable=self.produit_var, state="readonly", width=30)
        self.produit_combo.pack(side='left', padx=10)
        tk.Label(select_frame, text="Quantité:", font=("Arial", 10)).pack(side='left')
        self.quantite_var = tk.StringVar()
        tk.Entry(select_frame, textvariable=self.quantite_var, font=("Arial", 10), width=10).pack(side='left', padx=10)
        tk.Label(select_frame, text="Prix Achat:", font=("Arial", 10)).pack(side='left')
        self.prix_achat_var = tk.StringVar()
        tk.Entry(select_frame, textvariable=self.prix_achat_var, font=("Arial", 10), width=10).pack(side='left', padx=10)
        tk.Button(select_frame, text="➕ Ajouter", command=self.add_product_to_purchase, font=("Arial", 10), bg="#27ae60", fg="white").pack(side='left', padx=10)
        list_frame = tk.Frame(products_frame)
        list_frame.pack(fill='both', expand=True, pady=10)
        columns = ("produit", "quantite", "prix", "total")
        self.products_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=8)
        self.products_tree.heading("produit", text="Produit")
        self.products_tree.heading("quantite", text="Quantité")
        self.products_tree.heading("prix", text="Prix Unitaire")
        self.products_tree.heading("total", text="Total")
        self.products_tree.column("produit", width=250)
        self.products_tree.column("quantite", width=80)
        self.products_tree.column("prix", width=100)
        self.products_tree.column("total", width=100)
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.products_tree.yview)
        self.products_tree.configure(yscrollcommand=scrollbar.set)
        self.products_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        list_buttons_frame = tk.Frame(products_frame)
        list_buttons_frame.pack(fill='x', pady=5)
        tk.Button(list_buttons_frame, text="🗑️ Supprimer", command=self.remove_selected_product, font=("Arial", 9), bg="#e74c3c", fg="white").pack(side='left', padx=5)
        tk.Button(list_buttons_frame, text="📝 Modifier", command=self.edit_selected_product, font=("Arial", 9), bg="#f39c12", fg="white").pack(side='left', padx=5)
        total_frame = tk.Frame(products_frame)
        total_frame.pack(fill='x', pady=10)
        self.total_var = tk.StringVar(value="Total: 0.00DH")
        tk.Label(total_frame, textvariable=self.total_var, font=("Arial", 12, "bold"), fg="#2c3e50").pack(side='right')

        # Zone des boutons fixes en bas
        button_frame = tk.Frame(self.dialog, bg='white', height=60)
        button_frame.pack(side='bottom', fill='x')
        button_frame.pack_propagate(False)
        inner_btn_frame = tk.Frame(button_frame, bg='white')
        inner_btn_frame.pack(expand=True, fill='both')
        btn_center_frame = tk.Frame(inner_btn_frame, bg='white')
        btn_center_frame.pack(expand=True, anchor='center')
        cancel_btn = tk.Button(btn_center_frame, text="Annuler", font=("Arial", 11), bg="#95a5a6", fg="white", width=12, command=self.dialog.destroy)
        cancel_btn.pack(side='left', padx=5)
        action_text = "Modifier" if self.purchase_id else "Enregistrer"
        save_btn = tk.Button(btn_center_frame, text=action_text, font=("Arial", 11, "bold"), bg="#2ecc71", fg="white", width=12, command=self.save_purchase)
        save_btn.pack(side='left', padx=5)
    
    def load_suppliers(self):
        """Charger la liste des fournisseurs"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, nom FROM fournisseurs ORDER BY nom")
        suppliers = cursor.fetchall()
        self.fournisseur_combo['values'] = [""] + [f"{sup['id']} - {sup['nom']}" for sup in suppliers]
        
        conn.close()
    
    def load_products(self):
        """Charger la liste des produits"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, nom, reference, prix_achat FROM produits ORDER BY nom")
        products = cursor.fetchall()
        self.produit_combo['values'] = [f"{p['id']} - {p['nom']} ({p['reference']})" for p in products]
        
        conn.close()
    
    def load_purchase_data(self):
        """Charger les données de l'achat à modifier"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Informations de base
        cursor.execute('''
            SELECT numero_bon, id_fournisseur, statut 
            FROM achats WHERE id = ?
        ''', (self.purchase_id,))
        
        purchase = cursor.fetchone()
        
        if purchase:
            self.numero_bon_var.set(purchase['numero_bon'])
            self.statut_var.set(purchase['statut'])
            
            if purchase['id_fournisseur']:
                cursor.execute("SELECT nom FROM fournisseurs WHERE id = ?", (purchase['id_fournisseur'],))
                fournisseur = cursor.fetchone()
                if fournisseur:
                    self.fournisseur_var.set(f"{purchase['id_fournisseur']} - {fournisseur['nom']}")
        
        # Lignes d'achat
        cursor.execute('''
            SELECT p.id as pid, p.nom, p.reference, la.quantite, la.prix_achat
            FROM lignes_achat la
            JOIN produits p ON la.id_produit = p.id
            WHERE la.id_achat = ?
        ''', (self.purchase_id,))
        
        for ligne in cursor.fetchall():
            total = ligne['quantite'] * ligne['prix_achat']
            display = f"{ligne['pid']} - {ligne['nom']} ({ligne['reference']})"
            self.products_tree.insert('', tk.END, values=(
                f"{ligne['nom']} ({ligne['reference']})", ligne['quantite'], f"{ligne['prix_achat']:.2f}DH", f"{total:.2f}DH"
            ))
            self.lignes_achat.append({
                'produit_id': ligne['pid'],
                'produit_text': display,
                'quantite': ligne['quantite'],
                'prix_achat': ligne['prix_achat']
            })
        
        self.calculate_total()
        conn.close()
    
    def add_product_to_purchase(self):
        """Ajouter un produit à la liste d'achat"""
        produit_text = self.produit_var.get()
        quantite = self.quantite_var.get()
        prix_achat = self.prix_achat_var.get()
        
        if not produit_text or not quantite or not prix_achat:
            messagebox.showwarning("Attention", "Veuillez remplir tous les champs du produit")
            return
        
        try:
            quantite = int(quantite)
            prix_achat = float(prix_achat)
            
            if quantite <= 0 or prix_achat <= 0:
                messagebox.showwarning("Attention", "La quantité et le prix doivent être positifs")
                return
            
            # Extraire l'ID et le nom du produit
            try:
                produit_id = int(produit_text.split(' - ')[0])
            except Exception:
                messagebox.showerror("Erreur", "Format du produit invalide. Veuillez sélectionner un produit de la liste.")
                return
            produit_nom = produit_text.split(' - ', 1)[1].rsplit(' (', 1)[0]
            
            total = quantite * prix_achat
            
            self.products_tree.insert('', tk.END, values=(
                produit_nom, quantite, f"{prix_achat:.2f}DH", f"{total:.2f}DH"
            ))
            
            self.lignes_achat.append({
                'produit_id': produit_id,
                'produit_text': produit_text,
                'quantite': quantite,
                'prix_achat': prix_achat
            })
            
            # Réinitialiser les champs
            self.quantite_var.set("")
            self.prix_achat_var.set("")
            
            self.calculate_total()
            
        except ValueError:
            messagebox.showerror("Erreur", "Veuillez entrer des valeurs numériques valides")
    
    def remove_selected_product(self):
        """Supprimer le produit sélectionné de la liste"""
        selected = self.products_tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un produit à supprimer")
            return
        
        for item in selected:
            index = self.products_tree.index(item)
            self.products_tree.delete(item)
            if index < len(self.lignes_achat):
                self.lignes_achat.pop(index)
        
        self.calculate_total()
    
    def edit_selected_product(self):
        """Modifier le produit sélectionné"""
        selected = self.products_tree.selection()
        if not selected or len(selected) > 1:
            messagebox.showwarning("Attention", "Veuillez sélectionner un seul produit à modifier")
            return
        
        item = selected[0]
        values = self.products_tree.item(item)['values']
        
        # Pré-remplir les champs avec les valeurs actuelles
        if index < len(self.lignes_achat) and 'produit_text' in self.lignes_achat[index]:
            self.produit_var.set(self.lignes_achat[index]['produit_text'])
        else:
            self.produit_var.set(values[0])
        self.quantite_var.set(values[1])
        self.prix_achat_var.set(values[2].replace('DH', '').strip())
        
        # Supprimer l'ancienne entrée
        self.remove_selected_product()
    
    def calculate_total(self):
        """Calculer le total de l'achat"""
        total = 0
        for item in self.products_tree.get_children():
            values = self.products_tree.item(item)['values']
            if len(values) >= 4:
                total_str = values[3].replace('DH', '').strip()
                try:
                    total += float(total_str)
                except ValueError:
                    pass
        
        self.total_var.set(f"Total: {total:.2f}DH")
        return total
    
    def save_purchase(self):
        """Sauvegarder l'achat"""
        try:
            numero_bon = self.numero_bon_var.get().strip()
            fournisseur_text = self.fournisseur_var.get()
            statut = self.statut_var.get()
            
            # Validation
            if not numero_bon:
                messagebox.showerror("Erreur", "Le numéro de bon est obligatoire")
                return
            
            if not self.lignes_achat:
                messagebox.showerror("Erreur", "Veuillez ajouter au moins un produit")
                return
            
            # Extraire l'ID du fournisseur
            id_fournisseur = None
            if fournisseur_text and ' - ' in fournisseur_text:
                id_fournisseur = int(fournisseur_text.split(' - ')[0])
            
            total = self.calculate_total()
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            if self.purchase_id:
                # Modification
                cursor.execute('''
                    UPDATE achats 
                    SET numero_bon=?, id_fournisseur=?, montant_total=?, statut=?
                    WHERE id=?
                ''', (numero_bon, id_fournisseur, total, statut, self.purchase_id))
                
                # Supprimer les anciennes lignes
                cursor.execute("DELETE FROM lignes_achat WHERE id_achat = ?", (self.purchase_id,))
            else:
                # Nouvel achat
                cursor.execute('''
                    INSERT INTO achats (numero_bon, id_fournisseur, montant_total, statut)
                    VALUES (?, ?, ?, ?)
                ''', (numero_bon, id_fournisseur, total, statut))
                self.purchase_id = cursor.lastrowid
            
            # Ajouter les lignes d'achat
            for ligne in self.lignes_achat:
                produit_id = ligne.get('produit_id')
                if not produit_id:
                    try:
                        produit_id = int(ligne['produit_text'].split(' - ')[0])
                    except Exception:
                        raise ValueError("Produit invalide dans la liste d'achat. Veuillez re-sélectionner le produit.")
                cursor.execute('''
                    INSERT INTO lignes_achat (id_achat, id_produit, quantite, prix_achat)
                    VALUES (?, ?, ?, ?)
                ''', (self.purchase_id, produit_id, ligne['quantite'], ligne['prix_achat']))
                
                # Mettre à jour le stock si l'achat est terminé et enregistrer le mouvement
                if statut == 'termine':
                    cursor.execute('''
                        UPDATE produits 
                        SET quantite = quantite + ?, prix_achat = ?
                        WHERE id = ?
                    ''', (ligne['quantite'], ligne['prix_achat'], produit_id))
                    cursor.execute('''
                        INSERT INTO mouvements_stock (id_produit, type_mouvement, quantite, id_operation, type_operation)
                        VALUES (?, 'entree', ?, ?, 'achat')
                    ''', (produit_id, ligne['quantite'], self.purchase_id))
            
            conn.commit()
            
            messagebox.showinfo("Succès", "Achat enregistré avec succès")
            self.dialog.destroy()
            self.callback()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erreur", "Un achat avec ce numéro de bon existe déjà!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")
        finally:
            try:
                conn.close()
            except Exception:
                pass

class PurchaseDetailsDialog:
    def __init__(self, parent, purchase_id, purchase_number):
        self.parent = parent
        self.purchase_id = purchase_id
        self.purchase_number = purchase_number
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Détails de l'Achat - {purchase_number}")
        self.dialog.geometry("700x500")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.center_dialog()
        self.setup_ui()
        self.load_purchase_details()
    
    def center_dialog(self):
        """Centrer la boîte de dialogue"""
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (700 // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (500 // 2)
        self.dialog.geometry(f"700x500+{x}+{y}")
    
    def setup_ui(self):
        """Configurer l'interface des détails"""
        main_frame = tk.Frame(self.dialog, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        tk.Label(main_frame, text=f"Détails de l'Achat: {self.purchase_number}", 
                font=("Arial", 16, "bold"), fg="#2c3e50").pack(pady=(0, 20))
        
        # Informations générales
        info_frame = tk.LabelFrame(main_frame, text="Informations Générales", 
                                  font=("Arial", 11, "bold"), padx=10, pady=10)
        info_frame.pack(fill='x', pady=10)
        
        self.info_text = tk.Text(info_frame, height=4, font=("Arial", 10))
        self.info_text.pack(fill='x')
        self.info_text.config(state='disabled')
        
        # Produits
        products_frame = tk.LabelFrame(main_frame, text="Produits Achetés", 
                                      font=("Arial", 11, "bold"), padx=10, pady=10)
        products_frame.pack(fill='both', expand=True, pady=10)
        
        columns = ("produit", "quantite", "prix", "total")
        self.products_tree = ttk.Treeview(products_frame, columns=columns, show='headings', height=12)
        
        self.products_tree.heading("produit", text="Produit")
        self.products_tree.heading("quantite", text="Quantité")
        self.products_tree.heading("prix", text="Prix Unitaire")
        self.products_tree.heading("total", text="Total")
        
        self.products_tree.column("produit", width=300)
        self.products_tree.column("quantite", width=100)
        self.products_tree.column("prix", width=120)
        self.products_tree.column("total", width=120)
        
        scrollbar = ttk.Scrollbar(products_frame, orient=tk.VERTICAL, command=self.products_tree.yview)
        self.products_tree.configure(yscrollcommand=scrollbar.set)
        
        self.products_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Bouton fermer
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(fill='x', pady=10)
        
        tk.Button(btn_frame, text="Fermer", 
                 font=("Arial", 10), bg="#95a5a6", fg="white",
                 command=self.dialog.destroy).pack(side='right')
    
    def load_purchase_details(self):
        """Charger les détails de l'achat"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Informations générales
        cursor.execute('''
            SELECT a.numero_bon, f.nom as fournisseur, a.date_achat, 
                   a.montant_total, a.statut
            FROM achats a
            LEFT JOIN fournisseurs f ON a.id_fournisseur = f.id
            WHERE a.id = ?
        ''', (self.purchase_id,))
        
        purchase = cursor.fetchone()
        
        info_text = f"N° Bon: {purchase['numero_bon']}\n"
        info_text += f"Fournisseur: {purchase['fournisseur'] or 'Non spécifié'}\n"
        info_text += f"Date: {purchase['date_achat'][:19] if purchase['date_achat'] else 'N/A'}\n"
        info_text += f"Montant Total: {purchase['montant_total']:.2f}DH\n"
        info_text += f"Statut: {purchase['statut']}"
        
        self.info_text.config(state='normal')
        self.info_text.delete('1.0', tk.END)
        self.info_text.insert('1.0', info_text)
        self.info_text.config(state='disabled')
        
        # Produits
        cursor.execute('''
            SELECT p.nom, p.reference, la.quantite, la.prix_achat
            FROM lignes_achat la
            JOIN produits p ON la.id_produit = p.id
            WHERE la.id_achat = ?
        ''', (self.purchase_id,))
        
        for ligne in cursor.fetchall():
            total = ligne['quantite'] * ligne['prix_achat']
            self.products_tree.insert('', tk.END, values=(
                f"{ligne['nom']} ({ligne['reference']})",
                ligne['quantite'],
                f"{ligne['prix_achat']:.2f}DH",
                f"{total:.2f}DH"
            ))
        
        conn.close()