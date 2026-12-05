import firebase_admin
from firebase_admin import credentials, firestore
import os

db = None

key_path = os.getenv("FIREBASE_KEY_PATH", "serviceAccountKey.json")
if os.path.exists(key_path):
    cred = credentials.Certificate(key_path)
    firebase_admin.initialize_app(cred)
    db = firestore.client()
else:
    print(f"[ADDI] AVISO: '{key_path}' no encontrado. Firebase desactivado.")
