import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
from session_manager import SessionManager

MONGO_URI = "mongodb://localhost:27017"
client = MongoClient(MONGO_URI)
db = client["gestion"]
projet_col = db["projets"]
taches_col = db["taches"]

class Modifier:
    def __init__(self, root, user_id):
        self.root = root
        self.root.title("🖊️ Modifier Tache")
        self.root.geometry("800x600")
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1d29")  # Fond général sombre
        self.user_id = user_id

        session = SessionManager()
        if not session.is_logged_in():
            messagebox.showwarning("Non connecté", "Veuillez vous connecter d'abord")
            self.root.destroy()
            return

        # ========== HEADER ==========
        header = tk.Frame(self.root, bg="#6c5ce7", height=70)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="🖊️ Modifier une Tache",
            bg="#6c5ce7",
            fg="white",
            font=("Segoe UI", 20, "bold")
        ).pack(pady=15)

        # ========== CONTAINER PRINCIPAL ==========
        main_container = tk.Frame(self.root, bg="#252939")
        main_container.pack(fill="both", expand=True, padx=30, pady=20)

        def create_label(parent, text):
            return tk.Label(parent, text=text, bg="#252939", fg="#ffffff", font=("Segoe UI", 11), anchor="w")

        def create_entry(parent):
            e = tk.Entry(parent, bg="#1a1d29", fg="white", font=("Segoe UI", 11), relief="flat", insertbackground="white")
            e.pack(fill="x", pady=(0,10))
            return e

        def create_text(parent, height=5):
            t = tk.Text(parent, height=height, bg="#1a1d29", fg="white", font=("Segoe UI", 11),
                        relief="flat", insertbackground="white", wrap="word")
            t.pack(fill="both", pady=(0,10))
            return t

        def create_combobox(parent, values):
            style = ttk.Style()
            style.theme_use('clam')
            style.configure("Custom.TCombobox", fieldbackground="#1a1d29", background="#286FDA",
                            foreground="white", arrowcolor="white", borderwidth=0)
            cb = ttk.Combobox(parent, values=values, state="readonly", font=("Segoe UI", 11), style="Custom.TCombobox")
            cb.pack(fill="x", pady=(0,10))
            if values:
                cb.set(values[0])
            return cb

        def create_dateentry(parent):
            d = DateEntry(parent, background="#286FDA", foreground="white", date_pattern="yyyy-mm-dd", font=("Segoe UI", 11))
            d.pack(fill="x", pady=(0,10))
            return d

        # ----- Projet Combo -----
        create_label(main_container, "Sélectionnez le projet :").pack(anchor="w", pady=(6,2))
        self.projet_combo = create_combobox(main_container, [])
        self._load_projets()

        # ----- Titre -----
        create_label(main_container, "Titre de la tâche :").pack(anchor="w", pady=(6,2))
        self.titre_entry = create_entry(main_container)

        # ----- Statut -----
        create_label(main_container, "Statut :").pack(anchor="w", pady=(6,2))
        self.status_combo = create_combobox(main_container, ["A faire", "En cours", "Terminé(e)"])

        # ----- Date d'échéance -----
        create_label(main_container, "Date d'échéance (optionnel) :").pack(anchor="w", pady=(6,2))
        self.due_date = create_dateentry(main_container)

        # ----- Description -----
        create_label(main_container, "Description :").pack(anchor="w", pady=(6,2))
        self.description_text = create_text(main_container, height=6)

        # ----- Boutons -----
        buttons_frame = tk.Frame(main_container, bg="#252939")
        buttons_frame.pack(fill="x", pady=(15,0))

        def create_button(parent, text, bg_color, command):
            btn = tk.Button(parent, text=text, bg=bg_color, fg="white", font=("Segoe UI", 11, "bold"),
                            relief="flat", cursor="hand2", padx=15, pady=8, command=command)
            btn.pack(side="left", expand=True, fill="x", padx=5)

            def on_enter(e):
                btn.config(bg=self._darken_color(bg_color))
            def on_leave(e):
                btn.config(bg=bg_color)
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)
            return btn

        create_button(buttons_frame, "✓ Modifier", "#286FDA", self.modifier_tache)
        create_button(buttons_frame, "✕ Annuler", "#e74c3c", self.root.destroy)

        # Pré-remplir si projet existant
        self.projet_combo.bind("<<ComboboxSelected>>", self._on_projet_selected)
        if hasattr(self, "projets_map") and self.projets_map:
            self._on_projet_selected()

    def _darken_color(self, color):
        color = color.lstrip('#')
        r, g, b = tuple(int(color[i:i+2], 16) for i in (0,2,4))
        r = max(0, r-30)
        g = max(0, g-30)
        b = max(0, b-30)
        return f'#{r:02x}{g:02x}{b:02x}'

    def _load_projets(self):
        try:
            projets = list(projet_col.find({"user_id": self.user_id}))
            self.projets_map = {}
            titles = []
            for p in projets:
                titre = p.get("titre", "Projet sans titre")
                key = f"{titre} ({str(p['_id'])[:6]})" if titre in self.projets_map else titre
                self.projets_map[key] = p
                titles.append(key)
            if not titles:
                titles = ["-- Aucun projet trouvé --"]
                self.projet_combo.config(state="disabled")
            self.projet_combo['values'] = titles
            if titles:
                self.projet_combo.set(titles[0])
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de charger les projets : {e}")
            self.projet_combo['values'] = ["-- erreur --"]
            self.projet_combo.set("-- erreur --")
            self.projet_combo.config(state="disabled")

    def _on_projet_selected(self, event=None):
        selected_key = self.projet_combo.get()
        projet = self.projets_map.get(selected_key)
        if projet:
            self.titre_entry.delete(0, tk.END)
            self.titre_entry.insert(0, projet.get("titre", ""))
            self.description_text.delete("1.0", tk.END)
            self.description_text.insert("1.0", projet.get("description", ""))

    def modifier_tache(self):
        titre = self.titre_entry.get()
        description = self.description_text.get("1.0", tk.END).strip()
        statut = self.status_combo.get()
        due_date_str = self.due_date.get()
        try:
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d") if due_date_str else None
        except ValueError:
            due_date = None

        projet_selected_key = self.projet_combo.get()
        projet = self.projets_map.get(projet_selected_key)
        if not projet:
            messagebox.showerror("Erreur", "Aucun projet sélectionné")
            return

        projet_col.update_one(
            {"_id": projet["_id"]},
            {"$set": {
                "titre": titre,
                "description": description,
                "status": statut,
                "due_date": due_date
            }}
        )
        messagebox.showinfo("Succès", "Tâche modifiée avec succès !")


# ---- Test ----
if __name__ == "__main__":
    root = tk.Tk()
    app = Modifier(root)
    root.mainloop()
