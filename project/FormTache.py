import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from pymongo import MongoClient
from datetime import datetime
from session_manager import SessionManager

MONGO_URI = "mongodb://localhost:27017"
client = MongoClient(MONGO_URI)
db = client["gestion"]
projet_col = db["projets"]
tache_col = db["taches"]

class Tache:
    def __init__(self, root, IdUser):
        self.root = root
        self.root.title("📋 Nouvelle Tâche")
        self.root.geometry("550x650")  
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1d29")
        self.IdUser = IdUser

        session = SessionManager()
        if not session.is_logged_in():
            messagebox.showwarning("Non connecté", "Veuillez vous connecter d'abord")
            self.root.destroy()
            return
        user = session.get_user()
        self.user_id = user["_id"]

        # ========== HEADER ==========
        header = tk.Frame(self.root, bg="#6c5ce7", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="📋 Créer une Tâche", bg="#6c5ce7", fg="white", font=("Segoe UI", 18, "bold")).pack(pady=15)

        # ========== CONTAINER PRINCIPAL ==========
        main_container = tk.Frame(self.root, bg="#252939")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        main_container.grid_columnconfigure(0, weight=1)

        # Fonction pour créer un champ
        def create_field(parent, label_text, icon, row_num, widget_type="entry", values=None, height=1):
            tk.Label(parent, text=f"{icon} {label_text}", bg="#252939", fg="#8895a7", font=("Segoe UI", 10), anchor="w").grid(row=row_num, column=0, sticky="w", pady=(10, 3))
            field_container = tk.Frame(parent, bg="#1a1d29", highlightbackground="#3d4152", highlightthickness=2)
            field_container.grid(row=row_num+1, column=0, sticky="ew", pady=(0,5))

            if widget_type == "entry":
                widget = tk.Entry(field_container, bg="#1a1d29", fg="#ffffff", font=("Segoe UI", 10), relief="flat", insertbackground="#ffffff")
                widget.pack(fill="x", padx=10, pady=6)
            elif widget_type == "combobox":
                style = ttk.Style()
                style.theme_use('clam')
                style.configure("Custom.TCombobox", fieldbackground="#1a1d29", background="#6c5ce7", foreground="#ffffff", arrowcolor="#ffffff", borderwidth=0)
                widget = ttk.Combobox(field_container, state="readonly", font=("Segoe UI", 10), style="Custom.TCombobox")
                if values: widget['values'] = values; widget.set(values[0])
                widget.pack(fill="x", padx=10, pady=6)
            elif widget_type == "text":
                widget = tk.Text(field_container, bg="#1a1d29", fg="#ffffff", font=("Segoe UI", 10), relief="flat", height=height, insertbackground="#ffffff", wrap="word")
                widget.pack(fill="both", padx=10, pady=6)
            elif widget_type == "date":
                widget = DateEntry(field_container, background="#6c5ce7", foreground="white", date_pattern="yyyy-mm-dd", font=("Segoe UI", 10))
                widget.pack(fill="x", padx=10, pady=6)
            return widget

        # ========== CHAMPS DU FORMULAIRE ==========
        self.projet_combo = create_field(main_container, "Sélectionnez votre projet", "📁", 0, "combobox")
        self._load_projets()

        self.titre_entry = create_field(main_container, "Titre de la tâche", "✏️", 2, "entry")
        self.status_combo = create_field(main_container, "Statut", "🔄", 4, "combobox", values=["A faire", "En cours", "Terminé(e)"])
        self.due_date = create_field(main_container, "Date d'échéance (optionnel)", "📅", 6, "date")
        self.description_text = create_field(main_container, "Description", "📝", 8, "text", height=5)

        # ========== BOUTONS ==========
        buttons_frame = tk.Frame(main_container, bg="#252939")
        buttons_frame.grid(row=10, column=0, sticky="ew", pady=(20,0))

        def create_button(parent, text, bg_color, command, side="left"):
            btn = tk.Button(parent, text=text, bg=bg_color, fg="white", font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2", height=1, command=command)
            btn.pack(side=side, fill="x", expand=True, padx=(0,8) if side=="left" else (8,0))
            btn.bind("<Enter>", lambda e: btn.config(bg=self._darken_color(bg_color)))
            btn.bind("<Leave>", lambda e: btn.config(bg=bg_color))
            return btn

        create_button(buttons_frame, "✓ Créer la Tâche", "#51cf66", self.creer_tache, "left")
        create_button(buttons_frame, "✕ Annuler", "#e74c3c", self.root.destroy, "right")

    def _load_projets(self):
        try:
            cursor = projet_col.find({"user_id": self.user_id})
            self.projets_map = {}
            titles = []
            for p in cursor:
                titre = p.get("titre", "Projet sans titre")
                key = titre if titre not in self.projets_map else f"{titre} ({str(p.get('_id'))[:6]})"
                self.projets_map[key] = p["_id"]
                titles.append(key)
            if not titles:
                titles = ["-- Aucun projet trouvé --"]
                self.projet_combo.config(state="disabled")
            self.projet_combo['values'] = titles
            if titles: self.projet_combo.set(titles[0])
        except Exception as e:
            messagebox.showerror("❌ Erreur", f"Impossible de charger les projets : {e}")
            self.projet_combo['values'] = ["-- erreur --"]
            self.projet_combo.set("-- erreur --")
            self.projet_combo.config(state="disabled")

    def creer_tache(self):
        projet_sel = self.projet_combo.get()
        titre = self.titre_entry.get().strip()
        status = self.status_combo.get()
        description = self.description_text.get("1.0", "end").strip()
        due_date_val = None
        try:
            due_date_val = datetime.strptime(self.due_date.get(), "%Y-%m-%d")
        except: pass

        if projet_sel in ("-- Aucun projet trouvé --", "-- erreur --") or not projet_sel:
            messagebox.showerror("❌ Erreur", "Veuillez sélectionner un projet valide."); return
        if not titre: messagebox.showerror("❌ Erreur", "Veuillez saisir le titre de la tâche."); return
        if not status: messagebox.showerror("❌ Erreur", "Veuillez sélectionner le statut."); return
        if not description: messagebox.showerror("❌ Erreur", "Veuillez saisir une description."); return

        projet_id = self.projets_map.get(projet_sel)
        tache_doc = {
            "titre": titre, "description": description, "status": status,
            "projet_id": projet_id, "user_id": self.user_id,
            "created_at": datetime.now(), "due_date": due_date_val
        }

        try:
            tache_col.insert_one(tache_doc)
            messagebox.showinfo("✅ Succès", "Tâche créée avec succès !")
            self.titre_entry.delete(0, tk.END)
            self.description_text.delete("1.0", tk.END)
            self.status_combo.set("A faire")
            if self.projet_combo['values']: self.projet_combo.set(self.projet_combo['values'][0])
        except Exception as e:
            messagebox.showerror("❌ Erreur", f"Erreur lors de la création : {e}")

    def _darken_color(self, color):
        color = color.lstrip('#')
        r,g,b = tuple(int(color[i:i+2],16) for i in (0,2,4))
        r = max(0,r-30); g=max(0,g-30); b=max(0,b-30)
        return f'#{r:02x}{g:02x}{b:02x}'

if __name__ == "__main__":
    root = tk.Tk()
    app = Tache(root)
    root.mainloop()
