"""Étape 1 : lire et afficher des alertes de sécurité fictives."""

import json
import sys
from pathlib import Path


def charger_alertes(fichier):
    # Le mode « r » lit le fichier sans le modifier.
    with fichier.open("r", encoding="utf-8") as contenu:
        alertes = json.load(contenu)

    # Le JSON attendu est une liste de dictionnaires Python.
    if not isinstance(alertes, list) or not all(isinstance(a, dict) for a in alertes):
        raise ValueError("Le fichier doit contenir une liste d'objets JSON.")

    return alertes


def afficher_alertes(alertes):
    print("=== Alertes fictives — exercice d'apprentissage ===")
    print(f"Nombre d'alertes : {len(alertes)}")

    for alerte in alertes:
        print(f"\nIdentifiant : {alerte.get('id', 'inconnu')}")
        print(f"Source : {alerte.get('source', 'inconnue')}")
        print(f"Machine fictive : {alerte.get('machine', 'inconnue')}")
        print(f"Événement : {alerte.get('evenement', 'inconnu')}")
        print(f"Description : {alerte.get('description', 'non fournie')}")


def main():
    # Ce chemin reste correct même si le Terminal se trouve dans un autre dossier.
    fichier = Path(__file__).resolve().parent / "data" / "alertes_fictives.json"

    try:
        alertes = charger_alertes(fichier)
    except (OSError, UnicodeDecodeError, ValueError) as erreur:
        print(f"Impossible de lire les alertes : {erreur}", file=sys.stderr)
        return 1

    afficher_alertes(alertes)
    print("\nAucune analyse IA ni action de sécurité effectuée.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
