import sqlite3
import math
import os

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
    """
    podaci → rezultat iz citaj_stock_listu()
    proizvodac → "feal" / "schuco" / "wicona" / "reynaers"
    Vraća listu artikala za naručiti.
    """
    veza = spoji_bazu(proizvodac)
    kursor = veza.cursor()
    narudzba = []

    # --- PROFILES ---
    for stavka in podaci["Profiles"]:
        sifra = stavka["sifra"]
        boja = stavka["boja"]
        potrebno = stavka["kolicina"]

        kursor.execute(
            "SELECT id, stanje FROM profili WHERE sifra = ? AND boja = ?",
            (sifra, boja)
        )
        rezultat = kursor.fetchone()

        if rezultat is None:
            narudzba.append({
                "sekcija": "Profiles",
                "sifra": sifra,
                "boja": boja,
                "naruci": potrebno,
                "napomena": "Nije u bazi"
            })
            continue

        artikl_id, stanje = rezultat
        nedostaje = potrebno - stanje

        if nedostaje <= 0:
            # Ima dovoljno — rezerviraj
            kursor.execute(
                "UPDATE profili SET stanje = stanje - ? WHERE id = ?",
                (potrebno, artikl_id)
            )
        else:
            # Djelomično — rezerviraj što ima, naruči razliku
            if stanje > 0:
                kursor.execute(
                    "UPDATE profili SET stanje = 0 WHERE id = ?",
                    (artikl_id,)
                )
            narudzba.append({
                "sekcija": "Profiles",
                "sifra": sifra,
                "boja": boja,
                "naruci": nedostaje,
                "napomena": f"Na stanju bilo {stanje}m"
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
        else:
            if stanje > 0:
                kursor.execute(
                    "UPDATE hardware SET stanje = 0 WHERE id = ?",
                    (artikl_id,)
                )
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
        else:
            if stanje > 0:
                kursor.execute(
                    "UPDATE accessories SET stanje = 0 WHERE id = ?",
                    (artikl_id,)
                )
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
        else:
            if stanje > 0:
                kursor.execute(
                    "UPDATE brtve SET stanje = 0 WHERE id = ?",
                    (artikl_id,)
                )
            # Zaokruži na pakiranje
            paketa = math.ceil(nedostaje / pakiranje) if pakiranje else 1
            narudzba.append({
                "sekcija": "Gaskets",
                "sifra": sifra,
                "boja": "",
                "naruci": paketa * pakiranje if pakiranje else nedostaje,
                "napomena": f"Na stanju bilo {stanje}m, {paketa} kolut/a"
            })

    veza.commit()
    veza.close()
    return narudzba