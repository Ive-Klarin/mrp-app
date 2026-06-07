import openpyxl
import re
import sqlite3
import math
import glob
import os

def pronadi_najnoviji_fajl():
    """fajlovi = glob.glob("*.xlsx")
    if not fajlovi:
        print("Nije pronađen nijedan .xlsx fajl u trenutnom direktoriju.")
        return None
    najnoviji_fajl = max(fajlovi, key=lambda x: os.path.getctime(x))
    return najnoviji_fajl"""
    lista = [f for f in glob.glob("*.xlsx") if f.lower().startswith("stock")]
    if len(lista) == 0:
        print("nisam pronašao file")
    elif len(lista) > 1:
        print(f"pronašao sam {len(lista)} fileova, ukloni stare")
    else:
        return lista[0]

def citaj_gaskets(putanja):
    wb = openpyxl.load_workbook(putanja)
    ws = wb.active

    u_gaskets = False
    rezultati = []

    for row in ws.iter_rows(values_only=True):
        
        # Provjeri je li ovo početak Gaskets sekcije
        if row[1] == "Gaskets":
            u_gaskets = True
            continue

        # Ako nismo u Gaskets sekciji, preskoči
        if not u_gaskets:
            continue

        # Izvuci šifru i količinu
        kolicina_tekst = row[1]
        sifra = row[5]

        # Preskoči prazne redove i header red
        if not kolicina_tekst or not sifra:
            continue

        # Izvuci broj iz zagrada npr. "7.6 m (8)" → 8.0
        match = re.search(r'\(([\d.]+)\)', str(kolicina_tekst))
        if match:
            kolicina = float(match.group(1))
            rezultati.append({
                "sifra": str(sifra),
                "kolicina": kolicina
            })

    return rezultati

def provjeri_listu(stavke):
    veza = sqlite3.connect("mrp_baza.db")
    kursor = veza.cursor()

    print("\n===== LISTA NARUDŽBE =====\n")

    for stavka in stavke:
        sifra = stavka["sifra"]
        potrebno = stavka["kolicina"]

        kursor.execute("SELECT naziv, pakiranje, stanje FROM artikli WHERE sifra = ?", (sifra,))
        artikl = kursor.fetchone()

        if artikl is None:
            print(f"[NEPOZNAT] {sifra} — nije u bazi!")
            continue

        naziv = artikl[0]
        pakiranje = artikl[1]
        stanje = artikl[2]
        nedostaje = potrebno - stanje

        if nedostaje <= 0:
            print(f"[NA STANJU] {naziv} — trebaš {potrebno}m, imaš {stanje}m — izdvoji {potrebno}m")
        elif stanje > 0:
            paketa = math.ceil(nedostaje / pakiranje)
            print(f"[DJELOMIČNO] {naziv} — trebaš {potrebno}m, imaš {stanje}m — NARUČI {paketa} kolut/a, izdvoji {stanje}m sa stanja")
        else:
            paketa = math.ceil(potrebno / pakiranje)
            print(f"[NARUČI] {naziv} — trebaš {potrebno}m — NARUČI {paketa} kolut/a ({paketa * pakiranje}m)")

    veza.close()
    # Pokreni

def exportaj_narudzbu(stavke):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Narudžba"

    # Zaglavlje
    ws["A1"] = "Šifra"
    ws["B1"] = "Količina za naručiti"
    ws["C1"] = "Jedinica"

    red = 2
    veza = sqlite3.connect("mrp_baza.db")
    kursor = veza.cursor()

    for stavka in stavke:
        sifra = stavka["sifra"]
        potrebno = stavka["kolicina"]

        kursor.execute("SELECT pakiranje, stanje, jedinica FROM artikli WHERE sifra = ?", (sifra,))
        artikl = kursor.fetchone()

        if artikl is None:
            continue

        pakiranje = artikl[0]
        stanje = artikl[1]
        jedinica = artikl[2]
        nedostaje = potrebno - stanje

        if nedostaje > 0:
            paketa = math.ceil(nedostaje / pakiranje)
            naruci = paketa * pakiranje
            ws[f"A{red}"] = sifra
            ws[f"B{red}"] = naruci
            ws[f"C{red}"] = jedinica
            red += 1

    veza.close()
    wb.save("narudzba_export.xlsx")
    print(f"\nNarudžba exportana u narudzba_export.xlsx — {red - 2} artikla")