import tkinter as tk
from tkinter import messagebox, ttk
from pymongo import MongoClient
from datetime import datetime
from session_manager import SessionManager
from FormTache import Tache
MONGO_URI = "mongodb://localhost:27017"
client = MongoClient(MONGO_URI)
db = client["gestion"]
taches_col = db["taches"]

class DashboardPage:
    def __init__(self, root, user_id):
        self.root = root
        self.user_id = user_id

        # ---------- Configuration de la fenêtre ----------
        self._setup_window()

        # Vérification session
        session = SessionManager()
        if not session.is_logged_in():
            messagebox.showwarning("Non connecté", "Veuillez vous connecter d'abord")
            self.root.destroy()
            return

        # ---------- Header ----------
        self._setup_header()

        # ---------- Canvas principal ----------
        self._setup_canvas()

        # ---------- Colonnes ----------
        self._setup_columns()

    def _setup_window(self):
        """Fenêtre centrée et responsive"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        width = min(1400, int(screen_width * 0.9))
        height = min(800, int(screen_height * 0.85))
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.title("🚀 Task Management Dashboard")
        self.root.configure(bg="#1a1d29")
        self.root.minsize(1000, 600)

    def _setup_header(self):
        header_frame = tk.Frame(self.root, bg="#252939", height=80)
        header_frame.pack(fill="x", side="top")
        header_frame.pack_propagate(False)

        tk.Label(
            header_frame,
            text="📊 Tableau de Bord",
            bg="#252939",
            fg="#ffffff",
            font=("Segoe UI", 24, "bold")
        ).pack(side="left", padx=30, pady=20)
        def OpenCreateTache():
            page=tk.Toplevel()
            Tache(page,self.user_id)
        add_btn = tk.Button(
            header_frame,
            text="➕ Nouvelle Tâche",
            bg="#6c5ce7",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
            command=OpenCreateTache
        )
        add_btn.pack(side="right", padx=30, pady=20)

    def _setup_canvas(self):
        """Canvas scrollable pour les colonnes"""
        self.canvas = tk.Canvas(self.root, bg="#1a1d29", highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)

        self.scrollbar = tk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.main_frame = tk.Frame(self.canvas, bg="#1a1d29")
        self.canvas.create_window((0,0), window=self.main_frame, anchor="nw")

        self.main_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        # Configuration responsive des colonnes
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(1, weight=1)
        self.main_frame.grid_columnconfigure(2, weight=1)

    def _setup_columns(self):
        """Création des trois colonnes principales"""
        columns_config = [
            {"title":"📋 À Faire", "status":"A faire", "bg":"#2d3561", "accent":"#4c6ef5", "icon":"🔵"},
            {"title":"⚡ En Cours", "status":"En cours", "bg":"#2d4a3e", "accent":"#51cf66", "icon":"🟢"},
            {"title":"✅ Terminées", "status":"Terminé(e)", "bg":"#3d2d47", "accent":"#b197fc", "icon":"🟣"},
        ]
        for idx, config in enumerate(columns_config):
            self._create_column(idx, config)

    def _create_column(self, col_idx, config):
        """Crée une colonne stylisée"""
        column_container = tk.Frame(self.main_frame, bg="#1a1d29")
        column_container.grid(row=0, column=col_idx, sticky="nsew", padx=15, pady=20)

        # Header de colonne
        header = tk.Frame(column_container, bg=config["accent"], height=60)
        header.pack(fill="x", pady=(0,2))
        header.pack_propagate(False)

        tk.Label(header, text=config["title"], bg=config["accent"], fg="white",
                 font=("Segoe UI", 16, "bold")).pack(side="left", padx=20, pady=15)

        tasks = list(taches_col.find({"user_id": self.user_id, "status": config["status"]}))
        tk.Label(header, text=f"{len(tasks)}", bg="white", fg=config["accent"],
                 font=("Segoe UI", 12, "bold"), width=3, height=1).pack(side="right", padx=20)

        # Frame pour les tâches
        tasks_frame = tk.Frame(column_container, bg=config["bg"])
        tasks_frame.pack(fill="both", expand=True)

        if tasks:
            for t in tasks:
                self._create_task_card(tasks_frame, t, config)
        else:
            tk.Label(tasks_frame, text=f"{config['icon']}\n\nAucune tâche", bg=config["bg"],
                     fg="#8895a7", font=("Segoe UI", 13), pady=40).pack(pady=50)

    def _create_task_card(self, parent, task, config):
        """Carte de tâche moderne"""
        card = tk.Frame(parent, bg="white", relief="flat", bd=0)
        card.pack(fill="x", padx=15, pady=10)

        sidebar = tk.Frame(card, bg=config["accent"], width=6)
        sidebar.pack(side="left", fill="y")

        content = tk.Frame(card, bg="white")
        content.pack(side="left", fill="both", expand=True, padx=15, pady=15)

        tk.Label(content, text=task['titre'], bg="white", fg="#2d3436",
                 font=("Segoe UI", 13, "bold"), anchor="w").pack(fill="x", pady=(0,8))

        tk.Label(content, text=task['description'][:100]+"..." if len(task['description'])>100 else task['description'],
                 bg="white", fg="#636e72", font=("Segoe UI", 10), anchor="w",
                 justify="left", wraplength=300).pack(fill="x", pady=(0,12))

        btn_frame = tk.Frame(content, bg="white")
        btn_frame.pack(fill="x")

        action_text, action_bg = None, None
        if config["status"] == "A faire":
            action_text, action_bg = "▶️ Démarrer", "#51cf66"
        elif config["status"] == "En cours":
            action_text, action_bg = "✓ Terminer", "#b197fc"

        if action_text:
            action_btn = tk.Button(btn_frame, text=action_text, bg=action_bg, fg="white",
                                   font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2",
                                   padx=15, pady=6)
            action_btn.pack(side="right")
            action_btn.bind("<Enter>", lambda e, b=action_btn, c=action_bg: b.config(bg=self._darken_color(c)))
            action_btn.bind("<Leave>", lambda e, b=action_btn, c=action_bg: b.config(bg=c))

    def _darken_color(self, color):
        color = color.lstrip('#')
        r, g, b = tuple(int(color[i:i+2],16) for i in (0,2,4))
        return f'#{max(0,r-30):02x}{max(0,g-30):02x}{max(0,b-30):02x}'

if __name__ == "__main__":
    root = tk.Tk()
    app = DashboardPage(root)
    root.mainloop()
