# views/supplier_view.py
import tkinter as tk
import sqlite3
from tkinter import ttk, messagebox
from database import db

class SupplierView:
    def __init__(self, parent_frame, user_role):
        self.parent_frame = parent_frame
        self.user_role = user_role
        self.tree = None
        self.search_var = tk.StringVar()
        
        self.setup_ui()
        self.load_suppliers()
    
    def setup_ui(self):
        """Configurer l'interface des fournisseurs"""
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        # Titre
        title_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        title_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(title_frame, text="Gestion des Fournisseurs", 
                font=("Arial", 20, "bold"), fg="#2c3e50", bg="#ecf0f1"
                ).pack(side='left')
        
        # Contrôles
        self.create_controls(title_frame)
        
        # Treeview
        self.create_treeview()
        
        # Statistiques
        self.create_stats()
    
    def create_controls(self, parent):
        """Créer les contrôles (recherche, boutons)"""
        controls_frame = tk.Frame(parent, bg="#ecf0f1")
        controls_frame.pack(side='right')
        
        # Recherche
        search_frame = tk.Frame(controls_frame, bg="#ecf0f1")
        search_frame.pack(side='left', padx=10)
        
        tk.Entry(search_frame, textvariable=self.search_var, width=20,
                font=("Arial", 10)).pack(side='left', padx=(0, 5))
        tk.Button(search_frame, text="🔍 Rechercher", 
                 command=self.search_suppliers).pack(side='left')
        
        self.search_var.trace('w', self.on_search_change)
        
        # Boutons d'action
        btn_frame = tk.Frame(controls_frame, bg="#ecf0f1")
        btn_frame.pack(side='left', padx=10)
        
        if self.user_role in ['admin', 'gerant']:
            tk.Button(btn_frame, text="➕ Ajouter", 
                     command=self.open_add_dialog).pack(side='left', padx=2)
            tk.Button(btn_frame, text="✏️ Modifier", 
                     command=self.open_edit_dialog).pack(side='left', padx=2)
            tk.Button(btn_frame, text="🗑️ Supprimer", 
                     command=self.delete_supplier).pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="📊 Voir Achats", 
                 command=self.view_supplier_purchases,
                 font=("Arial", 10), bg="#3498db", fg="white").pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="🔄 Actualiser", 
                 command=self.load_suppliers).pack(side='left', padx=2)
    
    def create_treeview(self):
        """Créer le treeview des fournisseurs"""
        # Frame pour le treeview et scrollbar
        tree_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        # Configuration du style
        style = ttk.Style()
        style.configure("Treeview", font=('Arial', 10), rowheight=25)
        style.configure("Treeview.Heading", font=('Arial', 11, 'bold'))
        
        # Colonnes
        columns = ("id", "nom", "contact", "tel", "email", "adresse", "nb_achats", "total_achats")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # En-têtes
        self.tree.heading("id", text="ID")
        self.tree.heading("nom", text="Nom du Fournisseur")
        self.tree.heading("contact", text="Contact")
        self.tree.heading("tel", text="Téléphone")
        self.tree.heading("email", text="Email")
        self.tree.heading("adresse", text="Adresse")
        self.tree.heading("nb_achats", text="Nb Achats")
        self.tree.heading("total_achats", text="Total Achats")
        
        # Largeurs
        self.tree.column("id", width=60)
        self.tree.column("nom", width=180)
        self.tree.column("contact", width=120)
        self.tree.column("tel", width=120)
        self.tree.column("email", width=150)
        self.tree.column("adresse", width=200)
        self.tree.column("nb_achats", width=80)
        self.tree.column("total_achats", width=120)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Double-click pour modifier
        self.tree.bind('<Double-1>', lambda e: self.open_edit_dialog())
    
    def create_stats(self):
        """Créer la section des statistiques"""
        stats_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        stats_frame.pack(fill='x', pady=10)
        
        # Obtenir les statistiques
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                COUNT(DISTINCT f.id) as total_fournisseurs,
                COUNT(a.id) as total_achats,
                SUM(a.montant_total) as montant_total_achats,
                COUNT(DISTINCT p.id_fournisseur) as fournisseurs_actifs
            FROM fournisseurs f
            LEFT JOIN achats a ON f.id = a.id_fournisseur
            LEFT JOIN produits p ON f.id = p.id_fournisseur
        ''')
        
        stats = cursor.fetchone()
        conn.close()
        
        # Cartes de statistiques
        cards_data = [
            ("🏢 Fournisseurs Total", str(stats['total_fournisseurs']), "#3498db"),
            ("📦 Achats Total", str(stats['total_achats']), "#2ecc71"),
            ("💰 Montant Achats", f"{stats['montant_total_achats'] or 0:,.2f}DH", "#e67e22"),
            ("✅ Fournisseurs Actifs", f"{stats['fournisseurs_actifs']}/{stats['total_fournisseurs']}", "#9b59b6"),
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
    
    def load_suppliers(self, search_term=""):
        """Charger les fournisseurs depuis la base"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        if search_term:
            query = '''
                SELECT f.id, f.nom, f.contact, f.tel, f.email, f.adresse,
                       COUNT(a.id) as nb_achats,
                       COALESCE(SUM(a.montant_total), 0) as total_achats
                FROM fournisseurs f
                LEFT JOIN achats a ON f.id = a.id_fournisseur
                WHERE f.nom LIKE ? OR f.contact LIKE ? OR f.email LIKE ?
                GROUP BY f.id
                ORDER BY f.nom
            '''
            search_pattern = f'%{search_term}%'
            cursor.execute(query, (search_pattern, search_pattern, search_pattern))
        else:
            query = '''
                SELECT f.id, f.nom, f.contact, f.tel, f.email, f.adresse,
                       COUNT(a.id) as nb_achats,
                       COALESCE(SUM(a.montant_total), 0) as total_achats
                FROM fournisseurs f
                LEFT JOIN achats a ON f.id = a.id_fournisseur
                GROUP BY f.id
                ORDER BY f.nom
            '''
            cursor.execute(query)
        
        suppliers = cursor.fetchall()
        
        for supplier in suppliers:
            # Formater le total des achats
            total_achats = f"{supplier['total_achats']:,.2f}DH" if supplier['total_achats'] > 0 else "0.00DH"
            
            self.tree.insert('', tk.END, values=(
                supplier['id'],
                supplier['nom'],
                supplier['contact'] or "Non spécifié",
                supplier['tel'] or "Non spécifié",
                supplier['email'] or "Non spécifié",
                supplier['adresse'] or "Non spécifié",
                supplier['nb_achats'],
                total_achats
            ))
        
        conn.close()
    
    def search_suppliers(self):
        """Rechercher des fournisseurs"""
        search_term = self.search_var.get().strip()
        self.load_suppliers(search_term)
    
    def on_search_change(self, *args):
        """Recherche en temps réel"""
        if len(self.search_var.get()) > 2 or self.search_var.get() == "":
            self.search_suppliers()
    
    def open_add_dialog(self):
        """Ouvrir le dialogue d'ajout"""
        SupplierDialog(self.parent_frame, "Ajouter un Fournisseur", self.load_suppliers)
    
    def open_edit_dialog(self):
        """Ouvrir le dialogue de modification"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un fournisseur à modifier")
            return
        
        item = self.tree.item(selected[0])
        supplier_id = item['values'][0]
        
        SupplierDialog(self.parent_frame, "Modifier le Fournisseur", self.load_suppliers, supplier_id)
    
    def delete_supplier(self):
        """Supprimer le fournisseur sélectionné"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un fournisseur à supprimer")
            return
        
        item = self.tree.item(selected[0])
        supplier_name = item['values'][1]
        supplier_id = item['values'][0]
        
        # Vérifier si le fournisseur est utilisé
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Vérifier dans les produits
        cursor.execute("SELECT COUNT(*) FROM produits WHERE id_fournisseur = ?", (supplier_id,))
        product_count = cursor.fetchone()[0]
        
        # Vérifier dans les achats
        cursor.execute("SELECT COUNT(*) FROM achats WHERE id_fournisseur = ?", (supplier_id,))
        purchase_count = cursor.fetchone()[0]
        
        conn.close()
        
        if product_count > 0 or purchase_count > 0:
            messagebox.showerror("Erreur", 
                               f"Impossible de supprimer ce fournisseur car il est utilisé par:\n"
                               f"- {product_count} produit(s)\n"
                               f"- {purchase_count} achat(s)\n\n"
                               "Veuillez d'abord réaffecter ou supprimer les éléments concernés.")
            return
        
        if messagebox.askyesno("Confirmation", 
                             f"Êtes-vous sûr de vouloir supprimer le fournisseur '{supplier_name}' ?"):
            conn = db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute("DELETE FROM fournisseurs WHERE id = ?", (supplier_id,))
                conn.commit()
                messagebox.showinfo("Succès", "Fournisseur supprimé avec succès")
                self.load_suppliers()
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de la suppression: {str(e)}")
            finally:
                conn.close()
    
    def view_supplier_purchases(self):
        """Voir les achats d'un fournisseur"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un fournisseur")
            return
        
        item = self.tree.item(selected[0])
        supplier_id = item['values'][0]
        supplier_name = item['values'][1]
        
        SupplierPurchasesDialog(self.parent_frame, supplier_id, supplier_name)

class SupplierDialog:
    def __init__(self, parent, title, callback, supplier_id=None):
        self.parent = parent
        self.title = title
        self.callback = callback
        self.supplier_id = supplier_id
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x600")  # Augmenté la hauteur pour assurer la visibilité des boutons
        self.dialog.minsize(500, 600)    # Taille minimale pour garantir que tout est visible
        self.dialog.resizable(True, True)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.center_dialog()
        self.setup_form()
        
        if supplier_id:
            self.load_supplier_data()
    
    def center_dialog(self):
        """Centrer la boîte de dialogue"""
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (500 // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (600 // 2)
        self.dialog.geometry(f"+{x}+{y}")  # On garde la taille définie dans __init__
    
    def setup_form(self):
        """Configurer le formulaire"""
        # Titre en haut
        title_frame = tk.Frame(self.dialog, bg='white')
        title_frame.pack(fill='x', padx=20, pady=10)
        tk.Label(title_frame, text=self.title, 
                font=("Arial", 16, "bold"), fg="#2c3e50", bg='white').pack()

        # Conteneur principal pour le formulaire (entre le titre et les boutons)
        main_container = tk.Frame(self.dialog)
        main_container.pack(expand=True, fill='both', padx=20, pady=(0, 10))

        # Frame pour le contenu défilable avec scrollbar
        canvas_frame = tk.Frame(main_container)
        canvas_frame.pack(fill='both', expand=True)
        
        # Canvas et scrollbar
        canvas = tk.Canvas(canvas_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient='vertical', command=canvas.yview)
        
        # Frame pour le contenu du formulaire
        form_frame = tk.Frame(canvas)
        
        # Configuration du canvas
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Placement des widgets
        scrollbar.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        
        # Créer la fenêtre du canvas avec le form_frame
        canvas_window = canvas.create_window((0, 0), window=form_frame, anchor='nw')
        
        # Mise à jour de la région de défilement
        def on_frame_configure(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            # S'assurer que le form_frame prend toute la largeur du canvas
            canvas.itemconfig(canvas_window, width=canvas.winfo_width())
        
        # Mise à jour de la largeur du form_frame quand le canvas change de taille
        def on_canvas_configure(event):
            canvas.itemconfig(canvas_window, width=event.width)
        
        # Bindings des événements
        form_frame.bind('<Configure>', on_frame_configure)
        canvas.bind('<Configure>', on_canvas_configure)
        
        # Défilement avec la molette de la souris
        def on_mousewheel(event):
            if canvas.winfo_exists():
                canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            
        def bind_mousewheel(event=None):
            canvas.bind_all("<MouseWheel>", on_mousewheel)
            
        def unbind_mousewheel(event=None):
            canvas.unbind_all("<MouseWheel>")
        
        # N'activer le défilement que lorsque la souris est sur le canvas
        canvas.bind("<Enter>", bind_mousewheel)
        canvas.bind("<Leave>", unbind_mousewheel)
        
        # Nettoyer les bindings lorsque la fenêtre est fermée
        self.dialog.protocol("WM_DELETE_WINDOW", lambda: [unbind_mousewheel(), self.dialog.destroy()])
        
        # Forcer la largeur minimale du form_frame
        form_frame.grid_columnconfigure(0, minsize=460)
        
        # Champs du formulaire avec grid layout pour un meilleur contrôle
        self.fields = {}
        
        # Nom du fournisseur
        tk.Label(form_frame, text="Nom du Fournisseur*", 
                font=("Arial", 11)).grid(row=0, column=0, sticky='w', pady=(0, 5))
        self.fields["nom"] = tk.Entry(form_frame, font=("Arial", 12))
        self.fields["nom"].grid(row=1, column=0, sticky='ew', pady=(0, 10))
        
        # Contact
        tk.Label(form_frame, text="Personne à contacter", 
                font=("Arial", 11)).grid(row=2, column=0, sticky='w', pady=(0, 5))
        self.fields["contact"] = tk.Entry(form_frame, font=("Arial", 12))
        self.fields["contact"].grid(row=3, column=0, sticky='ew', pady=(0, 10))
        
        # Téléphone et Email dans un sous-frame
        contact_info_frame = tk.Frame(form_frame)
        contact_info_frame.grid(row=4, column=0, sticky='ew', pady=(0, 10))
        contact_info_frame.grid_columnconfigure(0, weight=1)
        contact_info_frame.grid_columnconfigure(1, weight=1)
        
        # Téléphone
        tk.Label(contact_info_frame, text="Téléphone", 
                font=("Arial", 11)).grid(row=0, column=0, sticky='w', pady=(0, 5), padx=(0, 10))
        self.fields["tel"] = tk.Entry(contact_info_frame, font=("Arial", 12))
        self.fields["tel"].grid(row=1, column=0, sticky='ew', pady=(0, 5), padx=(0, 10))
        
        # Email
        tk.Label(contact_info_frame, text="Email", 
                font=("Arial", 11)).grid(row=0, column=1, sticky='w', pady=(0, 5))
        self.fields["email"] = tk.Entry(contact_info_frame, font=("Arial", 12))
        self.fields["email"].grid(row=1, column=1, sticky='ew', pady=(0, 5))
        
        # Adresse
        tk.Label(form_frame, text="Adresse", 
                font=("Arial", 11)).grid(row=5, column=0, sticky='w', pady=(0, 5))
        self.fields["adresse"] = tk.Text(form_frame, font=("Arial", 11), height=3)
        self.fields["adresse"].grid(row=6, column=0, sticky='ew', pady=(0, 10))
        
        # Configure grid pour étirer les widgets horizontalement
        form_frame.grid_columnconfigure(0, weight=1)
        
        # Informations statistiques (en mode édition)
        # Informations statistiques en mode édition
        if self.supplier_id:
            info_frame = tk.Frame(form_frame, bg="#f8f9fa", relief='sunken', bd=1)
            info_frame.grid(row=7, column=0, sticky='ew', pady=10)
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    (SELECT COUNT(*) FROM produits WHERE id_fournisseur = ?) as nb_produits,
                    (SELECT COUNT(*) FROM achats WHERE id_fournisseur = ?) as nb_achats,
                    (SELECT COALESCE(SUM(montant_total), 0) FROM achats WHERE id_fournisseur = ?) as total_achats
            ''', (self.supplier_id, self.supplier_id, self.supplier_id))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                info_text = f"📦 {result['nb_produits']} produit(s) • 📊 {result['nb_achats']} achat(s) • 💰 {result['total_achats']:,.2f}DH"
                tk.Label(info_frame, text=info_text, font=("Arial", 10), 
                        bg="#f8f9fa", fg="#6c757d").pack(pady=5)
        
        # Zone des boutons en bas (fixe)
        button_frame = tk.Frame(self.dialog, bg='white', height=60)
        button_frame.pack(side='bottom', fill='x')
        button_frame.pack_propagate(False)  # Empêche le frame de se réduire
        
        # Conteneur intérieur pour les boutons
        inner_btn_frame = tk.Frame(button_frame, bg='white')
        inner_btn_frame.pack(expand=True, fill='both')
        
        # Centrer les boutons horizontalement et verticalement
        btn_center_frame = tk.Frame(inner_btn_frame, bg='white')
        btn_center_frame.pack(expand=True, anchor='center')
        
        # Bouton Annuler
        cancel_btn = tk.Button(btn_center_frame, text="Annuler",
                             font=("Arial", 11), bg="#95a5a6", fg="white",
                             width=12, command=self.dialog.destroy)
        cancel_btn.pack(side='left', padx=5)
        
        # Bouton Modifier/Ajouter
        action_text = "Modifier" if self.supplier_id else "Ajouter"
        save_btn = tk.Button(btn_center_frame, text=action_text,
                           font=("Arial", 11, "bold"), bg="#2ecc71", fg="white",
                           width=12, command=self.save_supplier)
        save_btn.pack(side='left', padx=5)
    
    def load_supplier_data(self):
        """Charger les données du fournisseur à modifier"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT nom, contact, tel, email, adresse 
            FROM fournisseurs WHERE id = ?
        ''', (self.supplier_id,))
        
        supplier = cursor.fetchone()
        conn.close()
        
        if supplier:
            self.fields["nom"].insert(0, supplier['nom'])
            self.fields["contact"].insert(0, supplier['contact'] or "")
            self.fields["tel"].insert(0, supplier['tel'] or "")
            self.fields["email"].insert(0, supplier['email'] or "")
            self.fields["adresse"].insert("1.0", supplier['adresse'] or "")
    
    def save_supplier(self):
        """Sauvegarder le fournisseur"""
        try:
            # Récupérer les valeurs
            nom = self.fields["nom"].get().strip()
            contact = self.fields["contact"].get().strip()
            tel = self.fields["tel"].get().strip()
            email = self.fields["email"].get().strip()
            adresse = self.fields["adresse"].get("1.0", tk.END).strip()
            
            # Validation
            if not nom:
                messagebox.showerror("Erreur", "Le nom du fournisseur est obligatoire")
                return
            
            # Validation email basique
            if email and '@' not in email:
                messagebox.showwarning("Attention", "L'adresse email semble invalide")
            
            # Sauvegarde
            conn = db.get_connection()
            cursor = conn.cursor()
            
            if self.supplier_id:
                # Modification
                cursor.execute('''
                    UPDATE fournisseurs 
                    SET nom=?, contact=?, tel=?, email=?, adresse=?
                    WHERE id=?
                ''', (nom, contact, tel, email, adresse, self.supplier_id))
            else:
                # Ajout
                cursor.execute('''
                    INSERT INTO fournisseurs (nom, contact, tel, email, adresse)
                    VALUES (?, ?, ?, ?, ?)
                ''', (nom, contact, tel, email, adresse))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Succès", 
                              "Fournisseur sauvegardé avec succès" if self.supplier_id else "Fournisseur ajouté avec succès")
            self.dialog.destroy()
            self.callback()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erreur", "Un fournisseur avec ce nom existe déjà!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")

class SupplierPurchasesDialog:
    def __init__(self, parent, supplier_id, supplier_name):
        self.parent = parent
        self.supplier_id = supplier_id
        self.supplier_name = supplier_name
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Achats - {supplier_name}")
        self.dialog.geometry("900x600")
        self.dialog.resizable(True, True)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.center_dialog()
        self.setup_ui()
        self.load_supplier_purchases()
    
    def center_dialog(self):
        """Centrer la boîte de dialogue"""
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (900 // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (600 // 2)
        self.dialog.geometry(f"900x600+{x}+{y}")
    
    def setup_ui(self):
        """Configurer l'interface des achats du fournisseur"""
        main_frame = tk.Frame(self.dialog, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # En-tête
        header_frame = tk.Frame(main_frame)
        header_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(header_frame, text=f"Historique des Achats - {self.supplier_name}", 
                font=("Arial", 16, "bold"), fg="#2c3e50").pack(side='left')
        
        # Statistiques du fournisseur
        self.create_supplier_stats(main_frame)
        
        # Treeview des achats
        self.create_purchases_treeview(main_frame)
        
        # Bouton fermer
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(fill='x', pady=10)
        
        tk.Button(btn_frame, text="Fermer", 
                 font=("Arial", 10), bg="#95a5a6", fg="white",
                 command=self.dialog.destroy).pack(side='right')
    
    def create_supplier_stats(self, parent):
        """Créer les statistiques du fournisseur"""
        stats_frame = tk.Frame(parent, bg="#ecf0f1")
        stats_frame.pack(fill='x', pady=10)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Statistiques détaillées
        cursor.execute('''
            SELECT 
                COUNT(a.id) as total_achats,
                SUM(a.montant_total) as total_montant,
                AVG(a.montant_total) as moyenne_achat,
                MIN(a.date_achat) as premier_achat,
                MAX(a.date_achat) as dernier_achat,
                COUNT(p.id) as nb_produits
            FROM fournisseurs f
            LEFT JOIN achats a ON f.id = a.id_fournisseur
            LEFT JOIN produits p ON f.id = p.id_fournisseur
            WHERE f.id = ?
            GROUP BY f.id
        ''', (self.supplier_id,))
        
        stats = cursor.fetchone()
        conn.close()
        
        if stats:
            cards_data = [
                ("📦 Achats Total", str(stats['total_achats'] or 0), "#3498db"),
                ("💰 Montant Total", f"{stats['total_montant'] or 0:,.2f}DH", "#2ecc71"),
                ("📊 Moyenne/Achat", f"{stats['moyenne_achat'] or 0:,.2f}DH", "#e67e22"),
                ("📦 Produits", str(stats['nb_produits'] or 0), "#9b59b6"),
            ]
            
            for text, value, color in cards_data:
                card = self.create_stat_card(stats_frame, text, value, color)
                card.pack(side='left', padx=5, expand=True, fill='both')
    
    def create_stat_card(self, parent, title, value, color):
        """Créer une carte de statistique"""
        card = tk.Frame(parent, bg=color, padx=10, pady=8, relief='raised', bd=1)
        
        tk.Label(card, text=title, font=("Arial", 9, "bold"),
                bg=color, fg="white").pack()
        tk.Label(card, text=value, font=("Arial", 12, "bold"),
                bg=color, fg="white").pack()
        
        return card
    
    def create_purchases_treeview(self, parent):
        """Créer le treeview des achats"""
        # Frame pour le treeview
        tree_frame = tk.Frame(parent)
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        # Colonnes
        columns = ("id", "numero_bon", "date_achat", "montant_total", "statut", "nb_produits")
        self.purchases_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # En-têtes
        self.purchases_tree.heading("id", text="ID")
        self.purchases_tree.heading("numero_bon", text="N° Bon")
        self.purchases_tree.heading("date_achat", text="Date Achat")
        self.purchases_tree.heading("montant_total", text="Montant Total")
        self.purchases_tree.heading("statut", text="Statut")
        self.purchases_tree.heading("nb_produits", text="Nb Produits")
        
        # Largeurs
        self.purchases_tree.column("id", width=60)
        self.purchases_tree.column("numero_bon", width=120)
        self.purchases_tree.column("date_achat", width=120)
        self.purchases_tree.column("montant_total", width=120)
        self.purchases_tree.column("statut", width=100)
        self.purchases_tree.column("nb_produits", width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.purchases_tree.yview)
        self.purchases_tree.configure(yscrollcommand=scrollbar.set)
        
        self.purchases_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Configurer les tags pour le style
        self.purchases_tree.tag_configure('en_cours', background='#fff3cd')
        self.purchases_tree.tag_configure('termine', background='#d4edda')
        self.purchases_tree.tag_configure('annule', background='#f8d7da')
        
        # Double-click pour voir les détails
        self.purchases_tree.bind('<Double-1>', self.view_purchase_details)
    
    def load_supplier_purchases(self):
        """Charger les achats du fournisseur"""
        for item in self.purchases_tree.get_children():
            self.purchases_tree.delete(item)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT a.id, a.numero_bon, a.date_achat, a.montant_total, a.statut,
                   COUNT(la.id) as nb_produits
            FROM achats a
            LEFT JOIN lignes_achat la ON a.id = la.id_achat
            WHERE a.id_fournisseur = ?
            GROUP BY a.id
            ORDER BY a.date_achat DESC
        ''', (self.supplier_id,))
        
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
            
            self.purchases_tree.insert('', tk.END, values=(
                purchase['id'],
                purchase['numero_bon'],
                date_achat,
                montant,
                statut_text,
                purchase['nb_produits']
            ), tags=(purchase['statut'],))
        
        # Si aucun achat
        if not purchases:
            self.purchases_tree.insert('', tk.END, values=(
                "", "Aucun achat trouvé", "", "", "", ""
            ))
        
        conn.close()
    
    def view_purchase_details(self, event):
        """Voir les détails d'un achat"""
        selected = self.purchases_tree.selection()
        if not selected:
            return
        
        item = self.purchases_tree.item(selected[0])
        purchase_id = item['values'][0]
        
        # Vérifier que c'est bien un achat (pas le message "Aucun achat")
        if not purchase_id:
            return
        
        purchase_number = item['values'][1]
        
        # Utiliser la classe PurchaseDetailsDialog du module purchase_view
        # Pour l'instant, on va afficher un message simple
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.nom, p.reference, la.quantite, la.prix_achat,
                   (la.quantite * la.prix_achat) as total_ligne
            FROM lignes_achat la
            JOIN produits p ON la.id_produit = p.id
            WHERE la.id_achat = ?
        ''', (purchase_id,))
        
        lignes = cursor.fetchall()
        
        details_text = f"Détails de l'achat {purchase_number}:\n\n"
        for ligne in lignes:
            details_text += f"• {ligne['nom']} ({ligne['reference']})\n"
            details_text += f"  Quantité: {ligne['quantite']} x {ligne['prix_achat']:.2f}DH = {ligne['total_ligne']:.2f}DH\n\n"
        
        conn.close()
        
        # Afficher dans une nouvelle fenêtre
        details_window = tk.Toplevel(self.dialog)
        details_window.title(f"Détails Achat - {purchase_number}")
        details_window.geometry("500x400")
        
        text_widget = tk.Text(details_window, wrap=tk.WORD, padx=10, pady=10)
        text_widget.insert('1.0', details_text)
        text_widget.config(state='disabled')
        
        scrollbar = tk.Scrollbar(details_window, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Bouton fermer
        tk.Button(details_window, text="Fermer", 
                 command=details_window.destroy).pack(pady=10)