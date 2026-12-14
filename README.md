# Security Alert Triage AI

Projet d'apprentissage Python et IA : lire des alertes de sécurité fictives,
puis développer progressivement une aide à leur analyse avec un modèle local.

Les données d'exemple sont entièrement fictives. Le programme n'accède à aucun
outil de sécurité réel et n'effectue aucune action de remédiation.

## Étape actuelle : lecture des alertes

Prérequis : Python 3. Aucun paquet supplémentaire, modèle IA ou accès réseau
n'est nécessaire pour exécuter cette étape.

Depuis le dossier du projet :

```sh
python3 main.py
```

Le programme lit `data/alertes_fictives.json`, affiche les dix alertes et précise
qu'aucune analyse IA n'a eu lieu. Il ne classe pas encore les événements et ne
conclut pas qu'une machine est infectée ou saine. Aucun fichier n'est créé.

| Fichier | Rôle |
|---|---|
| [main.py](main.py) | Charger et afficher les alertes. |
| [data/alertes_fictives.json](data/alertes_fictives.json) | Dix événements fictifs pour apprendre. |
| [COMPRENDRE_ETAPE_01.md](COMPRENDRE_ETAPE_01.md) | Explication du code et exercice de lecture. |

Une erreur de lecture ou de format JSON est affichée avec un code de sortie 1.
Les contrôles détaillés des champs et les tests automatisés seront ajoutés à
l'étape 2. La première vérification consiste à exécuter le programme et à retrouver
les identifiants `AL-001` à `AL-010` dans la sortie.

## Parcours

| Étape | Objectif |
|---|---|
| 1 | Lire et afficher dix alertes fictives au format JSON. |
| 2 | Valider les données, filtrer les alertes et écrire les tests nécessaires. |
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
