import sqlite3
import math

def provjeri_narudzbu(sifra, potrebna_kolicina):
    veza = sqlite3.connect("mrp_baza.db")
    kursor = veza.cursor()

    kursor.execute("SELECT * FROM artikli WHERE sifra = ?", (sifra,))
    artikl = kursor.fetchone()
    veza.close()

    if artikl is None:
        print(f"Artikl '{sifra}' nije pronađen u bazi!")
        return

    naziv = artikl[2]
    pakiranje = artikl[3]
    stanje = artikl[5]

    nedostaje = potrebna_kolicina - stanje

    if nedostaje <= 0:
        print(f"{naziv}: imaš {stanje} na stanju, trebaš {potrebna_kolicina} — NEMA NARUDŽBE")
    else:
        paketa = math.ceil(nedostaje / pakiranje)
        naruci = paketa * pakiranje
        print(f"{naziv}: trebaš {potrebna_kolicina}, na stanju {stanje} — NARUČI {paketa} kolut/a ({naruci}m)")

def izdaj_robu(sifra, kolicina):
    veza = sqlite3.connect("mrp_baza.db")
    kursor = veza.cursor()

    kursor.execute("SELECT naziv, stanje FROM artikli WHERE sifra = ?", (sifra,))
    artikl = kursor.fetchone()

    if artikl is None:
        print(f"Artikl '{sifra}' nije pronađen!")
        veza.close()
        return

    naziv = artikl[0]
    stanje = artikl[1]

    if kolicina > stanje:
        print(f"{naziv}: nema dovoljno! Na stanju {stanje}, tražiš {kolicina}")
        veza.close()
        return

    novo_stanje = stanje - kolicina
    kursor.execute("UPDATE artikli SET stanje = ? WHERE sifra = ?", (novo_stanje, sifra))
    veza.commit()
    veza.close()

    print(f"{naziv}: izdano {kolicina}m, novo stanje: {novo_stanje}m")

def vrati_robu(sifra, kolicina):
    veza = sqlite3.connect("mrp_baza.db")
    kursor = veza.cursor()

    kursor.execute("SELECT naziv, stanje FROM artikli WHERE sifra = ?", (sifra,))
    artikl = kursor.fetchone()

    if artikl is None:
        print(f"Artikl '{sifra}' nije pronađen!")
        veza.close()
        return

    naziv = artikl[0]
    stanje = artikl[1]
    novo_stanje = stanje + kolicina

    kursor.execute("UPDATE artikli SET stanje = ? WHERE sifra = ?", (novo_stanje, sifra))
    veza.commit()
    veza.close()

    print(f"{naziv}: vraćeno {kolicina}m, novo stanje: {novo_stanje}m")
