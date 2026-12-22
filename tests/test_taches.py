import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import taches as tc


class TestLogique(unittest.TestCase):
    def setUp(self):
        self.l = []
        tc.ajouter(self.l, "Réviser les maths", "haute", "2026-12-30")
        tc.ajouter(self.l, "Faire les courses", "basse")
        tc.ajouter(self.l, "Rendre le TP GitHub", "normale", "2026-12-24")

    def test_ajout_et_ids(self):
        self.assertEqual([t["id"] for t in self.l], [1, 2, 3])
        self.assertFalse(self.l[0]["faite"])

    def test_ajout_invalide(self):
        with self.assertRaises(ValueError):
            tc.ajouter(self.l, "   ")
        with self.assertRaises(ValueError):
            tc.ajouter(self.l, "x", "urgente")
        with self.assertRaises(ValueError):
            tc.ajouter(self.l, "x", echeance="30/12/2026")

    def test_terminer_supprimer(self):
        tc.terminer(self.l, 2)
        self.assertTrue(tc.trouver(self.l, 2)["faite"])
        tc.supprimer(self.l, 1)
        self.assertEqual([t["id"] for t in self.l], [2, 3])
        self.assertEqual(tc.prochain_id(self.l), 4)
        with self.assertRaises(KeyError):
            tc.terminer(self.l, 99)

    def test_tri(self):
        tc.terminer(self.l, 1)
        self.assertEqual([t["id"] for t in tc.trier(self.l)], [3, 2, 1])

    def test_chercher(self):
        self.assertEqual([t["id"] for t in tc.chercher(self.l, "TP")], [3])

    def test_stats(self):
        tc.terminer(self.l, 2)
        s = tc.stats(self.l, aujourd_hui="2026-12-25")
        self.assertEqual(s, {"total": 3, "faites": 1, "restantes": 2, "en_retard": 1})


class TestFichier(unittest.TestCase):
    def test_sauvegarde_et_cli(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "t.json")
            self.assertEqual(tc.charger(f), [])
            self.assertEqual(tc.main(["--fichier", f, "ajouter", "Tester", "--priorite", "haute"]), 0)
            self.assertEqual(tc.main(["--fichier", f, "terminer", "1"]), 0)
            self.assertTrue(tc.charger(f)[0]["faite"])
            self.assertEqual(tc.main(["--fichier", f, "supprimer", "5"]), 1)


if __name__ == "__main__":
    unittest.main()
