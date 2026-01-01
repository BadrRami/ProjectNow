import tkinter as tk
import tkinter.messagebox as messagebox
from pymongo import MongoClient
import bcrypt
from bson import ObjectId
from datetime import datetime
from session_manager import SessionManager
from tkcalendar import DateEntry
from FormTache import Tache
from Dashbord import DashboardPage
from ModifierProjet import Modifier

MONGO_URI = "mongodb://localhost:27017"
client = MongoClient(MONGO_URI)
db = client["gestion"]
projet_col = db["projets"]

class ProfilePage:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 Gestion de Projets")
        self.root.geometry("1400x750")  # dimensions réduites
        self.root.configure(bg="#1a1d29")
        
        session = SessionManager()
        if not session.is_logged_in():
            messagebox.showwarning("Non connecté", "Veuillez vous connecter d'abord")
            self.root.destroy()
            return
        
        self.user = session.get_user()

        # ================= HEADER =================
        header_frame = tk.Frame(self.root, bg="#252939", height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        logo_label = tk.Label(header_frame, text="🚀 ProjectNow", font=("Segoe UI", 20, "bold"), bg="#252939", fg="#6c5ce7")
        logo_label.pack(side="left", padx=20, pady=10)

        right_header = tk.Frame(header_frame, bg="#252939")
        right_header.pack(side="right", padx=20, pady=10)

        # Barre recherche
        search_frame = tk.Frame(right_header, bg="#1a1d29", highlightbackground="#3d4152", highlightthickness=2)
        search_frame.pack(side="left", padx=(0, 10))
        tk.Label(search_frame, text="🔍", bg="#1a1d29", fg="#8895a7", font=("Segoe UI", 10)).pack(side="left", padx=(5,3))
        tk.Entry(search_frame, font=("Segoe UI", 10), bg="#1a1d29", fg="#ffffff", relief="flat", insertbackground="#ffffff", width=20).pack(side="left", padx=(0,5), pady=5)
        def Deconnexion():
            self.root.destroy()
        # Bouton déconnexion
        btn_deconnexion = tk.Button(right_header, text="🚪 Déconnexion",command= Deconnexion, font=("Segoe UI", 10, "bold"), bg="#e74c3c", fg="white", relief="flat", cursor="hand2", padx=15, pady=5)
        btn_deconnexion.pack(side="left")
        btn_deconnexion.bind("<Enter>", lambda e: btn_deconnexion.config(bg="#c0392b"))
        btn_deconnexion.bind("<Leave>", lambda e: btn_deconnexion.config(bg="#e74c3c"))

        # ================= MAIN CONTAINER =================
        main_frame = tk.Frame(self.root, bg="#1a1d29")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        main_frame.grid_columnconfigure(0, weight=1, minsize=300)
        main_frame.grid_columnconfigure(1, weight=2, minsize=700)
        main_frame.grid_rowconfigure(0, weight=1)

        # ================= COLONNE GAUCHE - FORMULAIRE =================
        left_frame = tk.Frame(main_frame, bg="#252939")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0,10))

        form_header = tk.Frame(left_frame, bg="#6c5ce7", height=50)
        form_header.pack(fill="x")
        form_header.pack_propagate(False)
        tk.Label(form_header, text="📝 Nouveau Projet", bg="#6c5ce7", fg="white", font=("Segoe UI", 16, "bold")).pack(pady=10)

        form_content = tk.Frame(left_frame, bg="#252939")
        form_content.pack(fill="both", expand=True, padx=15, pady=15)

        # Champs formulaire
        def create_input_field(parent, label_text, row_num, widget_type="entry", height=1):
            tk.Label(parent, text=label_text, bg="#252939", fg="#8895a7", font=("Segoe UI", 10), anchor="w").grid(row=row_num, column=0, sticky="w", pady=(10, 3))
            input_container = tk.Frame(parent, bg="#1a1d29", highlightbackground="#3d4152", highlightthickness=2)
            input_container.grid(row=row_num+1, column=0, sticky="ew", pady=(0,8))
            if widget_type == "entry":
                widget = tk.Entry(input_container, bg="#1a1d29", fg="#ffffff", font=("Segoe UI", 10), relief="flat", insertbackground="#ffffff")
                widget.pack(fill="x", padx=10, pady=6)
            elif widget_type == "text":
                widget = tk.Text(input_container, bg="#1a1d29", fg="#ffffff", font=("Segoe UI", 10), relief="flat", height=height, insertbackground="#ffffff", wrap="word")
                widget.pack(fill="both", padx=10, pady=6)
            elif widget_type == "date":
                widget = DateEntry(input_container, background="#6c5ce7", foreground="white", date_pattern="yyyy-mm-dd", font=("Segoe UI", 10))
                widget.pack(fill="x", padx=10, pady=6)
            return widget

        entry_nom = create_input_field(form_content, "📌 Nom du Projet", 0)
        entry_desc = create_input_field(form_content, "📄 Description", 2, "text", 4)
        entry_date = create_input_field(form_content, "📅 Date de démarrage", 4, "date")

        form_content.grid_columnconfigure(0, weight=1)

        # Fonction création projet
        def insertion_info_projet():
            nom = entry_nom.get().strip()
            description = entry_desc.get("1.0", tk.END).strip()
            date_str = entry_date.get()
            if not nom or not description:
                messagebox.showerror("❌ Erreur", "Veuillez remplir tous les champs.")
                return
            date_demarage = datetime.strptime(date_str, "%Y-%m-%d")
            projet_document = {
                "titre": nom,
                "description": description,
                "user_id": self.user['_id'],
                "date_demarrage": date_demarage,
                "created_at": datetime.now()
            }
            try:
                projet_col.insert_one(projet_document)
                messagebox.showinfo("✅ Succès", "Projet créé avec succès!")
                entry_nom.delete(0, tk.END)
                entry_desc.delete("1.0", tk.END)
                entry_date.set_date(datetime.now())
                self.refresh_projects()
            except Exception as e:
                messagebox.showerror("❌ Erreur", f"Erreur: {e}")

        # Boutons actions
        buttons_frame = tk.Frame(form_content, bg="#252939")
        buttons_frame.grid(row=6, column=0, sticky="ew", pady=(15,0))

        def create_action_button(parent, text, bg_color, command, icon=""):
            btn = tk.Button(parent, text=f"{icon} {text}", bg=bg_color, fg="white", font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2", height=1, command=command)
            btn.pack(fill="x", pady=(0,8))
            btn.bind("<Enter>", lambda e: btn.config(bg=self._darken_color(bg_color)))
            btn.bind("<Leave>", lambda e: btn.config(bg=bg_color))
            return btn

        create_action_button(buttons_frame, "Créer Projet", "#51cf66", insertion_info_projet, "✓")
        create_action_button(buttons_frame, "Créer Tâche", "#4c6ef5", lambda: Tache(tk.Toplevel(), self.user["_id"]), "📋")
        create_action_button(buttons_frame, "Dashboard", "#b197fc", lambda: DashboardPage(tk.Toplevel(), self.user["_id"]), "📊")

        # ================= COLONNE DROITE - LISTE PROJETS =================
        right_frame = tk.Frame(main_frame, bg="#252939")
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(10,0))

        list_header = tk.Frame(right_frame, bg="#51cf66", height=50)
        list_header.pack(fill="x")
        list_header.pack_propagate(False)
        tk.Label(list_header, text="📁 Mes Projets", bg="#51cf66", fg="white", font=("Segoe UI", 16, "bold")).pack(side="left", pady=10, padx=10)
        self.project_count = tk.Label(list_header, text="0", bg="white", fg="#51cf66", font=("Segoe UI", 10, "bold"), width=3, height=1)
        self.project_count.pack(side="right", padx=10)

        canvas = tk.Canvas(right_frame, bg="#252939", highlightthickness=0)
        scrollbar = tk.Scrollbar(right_frame, orient="vertical", command=canvas.yview)
        self.projects_container = tk.Frame(canvas, bg="#252939")
        self.projects_container.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=self.projects_container, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)
        canvas.bind_all("<MouseWheel>", lambda event: canvas.yview_scroll(int(-1*(event.delta/120)), "units"))

        self.refresh_projects()

    def refresh_projects(self):
        for widget in self.projects_container.winfo_children():
            widget.destroy()
        projects = list(projet_col.find({"user_id": self.user['_id']}))
        self.project_count.config(text=str(len(projects)))
        if projects:
            for projet in projects:
                self.create_project_card(projet)
        else:
            tk.Label(self.projects_container, text="🎯 Aucun projet pour le moment", bg="#252939", fg="#8895a7", font=("Segoe UI", 12), justify="center").pack(pady=50)

    def create_project_card(self, projet):
        card = tk.Frame(self.projects_container, bg="white", relief="flat")
        card.pack(fill="x", pady=5)
        sidebar = tk.Frame(card, bg="#6c5ce7", width=5)
        sidebar.pack(side="left", fill="y")
        content = tk.Frame(card, bg="white")
        content.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        tk.Label(content, text=projet['titre'], bg="white", fg="#2d3436", font=("Segoe UI", 13, "bold"), anchor="w").pack(fill="x", pady=(0,4))
        desc_text = projet['description'][:100]+"..." if len(projet['description'])>100 else projet['description']
        tk.Label(content, text=desc_text, bg="white", fg="#636e72", font=("Segoe UI", 10), anchor="w", justify="left", wraplength=500).pack(fill="x", pady=(0,4))
        date_text = projet['date_demarrage'].strftime('%d/%m/%Y') if 'date_demarrage' in projet else 'Non renseignée'
        tk.Label(content, text=f"📅 {date_text}", bg="white", fg="#95a5a6", font=("Segoe UI", 9), anchor="w").pack(fill="x")
        actions_frame = tk.Frame(content, bg="white")
        actions_frame.pack(fill="x", pady=(8,0))
        self._create_icon_button(actions_frame, "🖊 Modifier", "#3498db", lambda: Modifier(tk.Toplevel(), self.user['_id']))
        self._create_icon_button(actions_frame, "🗑 Supprimer", "#e74c3c", lambda p_id=projet["_id"]: self.supprimer_projet(p_id))

    def _create_icon_button(self, parent, text, bg, command):
        btn = tk.Button(parent, text=text, bg=bg, fg="white", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=8, pady=4)
        btn.pack(side="left", padx=(0,5))
        btn.config(command=command)
        btn.bind("<Enter>", lambda e: btn.config(bg=self._darken_color(bg)))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))

    def supprimer_projet(self, projet_id):
        if messagebox.askyesno("⚠️ Confirmation", "Voulez-vous vraiment supprimer ce projet ?"):
            try:
                projet_col.delete_one({"_id": ObjectId(projet_id)})
                messagebox.showinfo("✅ Succès", "Projet supprimé!")
                self.refresh_projects()
            except Exception as e:
                messagebox.showerror("❌ Erreur", f"Erreur: {e}")

    def _darken_color(self, color):
        color = color.lstrip('#')
        r, g, b = tuple(int(color[i:i+2],16) for i in (0,2,4))
        r = max(0, r-30); g = max(0,g-30); b = max(0,b-30)
        return f'#{r:02x}{g:02x}{b:02x}'

if __name__ == "__main__":
    root = tk.Tk()
    app = ProfilePage(root)
    root.mainloop()
