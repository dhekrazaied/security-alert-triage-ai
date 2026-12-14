# Étape 3 — Demander une analyse à un modèle local

## Le trajet des données

`JSON → validation → filtres → une alerte → Ollama → texte → rapport local`

Ollama exécute le modèle sur le Mac. Python prépare la demande, vérifie le format
de la réponse et enregistre le résultat. Le modèle ne reçoit aucun outil pour agir
sur une machine ou modifier des réglages.

## 1. Sélectionner une seule alerte

```sh
python3 main.py --id AL-001 --analyser-ia
```

`--id` sélectionne l'alerte. `--analyser-ia` déclenche l'appel : lire ou filtrer
des alertes n'appelle jamais l'IA par défaut. La fonction `filtrer_alertes`
compare désormais aussi l'identifiant, toujours sans distinction de casse.

```python
if len(selection) != 1:
```

`len` compte les alertes retenues. `!=` signifie « différent de ». Si la sélection
ne contient pas exactement une alerte, le programme explique comment la préciser
et n'appelle pas le modèle. Cela permet d'apprendre sur un cas à la fois.

```python
alerte = selection[0]
```

Les indices des listes Python commencent à zéro. Cette instruction récupère
l'unique alerte après vérification du nombre d'éléments.

## 2. Comprendre les consignes et les données

Dans `ia_locale.py`, `CONSIGNES` contient le rôle et les limites de la réponse.
Le champ `system` transmet ces consignes à Ollama. Le champ `prompt` transmet
la demande et les cinq champs sélectionnés de l'alerte sous forme JSON.

```python
observations = {champ: alerte[champ] for champ in CHAMPS_TRANSMIS}
```

C'est une compréhension de dictionnaire : pour chaque nom autorisé, elle ajoute
le nom et la valeur correspondante dans un nouveau dictionnaire. Les champs
supplémentaires éventuels ne sont pas transmis ni inclus dans le rapport.

```python
"model": modele,
"stream": False,
"keep_alive": 0,
```

- `model` choisit `gemma3:4b` ou `gemma3:1b`, préalablement installé.
- `stream: False` demande une réponse en une fois.
- `keep_alive: 0` demande de libérer la mémoire du modèle après sa réponse.

Les options de génération fixent une température faible, un contexte de 4096
tokens et une génération limitée à 768 tokens. Ces limites ne garantissent pas
la justesse de l'analyse.

## 3. Envoyer une requête HTTP sur le Mac

```python
data=json.dumps(donnees).encode("utf-8")
```

`json.dumps` transforme le dictionnaire en texte JSON. `encode` le transforme en
octets UTF-8 pour l'envoi. L'adresse `127.0.0.1` désigne le Mac lui-même ; `11434`
est le port du service Ollama et `/api/generate` son chemin de génération.

`Request` construit la demande `POST`. `build_opener` crée un client qui ignore
les proxys et refuse les redirections. `connexion.open` envoie réellement la
demande et attend la réponse, avec un délai d'attente de 180 secondes.

## 4. Vérifier la réponse

`json.loads` lit l'enveloppe technique retournée par Ollama. Le champ `response`
contient encore du texte libre : une analyse métier structurée sera ajoutée à
l'étape 4. Le programme vérifie notamment :

- Que l'enveloppe est un JSON exploitable et ne dépasse pas la limite de taille.
- Que la génération est terminée et n'est pas coupée par sa limite de longueur.
- Que l'analyse est un texte non vide.

Ces vérifications contrôlent le résultat technique. Elles ne prouvent pas que
les affirmations du modèle sont correctes.

## 5. Conserver les observations et l'analyse

`sauvegarder_analyse` crée un fichier daté dans `reports`, avec le modèle utilisé,
les cinq champs de l'alerte et l'analyse générée. Le mode d'ouverture `"x"`
crée un nouveau fichier et refuse d'écraser un fichier existant. UTF-8 conserve
les accents. Le fichier contient la mention « à vérifier par un analyste ».

En cas d'erreur IA, aucun rapport d'analyse réussie n'est enregistré. Les erreurs
d'écriture sont aussi signalées explicitement. Les rapports restent exclus de Git.

## 6. Pourquoi lire la réponse du vrai modèle ?

Sur `AL-001`, « aucune information sur une connexion réussie » signifie que nous
ne savons pas si une connexion a réussi. Dire « aucune connexion réussie
enregistrée » change le sens et affirme quelque chose que les données ne prouvent pas.

La consigne demande donc de citer la description dans les faits et de conserver
les inconnues. Elle interdit aussi de qualifier un nombre d'inhabituel sans seuil
fourni. Ce sont des consignes, pas des garanties : chaque réponse doit être relue.

## Votre essai

```sh
python3 main.py --id AL-001 --analyser-ia
open reports
```

Comparer le rapport à la description initiale. Les douze échecs et les cinq minutes
sont-ils correctement repris ? L'absence d'information sur une connexion réussie
est-elle conservée ? La réponse propose-t-elle uniquement des vérifications ?

Pour lancer les 25 tests sans solliciter le modèle :

```sh
python3 -m unittest discover -s tests -v
```

Les tests IA simulent une réponse correcte, une erreur réseau, une réponse vide,
un JSON invalide, une génération tronquée et un échec de sauvegarde. Ils vérifient
aussi qu'une sélection vide ou multiple n'appelle pas le modèle. Ils ne constituent
pas une évaluation sémantique des réponses du vrai modèle.
