"""Validation des données et du comportement réel du programme en ligne de commande."""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from main import CHAMPS_REQUIS, charger_alertes, filtrer_alertes, valider_alertes

RACINE = Path(__file__).resolve().parent.parent


class TestAlertes(unittest.TestCase):
    def setUp(self):
        self.alertes = charger_alertes(RACINE / "data" / "alertes_fictives.json")

    def lancer(self, *arguments, cwd=None):
        return subprocess.run(
            [sys.executable, str(RACINE / "main.py"), *arguments],
            cwd=cwd, capture_output=True, text=True,
        )

    def test_jeu_exemple_valide(self):
        self.assertEqual(len(self.alertes), 10)
        self.assertEqual(len({a["id"] for a in self.alertes}), 10)

    def test_structure_invalide(self):
        for donnees in ({}, None, "texte", [42], [None]):
            with self.subTest(donnees=donnees):
                with self.assertRaises(ValueError):
                    valider_alertes(donnees)

    def test_champs_manquants(self):
        for champ in CHAMPS_REQUIS:
            with self.subTest(champ=champ):
                alerte = self.alertes[0].copy()
                del alerte[champ]
                with self.assertRaisesRegex(ValueError, champ):
                    valider_alertes([alerte])

    def test_valeurs_invalides(self):
        for champ in CHAMPS_REQUIS:
            for valeur in (None, "", "  ", 12, True, [], {}):
                with self.subTest(champ=champ, valeur=valeur):
                    alerte = dict(self.alertes[0], **{champ: valeur})
                    with self.assertRaisesRegex(ValueError, champ):
                        valider_alertes([alerte])

    def test_identifiants_dupliques(self):
        premiere = self.alertes[0].copy()
        seconde = dict(premiere, id="  al-001 ")
        with self.assertRaisesRegex(ValueError, "dupliqué"):
            valider_alertes([premiere, seconde])

    def test_liste_vide_acceptee(self):
        valider_alertes([])
        self.assertEqual(filtrer_alertes([], source="edr"), [])

    def test_filtre_source_insensible_a_la_casse(self):
        resultat = filtrer_alertes(self.alertes, source=" AUTHENTIFICATION ")
        self.assertEqual([a["id"] for a in resultat], ["AL-001", "AL-005", "AL-009"])

    def test_filtres_combines_et_sans_mutation(self):
        original = copy.deepcopy(self.alertes)
        resultat = filtrer_alertes(
            self.alertes, source="authentification", evenement="ECHECS_CONNEXION"
        )
        self.assertEqual([a["id"] for a in resultat], ["AL-001", "AL-009"])
        self.assertEqual(self.alertes, original)

    def test_aucun_filtre(self):
        self.assertEqual(filtrer_alertes(self.alertes), self.alertes)

    def test_commande_depuis_autre_dossier(self):
        with tempfile.TemporaryDirectory() as dossier:
            resultat = self.lancer(cwd=dossier)
        self.assertEqual(resultat.returncode, 0, resultat.stderr)
        self.assertIn("Alertes chargées : 10", resultat.stdout)
        self.assertEqual(resultat.stdout.count("Identifiant :"), 10)

    def test_commande_filtree(self):
        resultat = self.lancer("--source", "authentification", "--evenement", "echecs_connexion")
        self.assertEqual(resultat.returncode, 0, resultat.stderr)
        self.assertIn("Alertes affichées : 2", resultat.stdout)
        self.assertIn("AL-001", resultat.stdout)
        self.assertIn("AL-009", resultat.stdout)
        self.assertNotIn("AL-005", resultat.stdout)

    def test_commande_sans_correspondance(self):
        resultat = self.lancer("--source", "source-inexistante")
        self.assertEqual(resultat.returncode, 0, resultat.stderr)
        self.assertIn("Alertes affichées : 0", resultat.stdout)
        self.assertNotIn("Identifiant :", resultat.stdout)

    def test_filtre_vide_refuse(self):
        resultat = self.lancer("--source", "  ")
        self.assertEqual(resultat.returncode, 2)
        self.assertIn("texte non vide", resultat.stderr)

    def test_fichiers_invalides_sans_affichage_partiel(self):
        contenus = ["{", "[]", json.dumps([self.alertes[0], {"id": "AL-011"}])]
        with tempfile.TemporaryDirectory() as dossier:
            fichier = Path(dossier) / "exemple.json"
            for contenu in contenus:
                with self.subTest(contenu=contenu[:80]):
                    fichier.write_text(contenu, encoding="utf-8")
                    resultat = self.lancer("--fichier", str(fichier))
                    if contenu == "[]":
                        self.assertEqual(resultat.returncode, 0)
                        self.assertIn("Alertes chargées : 0", resultat.stdout)
                    else:
                        self.assertEqual(resultat.returncode, 1)
                        self.assertIn("Impossible de lire", resultat.stderr)
                        self.assertEqual(resultat.stdout, "")

    def test_fichier_absent(self):
        with tempfile.TemporaryDirectory() as dossier:
            resultat = self.lancer("--fichier", str(Path(dossier) / "absent.json"))
        self.assertEqual(resultat.returncode, 1)
        self.assertIn("Impossible de lire", resultat.stderr)


if __name__ == "__main__":
    unittest.main()
