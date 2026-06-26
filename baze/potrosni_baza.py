import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "db", "potrosni.db")

def kreiraj_bazu():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS potrosni_materijal (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                sifra     TEXT    NOT NULL UNIQUE,
                naziv     TEXT    NOT NULL,
                jedinica  TEXT    NOT NULL,
                stanje    REAL    NOT NULL DEFAULT 0,
                minimalno REAL    NOT NULL DEFAULT 0,
                napomena  TEXT
            )
        """)
        conn.commit()
    print("Baza potrosni.db kreirana.")


def dodaj_artikl(sifra: str, naziv: str, jedinica: str, minimalno: float, napomena: str = None):
    with sqlite3.connect(DB_PATH) as conn:
        try:
            conn.execute(
                "INSERT INTO potrosni_materijal (sifra, naziv, jedinica, minimalno, napomena) VALUES (?, ?, ?, ?, ?)",
                (sifra, naziv, jedinica, minimalno, napomena)
            )
            conn.commit()
            print(f"Dodan: [{sifra}] {naziv}")
        except sqlite3.IntegrityError:
            print(f"GREŠKA: Šifra '{sifra}' već postoji u bazi.")


def azuriraj_stanje(sifra: str, kolicina: float):
    """
    Pozitivna kolicina = ulaz (nabavka/povrat)
    Negativna kolicina = izlaz (potrosnja)
    """
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT naziv, stanje, jedinica FROM potrosni_materijal WHERE sifra = ?", (sifra,)
        ).fetchone()

        if not row:
            print(f"GREŠKA: Šifra '{sifra}' nije pronađena.")
            return

        naziv, trenutno, jedinica = row
        novo_stanje = trenutno + kolicina

        if novo_stanje < 0:
            print(f"UPOZORENJE: Nije moguće smanjiti ispod 0. Trenutno stanje: {trenutno} {jedinica}")
            return

        conn.execute(
            "UPDATE potrosni_materijal SET stanje = ? WHERE sifra = ?",
            (novo_stanje, sifra)
        )
        conn.commit()

        akcija = "Ulaz" if kolicina > 0 else "Izlaz"
        print(f"{akcija} | [{sifra}] {naziv}: {trenutno} -> {novo_stanje} {jedinica}")


def provjeri_zalihe():
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute("""
            SELECT sifra, naziv, stanje, minimalno, jedinica
            FROM potrosni_materijal
            WHERE stanje <= minimalno
            ORDER BY naziv
        """).fetchall()

    if not rows:
        print("Sve zalihe su uredne.")
        return

    print("=" * 50)
    print("  NARUC -- ZALIHE ISPOD MINIMUMA")
    print("=" * 50)
    for sifra, naziv, stanje, minimalno, jedinica in rows:
        print(f"  [{sifra}] {naziv:30s}  stanje: {stanje} / min: {minimalno} {jedinica}")
    print("=" * 50)


def ispis_stanja():
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute("""
            SELECT sifra, naziv, jedinica, stanje, minimalno, napomena
            FROM potrosni_materijal
            ORDER BY naziv
        """).fetchall()

    if not rows:
        print("Baza je prazna.")
        return

    print("=" * 70)
    print(f"  {'SIFRA':<12} {'NAZIV':<28} {'JED':>4}  {'STANJE':>8}  {'MIN':>6}  NAPOMENA")
    print("=" * 70)
    for sifra, naziv, jedinica, stanje, minimalno, napomena in rows:
        upozorenje = " (!)" if stanje <= minimalno else ""
        nap = napomena if napomena else "-"
        print(f"  {sifra:<12} {naziv:<28} {jedinica:>4}  {stanje:>8.2f}  {minimalno:>6.2f}  {nap}{upozorenje}")
    print("=" * 70)


if __name__ == "__main__":
    kreiraj_bazu()