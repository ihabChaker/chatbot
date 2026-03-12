import string
import re

STOP_WORDS = [
    'le', 'la', 'les', 'l', 'un', 'une', 'des', 'de', 'du', 'd', 
    'je', 'tu', 'il', 'elle', 'on', 'nous', 'vous', 'ils', 'elles',
    'et', 'ou', 'mais', 'donc', 'or', 'ni', 'car', 'a', 'à', 'au', 'aux', 
    'en', 'dans', 'pour', 'par', 'sur', 'sous', 'avec', 'sans', 
    'qui', 'que', 'quoi', 'dont', 'où', 'ce', 'cet', 'cette', 'ces', 
    'mon', 'ton', 'son', 'ma', 'ta', 'sa', 'mes', 'tes', 'ses', 
    'est', 'sont', 'suis', 'es', 'sommes', 'êtes', 'c', 's', 'm', 't', 
    'j', 'n', 'y', 'en', 'voudrais', 'aimerais', 'veux', 'svp', 'plait'
]

# Step 8 - Corrections 
CORRECTIONS = {
    'vx': 'veux',
    'dmain': 'demain',
    'ajd': "aujourd'hui",
    'resa': 'reservation',
    'rsvr': 'reserver',
    'rservr': 'reserver'
}

INTENTS = {
    'RESERVATION': ['reserver', 'reservation', 'book', 'prendre'],
    'HORAIRES': ['horaire', 'ouvert', 'ferme', 'heure', 'horaires', 'quand'],
    'ANNULATION': ['annuler', 'supprimer', 'cancel', 'annulation'],
    'LISTE': ['liste', 'voir', 'mes', 'reservations', 'list', 'afficher']
}
RESPONSES = {
    'RESERVATION': {
        'complete': "Réservation confirmée pour {date} à {heure} en salle {salle}.",
        'partial': "Réservation pour {date} à {heure}. Quelle salle souhaitez-vous ?",
        'missing': "Pour réserver, j'ai besoin de la date, l'heure et la salle.",
        'missing_date': "Pour quelle date voulez-vous réserver ?",
        'missing_heure': "À quelle heure voulez-vous réserver pour {date} ?",
        'missing_salle': "Quelle salle souhaitez-vous réserver pour {date} à {heure} ?"
    },
    'HORAIRES': {
        'default': "Nous sommes ouverts de 9h à 18h du lundi au vendredi."
    },
    'ANNULATION': {
        'default': "Pour annuler une réservation, veuillez contacter l'administration."
    },
    'LISTE': {
        'default': "Voici vos réservations : \n{liste_reservations}"
    },
    'UNKNOWN': {
        'default': "Je n'ai pas compris. Vous pouvez me demander de :\n - Réserver une salle\n - Consulter les horaires\n - Annuler une réservation"
    }
}

def clean_punctuation(text: str) -> str:
    """Removes punctuation and replaces accents for simpler matching."""
    text = text.lower()
    text = text.replace("'", '')
    text = text.replace("-", ' ')
    # Replace simple accents
    accents = {'é': 'e', 'è': 'e', 'ê': 'e', 'ë': 'e', 'à': 'a', 'â': 'a', 'î': 'i', 'ï': 'i', 'ô': 'o', 'û': 'u', 'ù': 'u', 'ç': 'c'}
    for acc, sans_acc in accents.items():
        text = text.replace(acc, sans_acc)
        
    for p in string.punctuation:
        text = text.replace(p, '')
    return text

def tokenize(text: str) -> list[str]:
    """Step 1 & 8: Decouper les phrases en mots et corriger les fautes usuelles."""
    clean_text = clean_punctuation(text)
    tokens = clean_text.split()
    # Apply simple typo correction
    tokens = [CORRECTIONS.get(t, t) for t in tokens]
    return tokens

def remove_stop_words(tokens: list[str]) -> list[str]:
    """Step 2: Supprimer les mots qui n'apportent pas de sens."""
    return [t for t in tokens if t not in STOP_WORDS]

def detect_intent(tokens: list[str]) -> tuple[str, float]:
    """Step 3 & 8: Identifier l'intention de l'utilisateur avec score > seuil."""
    best_intent = 'UNKNOWN'
    best_score = 0.0
    
    if not tokens:
        return best_intent, 0.0

    for intent, keywords in INTENTS.items():
        match_count = sum(1 for t in tokens if t in keywords)
        score = match_count / len(tokens)
        if score > best_score:
            best_score = score
            best_intent = intent

    if best_score < 0.2:
        return 'UNKNOWN', best_score
        
    return best_intent, best_score

def extract_entities(text: str) -> dict[str, str]:
    """Step 4 & 8: Extraire les informations et valider."""
    entities = {}
    
    # Text in lowercase for regex matches
    lower_text = text.lower()
    
    # DATE: regex for relative days and days of the week
    date_match = re.search(r'\b(demain|aujourd\'?hui|lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)\b', lower_text)
    if date_match:
        entities['date'] = date_match.group(1)
        
    # HEURE: e.g. 14h, 14h30 - with validation
    heure_match = re.search(r'\b(\d{1,2})h(\d{0,2})\b', lower_text)
    if heure_match:
        h = int(heure_match.group(1))
        # Validation d'heure
        if 0 <= h < 24:
             minute = heure_match.group(2)
             # Basic validation for minutes
             if not minute or (minute and 0 <= int(minute) < 60):
                 entities['heure'] = f"{h}h{minute}"

    # SALLE: e.g. salle A, salle B
    salle_match = re.search(r'\bsalle\s+([a-zA-Z0-9]+)\b', lower_text)
    if salle_match:
         entities['salle'] = salle_match.group(1).upper()
         # fallback validation if "salle A" missing
    elif re.search(r'\b([abc])\b', lower_text):
         # extremely basic fallback picking single letters if we asked for a room
         fallback = re.search(r'\b([abc])\b', lower_text)
         entities['salle'] = fallback.group(1).upper()

    # NOM: Firstname Lastname (capitalized)
    nom_match = re.search(r'\b([A-Z][a-z]+)\s+([A-Z][a-z]+)\b', text)
    if nom_match:
        entities['nom'] = f"{nom_match.group(1)} {nom_match.group(2)}"
        
    # EMAIL: simple generic regex
    email_match = re.search(r'\b\S+@\S+\.\S+\b', text)
    if email_match:
        entities['email'] = email_match.group(0)
        
    return entities

def generate_response(intent: str, entities: dict[str, str]) -> str:
    """Step 5: Generator responses adapting to intents and available entities."""
    if intent not in RESPONSES:
        intent = 'UNKNOWN'
        
    if intent == 'RESERVATION':
        if 'date' in entities and 'heure' in entities and 'salle' in entities:
             return RESPONSES['RESERVATION']['complete'].format(**entities)
        elif 'date' in entities and 'heure' in entities:
             return RESPONSES['RESERVATION']['missing_salle'].format(**entities)
        elif 'date' in entities:
             return RESPONSES['RESERVATION']['missing_heure'].format(**entities)
        else:
             return RESPONSES['RESERVATION']['missing_date']
             
    return RESPONSES[intent].get('default', RESPONSES['UNKNOWN']['default'])
