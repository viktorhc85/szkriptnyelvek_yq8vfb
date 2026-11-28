import runpy
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from felulet import TVZajnaplo


class GrafikusFeluletTesztek(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.proba_root = tk.Tk()
            cls.proba_root.withdraw()
            cls.proba_root.destroy()
        except tk.TclError as hiba:
            raise unittest.SkipTest(f"Nincs elérhető grafikus kijelző: {hiba}")

    def setUp(self):
        self.root = tk.Tk()
        self.app = TVZajnaplo(self.root)
        self.root.update()

    def tearDown(self):
        if self.root.winfo_exists():
            self.root.destroy()

    def test_alapablak_es_app(self):
        self.assertIn("CsendRadar", self.root.title())
        self.assertEqual(self.app.root, self.root)
        self.assertEqual(len(self.app.tabla.get_children()), 0)
        self.assertEqual(self.app.stat_ertekek[0].cget("text"), "—")

    def test_rogzit_gomb_es_hibas_input(self):
        self.app.hely_val.set("Könyvtár")
        self.app.zaj_val.set("31,5")
        self.app.rogzit_gomb.invoke()
        self.assertEqual(len(self.app.tar.listaz()), 1)
        self.assertEqual(len(self.app.tabla.get_children()), 1)
        self.assertTrue(self.app.mentetlen)
        self.assertEqual(self.app.stat_ertekek[0].cget("text"), "31.5")
        self.app.zaj_val.set("rossz")
        with patch("felulet.messagebox.showerror") as hiba:
            self.app.rogzit_gomb.invoke()
        hiba.assert_called_once()
        self.assertEqual(len(self.app.tar.listaz()), 1)

    def test_filter_es_grafikon_kattintas(self):
        self.app.tar.betolt(Path(__file__).resolve().parents[1]
                            / "mintaadatok.json")
        self.app.frissit()
        self.root.update()
        self.assertEqual(len(self.app.tabla.get_children()), 16)
        self.assertTrue(self.app.grafikon_savok)
        x0, x1, y0, y1, helyiseg = self.app.grafikon_savok[0]
        self.app.grafikon_kattintas(SimpleNamespace(
            x=(x0 + x1) // 2, y=(y0 + y1) // 2))
        self.assertEqual(self.app.szuro_val.get(), helyiseg)
        self.assertEqual(len(self.app.tabla.get_children()), 3)
        self.app.szuro_val.set("Összes helyiség")
        self.app.szuro.event_generate("<<ComboboxSelected>>")
        self.assertEqual(len(self.app.tabla.get_children()), 16)

    def test_torles_es_mentes_es_betoltes(self):
        self.app.tar.hozzaad("Könyvtár", 33)
        self.app.frissit()
        elso = self.app.tabla.get_children()[0]
        self.app.tabla.selection_set(elso)
        with patch("felulet.messagebox.askyesno", return_value=True):
            self.app.torol_gomb.invoke()
        self.assertEqual(len(self.app.tar.listaz()), 0)
        self.app.tar.hozzaad("Tanterem", 58)
        self.app.mentetlen = True
        with tempfile.TemporaryDirectory() as konyvtar:
            cel = str(Path(konyvtar) / "mentes.json")
            with patch(
                    "felulet.filedialog.asksaveasfilename", return_value=cel):
                self.app.ment_gomb.invoke()
            self.assertTrue(Path(cel).is_file())
            self.assertFalse(self.app.mentetlen)
            self.app.tar.torol(2)
            with patch("felulet.filedialog.askopenfilename", return_value=cel):
                self.app.megnyit_gomb.invoke()
            self.assertEqual(len(self.app.tar.listaz()), 1)

    def test_minta_betoltes_gomb(self):
        self.app.minta_gomb.invoke()
        self.assertEqual(len(self.app.tar.listaz()), 16)
        self.assertTrue(self.app.mentetlen)
        self.assertEqual(len(self.app.tabla.get_children()), 16)

    def test_main_py_valos_app_peldany(self):
        projekt = Path(__file__).resolve().parents[1] / "main.py"
        with patch.object(tk.Tk, "mainloop", return_value=None):
            nevter = runpy.run_path(str(projekt), run_name="__main__")
        extra_root = nevter["root"]
        try:
            self.assertIsInstance(nevter["app"], TVZajnaplo)
            self.assertIs(nevter["app"].root, extra_root)
        finally:
            extra_root.destroy()

    def test_mentetlen_bezaras_megszakitasa(self):
        self.app.tar.hozzaad("Könyvtár", 32)
        self.app.mentetlen = True
        with patch("felulet.messagebox.askyesnocancel", return_value=None):
            self.app.bezaras()
        self.assertTrue(self.root.winfo_exists())


if __name__ == "__main__":
    unittest.main()
