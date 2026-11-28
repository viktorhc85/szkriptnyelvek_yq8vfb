--- CSENDRADAR - ZAJSZINTMÉRŐ ---

--- NÉV ---

Tamás Viktor (NK: YQ8VFB)

--- A FELADAT LEÍRÁSA ---

A CsendRadar egy helyiségek manuálisan megadott zajszintjeit nyilvántartó, grafikus alkalmazás. Egy méréshez helyiség, zajszint (dB) és automatikusan rögzített időpont tartozik. A méréseket táblázatban listázza, átlag alapján összehasonlítja, és az adatokból háromféle statisztikát számít.

A program nem használja az eszköz mikrofonját, nem mér önállóan zajszintet. A felhasználó egy külön mérőeszközről származó, vagy becsült értéket ír be. A Csendes, Mérsékelt és Zajos kategóriák egyszerű, szemléltető programbeli sávok, nem hivatalos akusztikai vagy egészségügyi határértékek. Az eredmények azonos módon gyűjtött adatokkal hasonlíthatók össze a legjobban.


--- HASZNÁLT MODULOK ---

tkinter és tkinter.ttk 
Tk(), Frame(), Label(), Canvas(), StringVar(), Combobox(), Entry(), Button(), Treeview(), bind(), grid(), pack(), create_rectangle(), create_text() 

tkinter.messagebox 
showerror(), showwarning(), askyesno(), askyesnocancel()

tkinter.filedialog 
askopenfilename(), asksaveasfilename()

json 
json.dump(), json.load()

statistics 
statistics.mean(), statistics.median(), statistics.pstdev()

datetime
datetime.now(), datetime.fromisoformat(), isoformat(), strftime()

math 
math.isfinite()

pathlib
Path(), Path.open(), Path.resolve(), Path.mkdir()
unittest és unittest.mock
TestCase, assertEqual(), assertRaises(), patch()


--- FÜGGVÉNYEK ÉS OSZTÁLYOK --- 

TV_zajnaplo.py
Modul

TV_ertekel_zajszint(ertek): 
0–35 dB esetén Csendes, 35 dB fölött 55 dB-ig Mérsékelt, felette Zajos.

ellenoriz_zaj() és ellenoriz_helyiseg()
Bemenetellenőrző függvények a TV_zajnaplo.py modulban.

TVMeresTar
Mérések hozzáadása, törlése, szűrése, statisztikája és JSON-kezelése.

TVZajnaplo
Grafikus alkalmazásosztály a felulet.py fájlban. Ablak, beviteli mezők, eseménykezelők, diagram és táblázat.

