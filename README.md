# Chatbot de Réservation (Projet Algorithmique)

Un système complet de traitement de texte et de chatbot conversationnel en Python pour la gestion de réservations de salles. Ce projet est construit sans machine learning, uniquement à l'aide de principes algorithmiques d'extraction, de nettoyage et de gestion d'état contextuel.

## Fonctionnalités (Étapes I à X)
- **Tokenization** : Nettoyage de la ponctuation, des accents et découpage en mots.   
- **Filtrage des "Stop Words"** : Suppression de mots vides pour extraire le sens.
- **Détection d'Intentions** : Calcul de score pour repérer ce que veut l'utilisateur (`RESERVATION`, `HORAIRES`, `ANNULATION`, `LISTE`).
- **Extraction par Regex** : Capture d'entités comme la date (`aujourd'hui`, `demain`, jours), de l'heure (`14h30`) et de la salle.
- **Réponses par Templates** : Génération de la réponse adéquate ou de questions visant à obtenir les entités manquantes (système de fallback).
- **Contexte Conversationnel** : Mémorisation des informations d'une phrase à l'autre (ex. : "je veux réserver" -> "Où ?" -> "Salle A" -> Réservation confirmée).
- **Gestion des Conflits et Erreurs** : Vérification des doubles réservations et messages d'erreurs clairs en cas de fautes typo (`vx` -> `veux`).
- **Base de données JSON** : Sauvegarde persistante des réservations.
- **Interface Console Colorée** : Supporte `/list`, `/debug`, `/reset` et `/quit`.

## Fichiers Principaux
- `text_processor.py` : Moteur NLP (Natural Language Processing) algorithmique (tokenisation, regex, intents).
- `data_manager.py` : Moteur de persistance JSON.
- `bot.py` : Boucle principale d'interaction (REPL).

## Installation et Lancement
1. Assurez-vous d'avoir Python 3.9+ d'installé.
2. Clonez ce dépôt ou déplacez-vous dans ce dossier.
3. Exécutez le script principal :
   ```bash
   python3 bot.py
   ```

## Tests Unitaires
Pour lancer la suite de tests unitaires, exécutez la commande suivante :
```bash
python3 -m unittest test_chatbot.py
```

## Exemples d'Utilisation

**Réservation rapide :**
```text
> je voudrais reserver la salle A pour demain a 14h
[Vérification disponibilité...]
[Salle A libre demain à 14h: OK]
[Sauvegarde dans reservations.json]
Bot: Réservation confirmée et enregistrée : Salle A, demain à 14h
```

**Réservation par contexte itératif (Multi-turn) :**
```text
> je vx rsvr
Bot: Pour quelle date voulez-vous réserver ?
> vendredi
Bot: À quelle heure voulez-vous réserver pour vendredi ?
> 10h
Bot: Quelle salle souhaitez-vous réserver pour vendredi à 10h ?
> C
[Vérification disponibilité...]
[Salle C libre vendredi à 10h: OK]
[Sauvegarde dans reservations.json]
Bot: Réservation confirmée et enregistrée : Salle C, vendredi à 10h
```

**Mode Debug :**
```text
> /debug
Mode debug activé
> horaires
[DEBUG] Étape 1: ['horaires']
[DEBUG] Étape 2: ['horaires']
[DEBUG] Étape 3: Intent=HORAIRES (1.00)
[DEBUG] Étape 4: Entities={}
Bot: Nous sommes ouverts de 9h à 18h du lundi au vendredi.
```

## Architecture du Code
- `bot.py` gère le Context dict `{}` contenant toutes les variables capturées au cours de la session.
- Les fonctions dans `text_processor.py` opèrent comme un pipeline de données pur, transformant la chaîne d'entrée étape par étape.
- `data_manager.py` abstrait complètement les IO de fichiers. 

## Difficultés rencontrées et solutions
- **Extraction des salles** : Les utilisateurs ne disent pas toujours "salle A". Solution : utilisation de fallback regex ciblant une simple lettre majuscule si l'intention est une réservation.
- **Fautes de frappe ("vx", "dmain")** : Implémentation d'un dictionnaire de corrections de tokens remplaçant automatiquement les acronymes SMS à la tokenization.

## Améliorations Possibles
- Exporter les statistiques vers un CSV (commandes d'administration).
- Validation robuste de date exploitant `datetime` pour empêcher les dates passées.
- Intégrer une API Discord via le wrapper `discord.py` qui instancierait un contexte par `user_id`.
