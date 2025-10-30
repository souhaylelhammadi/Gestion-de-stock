# main.py
import tkinter as tk
from views.login_view import LoginView
from views.dashboard_view import DashboardView
from views.product_view import ProductView
from views.category_view import CategoryView
from views.supplier_view import SupplierView
from views.purchase_view import PurchaseView
from views.sale_view import SaleView
from views.report_view import ReportView
from views.user_view import UserView
from views.purchase_view import PurchaseView


class Application:
    def __init__(self):
        self.root = tk.Tk()
        self.current_user = None
        self.current_view = None
        
        self.show_login()
    
    def show_login(self):
        """Afficher l'écran de connexion"""
        if self.current_view:
            self.current_view.main_frame.destroy()
        
        self.current_view = LoginView(self.root, self.on_login_success)
    
    def on_login_success(self, user):
        """Callback après connexion réussie"""
        self.current_user = user
        self.show_dashboard()
    
    def show_dashboard(self):
        """Afficher le dashboard"""
        if self.current_view:
            self.current_view.main_frame.destroy()
        
        self.current_view = DashboardView(
            self.root, 
            self.current_user, 
            self.on_logout,
            self.show_section
        )
    
    def show_section(self, section_name):
        """Afficher une section spécifique"""
        if not self.current_view or not hasattr(self.current_view, 'content_frame'):
            return
        
        content_frame = self.current_view.content_frame
        
        if section_name == "dashboard":
            self.current_view.show_dashboard()
        elif section_name == "produits":
            ProductView(content_frame, self.current_user['role'])
        elif section_name == "categories":
            CategoryView(content_frame, self.current_user['role'])
        elif section_name == "fournisseurs":
            SupplierView(content_frame, self.current_user['role'])
        elif section_name == "achats":
            PurchaseView(content_frame, self.current_user['role'])
        elif section_name == "ventes":
            SaleView(content_frame, self.current_user['role'])
        elif section_name == "rapports":
            ReportView(content_frame, self.current_user['role'])
        elif section_name == "utilisateurs" and self.current_user['role'] == 'admin':
            UserView(content_frame)
    
    def on_logout(self):
        """Déconnexion"""
        self.current_user = None
        self.show_login()
    
    def run(self):
        """Lancer l'application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = Application()
    app.run()