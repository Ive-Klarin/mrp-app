import sqlite3

def dodaj_artikl(sifra, naziv, pakiranje, jedinica):
    veza = sqlite3.connect("mrp_baza.db")
    kursor = veza.cursor()

    try:
        kursor.execute("""
            INSERT INTO artikli (sifra, naziv, pakiranje, jedinica, stanje)
            VALUES (?, ?, ?, ?, ?)
        """, (sifra, naziv, pakiranje, jedinica, 0))
        veza.commit()
        print(f"Artikl '{naziv}' uspješno dodan!")
    except sqlite3.IntegrityError:
        print(f"Artikl sa šifrom '{sifra}' već postoji u bazi!")

    veza.close()

dodaj_artikl("311.007", "EPDM brtva prema staklu - Feal", 100, "m")
dodaj_artikl("311.008", "EPDM brtva prema krilu - Feal", 100, "m")

veza = sqlite3.connect("mrp_baza.db")
kursor = veza.cursor()
kursor.execute("SELECT * FROM artikli")
for artikl in kursor.fetchall():
    print(artikl)
veza.close()

dodaj_artikl("311.004", "Brtva prema staklu unutarnja - Feal", 50, "m")
dodaj_artikl("321.001", "Z106 Brtva u krilu - Feal", 50, "m")
dodaj_artikl("321.004", "SB85-S1 Dihtung za Staklo Vanjski EPDM - Feal", 50, "m")
dodaj_artikl("337.002", "Srednja brtva - Feal", 50, "m")
dodaj_artikl("348.002", "Plamaframe ispuna po opsegu stakla - Feal", 50, "m")