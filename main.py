"""Lire, valider et filtrer des alertes de sécurité fictives."""

import argparse
import json
import sys
from pathlib import Path

from ia_locale import ErreurIALocale, MODELES_LOCAUX, analyser_alerte, sauvegarder_analyse

CHAMPS_REQUIS = ("id", "source", "machine", "evenement", "description")


def valider_alertes(alertes):
    if not isinstance(alertes, list):
        raise ValueError("Le fichier doit contenir une liste d'objets JSON.")

    identifiants = set()
    for numero, alerte in enumerate(alertes, start=1):
        if not isinstance(alerte, dict):
            raise ValueError(f"L'alerte #{numero} doit être un objet JSON.")
        for champ in CHAMPS_REQUIS:
            valeur = alerte.get(champ)
            if not isinstance(valeur, str) or not valeur.strip():
                raise ValueError(
                    f"Alerte #{numero} : le champ '{champ}' doit être un texte non vide."
                )

        identifiant = alerte["id"].strip().casefold()
        if identifiant in identifiants:
            raise ValueError(f"Alerte #{numero} : identifiant dupliqué.")
        identifiants.add(identifiant)


def charger_alertes(fichier):
    # Le mode « r » lit le fichier sans le modifier.
    with fichier.open("r", encoding="utf-8") as contenu:
        alertes = json.load(contenu)

    valider_alertes(alertes)
    return alertes


def filtrer_alertes(alertes, source=None, evenement=None, identifiant=None):
    resultat = []
    for alerte in alertes:
        if source is not None and alerte["source"].strip().casefold() != source.strip().casefold():
            continue
        if evenement is not None and alerte["evenement"].strip().casefold() != evenement.strip().casefold():
            continue
        if identifiant is not None and alerte["id"].strip().casefold() != identifiant.strip().casefold():
            continue
        resultat.append(alerte)
    return resultat


def texte_filtre(valeur):
    if not valeur.strip():
        raise argparse.ArgumentTypeError("Le filtre doit contenir un texte non vide.")
    return valeur.strip()


def afficher_alertes(alertes, total):
    print("=== Alertes fictives — exercice d'apprentissage ===")
    print(f"Alertes chargées : {total}")
    print(f"Alertes affichées : {len(alertes)}")
    if not alertes:
        print("Aucune alerte ne correspond aux filtres ou le fichier est vide.")

    for alerte in alertes:
        print(f"\nIdentifiant : {alerte.get('id', 'inconnu')}")
        print(f"Source : {alerte.get('source', 'inconnue')}")
        print(f"Machine fictive : {alerte.get('machine', 'inconnue')}")
        print(f"Événement : {alerte.get('evenement', 'inconnu')}")
        print(f"Description : {alerte.get('description', 'non fournie')}")


def main():
    # Ce chemin reste correct même si le Terminal se trouve dans un autre dossier.
    fichier_defaut = Path(__file__).resolve().parent / "data" / "alertes_fictives.json"
    options = argparse.ArgumentParser(description="Lire et filtrer des alertes fictives.")
    options.add_argument("--fichier", type=Path, default=fichier_defaut, help="Fichier JSON à lire.")
    options.add_argument("--source", type=texte_filtre, help="Source à conserver.")
    options.add_argument("--evenement", type=texte_filtre, help="Événement à conserver.")
    options.add_argument("--id", dest="identifiant", type=texte_filtre, help="Identifiant à conserver.")
    options.add_argument(
        "--analyser-ia", action="store_true", help="Analyser une seule alerte avec Ollama local."
    )
    options.add_argument(
        "--modele", choices=MODELES_LOCAUX, default="gemma3:4b", help="Modèle local pour l'analyse."
    )
    arguments = options.parse_args()

    try:
        alertes = charger_alertes(arguments.fichier)
    except (OSError, UnicodeDecodeError, ValueError) as erreur:
        print(f"Impossible de lire les alertes : {erreur}", file=sys.stderr)
        return 1

    selection = filtrer_alertes(
        alertes, arguments.source, arguments.evenement, arguments.identifiant
    )
    afficher_alertes(selection, total=len(alertes))
    if not arguments.analyser_ia:
        print("\nAucune analyse IA ni action de sécurité effectuée.")
        return 0

    if len(selection) != 1:
        print(
            "L'analyse IA exige exactement une alerte. Utilisez par exemple --id AL-001.",
            file=sys.stderr,
        )
        return 2

    alerte = selection[0]
    print(f"\nAnalyse locale avec {arguments.modele} en cours…", flush=True)
    try:
        analyse = analyser_alerte(alerte, modele=arguments.modele)
    except ErreurIALocale as erreur:
        print(f"Analyse IA impossible : {erreur}", file=sys.stderr)
        return 1

    print(f"\nAnalyse générée par une IA locale — à vérifier.\n{analyse}")
    dossier = Path(__file__).resolve().parent / "reports"
    try:
        fichier = sauvegarder_analyse(alerte, analyse, arguments.modele, dossier)
    except OSError as erreur:
        print(f"Impossible d'enregistrer l'analyse : {erreur}", file=sys.stderr)
        return 1
    print(f"\nRapport enregistré : {fichier}")
    print("Aucune action de sécurité effectuée.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
