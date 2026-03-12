import json
import os

DB_FILE = "reservations.json"

def load_data() -> list[dict]:
    """Charge les données depuis le fichier JSON. Si le fichier n'existe pas, retourne une liste vide."""
    if not os.path.exists(DB_FILE):
        return []
    try:
         with open(DB_FILE, 'r', encoding='utf-8') as f:
              return json.load(f)
    except json.JSONDecodeError:
         return []

def save_data(data: list[dict]):
    """Sauvegarde les données dans le fichier JSON."""
    with open(DB_FILE, 'w', encoding='utf-8') as f:
         json.dump(data, f, indent=4, ensure_ascii=False)

def check_availability(date: str, heure: str, salle: str) -> bool:
    """Verifie si une salle est disponible à la date et heure données."""
    reservations = load_data()
    for res in reservations:
         if res.get('date') == date and res.get('heure') == heure and res.get('salle') == salle:
              return False # Conflit
    return True

def add_reservation(date: str, heure: str, salle: str) -> bool:
    """Ajoute une reservation si elle est disponible. Renvoie True en cas de succès, False sinon."""
    if check_availability(date, heure, salle):
         reservations = load_data()
         reservations.append({
              'date': date,
              'heure': heure,
              'salle': salle
         })
         save_data(reservations)
         return True
    return False

def format_reservations() -> str:
    """Renvoie une chaîne formatée listant toutes les réservations."""
    reservations = load_data()
    if not reservations:
         return "Aucune réservation enregistrée."
    
    lines = ["Réservations enregistrées :"]
    for i, res in enumerate(reservations, start=1):
         lines.append(f" {i}. Salle {res.get('salle')} - {res.get('date')} - {res.get('heure')}")
    return "\n".join(lines)
