import sqlite3
import os


def kreiraj_bazu():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DB_PATH = os.path.join(BASE_DIR, "..", "db", "reynaers.db")
    veza = sqlite3.connect(DB_PATH)
    kursor = veza.cursor()

    kursor.execute("""
        CREATE TABLE IF NOT EXISTS obradene_liste (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            naziv_fajla TEXT NOT NULL,
            projekt TEXT,
            datum_obrade TEXT NOT NULL
        )
    """)

    kursor.execute("""
        CREATE TABLE IF NOT EXISTS profili (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sifra TEXT NOT NULL,
            boja TEXT NOT NULL,
            duzina REAL NOT NULL,
            komadi INTEGER NOT NULL DEFAULT 0
        )
    """)

    kursor.execute("""
        CREATE TABLE IF NOT EXISTS hardware (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sifra TEXT NOT NULL,
            boja TEXT NOT NULL,
            naziv TEXT NOT NULL,
            stanje REAL DEFAULT 0
        )
    """)

    kursor.execute("""
        CREATE TABLE IF NOT EXISTS accessories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sifra TEXT UNIQUE NOT NULL,
            naziv TEXT NOT NULL,
            stanje REAL DEFAULT 0
        )
    """)

    kursor.execute("""
        CREATE TABLE IF NOT EXISTS brtve (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sifra TEXT UNIQUE NOT NULL,
            naziv TEXT NOT NULL,
            pakiranje REAL NOT NULL,
            jedinica TEXT NOT NULL,
            stanje REAL DEFAULT 0
        )
    """)

    kursor.execute("""
        CREATE TABLE IF NOT EXISTS rezervacije (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sifra TEXT NOT NULL,
            boja TEXT DEFAULT '',
            sekcija TEXT NOT NULL,
            kolicina REAL NOT NULL,
            projekt TEXT NOT NULL,
            datum TEXT NOT NULL
        )
    """)

    veza.commit()
    veza.close()


if __name__ == "__main__":
    kreiraj_bazu()
    print("Reynaers baza kreirana!")