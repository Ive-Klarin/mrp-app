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

def izdaj_robu(sifra, kolicina, projekt):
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
    kursor.execute("INSERT INTO rezervacije (sifra, kolicina, projekt) VALUES (?, ?, ?)", (sifra, kolicina, projekt))
    veza.commit()
    veza.close()

    print(f"{naziv}: izdano {kolicina}m, novo stanje: {novo_stanje}m, rezervirano za projekt '{projekt}'")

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

def otkazi_rezervaciju(projekt):
    veza = sqlite3.connect("mrp_baza.db")
    kursor = veza.cursor()

    kursor.execute("SELECT * FROM rezervacije WHERE projekt = ?", (projekt,))
    rezervacije = kursor.fetchall()

    if not rezervacije:
        print("Nema rezervacija za otkazivanje!")
        veza.close()
        return

    print("Rezervacije:")
    for rez in rezervacije:
        print(f"ID: {rez[0]}, Šifra: {rez[1]}, Količina: {rez[2]}, Projekt: {rez[3]}")

    for rez in rezervacije:
        sifra = rez[1]
        kolicina = rez[2]
        kursor.execute("UPDATE artikli SET stanje = stanje + ? WHERE sifra = ?", (kolicina, sifra))

    kursor.execute("DELETE FROM rezervacije WHERE projekt = ?", (projekt,))
    veza.commit()
    veza.close()

    print(f"Projekt '{projekt}' otkazan, vraćen materijal na stanje.")
