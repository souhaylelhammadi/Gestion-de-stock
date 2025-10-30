# views/sale_view.py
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

class SaleView:
    def __init__(self, parent_frame, user_role):
        self.parent_frame = parent_frame
        self.user_role = user_role
        self.tree = None
        self.search_var = tk.StringVar()
        self.date_debut_var = tk.StringVar()
        self.date_fin_var = tk.StringVar()
        self.statut_var = tk.StringVar(value="Tous")
        
        # Définir les dates par défaut (mois en cours)
        today = datetime.now()
        first_day = today.replace(day=1)
        self.date_debut_var.set(first_day.strftime("%Y-%m-%d"))
        self.date_fin_var.set(today.strftime("%Y-%m-%d"))
        
        self.setup_ui()
        self.load_sales()
    
    def setup_ui(self):
        """Configurer l'interface des ventes"""
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        # Titre
        title_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        title_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(title_frame, text="Gestion des Ventes", 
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
        
        tk.Button(btn_frame, text="🛒 Nouvelle Vente", 
                 command=self.open_new_sale_dialog,
                 font=("Arial", 10, "bold"), bg="#27ae60", fg="white"
                 ).pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="👁️ Voir Détails", 
                 command=self.view_sale_details,
                 font=("Arial", 10), bg="#3498db", fg="white"
                 ).pack(side='left', padx=2)
        
        if self.user_role in ['admin', 'gerant']:
            tk.Button(btn_frame, text="✏️ Modifier", 
                     command=self.open_edit_sale_dialog,
                     font=("Arial", 10), bg="#f39c12", fg="white"
                     ).pack(side='left', padx=2)
            
            tk.Button(btn_frame, text="🗑️ Annuler", 
                     command=self.cancel_sale,
                     font=("Arial", 10), bg="#e74c3c", fg="white"
                     ).pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="🧾 Générer Facture", 
                 command=self.generate_invoice,
                 font=("Arial", 10), bg="#9b59b6", fg="white"
                 ).pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="🔄 Actualiser", 
                 command=self.load_sales,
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
                 command=self.search_sales).pack(side='left')
        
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
        """Créer le treeview des ventes"""
        # Frame pour le treeview et scrollbar
        tree_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        # Configuration du style
        style = ttk.Style()
        style.configure("Treeview", font=('Arial', 10), rowheight=25)
        style.configure("Treeview.Heading", font=('Arial', 11, 'bold'))
        
        # Colonnes
        columns = ("id", "numero_facture", "client_nom", "date_vente", "montant_total", "statut", "nb_produits")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # En-têtes
        self.tree.heading("id", text="ID")
        self.tree.heading("numero_facture", text="N° Facture")
        self.tree.heading("client_nom", text="Client")
        self.tree.heading("date_vente", text="Date Vente")
        self.tree.heading("montant_total", text="Montant Total")
        self.tree.heading("statut", text="Statut")
        self.tree.heading("nb_produits", text="Nb Produits")
        
        # Largeurs
        self.tree.column("id", width=60)
        self.tree.column("numero_facture", width=120)
        self.tree.column("client_nom", width=150)
        self.tree.column("date_vente", width=120)
        self.tree.column("montant_total", width=120)
        self.tree.column("statut", width=100)
        self.tree.column("nb_produits", width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Double-click pour voir les détails
        self.tree.bind('<Double-1>', lambda e: self.view_sale_details())
        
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
                COUNT(*) as total_ventes,
                SUM(montant_total) as total_montant,
                AVG(montant_total) as moyenne_montant,
                MAX(montant_total) as plus_grosse_vente
            FROM ventes 
            WHERE statut = 'termine'
        ''')
        
        stats = cursor.fetchone()
        
        # Ventes du jour
        cursor.execute('''
            SELECT COUNT(*), SUM(montant_total)
            FROM ventes 
            WHERE DATE(date_vente) = DATE('now')
            AND statut = 'termine'
        ''')
        
        stats_jour = cursor.fetchone()
        conn.close()
        
        # Cartes de statistiques
        cards_data = [
            ("🛒 Ventes Total", str(stats['total_ventes'] or 0), "#3498db"),
            ("💰 CA Total", f"{stats['total_montant'] or 0:,.2f}DH", "#2ecc71"),
            ("📊 Panier Moyen", f"{stats['moyenne_montant'] or 0:,.2f}DH", "#e67e22"),
            ("📅 Ventes Aujourd'hui", f"{stats_jour[1] or 0:,.2f}DH", "#9b59b6"),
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
    
    def load_sales(self, search_term="", date_debut="", date_fin="", statut="Tous"):
        """Charger les ventes depuis la base"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Construction de la requête avec filtres
        query = '''
            SELECT v.id, v.numero_facture, v.client_nom, v.date_vente, 
                   v.montant_total, v.statut,
                   COUNT(lv.id) as nb_produits
            FROM ventes v
            LEFT JOIN lignes_vente lv ON v.id = lv.id_vente
            WHERE 1=1
        '''
        params = []
        
        if search_term:
            query += " AND (v.numero_facture LIKE ? OR v.client_nom LIKE ?)"
            params.extend([f'%{search_term}%', f'%{search_term}%'])
        
        if date_debut:
            query += " AND DATE(v.date_vente) >= ?"
            params.append(date_debut)
        
        if date_fin:
            query += " AND DATE(v.date_vente) <= ?"
            params.append(date_fin)
        
        if statut != "Tous":
            query += " AND v.statut = ?"
            params.append(statut)
        
        query += " GROUP BY v.id ORDER BY v.date_vente DESC"
        
        cursor.execute(query, params)
        sales = cursor.fetchall()
        
        for sale in sales:
            # Formater la date
            date_vente = sale['date_vente'][:10] if sale['date_vente'] else ""
            
            # Formater le montant
            montant = f"{sale['montant_total']:,.2f}DH" if sale['montant_total'] else "0.00DH"
            
            # Formater le statut
            statut_text = {
                'en_cours': '🟡 En Cours',
                'termine': '🟢 Terminé',
                'annule': '🔴 Annulé'
            }.get(sale['statut'], sale['statut'])
            
            # Client
            client_nom = sale['client_nom'] or "Client non spécifié"
            
            self.tree.insert('', tk.END, values=(
                sale['id'],
                sale['numero_facture'],
                client_nom,
                date_vente,
                montant,
                statut_text,
                sale['nb_produits']
            ), tags=(sale['statut'],))
        
        conn.close()
    
    def search_sales(self):
        """Rechercher des ventes"""
        search_term = self.search_var.get().strip()
        date_debut = self.date_debut_var.get().strip()
        date_fin = self.date_fin_var.get().strip()
        statut = self.statut_var.get()
        
        self.load_sales(search_term, date_debut, date_fin, statut)
    
    def on_search_change(self, *args):
        """Recherche en temps réel"""
        if len(self.search_var.get()) > 2 or self.search_var.get() == "":
            self.search_sales()
    
    def filter_by_date(self):
        """Filtrer par date"""
        self.search_sales()
    
    def filter_by_status(self):
        """Filtrer par statut"""
        self.search_sales()
    
    def open_new_sale_dialog(self):
        """Ouvrir le dialogue de nouvelle vente"""
        SaleDialog(self.parent_frame, "Nouvelle Vente", self.load_sales)
    
    def open_edit_sale_dialog(self):
        """Ouvrir le dialogue de modification de vente"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner une vente à modifier")
            return
        
        item = self.tree.item(selected[0])
        sale_id = item['values'][0]
        
        # Vérifier si la vente peut être modifiée
        statut = item['values'][5]
        if statut == "🟢 Terminé":
            messagebox.showwarning("Attention", "Impossible de modifier une vente terminée")
            return
        
        SaleDialog(self.parent_frame, "Modifier la Vente", self.load_sales, sale_id)
    
    def view_sale_details(self):
        """Voir les détails d'une vente"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner une vente à visualiser")
            return
        
        item = self.tree.item(selected[0])
        sale_id = item['values'][0]
        sale_number = item['values'][1]
        
        SaleDetailsDialog(self.parent_frame, sale_id, sale_number)
    
    def cancel_sale(self):
        """Annuler la vente sélectionnée"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner une vente à annuler")
            return
        
        item = self.tree.item(selected[0])
        sale_number = item['values'][1]
        sale_id = item['values'][0]
        current_status = item['values'][5]
        
        if current_status == "🔴 Annulé":
            messagebox.showwarning("Attention", "Cette vente est déjà annulée")
            return
        
        if messagebox.askyesno("Confirmation", 
                             f"Êtes-vous sûr de vouloir annuler la vente '{sale_number}' ?\n\n"
                             "Cette action est irréversible et remettra les produits en stock."):
            conn = db.get_connection()
            cursor = conn.cursor()
            
            try:
                # Récupérer les lignes de vente pour remettre en stock
                cursor.execute('''
                    SELECT lv.id_produit, lv.quantite
                    FROM lignes_vente lv
                    WHERE lv.id_vente = ?
                ''', (sale_id,))
                
                lignes = cursor.fetchall()
                
                # Remettre les produits en stock
                for ligne in lignes:
                    cursor.execute('''
                        UPDATE produits 
                        SET quantite = quantite + ?
                        WHERE id = ?
                    ''', (ligne['quantite'], ligne['id_produit']))
                    cursor.execute('''
                        INSERT INTO mouvements_stock (id_produit, type_mouvement, quantite, id_operation, type_operation)
                        VALUES (?, 'entree', ?, ?, 'annulation_vente')
                    ''', (ligne['id_produit'], ligne['quantite'], sale_id))
                
                # Marquer la vente comme annulée
                cursor.execute('''
                    UPDATE ventes 
                    SET statut = 'annule'
                    WHERE id = ?
                ''', (sale_id,))
                
                conn.commit()
                messagebox.showinfo("Succès", "Vente annulée avec succès. Stock remis à jour.")
                self.load_sales()
                
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de l'annulation: {str(e)}")
            finally:
                conn.close()
    
    def generate_invoice(self):
        """Générer une facture pour la vente sélectionnée"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner une vente pour générer la facture")
            return
        
        item = self.tree.item(selected[0])
        sale_id = item['values'][0]
        sale_number = item['values'][1]
        
        # Vérifier si la vente est terminée
        if item['values'][5] != "🟢 Terminé":
            messagebox.showwarning("Attention", "Seules les ventes terminées peuvent générer une facture")
            return
        
        # Générer la facture (version simplifiée)
        self.generate_invoice_pdf(sale_id, sale_number)
    
    def generate_invoice_pdf(self, sale_id, sale_number):
        """Générer un vrai PDF de facture en utilisant ReportLab."""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()

            # Récupérer les informations de la vente
            cursor.execute('''
                SELECT v.numero_facture, v.date_vente, v.montant_total, v.statut
                FROM ventes v
                WHERE v.id = ?
            ''', (sale_id,))
            sale_info = cursor.fetchone()

            # Récupérer les lignes de vente
            cursor.execute('''
                SELECT p.nom, p.reference, lv.quantite, lv.prix_vente
                FROM lignes_vente lv
                JOIN produits p ON lv.id_produit = p.id
                WHERE lv.id_vente = ?
            ''', (sale_id,))
            lignes = cursor.fetchall()

            if not sale_info:
                messagebox.showerror("Erreur", "Vente introuvable pour générer la facture.")
                conn.close()
                return

            # Fichier de sortie
            filename = f"facture_{sale_info[0]}.pdf"

            # Construire le document
            doc = SimpleDocTemplate(filename, pagesize=A4)
            styles = getSampleStyleSheet()
            elements = []

            # Titre
            elements.append(Paragraph(f"FACTURE N° {sale_info[0]}", styles['Title']))
            elements.append(Spacer(1, 12))

            # Infos client
            infos = f"Date: {sale_info[1][:19] if sale_info[1] else ''}<br/>"
            elements.append(Paragraph(infos, styles['Normal']))
            elements.append(Spacer(1, 12))

            # Table des lignes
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

            # Totaux
            tva = total_ht * 0.20
            total_ttc = total_ht + tva
            elements.append(Paragraph(f"SOUS-TOTAL: {total_ht:.2f}DH", styles['Normal']))
            elements.append(Paragraph(f"TVA (20%): {tva:.2f}DH", styles['Normal']))
            elements.append(Paragraph(f"TOTAL TTC: {total_ttc:.2f}DH", styles['Heading2']))

            elements.append(Spacer(1, 24))
            elements.append(Paragraph(f"Statut: {sale_info['statut']}", styles['Normal']))
            elements.append(Spacer(1, 12))
            elements.append(Paragraph("Merci pour votre achat !", styles['Normal']))

            # Générer le PDF
            doc.build(elements)

            conn.close()
            messagebox.showinfo("Facture Générée", f"Facture PDF générée avec succès:\n{filename}")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la génération de la facture: {str(e)}")

class SaleDialog:
    def __init__(self, parent, title, callback, sale_id=None):
        self.parent = parent
        self.title = title
        self.callback = callback
        self.sale_id = sale_id
        self.lignes_vente = []  # Liste des produits dans la vente
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("800x600")
        self.dialog.resizable(True, True)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.center_dialog()
        self.setup_form()
        self.load_products()
        
        if sale_id:
            self.load_sale_data()
    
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
        info_frame = tk.LabelFrame(form_frame, text="Informations de la Vente", font=("Arial", 11, "bold"), padx=10, pady=10)
        info_frame.pack(fill='x', pady=10)
        top_frame = tk.Frame(info_frame)
        top_frame.pack(fill='x', pady=5)
        tk.Label(top_frame, text="N° Facture*:", font=("Arial", 10)).pack(side='left')
        self.numero_facture_var = tk.StringVar()
        if not self.sale_id:
            self.numero_facture_var.set(f"FACT-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
        tk.Entry(top_frame, textvariable=self.numero_facture_var, font=("Arial", 10), width=20).pack(side='left', padx=10)
        tk.Label(top_frame, text="Client:", font=("Arial", 10)).pack(side='left', padx=(20,0))
        self.client_nom_var = tk.StringVar()
        tk.Entry(top_frame, textvariable=self.client_nom_var, font=("Arial", 10), width=25).pack(side='left', padx=10)
        client_frame = tk.Frame(info_frame)
        client_frame.pack(fill='x', pady=5)
        tk.Label(client_frame, text="Tél Client:", font=("Arial", 10)).pack(side='left')
        self.client_tel_var = tk.StringVar()
        tk.Entry(client_frame, textvariable=self.client_tel_var, font=("Arial", 10), width=20).pack(side='left', padx=10)
        statut_frame = tk.Frame(info_frame)
        statut_frame.pack(fill='x', pady=5)
        tk.Label(statut_frame, text="Statut:", font=("Arial", 10)).pack(side='left')
        self.statut_var = tk.StringVar(value="en_cours")
        statut_combo = ttk.Combobox(statut_frame, textvariable=self.statut_var, values=["en_cours", "termine", "annule"], state="readonly", width=15)
        statut_combo.pack(side='left', padx=10)
        products_frame = tk.LabelFrame(form_frame, text="Produits à Vendre", font=("Arial", 11, "bold"), padx=10, pady=10)
        products_frame.pack(fill='x', pady=10)
        select_frame = tk.Frame(products_frame)
        select_frame.pack(fill='x', pady=5)
        tk.Label(select_frame, text="Produit:", font=("Arial", 10)).pack(side='left')
        self.produit_var = tk.StringVar()
        self.produit_combo = ttk.Combobox(select_frame, textvariable=self.produit_var, state="readonly", width=30)
        self.produit_combo.pack(side='left', padx=10)
        self.produit_combo.bind('<<ComboboxSelected>>', self.on_product_selected)
        tk.Label(select_frame, text="Quantité:", font=("Arial", 10)).pack(side='left')
        self.quantite_var = tk.StringVar()
        self.quantite_spinbox = tk.Spinbox(select_frame, textvariable=self.quantite_var, from_=1, to=1000, width=8, font=("Arial", 10))
        self.quantite_spinbox.pack(side='left', padx=10)
        tk.Label(select_frame, text="Prix Vente:", font=("Arial", 10)).pack(side='left')
        self.prix_vente_var = tk.StringVar()
        self.prix_vente_entry = tk.Entry(select_frame, textvariable=self.prix_vente_var, width=10, font=("Arial", 10), state='normal')
        self.prix_vente_entry.pack(side='left', padx=10)
        tk.Button(select_frame, text="➕ Ajouter", command=self.add_product_to_sale, font=("Arial", 10), bg="#27ae60", fg="white").pack(side='left', padx=10)
        self.stock_label = tk.Label(select_frame, text="Stock: -", font=("Arial", 9), fg="#7f8c8d")
        self.stock_label.pack(side='left', padx=10)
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
        action_text = "Modifier" if self.sale_id else "Enregistrer"
        save_btn = tk.Button(btn_center_frame, text=action_text, font=("Arial", 11, "bold"), bg="#2ecc71", fg="white", width=12, command=self.save_sale)
        save_btn.pack(side='left', padx=5)
    
    def load_products(self):
        """Charger la liste des produits"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, nom, reference, prix_vente, quantite FROM produits WHERE quantite > 0 ORDER BY nom")
        products = cursor.fetchall()
        self.produit_combo['values'] = [f"{p['id']} - {p['nom']} ({p['reference']}) - Stock: {p['quantite']}" for p in products]
        
        conn.close()
    
    def on_product_selected(self, event):
        """Quand un produit est sélectionné"""
        produit_text = self.produit_var.get()
        if produit_text:
            # Extraire l'ID du produit
            produit_id = int(produit_text.split(' - ')[0])
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT prix_vente, quantite FROM produits WHERE id = ?", (produit_id,))
            produit = cursor.fetchone()
            
            if produit:
                self.prix_vente_var.set(f"{produit['prix_vente']:.2f}")
                self.stock_label.config(text=f"Stock: {produit['quantite']}")
                
                # Définir la quantité maximale
                self.quantite_spinbox.config(to=produit['quantite'])
                self.quantite_var.set("1")
            
            conn.close()
    
    def load_sale_data(self):
        """Charger les données de la vente à modifier"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Informations de base
        cursor.execute('''
            SELECT numero_facture, client_nom, client_tel, statut 
            FROM ventes WHERE id = ?
        ''', (self.sale_id,))
        
        sale = cursor.fetchone()
        
        if sale:
            self.numero_facture_var.set(sale['numero_facture'])
            self.client_nom_var.set(sale['client_nom'] or "")
            self.client_tel_var.set(sale['client_tel'] or "")
            self.statut_var.set(sale['statut'])
        
        # Lignes de vente
        cursor.execute('''
            SELECT p.nom, p.reference, lv.quantite, lv.prix_vente, p.id
            FROM lignes_vente lv
            JOIN produits p ON lv.id_produit = p.id
            WHERE lv.id_vente = ?
        ''', (self.sale_id,))
        
        for ligne in cursor.fetchall():
            total = ligne['quantite'] * ligne['prix_vente']
            self.products_tree.insert('', tk.END, values=(
                f"{ligne['nom']} ({ligne['reference']})", 
                ligne['quantite'], 
                f"{ligne['prix_vente']:.2f}DH", 
                f"{total:.2f}DH"
            ))
            self.lignes_vente.append({
                'produit_id': ligne['id'],
                'produit_text': f"{ligne['id']} - {ligne['nom']} ({ligne['reference']})",
                'quantite': ligne['quantite'],
                'prix_vente': ligne['prix_vente']
            })
        
        self.calculate_total()
        conn.close()
    
    def add_product_to_sale(self):
        """Ajouter un produit à la liste de vente"""
        produit_text = self.produit_var.get()
        quantite = self.quantite_var.get()
        prix_vente = self.prix_vente_var.get().replace('DH', '').strip()
        
        if not produit_text or not quantite or not prix_vente:
            messagebox.showwarning("Attention", "Veuillez sélectionner un produit et saisir la quantité")
            return
        
        try:
            quantite = int(quantite)
            prix_vente = float(prix_vente)
            
            if quantite <= 0:
                messagebox.showwarning("Attention", "La quantité doit être positive")
                return
            
            # Vérifier le stock
            produit_id = int(produit_text.split(' - ')[0])
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT quantite, nom FROM produits WHERE id = ?", (produit_id,))
            produit = cursor.fetchone()
            conn.close()
            
            if produit['quantite'] < quantite:
                messagebox.showerror("Erreur", f"Stock insuffisant!\nStock disponible: {produit['quantite']}")
                return
            
            # Vérifier si le produit est déjà dans la liste
            for ligne in self.lignes_vente:
                if ligne['produit_id'] == produit_id:
                    messagebox.showwarning("Attention", "Ce produit est déjà dans la vente")
                    return
            
            total = quantite * prix_vente
            
            # Ajouter à l'affichage
            produit_nom = produit_text.split(' - ', 1)[1].rsplit(' - Stock:', 1)[0]
            self.products_tree.insert('', tk.END, values=(
                produit_nom, quantite, f"{prix_vente:.2f}DH", f"{total:.2f}DH"
            ))
            
            # Ajouter aux données
            self.lignes_vente.append({
                'produit_id': produit_id,
                'produit_text': produit_text,
                'quantite': quantite,
                'prix_vente': prix_vente
            })
            
            # Réinitialiser les champs
            self.produit_var.set("")
            self.quantite_var.set("1")
            self.prix_vente_var.set("")
            self.stock_label.config(text="Stock: -")
            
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
            if index < len(self.lignes_vente):
                self.lignes_vente.pop(index)
        
        self.calculate_total()
    
    def edit_selected_product(self):
        """Modifier le produit sélectionné"""
        selected = self.products_tree.selection()
        if not selected or len(selected) > 1:
            messagebox.showwarning("Attention", "Veuillez sélectionner un seul produit à modifier")
            return
        
        item = selected[0]
        values = self.products_tree.item(item)['values']
        
        # Trouver la ligne correspondante
        index = self.products_tree.index(item)
        if index < len(self.lignes_vente):
            ligne = self.lignes_vente[index]
            
            # Pré-remplir les champs avec les valeurs actuelles
            self.produit_var.set(ligne['produit_text'])
            self.quantite_var.set(values[1])
            self.prix_vente_var.set(values[2].replace('DH', '').strip())
            
            # Mettre à jour l'affichage du stock
            produit_id = ligne['produit_id']
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT quantite FROM produits WHERE id = ?", (produit_id,))
            produit = cursor.fetchone()
            conn.close()
            self.stock_label.config(text=f"Stock: {produit['quantite']}")
            
            # Supprimer l'ancienne entrée
            self.remove_selected_product()
    
    def calculate_total(self):
        """Calculer le total de la vente"""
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
    
    def save_sale(self):
        """Sauvegarder la vente"""
        try:
            numero_facture = self.numero_facture_var.get().strip()
            client_nom = self.client_nom_var.get().strip()
            client_tel = self.client_tel_var.get().strip()
            statut = self.statut_var.get()
            
            # Validation
            if not numero_facture:
                messagebox.showerror("Erreur", "Le numéro de facture est obligatoire")
                return
            
            if not self.lignes_vente:
                messagebox.showerror("Erreur", "Veuillez ajouter au moins un produit")
                return
            
            total = self.calculate_total()
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            if self.sale_id:
                # Modification
                cursor.execute('''
                    UPDATE ventes 
                    SET numero_facture=?, client_nom=?, client_tel=?, montant_total=?, statut=?
                    WHERE id=?
                ''', (numero_facture, client_nom, client_tel, total, statut, self.sale_id))
                
                # Supprimer les anciennes lignes
                cursor.execute("DELETE FROM lignes_vente WHERE id_vente = ?", (self.sale_id,))
            else:
                # Nouvelle vente
                cursor.execute('''
                    INSERT INTO ventes (numero_facture, client_nom, client_tel, montant_total, statut)
                    VALUES (?, ?, ?, ?, ?)
                ''', (numero_facture, client_nom, client_tel, total, statut))
                self.sale_id = cursor.lastrowid
            
            # Ajouter les lignes de vente
            for ligne in self.lignes_vente:
                cursor.execute('''
                    INSERT INTO lignes_vente (id_vente, id_produit, quantite, prix_vente)
                    VALUES (?, ?, ?, ?)
                ''', (self.sale_id, ligne['produit_id'], ligne['quantite'], ligne['prix_vente']))
                
                # Mettre à jour le stock si la vente est terminée et enregistrer le mouvement
                if statut == 'termine':
                    cursor.execute('''
                        UPDATE produits 
                        SET quantite = quantite - ?
                        WHERE id = ?
                    ''', (ligne['quantite'], ligne['produit_id']))
                    cursor.execute('''
                        INSERT INTO mouvements_stock (id_produit, type_mouvement, quantite, id_operation, type_operation)
                        VALUES (?, 'sortie', ?, ?, 'vente')
                    ''', (ligne['produit_id'], ligne['quantite'], self.sale_id))
            
            conn.commit()
            
            messagebox.showinfo("Succès", "Vente enregistrée avec succès")
            self.dialog.destroy()
            self.callback()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erreur", "Une vente avec ce numéro de facture existe déjà!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")
        finally:
            try:
                conn.close()
            except Exception:
                pass

class SaleDetailsDialog:
    def __init__(self, parent, sale_id, sale_number):
        self.parent = parent
        self.sale_id = sale_id
        self.sale_number = sale_number
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Détails de la Vente - {sale_number}")
        self.dialog.geometry("700x500")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.center_dialog()
        self.setup_ui()
        self.load_sale_details()
    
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
        
        tk.Label(main_frame, text=f"Détails de la Vente: {self.sale_number}", 
                font=("Arial", 16, "bold"), fg="#2c3e50").pack(pady=(0, 20))
        
        # Informations générales
        info_frame = tk.LabelFrame(main_frame, text="Informations Générales", 
                                  font=("Arial", 11, "bold"), padx=10, pady=10)
        info_frame.pack(fill='x', pady=10)
        
        self.info_text = tk.Text(info_frame, height=4, font=("Arial", 10))
        self.info_text.pack(fill='x')
        self.info_text.config(state='disabled')
        
        # Produits
        products_frame = tk.LabelFrame(main_frame, text="Produits Vendus", 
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
    
    def load_sale_details(self):
        """Charger les détails de la vente"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Informations générales
        cursor.execute('''
            SELECT v.numero_facture, v.client_nom, v.client_tel, v.date_vente, 
                   v.montant_total, v.statut
            FROM ventes v
            WHERE v.id = ?
        ''', (self.sale_id,))
        
        sale = cursor.fetchone()
        
        info_text = f"N° Facture: {sale['numero_facture']}\n"
        info_text += f"Client: {sale['client_nom'] or 'Non spécifié'}\n"
        info_text += f"Téléphone: {sale['client_tel'] or 'Non spécifié'}\n"
        info_text += f"Date: {sale['date_vente'][:19] if sale['date_vente'] else 'N/A'}\n"
        info_text += f"Montant Total: {sale['montant_total']:.2f}DH\n"
        info_text += f"Statut: {sale['statut']}"
        
        self.info_text.config(state='normal')
        self.info_text.delete('1.0', tk.END)
        self.info_text.insert('1.0', info_text)
        self.info_text.config(state='disabled')
        
        # Produits
        cursor.execute('''
            SELECT p.nom, p.reference, lv.quantite, lv.prix_vente
            FROM lignes_vente lv
            JOIN produits p ON lv.id_produit = p.id
            WHERE lv.id_vente = ?
        ''', (self.sale_id,))
        
        for ligne in cursor.fetchall():
            total = ligne['quantite'] * ligne['prix_vente']
            self.products_tree.insert('', tk.END, values=(
                f"{ligne['nom']} ({ligne['reference']})",
                ligne['quantite'],
                f"{ligne['prix_vente']:.2f}DH",
                f"{total:.2f}DH"
            ))
        
        conn.close()