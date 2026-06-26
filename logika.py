import sqlite3
import math
import os
from datetime import datetime

DB_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db")

BAZE = {
    "feal": "feal.db",
    "schuco": "schuco.db",
    "wicona": "wicona.db",
    "reynaers": "reynaers.db"
}


def spoji_bazu(proizvodac):
    db_path = os.path.join(DB_FOLDER, BAZE[proizvodac])
    return sqlite3.connect(db_path)


def obradi_stock_listu(podaci, proizvodac):
    veza = spoji_bazu(proizvodac)
    kursor = veza.cursor()
    narudzba = []
    rezervacija = []
    projekt = podaci.get("projekt", "")
    datum = datetime.now().strftime("%Y-%m-%d %H:%M")

    # --- PROFILES ---
    for stavka in podaci["Profiles"]:
        sifra = stavka["sifra"]
        boja = stavka["boja"]
        potrebno = stavka["kolicina"]

        # Traži iskoristive komade (duzina >= potrebna)
        kursor.execute(
            "SELECT id, duzina, komadi FROM profili WHERE sifra = ? AND boja = ? AND duzina >= ?",
            (sifra, boja, potrebno)
        )
        rezultati = kursor.fetchall()

        ukupno_komada = sum(r[2] for r in rezultati)

        if ukupno_komada > 0:
            # Ima iskoristivih komada — ide u rezervaciju
            rezervacija.append({
                "sekcija": "Profiles",
                "sifra": sifra,
                "boja": boja,
                "kolicina": potrebno,
                "napomena": f"Iskoristivo na stanju: {ukupno_komada} kom (dužina ≥ {potrebno}m)"
            })
            # Smanji jedan komad
            prvi = rezultati[0]
            kursor.execute(
                "UPDATE profili SET komadi = komadi - 1 WHERE id = ?",
                (prvi[0],)
            )
        else:
            # Nema iskoristivih — ide u rezervaciju s napomenom
            rezervacija.append({
                "sekcija": "Profiles",
                "sifra": sifra,
                "boja": boja,
                "kolicina": potrebno,
                "napomena": "Nema iskoristivog komada na stanju"
            })

    # --- HARDWARE ---
    for stavka in podaci["Hardware"]:
        sifra = stavka["sifra"]
        boja = stavka["boja"]
        potrebno = stavka["kolicina"]

        kursor.execute(
            "SELECT id, stanje FROM hardware WHERE sifra = ? AND boja = ?",
            (sifra, boja)
        )
        rezultat = kursor.fetchone()

        if rezultat is None:
            narudzba.append({
                "sekcija": "Hardware",
                "sifra": sifra,
                "boja": boja,
                "naruci": potrebno,
                "napomena": "Nije u bazi"
            })
            continue

        artikl_id, stanje = rezultat
        nedostaje = potrebno - stanje

        if nedostaje <= 0:
            kursor.execute(
                "UPDATE hardware SET stanje = stanje - ? WHERE id = ?",
                (potrebno, artikl_id)
            )
            rezervacija.append({
                "sekcija": "Hardware",
                "sifra": sifra,
                "boja": boja,
                "kolicina": potrebno,
                "napomena": f"Sa stanja"
            })
        else:
            if stanje > 0:
                kursor.execute(
                    "UPDATE hardware SET stanje = 0 WHERE id = ?",
                    (artikl_id,)
                )
                rezervacija.append({
                    "sekcija": "Hardware",
                    "sifra": sifra,
                    "boja": boja,
                    "kolicina": stanje,
                    "napomena": f"Djelomično sa stanja"
                })
            narudzba.append({
                "sekcija": "Hardware",
                "sifra": sifra,
                "boja": boja,
                "naruci": nedostaje,
                "napomena": f"Na stanju bilo {stanje} pc"
            })

    # --- ACCESSORIES ---
    for stavka in podaci["Accessories"]:
        sifra = stavka["sifra"]
        potrebno = stavka["kolicina"]

        kursor.execute(
            "SELECT id, stanje FROM accessories WHERE sifra = ?",
            (sifra,)
        )
        rezultat = kursor.fetchone()

        if rezultat is None:
            narudzba.append({
                "sekcija": "Accessories",
                "sifra": sifra,
                "boja": "",
                "naruci": potrebno,
                "napomena": "Nije u bazi"
            })
            continue

        artikl_id, stanje = rezultat
        nedostaje = potrebno - stanje

        if nedostaje <= 0:
            kursor.execute(
                "UPDATE accessories SET stanje = stanje - ? WHERE id = ?",
                (potrebno, artikl_id)
            )
            rezervacija.append({
                "sekcija": "Accessories",
                "sifra": sifra,
                "boja": "",
                "kolicina": potrebno,
                "napomena": "Sa stanja"
            })
        else:
            if stanje > 0:
                kursor.execute(
                    "UPDATE accessories SET stanje = 0 WHERE id = ?",
                    (artikl_id,)
                )
                rezervacija.append({
                    "sekcija": "Accessories",
                    "sifra": sifra,
                    "boja": "",
                    "kolicina": stanje,
                    "napomena": "Djelomično sa stanja"
                })
            narudzba.append({
                "sekcija": "Accessories",
                "sifra": sifra,
                "boja": "",
                "naruci": nedostaje,
                "napomena": f"Na stanju bilo {stanje} pc"
            })

    # --- GASKETS ---
    for stavka in podaci["Gaskets"]:
        sifra = stavka["sifra"]
        potrebno = stavka["kolicina"]

        kursor.execute(
            "SELECT id, pakiranje, stanje FROM brtve WHERE sifra = ?",
            (sifra,)
        )
        rezultat = kursor.fetchone()

        if rezultat is None:
            narudzba.append({
                "sekcija": "Gaskets",
                "sifra": sifra,
                "boja": "",
                "naruci": potrebno,
                "napomena": "Nije u bazi"
            })
            continue

        artikl_id, pakiranje, stanje = rezultat
        nedostaje = potrebno - stanje

        if nedostaje <= 0:
            kursor.execute(
                "UPDATE brtve SET stanje = stanje - ? WHERE id = ?",
                (potrebno, artikl_id)
            )
            rezervacija.append({
                "sekcija": "Gaskets",
                "sifra": sifra,
                "boja": "",
                "kolicina": potrebno,
                "napomena": "Sa stanja"
            })
        else:
            if stanje > 0:
                kursor.execute(
                    "UPDATE brtve SET stanje = 0 WHERE id = ?",
                    (artikl_id,)
                )
                rezervacija.append({
                    "sekcija": "Gaskets",
                    "sifra": sifra,
                    "boja": "",
                    "kolicina": stanje,
                    "napomena": "Djelomično sa stanja"
                })
            paketa = math.ceil(nedostaje / pakiranje) if pakiranje else 1
            narudzba.append({
                "sekcija": "Gaskets",
                "sifra": sifra,
                "boja": "",
                "naruci": paketa * pakiranje if pakiranje else nedostaje,
                "napomena": f"Na stanju bilo {stanje}m, {paketa} kolut/a"
            })

    # Upiši rezervacije u bazu
    for r in rezervacija:
        kursor.execute(
            "INSERT INTO rezervacije (sifra, boja, sekcija, kolicina, projekt, datum) VALUES (?, ?, ?, ?, ?, ?)",
            (r["sifra"], r["boja"], r["sekcija"], r["kolicina"], projekt, datum)
        )

    veza.commit()
    veza.close()
    return narudzba, rezervacija