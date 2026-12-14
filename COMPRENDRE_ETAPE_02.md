# Étape 2 — Valider et filtrer les alertes

Le trajet des données est désormais :

`Fichier JSON → lecture → validation complète → filtres → affichage`

Nous apprenons ici des bases Python utiles à une application IA : vérifier ce
qu'elle reçoit et sélectionner les données pertinentes avant de les analyser.

## 1. Vérifier les cinq champs

```python
CHAMPS_REQUIS = ("id", "source", "machine", "evenement", "description")
```

Ce tuple rassemble les noms des champs obligatoires. Un tuple est une collection
ordonnée qui ne peut pas être modifiée après sa création.

```python
for numero, alerte in enumerate(alertes, start=1):
```

`for` parcourt les alertes. `enumerate` fournit aussi un numéro, en commençant par
1, pour identifier l'alerte incorrecte dans un message d'erreur.

```python
valeur = alerte.get(champ)
if not isinstance(valeur, str) or not valeur.strip():
```

- `get` lit le champ, ou renvoie `None` s'il manque.
- `isinstance(valeur, str)` vérifie que la valeur est du texte.
- `strip()` retire les espaces aux extrémités ; une chaîne composée uniquement
  d'espaces devient vide.
- `or` suffit à déclencher l'erreur si une des deux conditions est vraie.
  Python n'essaie pas `strip()` si la première condition a déjà détecté un type
  incorrect : cela évite d'appeler cette méthode sur un nombre, par exemple.

`raise ValueError(...)` signale l'erreur. `main` l'intercepte et affiche un message.
La validation ne corrige pas automatiquement les données : elle refuse les
données incorrectes pour éviter un résultat partiel trompeur.

## 2. Repérer les doublons

```python
identifiants = set()
```

Un ensemble, ou `set`, permet de mémoriser des identifiants sans doublon.

```python
identifiant = alerte["id"].strip().casefold()
```

Cette instruction prépare une valeur de comparaison. `casefold()` facilite une
comparaison sans distinction de majuscules et de minuscules. Ainsi, `AL-001` et
` al-001 ` correspondent au même identifiant. La valeur originale n'est pas modifiée.

```python
if identifiant in identifiants:
    raise ValueError(...)
identifiants.add(identifiant)
```

`in` vérifie si l'identifiant a déjà été vu. S'il est nouveau, `add` le mémorise.

## 3. Sélectionner les alertes

```python
resultat = []
for alerte in alertes:
```

La fonction construit une nouvelle liste en parcourant les données validées.
Pour chaque filtre demandé, elle compare la valeur de l'alerte à la valeur du
filtre après `strip()` et `casefold()`.

```python
continue
```

Si un filtre ne correspond pas, `continue` passe directement à l'alerte suivante.
Cette alerte ne sera pas ajoutée au résultat.

```python
resultat.append(alerte)
```

Une alerte qui a passé les filtres est ajoutée à la nouvelle liste. La fonction
ne supprime rien dans la liste d'origine et ne modifie pas les descriptions.
Deux filtres combinés forment une condition « ET ».

## 4. Ajouter les options du Terminal

```python
options = argparse.ArgumentParser(...)
options.add_argument("--source", type=texte_filtre, ...)
arguments = options.parse_args()
```

Ces extraits sont abrégés pour la lecture ; le code complet est dans `main.py`.
`argparse` est inclus avec Python. Il lit les options du Terminal, construit
l'aide `--help` et refuse une option incorrecte. Ici, `texte_filtre` empêche un
filtre vide ou constitué uniquement d'espaces.

`arguments.source` contient la valeur saisie après `--source`, ou `None` si
l'option n'a pas été fournie. `None` signifie ici « aucun filtre demandé ».

## 5. Comprendre les tests

```sh
python3 -m unittest discover -s tests -v
```

- `-m unittest` lance l'outil de test fourni avec Python.
- `discover` recherche les fichiers de tests.
- `-s tests` indique le dossier à parcourir.
- `-v` affiche chaque nom de test et son résultat.

Les tests vérifient notamment que :

- Les champs absents, vides ou de mauvais type sont refusés.
- Les identifiants dupliqués sont détectés.
- Les filtres combinés gardent uniquement les bonnes alertes.
- Une sélection sans résultat est acceptée.
- Un fichier invalide échoue avant tout affichage d'alerte.
- Le fichier par défaut est retrouvé même depuis un autre dossier du Terminal.

`assertEqual` compare le résultat obtenu au résultat attendu. `assertRaises`
vérifie qu'une entrée incorrecte produit bien une erreur. `subprocess.run` teste
le programme complet en lançant un autre processus Python. Les fichiers d'essai
sont créés dans des dossiers temporaires, sans changer les données d'exemple.

## Votre exercice

```sh
python3 main.py --source authentification
python3 main.py --source authentification --evenement echecs_connexion
python3 main.py --source source-inexistante
```

Résultats attendus : trois alertes, puis deux, puis zéro. Dans chaque cas, les
dix alertes d'origine restent dans le fichier. Pourquoi faut-il valider les
données avant de les transmettre à un modèle IA ?
