import json
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from TV_zajnaplo import TVMeresTar, TV_ertekel_zajszint


HATTER = "#f3f6fb"
FEHER = "#f3f3f3"
SOTET = "#172b4d"
KEK = "#2864b4"
HALVANY = "#e8f0fc"
SZURKE = "#62758c"
ZOLD = "#16856b"
NARANCS = "#d88736"
PIROS = "#c65359"


class TVZajnaplo:
    def __init__(self, root):
        self.root = root
        self.tar = TVMeresTar()
        self.fajlnev = None
        self.mentetlen = False
        self.grafikon_savok = []
        self.hely_val = tk.StringVar(value="Könyvtár")
        self.zaj_val = tk.StringVar(value="42,5")
        self.szuro_val = tk.StringVar(value="Összes helyiség")
        self.status_val = tk.StringVar(
            value="Készen áll. Adjon meg egy mérést!")
        self._beallitasok()
        self._fejlec()
        self._tartalom()
        self._lablec()
        self.frissit()
        self.root.protocol("WM_DELETE_WINDOW", self.bezaras)

    def _beallitasok(self):
        self.root.title("CsendRadar – zajszintnapló | TV")
        self.root.geometry("1120x750")
        self.root.minsize(890, 650)
        self.root.configure(bg=HATTER)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TFrame", background=FEHER)
        style.configure("TLabel", background=FEHER, foreground=SOTET,
                        font=("Segoe UI", 10))
        style.configure("TEntry", padding=7)
        style.configure("TCombobox", padding=6)
        style.configure("TButton", padding=(13, 9),
                        font=("Segoe UI", 10))
        style.configure("Primary.TButton", background=KEK,
                        foreground=FEHER, padding=(12, 11),
                        font=("Segoe UI", 10, "bold"))
        style.map("Primary.TButton", background=[("active", "#1c4d91")])
        style.configure("Treeview", rowheight=29,
                        font=("Segoe UI", 10), background=FEHER,
                        fieldbackground=FEHER)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background=HALVANY, foreground=SOTET)
        style.map("Treeview", background=[("selected", KEK)],
                  foreground=[("selected", FEHER)])

    def _fejlec(self):
        fejlec = tk.Frame(self.root, bg=SOTET, pady=17, padx=27)
        fejlec.grid(row=0, column=0, sticky="ew")
        tk.Label(fejlec, text="CSENDRADAR", bg=SOTET, fg=FEHER,
                 font=("Segoe UI", 23, "bold")).pack(side="left")
        tk.Label(fejlec, text="Helyiségek zajszintnaplója",
                 bg=SOTET, fg="#b8cce8", padx=24,
                 font=("Segoe UI", 11)).pack(side="left", pady=9)
        tk.Label(fejlec, text="PYTHON • TV", bg="#29466d", fg=FEHER,
                 padx=12, pady=7, font=("Segoe UI", 9, "bold")
                 ).pack(side="right")

    def _tartalom(self):
        main = tk.Frame(self.root, bg=HATTER, padx=18, pady=16)
        main.grid(row=1, column=0, sticky="nsew")
        main.columnconfigure(1, weight=1)
        main.rowconfigure(0, weight=1)

        bal = tk.Frame(main, bg=FEHER, padx=20, pady=16,
                       highlightbackground="#dbe4ef", highlightthickness=1)
        bal.grid(row=0, column=0, sticky="nsw", padx=(0, 15))
        bal.configure(width=267)
        bal.grid_propagate(False)
        bal.columnconfigure(0, weight=1)

        tk.Label(bal, text="Új mérés", bg=FEHER, fg=SOTET,
                 font=("Segoe UI", 16, "bold")).grid(
                     row=0, column=0, sticky="w", pady=(0, 5))
        tk.Label(
            bal, text="Külső eszközzel mért vagy\nbecsült érték rögzítése.",
                 bg=FEHER, fg=SZURKE, justify="left",
                 font=("Segoe UI", 10)).grid(
                     row=1, column=0, sticky="w", pady=(0, 23))
        ttk.Label(bal, text="Helyiség neve").grid(
            row=2, column=0, sticky="w", pady=(0, 7))
        self.hely_mezo = ttk.Combobox(
            bal, textvariable=self.hely_val,
            values=["Könyvtár", "Dolgozószoba", "Hálószoba",
                    "Tanterem", "Kávézó"], width=24,
        )
        self.hely_mezo.grid(row=3, column=0, sticky="ew", pady=(0, 19))
        ttk.Label(bal, text="Zajszint (dB)").grid(
            row=4, column=0, sticky="w", pady=(0, 7))
        self.zaj_mezo = ttk.Entry(bal, textvariable=self.zaj_val)
        self.zaj_mezo.grid(row=5, column=0, sticky="ew", pady=(0, 7))
        tk.Label(bal, text="0–140 dB, pl. 42,5", bg=FEHER,
                 fg=SZURKE, font=("Segoe UI", 9)).grid(
                     row=6, column=0, sticky="w", pady=(0, 17))
        self.rogzit_gomb = ttk.Button(
            bal, text="+  Mérés rögzítése", style="Primary.TButton",
            command=self.rogzit,
        )
        self.rogzit_gomb.grid(row=7, column=0, sticky="ew", pady=(0, 17))
        self.zaj_mezo.bind("<Return>", lambda esemeny: self.rogzit())

        elvalaszto = tk.Frame(bal, height=1, bg="#dbe4ef")
        elvalaszto.grid(row=8, column=0, sticky="ew", pady=(5, 23))
        tk.Label(bal, text="Adatfájlok", bg=FEHER, fg=SOTET,
                 font=("Segoe UI", 13, "bold")).grid(
                     row=9, column=0, sticky="w", pady=(0, 14))
        self.minta_gomb = ttk.Button(
            bal, text="Mintaadatok betöltése", command=self.minta_betolt)
        self.minta_gomb.grid(row=10, column=0, sticky="ew", pady=(0, 9))
        self.megnyit_gomb = ttk.Button(
            bal, text="JSON megnyitása…", command=self.megnyit)
        self.megnyit_gomb.grid(row=11, column=0, sticky="ew", pady=(0, 9))
        self.ment_gomb = ttk.Button(
            bal, text="JSON mentése…", command=self.ment)
        self.ment_gomb.grid(row=12, column=0, sticky="ew")
        bal.rowconfigure(13, weight=1)

        jobb = tk.Frame(main, bg=HATTER)
        jobb.grid(row=0, column=1, sticky="nsew")
        jobb.columnconfigure(0, weight=1)
        jobb.rowconfigure(1, weight=3)
        jobb.rowconfigure(2, weight=2)
        self._statisztika_panel(jobb)
        self._grafikon_panel(jobb)
        self._meresek_panel(jobb)

    def _statisztika_panel(self, szulo):
        kartya = tk.Frame(szulo, bg=HATTER)
        kartya.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        for index in range(3):
            kartya.columnconfigure(index, weight=1, uniform="statisztika")
        self.stat_ertekek = []
        for index, (cim, jel) in enumerate([
            ("ÁTLAG", "dB"), ("MEDIÁN", "dB"), ("SZÓRÁS", "dB")
        ]):
            keret = tk.Frame(kartya, bg=FEHER, padx=18, pady=13,
                             highlightbackground="#dbe4ef",
                             highlightthickness=1)
            keret.grid(row=0, column=index, sticky="nsew",
                       padx=(0, 7) if index < 2 else 0)
            tk.Label(keret, text=cim, bg=FEHER, fg=SZURKE,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
            belso = tk.Frame(keret, bg=FEHER)
            belso.pack(anchor="w", pady=(6, 0))
            ertek = tk.Label(belso, text="—", bg=FEHER, fg=SOTET,
                             font=("Segoe UI", 23, "bold"))
            ertek.pack(side="left")
            tk.Label(belso, text=" " + jel, bg=FEHER, fg=SZURKE,
                     font=("Segoe UI", 10)).pack(side="left", pady=(12, 0))
            self.stat_ertekek.append(ertek)

    def _grafikon_panel(self, szulo):
        keret = tk.Frame(szulo, bg=FEHER, padx=18, pady=13,
                         highlightbackground="#dbe4ef", highlightthickness=1)
        keret.grid(row=1, column=0, sticky="nsew", pady=(0, 14))
        keret.columnconfigure(0, weight=1)
        keret.rowconfigure(2, weight=1)
        tk.Label(keret, text="Helyiségek összehasonlítása",
                 bg=FEHER, fg=SOTET,
                 font=("Segoe UI", 15, "bold")).grid(
                     row=0, column=0, sticky="w")
        self.grafikon_megjegyzes = tk.Label(
            keret, text="Átlagos zajszint • kisebb érték = csendesebb",
            bg=FEHER, fg=SZURKE, font=("Segoe UI", 9))
        self.grafikon_megjegyzes.grid(
            row=1, column=0, sticky="w", pady=(3, 10))
        self.rajz = tk.Canvas(
            keret, bg=FEHER, borderwidth=0, highlightthickness=0,
            height=230, cursor="hand2")
        self.rajz.grid(row=2, column=0, sticky="nsew")
        self.rajz.bind("<Configure>", self.frissit_grafikon)
        self.rajz.bind("<Button-1>", self.grafikon_kattintas)
        tk.Label(keret, text="Kattintson egy oszlopra a helyiség szűréséhez.",
                 bg=FEHER, fg=SZURKE,
                 font=("Segoe UI", 9)).grid(
                     row=3, column=0, sticky="w", pady=(8, 0))

    def _meresek_panel(self, szulo):
        keret = tk.Frame(szulo, bg=FEHER, padx=18, pady=12,
                         highlightbackground="#dbe4ef", highlightthickness=1)
        keret.grid(row=2, column=0, sticky="nsew")
        keret.columnconfigure(0, weight=1)
        keret.rowconfigure(1, weight=1)
        teteje = tk.Frame(keret, bg=FEHER)
        teteje.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        teteje.columnconfigure(0, weight=1)
        tk.Label(teteje, text="Mérési előzmények", bg=FEHER, fg=SOTET,
                 font=("Segoe UI", 15, "bold")).grid(
                     row=0, column=0, sticky="w")
        self.szuro = ttk.Combobox(
            teteje, textvariable=self.szuro_val,
            values=["Összes helyiség"], width=21, state="readonly")
        self.szuro.grid(row=0, column=1, sticky="e")
        self.szuro.bind("<<ComboboxSelected>>", lambda esemeny: self.frissit())
        tabla_keret = tk.Frame(keret, bg=FEHER)
        tabla_keret.grid(row=1, column=0, sticky="nsew")
        tabla_keret.columnconfigure(0, weight=1)
        tabla_keret.rowconfigure(0, weight=1)
        self.tabla = ttk.Treeview(
            tabla_keret, columns=("idopont", "helyiseg", "zaj", "minosites"),
            show="headings", height=4, selectmode="browse")
        for oszlop, cim, szelesseg in [
            ("idopont", "Időpont", 150),
            ("helyiseg", "Helyiség", 135),
            ("zaj", "Zajszint", 87),
            ("minosites", "Besorolás", 95),
        ]:
            self.tabla.heading(oszlop, text=cim)
            self.tabla.column(oszlop, width=szelesseg, minwidth=75,
                              stretch=True)
        self.tabla.grid(row=0, column=0, sticky="nsew")
        gorgeto = ttk.Scrollbar(
            tabla_keret, orient="vertical", command=self.tabla.yview)
        gorgeto.grid(row=0, column=1, sticky="ns")
        self.tabla.configure(yscrollcommand=gorgeto.set)
        alja = tk.Frame(keret, bg=FEHER)
        alja.grid(row=2, column=0, sticky="ew", pady=(7, 0))
        self.darab_cimke = tk.Label(alja, text="0 mérés", bg=FEHER,
                                     fg=SZURKE, font=("Segoe UI", 9))
        self.darab_cimke.pack(side="left")
        self.torol_gomb = ttk.Button(
            alja, text="Kijelölt mérés törlése", command=self.torol)
        self.torol_gomb.pack(side="right")

    def _lablec(self):
        lablec = tk.Frame(self.root, bg="#e7edf5", padx=19, pady=9)
        lablec.grid(row=2, column=0, sticky="ew")
        tk.Label(lablec, textvariable=self.status_val, bg="#e7edf5",
                 fg=SOTET, font=("Segoe UI", 9)).pack(side="left")
        self.mentes_jel = tk.Label(
            lablec, text="Nincs mentetlen módosítás", bg="#e7edf5",
            fg=SZURKE, font=("Segoe UI", 9))
        self.mentes_jel.pack(side="right")

    def _szurt_helyiseg(self):
        ertek = self.szuro_val.get()
        return None if ertek == "Összes helyiség" else ertek

    def frissit(self):
        helyek = self.tar.helyisegek()
        lehetosegek = ["Összes helyiség"] + helyek
        self.szuro.configure(values=lehetosegek)
        if self.szuro_val.get() not in lehetosegek:
            self.szuro_val.set("Összes helyiség")
        helyiseg = self._szurt_helyiseg()
        stat = self.tar.statisztika(helyiseg)
        if stat is None:
            ertekek = ["—", "—", "—"]
        else:
            ertekek = [
                f"{stat['atlag']:.1f}", f"{stat['median']:.1f}",
                f"{stat['szoras']:.1f}",
            ]
        for cimke, ertek in zip(self.stat_ertekek, ertekek):
            cimke.configure(text=ertek)
        for azonosito in self.tabla.get_children():
            self.tabla.delete(azonosito)
        meresek = self.tar.listaz(helyiseg)
        for meres in meresek:
            idopont = datetime.fromisoformat(meres["idopont"])
            self.tabla.insert("", "end", iid=str(meres["id"]), values=(
                idopont.strftime("%Y.%m.%d. %H:%M"),
                meres["helyiseg"], f"{meres['zaj_db']:.1f} dB",
                TV_ertekel_zajszint(meres["zaj_db"]),
            ))
        self.darab_cimke.configure(text=f"{len(meresek)} mérés látható")
        self.grafikon_megjegyzes.configure(
            text=("Átlagos zajszint • szűrés: " + helyiseg)
            if helyiseg else
            "Átlagos zajszint • kisebb érték = csendesebb")
        self.mentes_jel.configure(
            text="Mentetlen módosítások" if self.mentetlen
            else "Nincs mentetlen módosítás",
            fg=NARANCS if self.mentetlen else SZURKE)
        self.frissit_grafikon()

    def frissit_grafikon(self, esemeny=None):
        self.rajz.delete("all")
        self.grafikon_savok = []
        szelesseg = max(self.rajz.winfo_width(), 420)
        magassag = max(self.rajz.winfo_height(), 80)
        sorok = self.tar.osszehasonlitas()[:8]
        if not sorok:
            self.rajz.create_text(
                szelesseg / 2, magassag / 2,
                text="Még nincs mérés. Töltsön be mintaadatokat!",
                fill=SZURKE, font=("Segoe UI", 11))
            return
        x0 = 145
        jobb_szel = max(x0 + 100, szelesseg - 67)
        lepes = min(40, max(12, (magassag - 18) / len(sorok)))
        oszlop_magassag = min(23, lepes * 0.62)
        maximum = max(80, max(ertek for _, ertek, _ in sorok) * 1.15)
        for index, (helyiseg, atlag, darab) in enumerate(sorok):
            kozep = 9 + index * lepes + lepes / 2
            hossz = (jobb_szel - x0) * atlag / maximum
            szin = ZOLD if atlag <= 35 else NARANCS if atlag <= 55 else PIROS
            self.rajz.create_text(
                8, kozep, text=helyiseg[:19], anchor="w", fill=SOTET,
                font=("Segoe UI", 10))
            self.rajz.create_rectangle(
                x0, kozep - oszlop_magassag / 2,
                jobb_szel, kozep + oszlop_magassag / 2,
                fill="#edf2f8", outline="")
            self.rajz.create_rectangle(
                x0, kozep - oszlop_magassag / 2,
                x0 + max(hossz, 2), kozep + oszlop_magassag / 2,
                fill=szin, outline="")
            self.rajz.create_text(
                jobb_szel + 8, kozep, text=f"{atlag:.1f}", anchor="w",
                fill=SOTET, font=("Segoe UI", 10, "bold"))
            self.grafikon_savok.append((
                x0, jobb_szel, kozep - lepes / 2,
                kozep + lepes / 2, helyiseg,
            ))
        if len(self.tar.helyisegek()) > 8:
            self.rajz.create_text(
                x0, magassag - 8,
                text="A 8 legalacsonyabb átlagú helyiség látható.",
                anchor="w", fill=SZURKE,
                font=("Segoe UI", 9))

    def grafikon_kattintas(self, esemeny):
        for x0, x1, y0, y1, helyiseg in self.grafikon_savok:
            if x0 <= esemeny.x <= x1 and y0 <= esemeny.y <= y1:
                self.szuro_val.set(helyiseg)
                self.status_val.set("Kiválasztott helyiség: " + helyiseg)
                self.frissit()
                return

    def rogzit(self):
        try:
            meres = self.tar.hozzaad(self.hely_val.get(), self.zaj_val.get())
        except ValueError as hiba:
            messagebox.showerror("Hibás adat", str(hiba), parent=self.root)
            self.zaj_mezo.focus_set()
            return
        self.mentetlen = True
        self.status_val.set(
            f"Rögzítve: {meres['helyiseg']} – {meres['zaj_db']:.1f} dB")
        self.frissit()
        self.zaj_mezo.focus_set()

    def torol(self):
        kivalasztott = self.tabla.selection()
        if not kivalasztott:
            messagebox.showwarning(
                "Nincs kijelölés", "Válasszon ki egy mérést a táblázatban!",
                parent=self.root)
            return
        if not messagebox.askyesno(
                "Törlés megerősítése", "Biztosan törli a kijelölt mérést?",
                parent=self.root):
            return
        if self.tar.torol(int(kivalasztott[0])):
            self.mentetlen = True
            self.status_val.set("A kijelölt mérés törölve.")
            self.frissit()

    def ment(self):
        kezdo = (Path(self.fajlnev).name if self.fajlnev
                 else "csendradar_meresek.json")
        cel = filedialog.asksaveasfilename(
            parent=self.root, title="Mérések mentése", initialfile=kezdo,
            defaultextension=".json",
            filetypes=[("JSON-fájl", "*.json")])
        if not cel:
            return False
        try:
            self.tar.ment(cel)
        except OSError as hiba:
            messagebox.showerror(
                "Mentési hiba", str(hiba), parent=self.root)
            return False
        self.fajlnev = cel
        self.mentetlen = False
        self.status_val.set(f"Sikeres mentés: {Path(cel).name}")
        self.frissit()
        return True

    def _mentetlen_ellenorzes(self):
        if not self.mentetlen:
            return True
        valasz = messagebox.askyesnocancel(
            "Mentetlen módosítások",
            "A jelenlegi adatok még nincsenek mentve. Menti őket?",
            parent=self.root)
        if valasz is None:
            return False
        if valasz:
            return self.ment()
        return True

    def megnyit(self):
        if not self._mentetlen_ellenorzes():
            return
        cel = filedialog.askopenfilename(
            parent=self.root, title="Mérések betöltése",
            filetypes=[("JSON-fájl", "*.json")])
        if not cel:
            return
        try:
            self.tar.betolt(cel)
        except (OSError, UnicodeError, ValueError,
                json.JSONDecodeError) as hiba:
            messagebox.showerror(
                "Betöltési hiba", str(hiba), parent=self.root)
            return
        self.fajlnev = cel
        self.mentetlen = False
        self.szuro_val.set("Összes helyiség")
        self.status_val.set(f"Betöltve: {Path(cel).name}")
        self.frissit()

    def minta_betolt(self):
        if not self._mentetlen_ellenorzes():
            return
        if self.tar.meresek and not messagebox.askyesno(
                "Mintaadatok", "Lecseréli a jelenlegi méréseket a mintára?",
                parent=self.root):
            return
        forras = Path(__file__).resolve().parent / "mintaadatok.json"
        try:
            self.tar.betolt(forras)
        except (OSError, UnicodeError, ValueError,
                json.JSONDecodeError) as hiba:
            messagebox.showerror(
                "Mintaadat-hiba", str(hiba), parent=self.root)
            return
        self.fajlnev = None
        self.mentetlen = True
        self.szuro_val.set("Összes helyiség")
        self.status_val.set("Betöltve a 16 demonstrációs mérés.")
        self.frissit()

    def bezaras(self):
        if self._mentetlen_ellenorzes():
            self.root.destroy()
