import sys
from text_processor import tokenize, remove_stop_words, detect_intent, extract_entities, generate_response
from data_manager import add_reservation, format_reservations

class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_bienvenue():
    print(f"{Colors.OKCYAN}╔═══════════════════════════════════════╗")
    print(f"║   ChatBot de Réservation v1.0         ║")
    print(f"╚═══════════════════════════════════════╝{Colors.ENDC}\n")
    print("Commandes disponibles:")
    print(" /help  - Afficher l'aide")
    print(" /list  - Liste des réservations")
    print(" /debug - Activer/désactiver le mode debug")
    print(" /reset - Réinitialiser le contexte")
    print(" /quit  - Quitter\n")
    print("Comment puis-je vous aider ?\n")

def main():
    print_bienvenue()
    
    debug_mode = False
    context = {}
    
    while True:
        try:
            user_input = input(f"{Colors.BOLD}> {Colors.ENDC}").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nAu revoir !")
            break
            
        if not user_input:
            print(f"{Colors.WARNING}Bot: Message vide. Comment puis-je vous aider ?{Colors.ENDC}")
            continue
            
        if user_input.lower() == '/quit':
            print("Au revoir !")
            break
            
        if user_input.lower() == '/help':
            print("Commandes: /help, /list, /debug, /reset, /quit")
            continue
            
        if user_input.lower() == '/debug':
            debug_mode = not debug_mode
            print(f"Mode debug {'activé' if debug_mode else 'désactivé'}")
            continue
            
        if user_input.lower() == '/reset':
            context.clear()
            print("Contexte réinitialisé")
            print(f"{Colors.OKGREEN}Bot: Contexte effacé. Comment puis-je vous aider ?{Colors.ENDC}")
            continue
            
        if user_input.lower() == '/list':
            print(format_reservations())
            continue
            
        # Étape 1: Tokenization
        tokens = tokenize(user_input)
        if debug_mode:
            print(f"[DEBUG] Étape 1: {tokens}")
            
        # Étape 2: Stop Words
        filtered_tokens = remove_stop_words(tokens)
        if debug_mode:
            print(f"[DEBUG] Étape 2: {filtered_tokens}")
            
        # Étape 3: Intent Detection
        intent, score = detect_intent(filtered_tokens)
        if debug_mode:
            print(f"[DEBUG] Étape 3: Intent={intent} ({score:.2f})")
            
        # Gestion du contexte d'intention (Step 7)
        if intent != 'UNKNOWN':
             context['intent'] = intent
        else:
             intent = context.get('intent', 'UNKNOWN')
             
        # Étape 4: Extraction des entités
        entities = extract_entities(user_input)
        if debug_mode:
            print(f"[DEBUG] Étape 4: Entities={entities}")
            
        # Mise à jour du contexte (Step 7)
        context.update(entities)
        
        if intent == 'LISTE':
             print(format_reservations())
             context.clear()
             continue

        # Logique de réservation complète (Step 9)
        if intent == 'RESERVATION' and 'date' in context and 'heure' in context and 'salle' in context:
            print("[Vérification disponibilité...]")
            date = context['date']
            heure = context['heure']
            salle = context['salle']
            
            if add_reservation(date, heure, salle):
                 print(f"{Colors.OKGREEN}[Salle {salle} libre {date} à {heure}: OK]{Colors.ENDC}")
                 print("[Sauvegarde dans reservations.json]")
                 print(f"{Colors.OKCYAN}Bot: Réservation confirmée et enregistrée : Salle {salle}, {date} à {heure}{Colors.ENDC}")
                 context.clear() 
            else:
                 print(f"{Colors.FAIL}[CONFLIT: Salle {salle} déjà réservée {date} à {heure}]{Colors.ENDC}")
                 print(f"{Colors.WARNING}Bot: Désolé, la salle {salle} est déjà réservée {date} à {heure}. Choisissez une autre salle ou un autre horaire.{Colors.ENDC}")
                 context.pop('salle', None)
                 context.pop('heure', None)
            continue
            
        # Étape 5: Génération de réponse
        response = generate_response(intent, context)
        print(f"{Colors.OKCYAN}Bot: {response}{Colors.ENDC}")

if __name__ == '__main__':
    main()
