import json
import tempfile
import unittest
from pathlib import Path

from TV_zajnaplo import (
    MAX_MERESEK,
    TVMeresTar,
    TV_ertekel_zajszint,
    ellenoriz_helyiseg,
    ellenoriz_zaj,
)


class MeresTarTesztek(unittest.TestCase):
    def setUp(self):
        self.tar = TVMeresTar()

    def test_sajat_tv_fuggveny(self):
        self.assertEqual(TV_ertekel_zajszint(20), "Csendes")
        self.assertEqual(TV_ertekel_zajszint(35), "Csendes")
        self.assertEqual(TV_ertekel_zajszint(35.1), "Mérsékelt")
        self.assertEqual(TV_ertekel_zajszint(55), "Mérsékelt")
        self.assertEqual(TV_ertekel_zajszint(55.1), "Zajos")

    def test_zajszint_ellenorzes(self):
        self.assertEqual(ellenoriz_zaj(" 42,56 "), 42.6)
        self.assertEqual(ellenoriz_zaj(0), 0)
        self.assertEqual(ellenoriz_zaj(140), 140)
        for hibas in ["", "abc", "12 decibel", -0.1, 140.1,
                      "NaN", float("inf"), "-inf", None, True]:
            with self.subTest(hibas=hibas):
                with self.assertRaises(ValueError):
                    ellenoriz_zaj(hibas)

    def test_helyiseg_ellenorzes(self):
        self.assertEqual(ellenoriz_helyiseg(" Könyvtár "), "Könyvtár")
        for hibas in ["", "a", "a" * 41, "Tanterem\nMásik", None]:
            with self.subTest(hibas=hibas):
                with self.assertRaises(ValueError):
                    ellenoriz_helyiseg(hibas)

    def test_hozzaadas_es_torles(self):
        elso = self.tar.hozzaad("Könyvtár", "31,5", "2026-11-25T13:05")
        masodik = self.tar.hozzaad("Kávézó", 62, "2026-11-25T14:00")
        self.assertEqual((elso["id"], masodik["id"]), (1, 2))
        self.assertEqual(self.tar.listaz()[0]["id"], 2)
        self.assertTrue(self.tar.torol(1))
        self.assertFalse(self.tar.torol(999))
        self.assertEqual(len(self.tar.listaz()), 1)
        self.assertEqual(self.tar.hozzaad("Hálószoba", 29)["id"], 3)

    def test_statisztika_harom_uj_fuggvennyel(self):
        self.tar.hozzaad("Könyvtár", 20)
        self.tar.hozzaad("Könyvtár", 30)
        self.tar.hozzaad("Könyvtár", 40)
        self.tar.hozzaad("Kávézó", 70)
        stat = self.tar.statisztika("Könyvtár")
        self.assertEqual(stat["darab"], 3)
        self.assertEqual(stat["atlag"], 30)
        self.assertEqual(stat["median"], 30)
        self.assertEqual(stat["szoras"], 8.2)
        self.assertEqual(stat["minimum"], 20)
        self.assertEqual(stat["maximum"], 40)
        self.assertEqual(self.tar.statisztika("Hálószoba"), None)
        self.assertEqual(self.tar.osszehasonlitas()[0][0], "Könyvtár")
        self.assertEqual(self.tar.statisztika()["darab"], 4)

    def test_egyetlen_adat_szoras_nulla(self):
        self.tar.hozzaad("Könyvtár", 42)
        self.assertEqual(self.tar.statisztika()["szoras"], 0)

    def test_json_korbejaras_unicode(self):
        self.tar.hozzaad("Hálószoba", "36,2", "2026-11-21T09:00")
        self.tar.hozzaad("Könyvtár", 32, "2026-11-22T09:00")
        with tempfile.TemporaryDirectory() as konyvtar:
            fajl = Path(konyvtar) / "almappa" / "meres.json"
            self.tar.ment(fajl)
            with fajl.open(encoding="utf-8") as forras:
                adatok = json.load(forras)
            self.assertEqual(adatok["verzio"], 1)
            self.assertEqual(len(adatok["meresek"]), 2)
            self.assertIn("Hálószoba", fajl.read_text(encoding="utf-8"))
            masik = TVMeresTar()
            masik.betolt(fajl)
            self.assertEqual(masik.listaz(), self.tar.listaz())

    def test_hibas_json_nem_irja_felul_memoriat(self):
        self.tar.hozzaad("Könyvtár", 31)
        eredeti = self.tar.listaz()
        hibak = [
            {"verzio": 2, "meresek": []},
            {"verzio": 1, "meresek": "nem lista"},
            {"verzio": 1, "meresek": [{"id": 1, "helyiseg": "A",
                                       "zaj_db": 20,
                                       "idopont": "2026-01-01"}]},
            {"verzio": 1, "meresek": [{"id": 1, "helyiseg": "Könyvtár",
                                       "zaj_db": "20",
                                       "idopont": "2026-01-01"}]},
            {"verzio": 1, "meresek": [{"id": 1, "helyiseg": "Könyvtár",
                                       "zaj_db": 20, "idopont": "rossz"}]},
            {"verzio": 1, "meresek": [
                {"id": 2, "helyiseg": "Könyvtár", "zaj_db": 30,
                 "idopont": "2026-11-21T12:30"},
                {"id": 2, "helyiseg": "Kávézó", "zaj_db": 60,
                 "idopont": "2026-11-22T12:30"},
            ]},
        ]
        with tempfile.TemporaryDirectory() as konyvtar:
            fajl = Path(konyvtar) / "hibas.json"
            for hibas in hibak:
                with self.subTest(hibas=hibas):
                    fajl.write_text(json.dumps(hibas), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        self.tar.betolt(fajl)
                    self.assertEqual(self.tar.listaz(), eredeti)
            fajl.write_text("{ hibas JSON", encoding="utf-8")
            with self.assertRaises(json.JSONDecodeError):
                self.tar.betolt(fajl)
            self.assertEqual(self.tar.listaz(), eredeti)

    def test_mintaadatok_beolvasasa(self):
        fajl = Path(__file__).resolve().parents[1] / "mintaadatok.json"
        self.tar.betolt(fajl)
        self.assertEqual(len(self.tar.listaz()), 16)
        self.assertEqual(len(self.tar.helyisegek()), 5)
        self.assertEqual(self.tar.osszehasonlitas()[0][0], "Hálószoba")

    def test_korlat(self):
        self.tar.meresek = [
            {"id": i, "helyiseg": "Könyvtár", "zaj_db": 20,
             "idopont": "2026-11-20T10:00"}
            for i in range(1, MAX_MERESEK + 1)
        ]
        with self.assertRaisesRegex(ValueError, "2000"):
            self.tar.hozzaad("Könyvtár", 20)


if __name__ == "__main__":
    unittest.main()
