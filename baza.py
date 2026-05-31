import sqlite3

def kreiraj_bazu():
    veza = sqlite3.connect("mrp_baza.db")
    kursor = veza.cursor()

    kursor.execute("""
        CREATE TABLE IF NOT EXISTS artikli (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sifra TEXT UNIQUE NOT NULL,
            naziv TEXT NOT NULL,
            pakiranje REAL NOT NULL,
            jedinica TEXT NOT NULL,
            stanje REAL DEFAULT 0
        )
    """)

    veza.commit()
    veza.close()
    print("Baza kreirana!")

kreiraj_bazu()