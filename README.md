# Security Alert Triage AI

Projet d'apprentissage Python et IA : lire des alertes de sécurité fictives,
puis développer progressivement une aide à leur analyse avec un modèle local.

Les données d'exemple sont entièrement fictives. Le programme n'accède à aucun
outil de sécurité réel et n'effectue aucune action de remédiation.

## Étape actuelle : validation et filtres

Prérequis : Python 3. Aucun paquet supplémentaire, modèle IA ou accès réseau
n'est nécessaire pour exécuter cette étape.

Depuis le dossier du projet :

```sh
python3 main.py
```

Le programme lit et valide `data/alertes_fictives.json`, puis affiche les alertes.
Il distingue le nombre chargé du nombre affiché après filtrage. Aucune analyse IA
n'a lieu ; il ne conclut pas qu'une machine est infectée ou saine. Aucun fichier
n'est créé par le programme.

### Filtrer les alertes

```sh
python3 main.py --source authentification
python3 main.py --evenement echecs_connexion
python3 main.py --source authentification --evenement echecs_connexion
```

Les filtres comparent des valeurs complètes, sans distinction entre majuscules et
minuscules et en ignorant les espaces au début ou à la fin. Deux filtres combinés
doivent tous les deux correspondre. Avec le fichier d'exemple, la dernière commande
charge dix alertes et affiche uniquement `AL-001` et `AL-009`.

Pour lire un autre fichier fictif ou consulter l'aide :

```sh
python3 main.py --fichier data/alertes_fictives.json
python3 main.py --help
```

Un chemin fourni avec `--fichier` est relatif au dossier du Terminal, sauf s'il
est absolu. Sans cette option, le fichier par défaut est retrouvé à partir du
dossier du programme.

### Valider les données

Le fichier doit contenir une liste d'objets. Chaque alerte doit avoir cinq champs
textuels non vides : `id`, `source`, `machine`, `evenement` et `description`.
Les identifiants doivent être uniques, y compris après suppression des espaces
aux extrémités et comparaison sans distinction de casse.

Toutes les alertes sont validées avant le filtrage. Une alerte incorrecte arrête
la lecture avec un message sur la sortie d'erreur et un code de sortie 1. Un filtre
vide est refusé avec un code 2. Un fichier vide au sens JSON (`[]`) ou un filtre
sans correspondance produit zéro alerte et reste une exécution réussie (code 0).

Cette validation porte sur la structure : elle ne garantit pas la véracité ou
la pertinence de la description de sécurité.

### Lancer les tests

```sh
python3 -m unittest discover -s tests -v
```

Les quinze tests vérifient les données, la combinaison des filtres, les erreurs
de fichiers et l'exécution réelle en ligne de commande. Aucun modèle ni accès
réseau n'est nécessaire.

| Fichier | Rôle |
|---|---|
| [main.py](main.py) | Charger, valider, filtrer et afficher les alertes. |
| [data/alertes_fictives.json](data/alertes_fictives.json) | Dix événements fictifs pour apprendre. |
| [COMPRENDRE_ETAPE_01.md](COMPRENDRE_ETAPE_01.md) | Explication du code et exercice de lecture. |
| [COMPRENDRE_ETAPE_02.md](COMPRENDRE_ETAPE_02.md) | Validation, filtres et explication des tests. |
| [tests/test_alertes.py](tests/test_alertes.py) | Tests automatisés de l'étape 2. |

La première vérification consiste à exécuter le programme sans filtre pour retrouver
les identifiants `AL-001` à `AL-010`, puis à essayer les commandes filtrées ci-dessus.

## Parcours

| Étape | Objectif |
|---|---|
| 1 | Lecture de dix alertes fictives : réalisée. |
| 2 | Validation, filtres et quinze tests : réalisés. |
| 3 | Demander une analyse à un modèle local via Ollama. |
| 4 | Obtenir et valider une réponse IA structurée. |
| 5 | Évaluer les réponses sur des cas de référence et comparer les modèles. |
| 6 | Conserver les analyses dans une base SQLite locale. |
| 7 | Ajouter des procédures de référence et découvrir le RAG. |
| 8 | Présenter les résultats dans une interface simple. |

## Méthode GitHub

Une branche par étape, un changement expliqué et un essai local avant fusion.
`main` contient les étapes fusionnées. Les branches suivantes sont créées depuis
un `main` à jour. La publication d'une branche ne vaut pas fusion.

## Données

Seules les données fictives d'apprentissage sont destinées à GitHub. Les rapports,
bases locales, journaux et fichiers `.env` sont exclus de Git. Ne pas y ajouter
de secrets ou d'alertes réelles contenant des données sensibles.
