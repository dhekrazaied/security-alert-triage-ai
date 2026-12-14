# Security Alert Triage AI

Projet d'apprentissage Python et IA : lire des alertes de sécurité fictives,
puis développer progressivement une aide à leur analyse avec un modèle local.

Les données d'exemple sont entièrement fictives. Le programme n'accède à aucun
outil de sécurité réel et n'effectue aucune action de remédiation.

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
