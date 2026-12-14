"""Tests sans Ollama : contrôle des appels et des échecs d'analyse."""

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

import main
from ia_locale import ADRESSE_OLLAMA, ErreurIALocale, analyser_alerte, sauvegarder_analyse


class TestIALocale(unittest.TestCase):
    def setUp(self):
        self.alerte = {
            "id": "AL-TEST", "source": "authentification", "machine": "LAB-TEST",
            "evenement": "echecs_connexion", "description": "Trois échecs, suite inconnue.",
            "champ_non_transmis": "information-superflue",
        }

    def connexion_factice(self, contenu):
        connexion = MagicMock()
        connexion.open.return_value.__enter__.return_value.read.return_value = contenu
        return connexion

    def test_requete_locale_et_champs_transmis(self):
        connexion = self.connexion_factice(
            json.dumps({"response": "  Analyse de test. ", "done": True}).encode()
        )
        with patch("ia_locale.build_opener", return_value=connexion):
            resultat = analyser_alerte(self.alerte)
        self.assertEqual(resultat, "Analyse de test.")
        requete = connexion.open.call_args.args[0]
        self.assertEqual(requete.full_url, ADRESSE_OLLAMA)
        self.assertEqual(requete.get_method(), "POST")
        donnees = json.loads(requete.data)
        self.assertEqual(donnees["model"], "gemma3:4b")
        self.assertFalse(donnees["stream"])
        self.assertIn("AL-TEST", donnees["prompt"])
        self.assertNotIn("information-superflue", donnees["prompt"])
        self.assertIn("inconnues", donnees["system"])

    def test_modele_non_autorise_sans_connexion(self):
        with patch("ia_locale.build_opener") as connexion:
            with self.assertRaises(ErreurIALocale):
                analyser_alerte(self.alerte, modele="modele-cloud")
            connexion.assert_not_called()

    def test_reponses_inutilisables(self):
        contenus = [
            b"illisible", b"[]", b'{"error":"probleme"}',
            b'{"done":false,"response":"partiel"}',
            b'{"done":true,"done_reason":"length","response":"tronque"}',
            b'{"done":true,"response":"  "}', b'{"done":true,"response":42}',
            b"x" * 1_000_001,
        ]
        for contenu in contenus:
            with self.subTest(contenu=contenu[:70]):
                with patch("ia_locale.build_opener", return_value=self.connexion_factice(contenu)):
                    with self.assertRaises(ErreurIALocale):
                        analyser_alerte(self.alerte)

    def test_erreurs_de_connexion(self):
        cas = [
            (HTTPError(ADRESSE_OLLAMA, 404, "Absent", {}, None), "ollama pull"),
            (HTTPError(ADRESSE_OLLAMA, 500, "Erreur", {}, None), "HTTP 500"),
            (URLError("refus"), "inaccessible"),
            (TimeoutError(), "inaccessible"),
        ]
        for erreur, message in cas:
            with self.subTest(erreur=type(erreur).__name__):
                connexion = MagicMock()
                connexion.open.side_effect = erreur
                with patch("ia_locale.build_opener", return_value=connexion):
                    with self.assertRaisesRegex(ErreurIALocale, message):
                        analyser_alerte(self.alerte)

    def test_rapport_local_traçable_et_sans_ecrasement(self):
        with tempfile.TemporaryDirectory() as dossier:
            premier = sauvegarder_analyse(self.alerte, "Analyse fictive é", "gemma3:4b", Path(dossier))
            second = sauvegarder_analyse(self.alerte, "Autre analyse", "gemma3:4b", Path(dossier))
            texte = premier.read_text(encoding="utf-8")
            self.assertNotEqual(premier, second)
            self.assertTrue(second.exists())
        for attendu in ("AL-TEST", "gemma3:4b", "Analyse fictive é", "à vérifier", "Date :"):
            self.assertIn(attendu, texte)
        self.assertNotIn("information-superflue", texte)

    def test_sans_option_aucun_appel_ni_rapport(self):
        with (
            patch.object(sys, "argv", ["main.py"]),
            patch("main.analyser_alerte") as appel,
            patch("main.sauvegarder_analyse") as sauvegarde,
            redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(main.main(), 0)
            appel.assert_not_called()
            sauvegarde.assert_not_called()

    def test_selection_zero_ou_multiple_refusee_sans_appel(self):
        for options in ([], ["--id", "absent"], ["--source", "authentification"]):
            with self.subTest(options=options):
                with (
                    patch.object(sys, "argv", ["main.py", "--analyser-ia", *options]),
                    patch("main.analyser_alerte") as appel,
                    redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()),
                ):
                    self.assertEqual(main.main(), 2)
                    appel.assert_not_called()

    def test_identifiant_et_modele_transmis(self):
        with (
            patch.object(sys, "argv", ["main.py", "--id", " al-001 ", "--analyser-ia", "--modele", "gemma3:1b"]),
            patch("main.analyser_alerte", return_value="Analyse fictive") as appel,
            patch("main.sauvegarder_analyse", return_value=Path("rapport.txt")) as sauvegarde,
            redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(main.main(), 0)
            self.assertEqual(appel.call_args.args[0]["id"], "AL-001")
            self.assertEqual(appel.call_args.kwargs["modele"], "gemma3:1b")
            self.assertEqual(sauvegarde.call_args.args[1], "Analyse fictive")

    def test_echec_ia_sans_rapport(self):
        with (
            patch.object(sys, "argv", ["main.py", "--id", "AL-001", "--analyser-ia"]),
            patch("main.analyser_alerte", side_effect=ErreurIALocale("indisponible")),
            patch("main.sauvegarder_analyse") as sauvegarde,
            redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as erreurs,
        ):
            self.assertEqual(main.main(), 1)
            sauvegarde.assert_not_called()
            self.assertIn("indisponible", erreurs.getvalue())

    def test_echec_sauvegarde_signale(self):
        with (
            patch.object(sys, "argv", ["main.py", "--id", "AL-001", "--analyser-ia"]),
            patch("main.analyser_alerte", return_value="Analyse fictive"),
            patch("main.sauvegarder_analyse", side_effect=PermissionError("Refus")),
            redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as erreurs,
        ):
            self.assertEqual(main.main(), 1)
            self.assertIn("Impossible d'enregistrer", erreurs.getvalue())


if __name__ == "__main__":
    unittest.main()
