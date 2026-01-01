import tkinter as tk
import tkinter.messagebox as messagebox
from pymongo import MongoClient
import bcrypt
from datetime import datetime
from profile import ProfilePage
from session_manager import SessionManager

MONGO_URI = "mongodb://localhost:27017"
client = MongoClient(MONGO_URI)
db = client["gestion"]
inscription_col = db["inscriptionUsers"]

# ======================= LOGIN PAGE =======================
class LoginPage:
    def __init__(self, root):
        self.root = root
        self.root.title("🔐 Connexion")
        self.root.geometry("900x600")
        self.root.configure(bg="#1a1d29")

        # Container principal
        main_container = tk.Frame(self.root, bg="#1a1d29")
        main_container.pack(expand=True, fill="both")

        # Frame de gauche - Illustration
        left_frame = tk.Frame(main_container, bg="#252939", width=350)
        left_frame.pack(side="left", fill="both", padx=10, pady=10)
        left_frame.pack_propagate(False)

        tk.Label(left_frame, text="🚀", bg="#252939", fg="#6c5ce7", font=("Segoe UI", 60)).pack(pady=50)
        tk.Label(left_frame, text="Bienvenue !", bg="#252939", fg="#ffffff", font=("Segoe UI", 22, "bold")).pack()
        tk.Label(left_frame, text="Gérez vos tâches efficacement", bg="#252939", fg="#8895a7", font=("Segoe UI", 11)).pack(pady=5)

        # Frame de droite - Formulaire
        right_frame = tk.Frame(main_container, bg="#252939", width=450)
        right_frame.pack(side="right", fill="both", padx=10, pady=10)
        right_frame.pack_propagate(False)

        tk.Label(right_frame, text="Se connecter", bg="#252939", fg="#ffffff", font=("Segoe UI", 22, "bold")).pack(pady=(40, 20))

        form_frame = tk.Frame(right_frame, bg="#252939")
        form_frame.pack(pady=5, padx=20, fill="x")

        def create_field(parent, label, icon, show=None):
            tk.Label(parent, text=f"{icon} {label}", bg="#252939", fg="#8895a7", font=("Segoe UI", 10), anchor="w").pack(fill="x", pady=(10, 3))
            container = tk.Frame(parent, bg="#1a1d29", highlightbackground="#3d4152", highlightthickness=2)
            container.pack(fill="x")
            entry = tk.Entry(container, bg="#1a1d29", fg="#ffffff", font=("Segoe UI", 11), relief="flat", insertbackground="#ffffff", show=show)
            entry.pack(fill="x", padx=10, pady=8)
            return entry

        self.Input_username = create_field(form_frame, "Email", "📧")
        self.Input_password = create_field(form_frame, "Mot de passe", "🔒", "●")

        login_btn = tk.Button(form_frame, text="Se connecter", bg="#6c5ce7", fg="white", font=("Segoe UI", 12, "bold"),
                              relief="flat", cursor="hand2", height=1, command=self.connexion)
        login_btn.pack(fill="x", pady=(20, 10))
        login_btn.bind("<Enter>", lambda e: login_btn.config(bg="#5f4dd1"))
        login_btn.bind("<Leave>", lambda e: login_btn.config(bg="#6c5ce7"))

        tk.Label(form_frame, text="OU", bg="#252939", fg="#8895a7", font=("Segoe UI", 10)).pack(pady=10)

        signup_btn = tk.Button(form_frame, text="Créer un compte", bg="#1a1d29", fg="#6c5ce7", font=("Segoe UI", 12, "bold"),
                               relief="flat", cursor="hand2", height=1, highlightbackground="#6c5ce7", highlightthickness=2,
                               command=self.open_signup_page)
        signup_btn.pack(fill="x", pady=(10, 20))
        signup_btn.bind("<Enter>", lambda e: signup_btn.config(bg="#252939", fg="#8b7ef0"))
        signup_btn.bind("<Leave>", lambda e: signup_btn.config(bg="#1a1d29", fg="#6c5ce7"))

        self.Input_password.bind("<Return>", lambda e: self.connexion())

    def open_signup_page(self):
        self.root.destroy()
        signup_root = tk.Tk()
        sinscrirePage(signup_root)
        signup_root.mainloop()

    def connexion(self):
        email = self.Input_username.get().strip()
        password = self.Input_password.get()
        if not email or not password:
            messagebox.showerror("❌ Erreur", "Veuillez remplir tous les champs")
            return

        user_data = inscription_col.find_one({'email': email})
        if user_data:
            if bcrypt.checkpw(password.encode('utf-8'), user_data['password_hash'].encode('utf-8')):
                user_data['_id'] = str(user_data['_id'])
                session = SessionManager()
                session.login(user_data)
                messagebox.showinfo("✅ Succès", f"Bienvenue {user_data['prenom']} !")
                profilePage = tk.Toplevel(self.root)
                ProfilePage(profilePage)
            else:
                messagebox.showerror("❌ Erreur", "Identifiants incorrects")
        else:
            messagebox.showerror("❌ Erreur", "Identifiants incorrects")

# ======================= SIGNUP PAGE =======================
class sinscrirePage:
    def __init__(self, root):
        self.root = root
        self.root.title("📝 S'inscrire")
        self.root.geometry("500x550")
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1d29")  # Fond général sombre

        # ========== HEADER ==========
        header = tk.Frame(self.root, bg="#6c5ce7", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text="📝 Créer un compte",
            bg="#6c5ce7",
            fg="white",
            font=("Segoe UI", 18, "bold")
        ).pack(pady=10)

        # ========== CARD PRINCIPALE ==========
        card = tk.Frame(self.root, bg="#252939", padx=20, pady=20)
        card.pack(pady=20, padx=20, fill="both", expand=True)

        def create_label(parent, text):
            return tk.Label(parent, text=text, bg="#252939", fg="white", font=("Segoe UI", 11), anchor="w")

        def create_entry(parent, show=None):
            e = tk.Entry(parent, bg="#1a1d29", fg="white", font=("Segoe UI", 11),
                         relief="flat", insertbackground="white", show=show)
            e.pack(fill="x", pady=(0,10))
            return e

        # ----- Champs -----
        create_label(card, "Email:").pack(anchor="w", pady=(6,2))
        Input_username = create_entry(card)

        create_label(card, "Mot de passe:").pack(anchor="w", pady=(6,2))
        Input_password = create_entry(card, show="*")

        create_label(card, "Confirmer le mot de passe:").pack(anchor="w", pady=(6,2))
        Input_confirm_password = create_entry(card, show="*")

        create_label(card, "Nom:").pack(anchor="w", pady=(6,2))
        Input_name = create_entry(card)

        create_label(card, "Prénom:").pack(anchor="w", pady=(6,2))
        Input_prenom = create_entry(card)

        # ----- Bouton S'inscrire -----
        buttons_frame = tk.Frame(card, bg="#252939")
        buttons_frame.pack(fill="x", pady=(12,0))

        def create_button(parent, text, bg_color, command):
            btn = tk.Button(parent, text=text, bg=bg_color, fg="white", font=("Segoe UI", 11, "bold"),
                            relief="flat", cursor="hand2", padx=10, pady=8, command=command)
            btn.pack(side="left", expand=True, fill="x", padx=5)

            def on_enter(e):
                btn.config(bg=self._darken_color(bg_color))
            def on_leave(e):
                btn.config(bg=bg_color)
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)
            return btn

        def Clique_Signup():
            if Input_password.get() != Input_confirm_password.get():
                messagebox.showerror("Erreur", "Les mots de passe ne correspondent pas.")
                return
            if not Input_username.get() or not Input_password.get() or not Input_name.get() or not Input_prenom.get():
                messagebox.showerror("Erreur", "Tous les champs doivent être remplis.")
                return

            email_val = Input_username.get().strip()
            password_val = Input_password.get()
            nom_val = Input_name.get().strip()
            prenom_val = Input_prenom.get().strip()

            try:
                pw_hash = bcrypt.hashpw(password_val.encode("utf-8"), bcrypt.gensalt())
                pw_hash_str = pw_hash.decode("utf-8")
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur de hash du mot de passe: {e}")
                return

            user_doc = {
                "email": email_val,
                "password_hash": pw_hash_str,
                "nom": nom_val,
                "prenom": prenom_val,
                "created_at": datetime.utcnow()
            }

            try:
                result = inscription_col.insert_one(user_doc)
                user_doc['_id'] = str(result.inserted_id)
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de l'insertion: {e}")
                return

            Input_username.delete(0, tk.END)
            Input_password.delete(0, tk.END)
            Input_confirm_password.delete(0, tk.END)
            Input_name.delete(0, tk.END)
            Input_prenom.delete(0, tk.END)

            messagebox.showinfo("Inscription", "Inscription réussie!")

            session = SessionManager()
            session.login(user_doc)

            acceuil_win = tk.Toplevel(self.root)
            ProfilePage(acceuil_win)

        create_button(buttons_frame, "S'inscrire", "#6c5ce7", Clique_Signup)

    def _darken_color(self, color):
        color = color.lstrip('#')
        r, g, b = tuple(int(color[i:i+2],16) for i in (0,2,4))
        r = max(0, r-30)
        g = max(0, g-30)
        b = max(0, b-30)
        return f'#{r:02x}{g:02x}{b:02x}'


    def go_to_login(self):
        self.root.destroy()
        login_root = tk.Tk()
        LoginPage(login_root)
        login_root.mainloop()


# ======================= DÉMARRAGE =======================
if __name__ == "__main__":
    root = tk.Tk()
    LoginPage(root)
    root.mainloop()
