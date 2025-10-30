# views/user_view.py
import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
from database import db

class UserView:
    def __init__(self, parent_frame):
        self.parent_frame = parent_frame
        self.tree = None
        self.search_var = tk.StringVar()
        
        self.setup_ui()
        self.load_users()
    
    def setup_ui(self):
        """Configurer l'interface des utilisateurs"""
        for widget in self.parent_frame.winfo_children():
            widget.destroy()
        
        # Titre
        title_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        title_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(title_frame, text="Gestion des Utilisateurs", 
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
                 command=self.search_users).pack(side='left')
        
        self.search_var.trace('w', self.on_search_change)
        
        # Boutons d'action
        btn_frame = tk.Frame(controls_frame, bg="#ecf0f1")
        btn_frame.pack(side='left', padx=10)
        
        tk.Button(btn_frame, text="👤 Ajouter Utilisateur", 
                 command=self.open_add_dialog,
                 font=("Arial", 10, "bold"), bg="#27ae60", fg="white"
                 ).pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="✏️ Modifier", 
                 command=self.open_edit_dialog,
                 font=("Arial", 10), bg="#3498db", fg="white"
                 ).pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="🔒 Réinitialiser MDP", 
                 command=self.reset_password,
                 font=("Arial", 10), bg="#f39c12", fg="white"
                 ).pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="🗑️ Désactiver", 
                 command=self.toggle_user_status,
                 font=("Arial", 10), bg="#e74c3c", fg="white"
                 ).pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="📊 Logs", 
                 command=self.view_user_logs,
                 font=("Arial", 10), bg="#9b59b6", fg="white"
                 ).pack(side='left', padx=2)
        
        tk.Button(btn_frame, text="🔄 Actualiser", 
                 command=self.load_users,
                 font=("Arial", 10), bg="#95a5a6", fg="white"
                 ).pack(side='left', padx=2)
    
    def create_treeview(self):
        """Créer le treeview des utilisateurs"""
        # Frame pour le treeview et scrollbar
        tree_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        # Configuration du style
        style = ttk.Style()
        style.configure("Treeview", font=('Arial', 10), rowheight=25)
        style.configure("Treeview.Heading", font=('Arial', 11, 'bold'))
        
        # Colonnes
        columns = ("id", "username", "nom", "prenom", "role", "email", "tel", "date_creation", "statut")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # En-têtes
        self.tree.heading("id", text="ID")
        self.tree.heading("username", text="Nom d'utilisateur")
        self.tree.heading("nom", text="Nom")
        self.tree.heading("prenom", text="Prénom")
        self.tree.heading("role", text="Rôle")
        self.tree.heading("email", text="Email")
        self.tree.heading("tel", text="Téléphone")
        self.tree.heading("date_creation", text="Date Création")
        self.tree.heading("statut", text="Statut")
        
        # Largeurs
        self.tree.column("id", width=50)
        self.tree.column("username", width=120)
        self.tree.column("nom", width=100)
        self.tree.column("prenom", width=100)
        self.tree.column("role", width=100)
        self.tree.column("email", width=150)
        self.tree.column("tel", width=100)
        self.tree.column("date_creation", width=100)
        self.tree.column("statut", width=80)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Double-click pour modifier
        self.tree.bind('<Double-1>', lambda e: self.open_edit_dialog())
        
        # Configurer les tags pour le style
        self.tree.tag_configure('inactif', background='#f8d7da')
        self.tree.tag_configure('admin', background='#d4edda')
    
    def create_stats(self):
        """Créer la section des statistiques"""
        stats_frame = tk.Frame(self.parent_frame, bg="#ecf0f1")
        stats_frame.pack(fill='x', pady=10)
        
        # Obtenir les statistiques
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                COUNT(*) as total_utilisateurs,
                COUNT(CASE WHEN actif = 1 THEN 1 END) as utilisateurs_actifs,
                COUNT(CASE WHEN role = 'admin' THEN 1 END) as administrateurs,
                COUNT(CASE WHEN role = 'employe' THEN 1 END) as employes
            FROM users
        ''')
        
        stats = cursor.fetchone()
        conn.close()
        
        # Cartes de statistiques
        cards_data = [
            ("👥 Utilisateurs Total", str(stats['total_utilisateurs']), "#3498db"),
            ("✅ Utilisateurs Actifs", f"{stats['utilisateurs_actifs']}/{stats['total_utilisateurs']}", "#2ecc71"),
            ("👑 Administrateurs", str(stats['administrateurs']), "#e67e22"),
            ("👨‍💼 Employés", str(stats['employes']), "#9b59b6"),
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
    
    def load_users(self, search_term=""):
        """Charger les utilisateurs depuis la base"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        if search_term:
            query = '''
                SELECT id, username, nom, prenom, role, email, tel, date_creation, actif
                FROM users 
                WHERE username LIKE ? OR nom LIKE ? OR prenom LIKE ? OR email LIKE ?
                ORDER BY nom, prenom
            '''
            search_pattern = f'%{search_term}%'
            cursor.execute(query, (search_pattern, search_pattern, search_pattern, search_pattern))
        else:
            query = '''
                SELECT id, username, nom, prenom, role, email, tel, date_creation, actif
                FROM users 
                ORDER BY nom, prenom
            '''
            cursor.execute(query)
        
        users = cursor.fetchall()
        
        for user in users:
            # Déterminer les tags
            tags = ()
            if user['role'] == 'admin':
                tags = ('admin',)
            elif user['actif'] == 0:
                tags = ('inactif',)
            
            # Formater la date
            date_creation = user['date_creation'][:10] if user['date_creation'] else ""
            
            # Formater le statut
            statut = "🟢 Actif" if user['actif'] == 1 else "🔴 Inactif"
            
            self.tree.insert('', tk.END, values=(
                user['id'],
                user['username'],
                user['nom'],
                user['prenom'],
                self.format_role(user['role']),
                user['email'] or "Non spécifié",
                user['tel'] or "Non spécifié",
                date_creation,
                statut
            ), tags=tags)
        
        conn.close()
    
    def format_role(self, role):
        """Formatter l'affichage du rôle"""
        role_display = {
            'admin': '👑 Administrateur',
            'gerant': '💼 Gérant',
            'employe': '👨‍💼 Employé',
            'invite': '👤 Invité'
        }
        return role_display.get(role, role)
    
    def search_users(self):
        """Rechercher des utilisateurs"""
        search_term = self.search_var.get().strip()
        self.load_users(search_term)
    
    def on_search_change(self, *args):
        """Recherche en temps réel"""
        if len(self.search_var.get()) > 2 or self.search_var.get() == "":
            self.search_users()
    
    def open_add_dialog(self):
        """Ouvrir le dialogue d'ajout"""
        UserDialog(self.parent_frame, "Ajouter un Utilisateur", self.load_users)
    
    def open_edit_dialog(self):
        """Ouvrir le dialogue de modification"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un utilisateur à modifier")
            return
        
        item = self.tree.item(selected[0])
        user_id = item['values'][0]
        
        UserDialog(self.parent_frame, "Modifier l'Utilisateur", self.load_users, user_id)
    
    def reset_password(self):
        """Réinitialiser le mot de passe d'un utilisateur"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un utilisateur")
            return
        
        item = self.tree.item(selected[0])
        user_id = item['values'][0]
        username = item['values'][1]
        nom_complet = f"{item['values'][3]} {item['values'][2]}"
        
        # Demander confirmation
        if messagebox.askyesno("Confirmation", 
                             f"Êtes-vous sûr de vouloir réinitialiser le mot de passe de {nom_complet} ({username}) ?\n\n"
                             "Le nouveau mot de passe sera 'password123'."):
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            try:
                # Dans un vrai système, on devrait hasher le mot de passe
                nouveau_mdp = "password123"  # Mot de passe par défaut
                
                cursor.execute('''
                    UPDATE users 
                    SET password = ?
                    WHERE id = ?
                ''', (nouveau_mdp, user_id))
                
                conn.commit()
                messagebox.showinfo("Succès", 
                                  f"Mot de passe réinitialisé avec succès pour {nom_complet}.\n\n"
                                  f"Nouveau mot de passe: password123\n\n"
                                  "L'utilisateur devra changer son mot de passe à la première connexion.")
                
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de la réinitialisation: {str(e)}")
            finally:
                conn.close()
    
    def toggle_user_status(self):
        """Activer/Désactiver un utilisateur"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un utilisateur")
            return
        
        item = self.tree.item(selected[0])
        user_id = item['values'][0]
        username = item['values'][1]
        nom_complet = f"{item['values'][3]} {item['values'][2]}"
        current_status = item['values'][8]
        
        # Empêcher la désactivation de soi-même (serait géré côté application)
        # Ici on va simplement demander confirmation
        
        nouvelle_action = "désactiver" if current_status == "🟢 Actif" else "activer"
        
        if messagebox.askyesno("Confirmation", 
                             f"Êtes-vous sûr de vouloir {nouvelle_action} l'utilisateur {nom_complet} ({username}) ?"):
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            try:
                nouvel_etat = 0 if current_status == "🟢 Actif" else 1
                
                cursor.execute('''
                    UPDATE users 
                    SET actif = ?
                    WHERE id = ?
                ''', (nouvel_etat, user_id))
                
                conn.commit()
                
                action_text = "désactivé" if nouvel_etat == 0 else "activé"
                messagebox.showinfo("Succès", f"Utilisateur {action_text} avec succès")
                self.load_users()
                
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors du changement de statut: {str(e)}")
            finally:
                conn.close()
    
    def view_user_logs(self):
        """Voir les logs d'activité d'un utilisateur"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un utilisateur")
            return
        
        item = self.tree.item(selected[0])
        user_id = item['values'][0]
        username = item['values'][1]
        nom_complet = f"{item['values'][3]} {item['values'][2]}"
        
        UserLogsDialog(self.parent_frame, user_id, username, nom_complet)

class UserDialog:
    def __init__(self, parent, title, callback, user_id=None):
        self.parent = parent
        self.title = title
        self.callback = callback
        self.user_id = user_id
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x600")
        self.dialog.minsize(500, 600)
        self.dialog.resizable(True, True)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.center_dialog()
        self.setup_form()
        
        if user_id:
            self.load_user_data()
    
    def center_dialog(self):
        """Centrer la boîte de dialogue"""
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (500 // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (500 // 2)
        self.dialog.geometry(f"500x500+{x}+{y}")
    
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

        # Champs du formulaire (copie de l'ancien code)
        self.fields = {}
        login_frame = tk.LabelFrame(form_frame, text="Informations de Connexion", font=("Arial", 11, "bold"), padx=10, pady=10)
        login_frame.pack(fill='x', pady=10)
        username_frame = tk.Frame(login_frame)
        username_frame.pack(fill='x', pady=5)
        tk.Label(username_frame, text="Nom d'utilisateur*", font=("Arial", 10)).pack(anchor='w')
        self.fields["username"] = tk.Entry(username_frame, font=("Arial", 11))
        self.fields["username"].pack(fill='x', pady=2)
        if not self.user_id:
            password_frame = tk.Frame(login_frame)
            password_frame.pack(fill='x', pady=5)
            tk.Label(password_frame, text="Mot de passe*", font=("Arial", 10)).pack(anchor='w')
            self.fields["password"] = tk.Entry(password_frame, font=("Arial", 11), show="*")
            self.fields["password"].pack(fill='x', pady=2)
            confirm_frame = tk.Frame(login_frame)
            confirm_frame.pack(fill='x', pady=5)
            tk.Label(confirm_frame, text="Confirmer le mot de passe*", font=("Arial", 10)).pack(anchor='w')
            self.fields["confirm_password"] = tk.Entry(confirm_frame, font=("Arial", 11), show="*")
            self.fields["confirm_password"].pack(fill='x', pady=2)
        info_frame = tk.LabelFrame(form_frame, text="Informations Personnelles", font=("Arial", 11, "bold"), padx=10, pady=10)
        info_frame.pack(fill='x', pady=10)
        name_frame = tk.Frame(info_frame)
        name_frame.pack(fill='x', pady=5)
        prenom_frame = tk.Frame(name_frame)
        prenom_frame.pack(side='left', fill='x', expand=True, padx=(0, 10))
        tk.Label(prenom_frame, text="Prénom*", font=("Arial", 10)).pack(anchor='w')
        self.fields["prenom"] = tk.Entry(prenom_frame, font=("Arial", 11))
        self.fields["prenom"].pack(fill='x', pady=2)
        nom_frame = tk.Frame(name_frame)
        nom_frame.pack(side='left', fill='x', expand=True, padx=(10, 0))
        tk.Label(nom_frame, text="Nom*", font=("Arial", 10)).pack(anchor='w')
        self.fields["nom"] = tk.Entry(nom_frame, font=("Arial", 11))
        self.fields["nom"].pack(fill='x', pady=2)
        contact_frame = tk.Frame(info_frame)
        contact_frame.pack(fill='x', pady=5)
        email_frame = tk.Frame(contact_frame)
        email_frame.pack(side='left', fill='x', expand=True, padx=(0, 10))
        tk.Label(email_frame, text="Email", font=("Arial", 10)).pack(anchor='w')
        self.fields["email"] = tk.Entry(email_frame, font=("Arial", 11))
        self.fields["email"].pack(fill='x', pady=2)
        tel_frame = tk.Frame(contact_frame)
        tel_frame.pack(side='left', fill='x', expand=True, padx=(10, 0))
        tk.Label(tel_frame, text="Téléphone", font=("Arial", 10)).pack(anchor='w')
        self.fields["tel"] = tk.Entry(tel_frame, font=("Arial", 11))
        self.fields["tel"].pack(fill='x', pady=2)
        settings_frame = tk.LabelFrame(form_frame, text="Paramètres", font=("Arial", 11, "bold"), padx=10, pady=10)
        settings_frame.pack(fill='x', pady=10)
        role_frame = tk.Frame(settings_frame)
        role_frame.pack(fill='x', pady=5)
        tk.Label(role_frame, text="Rôle*", font=("Arial", 10)).pack(anchor='w')
        self.fields["role"] = ttk.Combobox(role_frame, values=["admin", "gerant", "employe", "invite"], state="readonly", font=("Arial", 11))
        self.fields["role"].pack(fill='x', pady=2)
        self.fields["role"].set("employe")
        if self.user_id:
            statut_frame = tk.Frame(settings_frame)
            statut_frame.pack(fill='x', pady=5)
            tk.Label(statut_frame, text="Statut", font=("Arial", 10)).pack(anchor='w')
            self.fields["actif"] = tk.BooleanVar(value=True)
            tk.Checkbutton(statut_frame, text="Utilisateur actif", variable=self.fields["actif"], font=("Arial", 10)).pack(anchor='w')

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
        action_text = "Modifier" if self.user_id else "Ajouter"
        save_btn = tk.Button(btn_center_frame, text=action_text, font=("Arial", 11, "bold"), bg="#2ecc71", fg="white", width=12, command=self.save_user)
        save_btn.pack(side='left', padx=5)
    
    def load_user_data(self):
        """Charger les données de l'utilisateur à modifier"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT username, nom, prenom, role, email, tel, actif 
            FROM users WHERE id = ?
        ''', (self.user_id,))
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            self.fields["username"].insert(0, user['username'])
            self.fields["nom"].insert(0, user['nom'])
            self.fields["prenom"].insert(0, user['prenom'])
            self.fields["role"].set(user['role'])
            self.fields["email"].insert(0, user['email'] or "")
            self.fields["tel"].insert(0, user['tel'] or "")
            
            if 'actif' in self.fields:
                self.fields["actif"].set(user['actif'] == 1)
    
    def save_user(self):
        """Sauvegarder l'utilisateur"""
        try:
            # Récupérer les valeurs
            username = self.fields["username"].get().strip()
            nom = self.fields["nom"].get().strip()
            prenom = self.fields["prenom"].get().strip()
            role = self.fields["role"].get()
            email = self.fields["email"].get().strip()
            tel = self.fields["tel"].get().strip()
            
            # Validation
            if not username or not nom or not prenom or not role:
                messagebox.showerror("Erreur", "Les champs marqués d'un * sont obligatoires")
                return
            
            # Validation mot de passe pour nouvel utilisateur
            if not self.user_id:
                password = self.fields["password"].get()
                confirm_password = self.fields["confirm_password"].get()
                
                if not password:
                    messagebox.showerror("Erreur", "Le mot de passe est obligatoire")
                    return
                
                if password != confirm_password:
                    messagebox.showerror("Erreur", "Les mots de passe ne correspondent pas")
                    return
            
            # Validation email
            if email and '@' not in email:
                messagebox.showwarning("Attention", "L'adresse email semble invalide")
            
            # Sauvegarde
            conn = db.get_connection()
            cursor = conn.cursor()
            
            if self.user_id:
                # Modification
                if 'actif' in self.fields:
                    actif = 1 if self.fields["actif"].get() else 0
                    cursor.execute('''
                        UPDATE users 
                        SET username=?, nom=?, prenom=?, role=?, email=?, tel=?, actif=?
                        WHERE id=?
                    ''', (username, nom, prenom, role, email, tel, actif, self.user_id))
                else:
                    cursor.execute('''
                        UPDATE users 
                        SET username=?, nom=?, prenom=?, role=?, email=?, tel=?
                        WHERE id=?
                    ''', (username, nom, prenom, role, email, tel, self.user_id))
            else:
                # Ajout
                password = self.fields["password"].get()
                cursor.execute('''
                    INSERT INTO users (username, password, nom, prenom, role, email, tel)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (username, password, nom, prenom, role, email, tel))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Succès", 
                              "Utilisateur sauvegardé avec succès" if self.user_id else "Utilisateur ajouté avec succès")
            self.dialog.destroy()
            self.callback()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erreur", "Un utilisateur avec ce nom d'utilisateur existe déjà!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")

class UserLogsDialog:
    def __init__(self, parent, user_id, username, nom_complet):
        self.parent = parent
        self.user_id = user_id
        self.username = username
        self.nom_complet = nom_complet
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Logs d'activité - {nom_complet}")
        self.dialog.geometry("800x500")
        self.dialog.resizable(True, True)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.center_dialog()
        self.setup_ui()
        self.load_user_logs()
    
    def center_dialog(self):
        """Centrer la boîte de dialogue"""
        self.dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (800 // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (500 // 2)
        self.dialog.geometry(f"800x500+{x}+{y}")
    
    def setup_ui(self):
        """Configurer l'interface des logs"""
        main_frame = tk.Frame(self.dialog, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # En-tête
        header_frame = tk.Frame(main_frame)
        header_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(header_frame, text=f"Logs d'Activité - {self.nom_complet} ({self.username})", 
                font=("Arial", 16, "bold"), fg="#2c3e50").pack(side='left')
        
        # Boutons de filtrage
        filter_frame = tk.Frame(main_frame)
        filter_frame.pack(fill='x', pady=10)
        
        tk.Button(filter_frame, text="📅 7 derniers jours", 
                 command=lambda: self.filter_logs(7),
                 font=("Arial", 9)).pack(side='left', padx=5)
        
        tk.Button(filter_frame, text="📅 30 derniers jours", 
                 command=lambda: self.filter_logs(30),
                 font=("Arial", 9)).pack(side='left', padx=5)
        
        tk.Button(filter_frame, text="📅 Tout afficher", 
                 command=lambda: self.filter_logs(0),
                 font=("Arial", 9)).pack(side='left', padx=5)
        
        # Treeview des logs
        tree_frame = tk.Frame(main_frame)
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        columns = ("date", "action", "details")
        self.logs_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=20)
        
        self.logs_tree.heading("date", text="Date et Heure")
        self.logs_tree.heading("action", text="Action")
        self.logs_tree.heading("details", text="Détails")
        
        self.logs_tree.column("date", width=150)
        self.logs_tree.column("action", width=200)
        self.logs_tree.column("details", width=400)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.logs_tree.yview)
        self.logs_tree.configure(yscrollcommand=scrollbar.set)
        
        self.logs_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Bouton fermer
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(fill='x', pady=10)
        
        tk.Button(btn_frame, text="Fermer", 
                 font=("Arial", 10), bg="#95a5a6", fg="white",
                 command=self.dialog.destroy).pack(side='right')
    
    def load_user_logs(self, days=30):
        """Charger les logs de l'utilisateur"""
        for item in self.logs_tree.get_children():
            self.logs_tree.delete(item)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        if days > 0:
            query = '''
                SELECT action, details, date_action
                FROM logs 
                WHERE id_user = ? 
                AND date_action >= datetime('now', ?)
                ORDER BY date_action DESC
            '''
            cursor.execute(query, (self.user_id, f'-{days} days'))
        else:
            query = '''
                SELECT action, details, date_action
                FROM logs 
                WHERE id_user = ?
                ORDER BY date_action DESC
            '''
            cursor.execute(query, (self.user_id,))
        
        logs = cursor.fetchall()
        
        if logs:
            for log in logs:
                # Formater la date
                date_formatted = log['date_action'][:19] if log['date_action'] else ""
                
                self.logs_tree.insert('', tk.END, values=(
                    date_formatted,
                    log['action'],
                    log['details'] or "Aucun détail"
                ))
        else:
            self.logs_tree.insert('', tk.END, values=(
                "", "Aucun log trouvé", "Aucune activité enregistrée pour cet utilisateur"
            ))
        
        conn.close()
    
    def filter_logs(self, days):
        """Filtrer les logs par période"""
        self.load_user_logs(days)

# Fonction utilitaire pour logger les actions
def log_action(user_id, action, details=None):
    """Logger une action utilisateur dans la base de données"""
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO logs (id_user, action, details)
            VALUES (?, ?, ?)
        ''', (user_id, action, details))
        
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Erreur lors du log: {e}")