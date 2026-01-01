from pymongo import MongoClient

try:
    client = MongoClient("mongodb://localhost:27017")
    db = client["gestion"]
    print("Connexion réussie ! Bases de données :", client.list_database_names())
except Exception as e:
    print("Erreur MongoDB :", e)
