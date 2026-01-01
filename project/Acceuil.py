import tkinter as tk
from session_manager import SessionManager
from login import LoginPage, sinscrirePage

class AcceuilPage:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 ProjectNow - Accueil")
        self.root.geometry("1280x720")
        self.root.configure(bg="#1a1d29")

        session = SessionManager()

        # ----------- HEADER -----------
        header_frame = tk.Frame(self.root, bg="#252939", height=80)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        logo_label = tk.Label(header_frame, text="🚀 ProjectNow", font=("Segoe UI", 24, "bold"),
                              bg="#252939", fg="#6c5ce7")
        logo_label.pack(side="left", padx=40, pady=20)

        btn_frame = tk.Frame(header_frame, bg="#252939")
        btn_frame.pack(side="right", padx=40, pady=20)

        def afficherInscription():
            inscriptionConfig = tk.Toplevel()
            sinscrirePage(inscriptionConfig)

        def connexion():
            connexionconfig = tk.Toplevel()
            LoginPage(connexionconfig)

        if not session.is_logged_in():
            btn_connexion = tk.Button(btn_frame, text="Connexion", font=("Segoe UI", 11, "bold"),
                                      bg="#1a1d29", fg="#6c5ce7", relief="flat", padx=20, pady=10,
                                      cursor="hand2", highlightbackground="#6c5ce7", highlightthickness=2,
                                      command=connexion)
            btn_connexion.pack(side="left", padx=5)
            btn_connexion.bind("<Enter>", lambda e: btn_connexion.config(fg="#8b7ef0"))
            btn_connexion.bind("<Leave>", lambda e: btn_connexion.config(fg="#6c5ce7"))

            btn_inscription = tk.Button(btn_frame, text="S'inscrire", font=("Segoe UI", 11, "bold"),
                                        bg="#6c5ce7", fg="white", relief="flat", padx=20, pady=10,
                                        cursor="hand2", command=afficherInscription)
            btn_inscription.pack(side="left", padx=5)
            btn_inscription.bind("<Enter>", lambda e: btn_inscription.config(bg="#5f4dd1"))
            btn_inscription.bind("<Leave>", lambda e: btn_inscription.config(bg="#6c5ce7"))
        else:
            btn_deconnexion = tk.Button(btn_frame, text="🚪 Déconnexion", font=("Segoe UI", 11, "bold"),
                                        bg="#e74c3c", fg="white", relief="flat", padx=20, pady=10,
                                        cursor="hand2")
            btn_deconnexion.pack(side="left", padx=5)
            btn_deconnexion.bind("<Enter>", lambda e: btn_deconnexion.config(bg="#c0392b"))
            btn_deconnexion.bind("<Leave>", lambda e: btn_deconnexion.config(bg="#e74c3c"))

        # ----------- HERO SECTION -----------
        hero_frame = tk.Frame(self.root, bg="#1a1d29")
        hero_frame.pack(fill="both", expand=True, pady=40)

        content_frame = tk.Frame(hero_frame, bg="#1a1d29")
        content_frame.pack(padx=60, pady=20, anchor="n")

        badge = tk.Label(content_frame, text="✨ Nouveau", font=("Segoe UI", 11, "bold"),
                         bg="#6c5ce7", fg="white", padx=15, pady=5)
        badge.pack(pady=(0, 10))

        title = tk.Label(content_frame, text="Gérez vos projets avec élégance",
                         font=("Segoe UI", 36, "bold"), bg="#1a1d29", fg="#ffffff")
        title.pack(pady=(0, 10))

        subtitle = tk.Label(content_frame,
                            text="Une plateforme moderne et intuitive pour organiser,\nsuivre et réussir tous vos projets",
                            font=("Segoe UI", 14), bg="#1a1d29", fg="#8895a7", justify="center")
        subtitle.pack(pady=(0, 20))

        # CTA Buttons
        cta_frame = tk.Frame(content_frame, bg="#1a1d29")
        cta_frame.pack(pady=(0, 20))

        cta_button = tk.Button(cta_frame, text="Commencer gratuitement →", font=("Segoe UI", 14, "bold"),
                               bg="#6c5ce7", fg="white", relief="flat", padx=25, pady=10, cursor="hand2",
                               command=self.start_action)
        cta_button.pack(side="left", padx=10)
        cta_button.bind("<Enter>", lambda e: cta_button.config(bg="#5f4dd1"))
        cta_button.bind("<Leave>", lambda e: cta_button.config(bg="#6c5ce7"))

        demo_button = tk.Button(cta_frame, text="📺 Voir la démo", font=("Segoe UI", 14, "bold"),
                                bg="#252939", fg="white", relief="flat", padx=25, pady=10, cursor="hand2",
                                highlightbackground="#3d4152", highlightthickness=2)
        demo_button.pack(side="left", padx=10)
        demo_button.bind("<Enter>", lambda e: demo_button.config(bg="#2d3340"))
        demo_button.bind("<Leave>", lambda e: demo_button.config(bg="#252939"))

        # ----------- FEATURES SECTION -----------
        features_container = tk.Frame(self.root, bg="#1a1d29")
        features_container.pack(fill="x", padx=60, pady=20)

        features = [
            ("⚡", "Ultra Rapide", "Performance optimale\npour une productivité maximale", "#f39c12"),
            ("🔒", "100% Sécurisé", "Vos données sont protégées\navec le chiffrement de bout en bout", "#e74c3c"),
            ("🎨", "Design Moderne", "Interface élégante et intuitive\npour une expérience unique", "#9b59b6"),
            ("📊", "Suivi Intelligent", "Tableaux de bord et statistiques en temps réel\nPrenez des décisions éclairées rapidement", "#2ecc71"),
        ]

        for icon, title, desc, accent_color in features:
            feature_card = tk.Frame(features_container, bg="#252939", width=280, height=250, relief="flat")
            feature_card.pack(side="left", padx=10)
            feature_card.pack_propagate(False)  

            accent_bar = tk.Frame(feature_card, bg=accent_color, height=4)
            accent_bar.pack(fill="x")

            content = tk.Frame(feature_card, bg="#252939")
            content.pack(fill="both", expand=True, padx=10, pady=10)

            icon_label = tk.Label(content, text=icon, font=("Segoe UI", 28), bg="#252939", fg=accent_color)
            icon_label.pack(pady=(5, 10))

            title_label = tk.Label(content, text=title, font=("Segoe UI", 12, "bold"), bg="#252939", fg="white")
            title_label.pack(pady=(0, 5))

            desc_label = tk.Label(content, text=desc, font=("Segoe UI", 10), bg="#252939", fg="#8895a7",
                                  justify="center")
            desc_label.pack(pady=(0, 5))

    def start_action(self):
        inscriptionConfig = tk.Toplevel()
        sinscrirePage(inscriptionConfig)


if __name__ == "__main__":
    root = tk.Tk()
    app = AcceuilPage(root)
    root.mainloop()
