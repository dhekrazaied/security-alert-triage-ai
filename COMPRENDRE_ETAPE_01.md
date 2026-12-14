# Étape 1 — Comprendre la lecture d'un fichier JSON

L'objectif est de comprendre comment un programme récupère des données avant
d'ajouter une analyse IA. Aucun outil de sécurité réel n'est connecté.

Ce guide décrit les bases introduites à l'étape 1. La version actuelle ajoute la
validation des champs et des filtres : voir [l'étape 2](COMPRENDRE_ETAPE_02.md).

## Les données

Dans `data/alertes_fictives.json`, les crochets `[` et `]` contiennent une liste.
Chaque paire d'accolades `{` et `}` contient un objet décrivant une alerte.

```json
{
  "id": "AL-001",
  "source": "authentification",
  "machine": "LAB-PC-01",
  "evenement": "echecs_connexion",
  "description": "12 échecs de connexion en 5 minutes sur un compte fictif."
}
```

`id`, `source`, `machine`, `evenement` et `description` sont des clés. Le texte
après les deux-points est la valeur associée. Python transforme les objets JSON
en dictionnaires, et la liste JSON en liste Python.

## Les instructions de main.py

| Instruction | Explication |
|---|---|
| `import json` | Charge l'outil Python de lecture du JSON. |
| `import sys` | Donne notamment accès à la sortie des erreurs. |
| `from pathlib import Path` | Permet de manipuler des chemins de fichiers. |
| `def charger_alertes(fichier):` | Définit une fonction réutilisable recevant un chemin. |
| `with fichier.open("r", encoding="utf-8") as contenu:` | Ouvre le fichier en lecture. `with` le referme en quittant le bloc ; UTF-8 permet de lire les accents. |
| `alertes = json.load(contenu)` | Lit le JSON et le transforme en objets Python. Une erreur de syntaxe JSON provoque une exception. |
| `isinstance(alertes, list)` | Vérifie que le résultat est une liste. |
| `all(isinstance(a, dict) for a in alertes)` | Vérifie que chaque élément est un dictionnaire. Cela ne valide pas encore ses champs. |
| `raise ValueError(...)` | Signale que la structure ne correspond pas à celle attendue. |
| `return alertes` | Renvoie la liste au code qui a appelé la fonction. |
| `def afficher_alertes(alertes):` | Définit la fonction qui affiche les données. |
| `print(...)` | Affiche un texte dans le Terminal. |
| `len(alertes)` | Compte les éléments de la liste. |
| `for alerte in alertes:` | Répète les instructions du bloc pour chaque alerte. |
| `alerte.get('id', 'inconnu')` | Lit l'identifiant, ou utilise « inconnu » si la clé est absente. |
| `alerte.get('source', 'inconnue')` | Lit la source. |
| `alerte.get('machine', 'inconnue')` | Lit le nom fictif de la machine. |
| `alerte.get('evenement', 'inconnu')` | Lit la catégorie d'événement fournie dans le fichier. Aucune classification IA n'a lieu. |
| `alerte.get('description', 'non fournie')` | Lit la description. Le programme l'affiche comme donnée, sans l'exécuter. |
| `f"...{expression}..."` | Insère le résultat d'une expression dans un texte. |
| `\n` dans un texte | Ajoute un retour à la ligne. |
| `def main():` | Définit la fonction qui organise les étapes du programme. |
| `Path(__file__).resolve().parent` | Retrouve le dossier contenant le programme. |
| `/ "data" / "alertes_fictives.json"` | Ajoute le sous-dossier et le nom du fichier au chemin. |
| `try:` | Commence une opération dont les erreurs prévues seront traitées. |
| `alertes = charger_alertes(fichier)` | Appelle la fonction de lecture et conserve le résultat. |
| `except (OSError, UnicodeDecodeError, ValueError) as erreur:` | Intercepte un fichier inaccessible, un encodage illisible, un JSON invalide ou une structure incorrecte. |
| `file=sys.stderr` | Envoie le message sur la sortie réservée aux erreurs. |
| `return 1` | Signale un échec au système qui a lancé le programme. |
| `afficher_alertes(alertes)` | Transmet la liste à la fonction d'affichage. |
| `return 0` | Signale une exécution terminée avec succès. |
| `if __name__ == "__main__":` | Lance la suite uniquement lorsque ce fichier est exécuté directement. |
| `raise SystemExit(main())` | Appelle `main` et transmet son code de sortie au système. |

Les indentations — espaces au début des lignes — indiquent quels blocs vont
ensemble. Les lignes commençant par `#` sont des commentaires pour le lecteur.

## Votre premier exercice

1. Exécuter `python3 main.py` depuis le dossier du projet.
2. Vérifier que dix alertes sont affichées.
3. Retrouver `AL-001` et lire sa description dans le fichier JSON.
4. Expliquer la différence entre une liste et un dictionnaire.
5. Expliquer pourquoi douze échecs de connexion ne suffisent pas, seuls, à
   confirmer qu'une attaque a réussi.

La validation des champs et les premiers filtres sont expliqués dans le guide
de l'étape 2. Les nouveaux compteurs affichent le nombre d'alertes chargées et
le nombre d'alertes retenues.
