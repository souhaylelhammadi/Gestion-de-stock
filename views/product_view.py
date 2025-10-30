# views/product_view.py
import tkinter as tk
from tkinter import ttk, messagebox
from database import db
import sqlite3

class ProductView:
    def __init__(self, parent_frame, user_role):
        self.parent_frame = parent_frame
        self.user_role = user_role
        self.tree = None
        self.search_var = tk.StringVar()
        
        self.setup_ui()
        self.load_products()
    
    def setup_ui(self):
        """Configurer l'interface des produits"""
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        # Titre
        title_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        title_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(title_frame, text="Gestion des Produits", 
                font=("Arial", 20, "bold"), fg="#2c3e50", bg="#ecf0f1"
                ).pack(side='left')
        
        # Contrôles
        self.create_controls(title_frame)
        
        # Treeview
        self.create_treeview()
    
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
                 command=self.search_products).pack(side='left')
        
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
                     command=self.delete_product).pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="🔄 Actualiser", 
                 command=self.load_products).pack(side='left', padx=2)
    
    def create_treeview(self):
        """Créer le treeview des produits"""
        # Frame pour le treeview et scrollbar
        tree_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        tree_frame.pack(fill='both', expand=True)
        
        # Configuration du style
        style = ttk.Style()
        style.configure("Treeview", font=('Arial', 10), rowheight=25)
        style.configure("Treeview.Heading", font=('Arial', 11, 'bold'))
        
        # Colonnes
        columns = ("id", "ref", "nom", "categorie", "fournisseur", "quantite", "prix_achat", "prix_vente", "seuil")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)
        
        # En-têtes
        self.tree.heading("id", text="ID")
        self.tree.heading("ref", text="Référence")
        self.tree.heading("nom", text="Nom")
        self.tree.heading("categorie", text="Catégorie")
        self.tree.heading("fournisseur", text="Fournisseur")
        self.tree.heading("quantite", text="Quantité")
        self.tree.heading("prix_achat", text="Prix Achat")
        self.tree.heading("prix_vente", text="Prix Vente")
        self.tree.heading("seuil", text="Seuil")
        
        # Largeurs
        self.tree.column("id", width=50)
        self.tree.column("ref", width=100)
        self.tree.column("nom", width=200)
        self.tree.column("categorie", width=150)
        self.tree.column("fournisseur", width=150)
        self.tree.column("quantite", width=80)
        self.tree.column("prix_achat", width=100)
        self.tree.column("prix_vente", width=100)
        self.tree.column("seuil", width=80)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Double-click pour modifier
        self.tree.bind('<Double-1>', lambda e: self.open_edit_dialog())
    
    def load_products(self, search_term=""):
        """Charger les produits depuis la base"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        if search_term:
            query = '''
                SELECT p.id, p.reference, p.nom, c.nom as categorie, f.nom as fournisseur,
                       p.quantite, p.prix_achat, p.prix_vente, p.seuil_alerte
                FROM produits p
                LEFT JOIN categories c ON p.id_categorie = c.id
                LEFT JOIN fournisseurs f ON p.id_fournisseur = f.id
                WHERE p.nom LIKE ? OR p.reference LIKE ? OR c.nom LIKE ?
                ORDER BY p.nom
            '''
            search_pattern = f'%{search_term}%'
            cursor.execute(query, (search_pattern, search_pattern, search_pattern))
        else:
            query = '''
                SELECT p.id, p.reference, p.nom, c.nom as categorie, f.nom as fournisseur,
                       p.quantite, p.prix_achat, p.prix_vente, p.seuil_alerte
                FROM produits p
                LEFT JOIN categories c ON p.id_categorie = c.id
                LEFT JOIN fournisseurs f ON p.id_fournisseur = f.id
                ORDER BY p.nom
            '''
            cursor.execute(query)
        
        products = cursor.fetchall()
        
        # Configurer les tags pour le style
        self.tree.tag_configure('stock_bas', background='#fff3cd')
        self.tree.tag_configure('rupture', background='#f8d7da')
        
        for product in products:
            tags = ()
            if product['quantite'] == 0:
                tags = ('rupture',)
            elif product['quantite'] <= product['seuil_alerte']:
                tags = ('stock_bas',)
            
            self.tree.insert('', tk.END, values=(
                product['id'], product['reference'], product['nom'],
                product['categorie'] or 'Non catégorisé',
                product['fournisseur'] or 'Non défini',
                product['quantite'], f"{product['prix_achat']:.2f}DH",
                f"{product['prix_vente']:.2f}DH", product['seuil_alerte']
            ), tags=tags)
        
        conn.close()
    
    def search_products(self):
        """Rechercher des produits"""
        search_term = self.search_var.get().strip()
        self.load_products(search_term)
    
    def on_search_change(self, *args):
        """Recherche en temps réel"""
        if len(self.search_var.get()) > 2 or self.search_var.get() == "":
            self.search_products()
    
    def open_add_dialog(self):
        """Ouvrir le dialogue d'ajout"""
        root_window = self.parent_frame.winfo_toplevel()
        dialog = ProductDialog(root_window, "Ajouter un Produit", self.load_products)
        root_window.wait_window(dialog.dialog)
    
    def open_edit_dialog(self):
        """Ouvrir le dialogue de modification"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un produit à modifier")
            return
        
        item = self.tree.item(selected[0])
        product_id = item['values'][0]
        root_window = self.parent_frame.winfo_toplevel()
        dialog = ProductDialog(root_window, "Modifier le Produit", self.load_products, product_id)
        root_window.wait_window(dialog.dialog)
    
    def delete_product(self):
        """Supprimer le produit sélectionné"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un produit à supprimer")
            return
        
        item = self.tree.item(selected[0])
        product_name = item['values'][2]
        product_id = item['values'][0]
        
        # Vérifier si le produit est utilisé dans des ventes/achats
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) FROM lignes_vente WHERE id_produit = ?
            UNION ALL
            SELECT COUNT(*) FROM lignes_achat WHERE id_produit = ?
        ''', (product_id, product_id))
        
        results = cursor.fetchall()
        total_usage = sum(result[0] for result in results)
        conn.close()
        
        if total_usage > 0:
            messagebox.showerror("Erreur", 
                               "Impossible de supprimer ce produit car il est utilisé dans des transactions.")
            return
        
        if messagebox.askyesno("Confirmation", 
                             f"Êtes-vous sûr de vouloir supprimer le produit '{product_name}' ?"):
            conn = db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute("DELETE FROM produits WHERE id = ?", (product_id,))
                conn.commit()
                messagebox.showinfo("Succès", "Produit supprimé avec succès")
                self.load_products()
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de la suppression: {str(e)}")
            finally:
                conn.close()

class ProductDialog:
    def __init__(self, parent, title, callback, product_id=None):
        self.parent = parent
        self.title = title
        self.callback = callback
        self.product_id = product_id
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x600")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.center_dialog()
        self.setup_form()
        self.load_categories_suppliers()
        
        if product_id:
            self.load_product_data()
    
    def center_dialog(self):
        """Centrer la boîte de dialogue"""
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (500 // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (600 // 2)
        self.dialog.geometry(f"500x600+{x}+{y}")
    
    def setup_form(self):
        """Configurer le formulaire avec zone de contenu et boutons fixes en bas"""
        # Main container that fills the dialog
        main_frame = tk.Frame(self.dialog)
        main_frame.pack(fill='both', expand=True)

        # Content area with scrollable canvas so fields don't push buttons off-screen
        content_outer = tk.Frame(main_frame)
        content_outer.pack(fill='both', expand=True)

        canvas = tk.Canvas(content_outer, borderwidth=0)
        vsb = ttk.Scrollbar(content_outer, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)

        # Inner frame placed inside the canvas
        content_frame = tk.Frame(canvas, padx=20, pady=10)
        canvas.create_window((0, 0), window=content_frame, anchor='nw')

        def _on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox('all'))

        content_frame.bind('<Configure>', _on_frame_configure)

        tk.Label(content_frame, text=self.title, 
                 font=("Arial", 16, "bold"), fg="#2c3e50").pack(pady=(0, 12))

        # Champs du formulaire
        self.fields = {}
        field_configs = [
            ("Référence*", "reference", "entry"),
            ("Nom du Produit*", "nom", "entry"),
            ("Description", "description", "text"),
            ("Quantité*", "quantite", "spinbox"),
            ("Prix d'Achat (DH)*", "prix_achat", "entry"),
            ("Prix de Vente (DH)*", "prix_vente", "entry"),
            ("Seuil d'Alerte", "seuil_alerte", "spinbox"),
            ("Catégorie", "id_categorie", "combobox"),
            ("Fournisseur", "id_fournisseur", "combobox"),
        ]

        for label, field, field_type in field_configs:
            frame = tk.Frame(content_frame)
            frame.pack(fill='x', pady=6)

            tk.Label(frame, text=label, font=("Arial", 10)).pack(anchor='w')

            if field_type == "entry":
                widget = tk.Entry(frame, font=("Arial", 11))
                widget.pack(fill='x', pady=2)
            elif field_type == "text":
                widget = tk.Text(frame, font=("Arial", 11), height=3)
                widget.pack(fill='x', pady=2)
            elif field_type == "spinbox":
                widget = tk.Spinbox(frame, from_=0, to=10000, font=("Arial", 11))
                widget.pack(fill='x', pady=2)
            elif field_type == "combobox":
                widget = ttk.Combobox(frame, font=("Arial", 11), state="readonly")
                widget.pack(fill='x', pady=2)

            self.fields[field] = widget

        # Valeurs par défaut
        self.fields["quantite"].delete(0, tk.END)
        self.fields["quantite"].insert(0, "0")
        self.fields["seuil_alerte"].delete(0, tk.END)
        self.fields["seuil_alerte"].insert(0, "5")

        # Button container fixed at bottom so buttons remain visible
        button_container = tk.Frame(main_frame, bg='#f0f0f0', padx=16, pady=12)
        button_container.pack(fill='x', side='bottom')

        btn_frame = tk.Frame(button_container, bg='#f0f0f0')
        btn_frame.pack()

        tk.Button(btn_frame, text="Annuler", 
                  font=("Arial", 11), bg="#95a5a6", fg="white",
                  command=self.dialog.destroy, width=10).pack(side='left', padx=8)

        action_text = "Modifier" if self.product_id else "Ajouter"
        tk.Button(btn_frame, text=action_text, 
                  font=("Arial", 11, "bold"), bg="#2ecc71", fg="white",
                  command=self.save_product, width=10).pack(side='left', padx=8)
    
    def load_categories_suppliers(self):
        """Charger les catégories et fournisseurs"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Catégories
        cursor.execute("SELECT id, nom FROM categories ORDER BY nom")
        categories = cursor.fetchall()
        self.fields["id_categorie"]['values'] = [""] + [f"{cat['id']} - {cat['nom']}" for cat in categories]
        
        # Fournisseurs
        cursor.execute("SELECT id, nom FROM fournisseurs ORDER BY nom")
        suppliers = cursor.fetchall()
        self.fields["id_fournisseur"]['values'] = [""] + [f"{sup['id']} - {sup['nom']}" for sup in suppliers]
        
        conn.close()
    
    def load_product_data(self):
        """Charger les données du produit à modifier"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT reference, nom, description, quantite, prix_achat, prix_vente, 
                   seuil_alerte, id_categorie, id_fournisseur
            FROM produits WHERE id = ?
        ''', (self.product_id,))
        
        product = cursor.fetchone()
        conn.close()
        
        if product:
            self.fields["reference"].insert(0, product['reference'])
            self.fields["nom"].insert(0, product['nom'])
            self.fields["description"].insert("1.0", product['description'] or "")
            self.fields["quantite"].delete(0, tk.END)
            self.fields["quantite"].insert(0, str(product['quantite']))
            self.fields["prix_achat"].insert(0, str(product['prix_achat']))
            self.fields["prix_vente"].insert(0, str(product['prix_vente']))
            self.fields["seuil_alerte"].delete(0, tk.END)
            self.fields["seuil_alerte"].insert(0, str(product['seuil_alerte']))
            
            if product['id_categorie']:
                self.fields["id_categorie"].set(f"{product['id_categorie']} - ...")
            
            if product['id_fournisseur']:
                self.fields["id_fournisseur"].set(f"{product['id_fournisseur']} - ...")
    
    def save_product(self):
        """Sauvegarder le produit"""
        try:
            # Récupérer les valeurs
            data = {}
            for field, widget in self.fields.items():
                if isinstance(widget, tk.Text):
                    value = widget.get("1.0", tk.END).strip()
                else:
                    value = widget.get().strip()
                
                if field in ["quantite", "seuil_alerte"]:
                    data[field] = int(value) if value else 0
                elif field in ["prix_achat", "prix_vente"]:
                    data[field] = float(value) if value else 0.0
                elif field in ["id_categorie", "id_fournisseur"]:
                    # Extraire l'ID du format "ID - Nom"
                    data[field] = int(value.split(' - ')[0]) if value and ' - ' in value else None
                else:
                    data[field] = value
            
            # Validation
            if not data['reference'] or not data['nom']:
                messagebox.showerror("Erreur", "Les champs marqués d'un * sont obligatoires")
                return
            
            if data['prix_achat'] < 0 or data['prix_vente'] < 0:
                messagebox.showerror("Erreur", "Les prix doivent être positifs")
                return
            
            # Sauvegarde
            conn = db.get_connection()
            cursor = conn.cursor()
            
            if self.product_id:
                # Modification
                cursor.execute('''
                    UPDATE produits 
                    SET reference=?, nom=?, description=?, quantite=?, prix_achat=?, 
                        prix_vente=?, seuil_alerte=?, id_categorie=?, id_fournisseur=?
                    WHERE id=?
                ''', (data['reference'], data['nom'], data['description'], data['quantite'],
                      data['prix_achat'], data['prix_vente'], data['seuil_alerte'],
                      data['id_categorie'], data['id_fournisseur'], self.product_id))
            else:
                # Ajout
                cursor.execute('''
                    INSERT INTO produits (reference, nom, description, quantite, prix_achat, 
                                        prix_vente, seuil_alerte, id_categorie, id_fournisseur)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (data['reference'], data['nom'], data['description'], data['quantite'],
                      data['prix_achat'], data['prix_vente'], data['seuil_alerte'],
                      data['id_categorie'], data['id_fournisseur']))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Succès", 
                              "Produit sauvegardé avec succès" if self.product_id else "Produit ajouté avec succès")
            self.dialog.destroy()
            self.callback()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erreur", "Cette référence existe déjà!")
        except ValueError as e:
            messagebox.showerror("Erreur", "Veuillez vérifier les valeurs numériques")
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")