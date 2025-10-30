# dashboard.py
import tkinter as tk

def open_dashboard():
    dashboard = tk.Tk()
    dashboard.title("Dashboard")
    screen_width = dashboard.winfo_screenwidth()
    screen_height = dashboard.winfo_screenheight()
    dashboard.geometry(f"{screen_width}x{screen_height}")

    dashboard.resizable(False, False)

    tk.Label(dashboard, text="🏠 Tableau de Bord", font=("Arial", 18, "bold")).pack(pady=20)
    tk.Label(dashboard, text="Bienvenue dans votre espace administrateur !", font=("Arial", 12)).pack(pady=10)

    tk.Button(dashboard, text="Gérer les utilisateurs", width=20, bg="#2196F3", fg="white").pack(pady=5)
    tk.Button(dashboard, text="Voir les rapports", width=20, bg="#4CAF50", fg="white").pack(pady=5)
    tk.Button(dashboard, text="Déconnexion", width=20, bg="#f44336", fg="white", command=dashboard.destroy).pack(pady=30)

    dashboard.mainloop()
