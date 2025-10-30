# views/category_view.py
import tkinter as tk
from tkinter import ttk, messagebox
from database import db
import sqlite3
from datetime import datetime
import pandas as pd



class CategoryView:
    def __init__(self, parent_frame, user_role):
        self.parent_frame = parent_frame
        self.user_role = user_role
        self.tree = None
        self.search_var = tk.StringVar()
        
        self.setup_ui()
        self.load_categories()
    
    def setup_ui(self):
        """Configurer l'interface des catégories"""
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        # Titre
        title_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        title_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(title_frame, text="Gestion des Catégories", 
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
                 command=self.search_categories).pack(side='left')
        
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
                     command=self.delete_category).pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="🔄 Actualiser", 
                 command=self.load_categories).pack(side='left', padx=2)
    
    def create_treeview(self):
        """Créer le treeview des catégories"""
        # Frame pour le treeview et scrollbar
        tree_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        # Configuration du style
        style = ttk.Style()
        style.configure("Treeview", font=('Arial', 10), rowheight=25)
        style.configure("Treeview.Heading", font=('Arial', 11, 'bold'))
        
        # Colonnes
        columns = ("id", "nom", "description", "nb_produits", "date_creation")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # En-têtes
        self.tree.heading("id", text="ID")
        self.tree.heading("nom", text="Nom de la Catégorie")
        self.tree.heading("description", text="Description")
        self.tree.heading("nb_produits", text="Nb Produits")
        self.tree.heading("date_creation", text="Date Création")
        
        # Largeurs
        self.tree.column("id", width=60)
        self.tree.column("nom", width=200)
        self.tree.column("description", width=300)
        self.tree.column("nb_produits", width=100)
        self.tree.column("date_creation", width=120)
        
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
                COUNT(DISTINCT c.id) as total_categories,
                COUNT(p.id) as total_produits,
                COUNT(DISTINCT p.id_categorie) as categories_utilisees
            FROM categories c
            LEFT JOIN produits p ON c.id = p.id_categorie
        ''')
        
        stats = cursor.fetchone()
        conn.close()
        
        # Cartes de statistiques
        cards_data = [
            ("📁 Catégories Total", str(stats['total_categories']), "#3498db"),
            ("📦 Produits Total", str(stats['total_produits']), "#2ecc71"),
            ("✅ Catégories Utilisées", f"{stats['categories_utilisees']}/{stats['total_categories']}", "#e67e22"),
        ]
        
        for text, value, color in cards_data:
            card = self.create_stat_card(stats_frame, text, value, color)
            card.pack(side='left', padx=10, expand=True, fill='both')
    
    def create_stat_card(self, parent, title, value, color):
        """Créer une carte de statistique"""
        card = tk.Frame(parent, bg=color, padx=15, pady=12, relief='raised', bd=1)
        
        tk.Label(card, text=title, font=("Arial", 10, "bold"),
                bg=color, fg="white").pack()
        tk.Label(card, text=value, font=("Arial", 18, "bold"),
                bg=color, fg="white").pack()
        
        return card
    
    def load_categories(self, search_term=""):
        """Charger les catégories depuis la base"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        if search_term:
            query = '''
                SELECT c.id, c.nom, c.description, c.date_creation,
                       COUNT(p.id) as nb_produits
                FROM categories c
                LEFT JOIN produits p ON c.id = p.id_categorie
                WHERE c.nom LIKE ? OR c.description LIKE ?
                GROUP BY c.id
                ORDER BY c.nom
            '''
            search_pattern = f'%{search_term}%'
            cursor.execute(query, (search_pattern, search_pattern))
        else:
            query = '''
                SELECT c.id, c.nom, c.description, c.date_creation,
                       COUNT(p.id) as nb_produits
                FROM categories c
                LEFT JOIN produits p ON c.id = p.id_categorie
                GROUP BY c.id
                ORDER BY c.nom
            '''
            cursor.execute(query)
        
        categories = cursor.fetchall()
        
        for category in categories:
            # Formater la date
            date_creation = category['date_creation'][:10] if category['date_creation'] else ""
            
            self.tree.insert('', tk.END, values=(
                category['id'], 
                category['nom'], 
                category['description'] or "Aucune description",
                category['nb_produits'],
                date_creation
            ))
        
        conn.close()
    
    def search_categories(self):
        """Rechercher des catégories"""
        search_term = self.search_var.get().strip()
        self.load_categories(search_term)
    
    def on_search_change(self, *args):
        """Recherche en temps réel"""
        if len(self.search_var.get()) > 2 or self.search_var.get() == "":
            self.search_categories()
    
    def open_add_dialog(self):
        """Ouvrir le dialogue d'ajout"""
        root_window = self.parent_frame.winfo_toplevel()
        dialog = CategoryDialog(root_window, "Ajouter une Catégorie", self.load_categories)
        root_window.wait_window(dialog.dialog)
    
    def open_edit_dialog(self):
        """Ouvrir le dialogue de modification"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner une catégorie à modifier")
            return
        
        item = self.tree.item(selected[0])
        category_id = item['values'][0]
        
        CategoryDialog(self.parent_frame, "Modifier la Catégorie", self.load_categories, category_id)
    
    def delete_category(self):
        """Supprimer la catégorie sélectionnée"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner une catégorie à supprimer")
            return
        
        item = self.tree.item(selected[0])
        category_name = item['values'][1]
        category_id = item['values'][0]
        
        # Vérifier si la catégorie est utilisée par des produits
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM produits WHERE id_categorie = ?", (category_id,))
        product_count = cursor.fetchone()[0]
        conn.close()
        
        if product_count > 0:
            messagebox.showerror("Erreur", 
                               f"Impossible de supprimer cette catégorie car elle est utilisée par {product_count} produit(s).\n\n"
                               "Veuillez d'abord réaffecter ou supprimer les produits concernés.")
            return
        
        if messagebox.askyesno("Confirmation", 
                             f"Êtes-vous sûr de vouloir supprimer la catégorie '{category_name}' ?"):
            conn = db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
                conn.commit()
                messagebox.showinfo("Succès", "Catégorie supprimée avec succès")
                self.load_categories()
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de la suppression: {str(e)}")
            finally:
                conn.close()

class CategoryDialog:
    def __init__(self, parent, title, callback, category_id=None):
        self.parent = parent
        self.title = title
        self.callback = callback
        self.category_id = category_id

        # Determine the toplevel/root for the dialog
        try:
            root = parent if isinstance(parent, (tk.Tk, tk.Toplevel)) else parent.winfo_toplevel()
        except Exception:
            root = parent

        # Create the modal dialog
        self.dialog = tk.Toplevel(root)
        self.dialog.transient(root)
        self.dialog.grab_set()
        self.dialog.title(self.title)
        self.dialog.geometry("560x360")

        # Build the form UI
        self.setup_form()

        # If editing, load existing data
        if self.category_id:
            self.load_category_data()
    
    def setup_form(self):
        """Configurer le formulaire"""
        # Main container that fills the dialog
        main_frame = tk.Frame(self.dialog)
        main_frame.pack(fill='both', expand=True)

        # Content frame for form fields (expands to fill space)
        content_frame = tk.Frame(main_frame, padx=20, pady=10)
        content_frame.pack(fill='both', expand=True)

        # Title
        tk.Label(content_frame, text=self.title, 
                 font=("Arial", 16, "bold"), fg="#2c3e50").pack(pady=(0, 20))

        # Champs du formulaire
        self.fields = {}

        # Nom
        nom_frame = tk.Frame(content_frame)
        nom_frame.pack(fill='x', pady=5)

        tk.Label(nom_frame, text="Nom de la Catégorie*", 
                 font=("Arial", 11)).pack(anchor='w')
        self.fields["nom"] = tk.Entry(nom_frame, font=("Arial", 12))
        self.fields["nom"].pack(fill='x', pady=5)

        # Description
        desc_frame = tk.Frame(content_frame)
        desc_frame.pack(fill='x', pady=5)

        tk.Label(desc_frame, text="Description", 
                 font=("Arial", 11)).pack(anchor='w')
        self.fields["description"] = tk.Text(desc_frame, font=("Arial", 11), height=3)
        self.fields["description"].pack(fill='x', pady=5)

        # Information produits (en mode édition)
        if self.category_id:
            info_frame = tk.Frame(content_frame, bg="#f8f9fa", relief='sunken', bd=1)
            info_frame.pack(fill='x', pady=10)

            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COUNT(*) as nb_produits 
                FROM produits 
                WHERE id_categorie = ?
            ''', (self.category_id,))
            result = cursor.fetchone()
            conn.close()

            nb = result['nb_produits'] if isinstance(result, dict) and 'nb_produits' in result else (result[0] if result else 0)
            info_text = f"📦 Cette catégorie contient {nb} produit(s)"
            tk.Label(info_frame, text=info_text, font=("Arial", 10), 
                     bg="#f8f9fa", fg="#6c757d").pack(pady=5)

        # Button frame at the bottom (doesn't expand)
        button_container = tk.Frame(main_frame, bg='#f0f0f0', padx=20, pady=15)
        button_container.pack(fill='x', side='bottom')

        # Center the buttons
        btn_frame = tk.Frame(button_container, bg='#f0f0f0')
        btn_frame.pack()

        tk.Button(btn_frame, text="Annuler", 
                  font=("Arial", 11), bg="#95a5a6", fg="white",
                  command=self.dialog.destroy,
                  width=10, height=1).pack(side='left', padx=10)

        action_text = "Modifier" if self.category_id else "Ajouter"
        tk.Button(btn_frame, text=action_text, 
                  font=("Arial", 11, "bold"), bg="#2ecc71", fg="white",
                  command=self.save_category,
                  width=10, height=1).pack(side='left', padx=10)
    
    def load_category_data(self):
        """Charger les données de la catégorie à modifier"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT nom, description FROM categories WHERE id = ?
        ''', (self.category_id,))
        
        category = cursor.fetchone()
        conn.close()
        
        if category:
            self.fields["nom"].insert(0, category['nom'])
            self.fields["description"].insert("1.0", category['description'] or "")
    
    def save_category(self):
        """Sauvegarder la catégorie"""
        try:
            # Récupérer les valeurs
            nom = self.fields["nom"].get().strip()
            description = self.fields["description"].get("1.0", tk.END).strip()
            
            # Validation
            if not nom:
                messagebox.showerror("Erreur", "Le nom de la catégorie est obligatoire")
                return
            
            # Sauvegarde
            conn = db.get_connection()
            cursor = conn.cursor()
            
            if self.category_id:
                # Modification
                cursor.execute('''
                    UPDATE categories 
                    SET nom=?, description=?
                    WHERE id=?
                ''', (nom, description, self.category_id))
            else:
                # Ajout
                cursor.execute('''
                    INSERT INTO categories (nom, description)
                    VALUES (?, ?)
                ''', (nom, description))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Succès", 
                              "Catégorie sauvegardée avec succès" if self.category_id else "Catégorie ajoutée avec succès")
            self.dialog.destroy()
            self.callback()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erreur", "Une catégorie avec ce nom existe déjà!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")