import json
import math
import statistics
from datetime import datetime
from pathlib import Path


MAX_MERESEK = 2000


def TV_ertekel_zajszint(ertek):
    if ertek <= 35:
        return "Csendes"
    if ertek <= 55:
        return "Mérsékelt"
    return "Zajos"


def ellenoriz_helyiseg(helyiseg):
    if not isinstance(helyiseg, str):
        raise ValueError("A helyiség neve szöveg legyen.")
    helyiseg = helyiseg.strip()
    if not 2 <= len(helyiseg) <= 40:
        raise ValueError("A helyiség neve 2–40 karakterből álljon.")
    if any(ord(betu) < 32 or ord(betu) == 127 for betu in helyiseg):
        raise ValueError("A helyiség neve nem tartalmazhat ilyen karaktert.")
    return helyiseg


def ellenoriz_zaj(ertek):
    if isinstance(ertek, bool):
        raise ValueError("A zajszint szám legyen.")
    try:
        if isinstance(ertek, str):
            ertek = ertek.strip().replace(",", ".")
        zaj = float(ertek)
    except (ValueError, TypeError, OverflowError) as hiba:
        raise ValueError("A zajszinthez számot adjon meg.") from hiba
    if not math.isfinite(zaj) or not 0 <= zaj <= 140:
        raise ValueError("A zajszint 0 és 140 dB közötti véges szám legyen.")
    return round(zaj, 1)


class TVMeresTar:
    def __init__(self):
        self.meresek = []

    def hozzaad(self, helyiseg, zaj, idopont=None):
        if len(self.meresek) >= MAX_MERESEK:
            raise ValueError("Elérte a 2000 méréses korlátot.")
        helyiseg = ellenoriz_helyiseg(helyiseg)
        zaj = ellenoriz_zaj(zaj)
        if idopont is None:
            idopont = datetime.now().isoformat(timespec="minutes")
        self._ellenoriz_idopont(idopont)
        kovetkezo = max((elem["id"] for elem in self.meresek), default=0) + 1
        meres = {
            "id": kovetkezo,
            "helyiseg": helyiseg,
            "zaj_db": zaj,
            "idopont": idopont,
        }
        self.meresek.append(meres)
        return meres.copy()

    def torol(self, azonosito):
        for index, meres in enumerate(self.meresek):
            if meres["id"] == azonosito:
                self.meresek.pop(index)
                return True
        return False

    def listaz(self, helyiseg=None):
        if helyiseg is None:
            eredmeny = self.meresek
        else:
            eredmeny = [
                meres for meres in self.meresek
                if meres["helyiseg"] == helyiseg
            ]
        return sorted(
            (meres.copy() for meres in eredmeny),
            key=lambda meres: (meres["idopont"], meres["id"]),
            reverse=True,
        )

    def helyisegek(self):
        return sorted({meres["helyiseg"] for meres in self.meresek})

    def statisztika(self, helyiseg=None):
        ertekek = [
            meres["zaj_db"] for meres in self.meresek
            if helyiseg is None or meres["helyiseg"] == helyiseg
        ]
        if not ertekek:
            return None
        return {
            "darab": len(ertekek),
            "atlag": round(statistics.mean(ertekek), 1),
            "median": round(statistics.median(ertekek), 1),
            "szoras": round(statistics.pstdev(ertekek), 1),
            "minimum": min(ertekek),
            "maximum": max(ertekek),
        }

    def osszehasonlitas(self):
        sorok = []
        for helyiseg in self.helyisegek():
            stat = self.statisztika(helyiseg)
            sorok.append((helyiseg, stat["atlag"], stat["darab"]))
        return sorted(sorok, key=lambda elem: (elem[1], elem[0]))

    def ment(self, fajlnev):
        cel = Path(fajlnev)
        cel.parent.mkdir(parents=True, exist_ok=True)
        adatok = {"verzio": 1, "meresek": self.listaz()}
        with cel.open("w", encoding="utf-8") as fajl:
            json.dump(adatok, fajl, ensure_ascii=False, indent=2)

    def betolt(self, fajlnev):
        with Path(fajlnev).open("r", encoding="utf-8") as fajl:
            adatok = json.load(fajl)
        if not isinstance(adatok, dict) or adatok.get("verzio") != 1:
            raise ValueError("Ismeretlen, vagy hibás JSON-adatformátum.")
        meresek = adatok.get("meresek")
        if not isinstance(meresek, list) or len(meresek) > MAX_MERESEK:
            raise ValueError("Hibás méréslista, vagy túl sok mérés.")
        ellenorzott = []
        azonositok = set()
        for elem in meresek:
            if not isinstance(elem, dict):
                raise ValueError("Érvénytelen mérési rekord.")
            azonosito = elem.get("id")
            if (type(azonosito) is not int or azonosito < 1
                    or azonosito in azonositok):
                raise ValueError("Érvénytelen, vagy ismétlődő mérésazonosító.")
            azonositok.add(azonosito)
            helyiseg = ellenoriz_helyiseg(elem.get("helyiseg"))
            ertek = elem.get("zaj_db")
            if isinstance(ertek, str):
                raise ValueError(
                "A JSON zajszintmezőjének számnak kell lennie.")
            zaj = ellenoriz_zaj(ertek)
            idopont = elem.get("idopont")
            self._ellenoriz_idopont(idopont)
            ellenorzott.append({
                "id": azonosito,
                "helyiseg": helyiseg,
                "zaj_db": zaj,
                "idopont": idopont,
            })
        self.meresek = ellenorzott

    @staticmethod
    def _ellenoriz_idopont(idopont):
        if not isinstance(idopont, str):
            raise ValueError("Az időpontnak szövegnek kell lennie.")
        try:
            datetime.fromisoformat(idopont)
        except ValueError as hiba:
            raise ValueError("Hibás ISO-dátum vagy időpont.") from hiba
