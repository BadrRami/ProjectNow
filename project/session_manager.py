# session_manager.py

class SessionManager:
    _instance = None  # Variable partagée
    
    def __new__(cls):
        # Si aucune instance n'existe
        if cls._instance is None:
            # Créer une nouvelle instance
            cls._instance = super().__new__(cls)
            # Initialiser current_user à None
            cls._instance.current_user = None
        # Toujours retourner la même instance
        return cls._instance
    
    def login(self, user_data):
        # Stocker les données de l'utilisateur
        self.current_user = user_data
    
    def get_user(self):
        # Retourner les données de l'utilisateur
        return self.current_user
    
    def is_logged_in(self):
        # Vérifier si un utilisateur est connecté
        return self.current_user is not None
    
    def logout(self):
        # Déconnecter l'utilisateur
        self.current_user = None