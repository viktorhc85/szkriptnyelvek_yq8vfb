import ast
import tokenize
import unittest
from pathlib import Path


PROJEKT = Path(__file__).resolve().parents[1]


class KotelezoEloirasTesztek(unittest.TestCase):
    def test_pythonszovegek_kommentmentesek(self):
        for fajl in PROJEKT.rglob("*.py"):
            with self.subTest(fajl=str(fajl.relative_to(PROJEKT))):
                with tokenize.open(fajl) as forras:
                    tokenek = tokenize.generate_tokens(forras.readline)
                    kommentek = [
                        token for token in tokenek
                        if token.type == tokenize.COMMENT
                    ]
                self.assertEqual(kommentek, [])

    def test_main_py_root_app_valtozok(self):
        kod = ast.parse((PROJEKT / "main.py").read_text(encoding="utf-8"))
        nevek = {
            cel.id
            for elem in ast.walk(kod)
            if isinstance(elem, ast.Assign)
            for cel in elem.targets
            if isinstance(cel, ast.Name)
        }
        self.assertIn("root", nevek)
        self.assertIn("app", nevek)

    def test_tv_nevek_es_statisztika(self):
        kod = ast.parse((PROJEKT / "TV_zajnaplo.py").read_text(
            encoding="utf-8"))
        fv_nevek = {
            elem.name for elem in ast.walk(kod)
            if isinstance(elem, ast.FunctionDef)
        }
        osztalyok = {
            elem.name for elem in ast.walk(kod)
            if isinstance(elem, ast.ClassDef)
        }
        hivasok = {
            ast.unparse(elem.func)
            for elem in ast.walk(kod)
            if isinstance(elem, ast.Call)
        }
        self.assertIn("TV_ertekel_zajszint", fv_nevek)
        self.assertIn("TVMeresTar", osztalyok)
        for fv in ["statistics.mean", "statistics.median",
                   "statistics.pstdev"]:
            self.assertIn(fv, hivasok)


if __name__ == "__main__":
    unittest.main()
