# Security Alert Triage AI

Projet d'apprentissage Python et IA : lire des alertes de sécurité fictives,
puis développer progressivement une aide à leur analyse avec un modèle local.

Les données d'exemple sont entièrement fictives. Le programme n'accède à aucun
outil de sécurité réel et n'effectue aucune action de remédiation.

## Étape actuelle : analyse d'une alerte avec Ollama local

Prérequis : Python 3, sans paquet Python supplémentaire. La lecture, les filtres
et les tests ne nécessitent aucun modèle. L'analyse IA demande Ollama ouvert et
un modèle local téléchargé.

Depuis le dossier du projet :

```sh
python3 main.py
```

Le programme lit et valide `data/alertes_fictives.json`, puis affiche les alertes.
Il distingue le nombre chargé du nombre affiché après filtrage. Sans l'option
`--analyser-ia`, aucun modèle n'est appelé et aucun fichier n'est créé.

### Filtrer les alertes

```sh
python3 main.py --source authentification
python3 main.py --evenement echecs_connexion
python3 main.py --source authentification --evenement echecs_connexion
python3 main.py --id AL-001
```

Les filtres comparent des valeurs complètes, sans distinction entre majuscules et
minuscules et en ignorant les espaces au début ou à la fin. Deux filtres combinés
doivent tous les deux correspondre. La combinaison `--source authentification
--evenement echecs_connexion` charge dix alertes et affiche uniquement `AL-001`
et `AL-009`. Le filtre `--id` permet de sélectionner une alerte précise.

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

### Analyser une alerte avec l'IA locale

Installer et ouvrir [Ollama](https://ollama.com/download/mac), puis préparer le
modèle si nécessaire :

```sh
ollama pull gemma3:4b
ollama list
```

Le téléchargement initial utilise Internet. Aucun modèle n'est téléchargé par
le programme. Depuis le dossier du projet, lancer :

```sh
python3 main.py --id AL-001 --analyser-ia
```

Le programme transmet les cinq champs de l'alerte au service local
`http://127.0.0.1:11434/api/generate`. Il ne suit pas les redirections HTTP et
n'utilise pas de proxy. Aucune clé API ni outil d'action n'est fourni au modèle.
Le modèle est déchargé de la mémoire après la réponse, tout en restant installé.
La requête a un délai d'attente de 180 secondes.

L'analyse est affichée puis enregistrée dans `reports/analyse-….txt` avec la date,
le nom du modèle et les observations initiales. Ce dossier reste exclu de Git.
L'option est limitée à une seule alerte : une sélection vide ou multiple est
refusée avant l'appel, avec un code de sortie 2.

L'autre modèle autorisé est `gemma3:1b` :

```sh
ollama pull gemma3:1b
python3 main.py --id AL-001 --analyser-ia --modele gemma3:1b
```

En cas d'erreur de connexion, de réponse vide, illisible ou incomplète, le
programme retourne un code 1 sans rapport d'analyse réussie. Une erreur de
sauvegarde est également signalée ; l'analyse peut alors rester visible dans
le Terminal.

L'analyse attendue distingue faits, interprétation incertaine, informations
manquantes et vérifications en lecture seule. Elle n'attribue pas encore de
priorité ni de classification structurée. Une génération réussie ne garantit pas
l'exactitude du contenu : relire les faits et vérifier que les inconnues restent
inconnues. Aucune action de remédiation n'est effectuée.

### Lancer les tests

```sh
python3 -m unittest discover -s tests -v
```

Les 25 tests vérifient les données, les filtres, les erreurs de fichiers, la
connexion IA simulée, la sélection d'une seule alerte et les rapports locaux.
Aucun modèle ni accès réseau n'est nécessaire pour ces tests. Un essai distinct
avec le vrai modèle permet de vérifier l'intégration et de commencer l'évaluation
de qualité ; il ne remplace pas une campagne sur plusieurs cas de référence.

| Fichier | Rôle |
|---|---|
| [main.py](main.py) | Charger, valider, filtrer et afficher les alertes. |
| [ia_locale.py](ia_locale.py) | Demande à Ollama, contrôle du résultat et sauvegarde de l'analyse. |
| [data/alertes_fictives.json](data/alertes_fictives.json) | Dix événements fictifs pour apprendre. |
| [COMPRENDRE_ETAPE_01.md](COMPRENDRE_ETAPE_01.md) | Explication du code et exercice de lecture. |
| [COMPRENDRE_ETAPE_02.md](COMPRENDRE_ETAPE_02.md) | Validation, filtres et explication des tests. |
| [tests/test_alertes.py](tests/test_alertes.py) | Tests automatisés de l'étape 2. |
| [COMPRENDRE_ETAPE_03.md](COMPRENDRE_ETAPE_03.md) | Comprendre l'appel au modèle et ses limites. |
| [tests/test_ia_locale.py](tests/test_ia_locale.py) | Tests IA simulés, sans connexion au modèle. |

La première vérification consiste à exécuter le programme sans filtre pour retrouver
les identifiants `AL-001` à `AL-010`, puis à essayer les commandes filtrées ci-dessus.

## Parcours

| Étape | Objectif |
|---|---|
| 1 | Lecture de dix alertes fictives : réalisée. |
| 2 | Validation, filtres et quinze tests : réalisés. |
| 3 | Analyse locale d'une alerte via Ollama : implémentée. |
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
