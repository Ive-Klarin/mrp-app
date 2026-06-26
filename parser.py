import openpyxl
import re
import glob
import os

SEKCIJE = {"Profiles", "Hardware", "Accessories", "Gaskets"}


def pronadi_stock_listu(folder="."):
    lista = [f for f in glob.glob(os.path.join(folder, "*.xlsx")) 
             if os.path.basename(f).lower().startswith("stock")]
    if len(lista) == 0:
        print("Nisam pronašao Stock List file.")
        return None
    elif len(lista) > 1:
        print(f"Pronašao sam {len(lista)} fileova, ukloni stare.")
        return None
    return lista[0]


def _izvuci_kolicinu_zagrade(tekst):
    """Izvlači broj iz zagrada: '7.6 m (8)' → 8.0, '4 pc (4)' → 4.0"""
    match = re.search(r'\(([\d.]+)\)', str(tekst))
    return float(match.group(1)) if match else None


def _izvuci_kolicinu_pc(tekst):
    """Izvlači broj iz '1 pc' ili '2 Pair' → cijeli broj"""
    match = re.match(r'^(\d+)', str(tekst).strip())
    return float(match.group(1)) if match else None


def citaj_stock_listu(putanja):
    wb = openpyxl.load_workbook(putanja)

    naziv_projekta = ""
    ws_prvi = wb.worksheets[0]
    kandidati = []
    for row in ws_prvi.iter_rows(min_row=1, max_row=5, min_col=12, max_col=20, values_only=True):
        for cell in row:
            if cell and str(cell).strip():
                kandidati.append(str(cell).strip())

# Uzmi najduži tekst kao naziv projekta
    if kandidati:
        naziv_projekta = max(kandidati, key=len)
    
    rezultati = {
        "projekt": naziv_projekta,
        "Profiles": [],
        "Hardware": [],
        "Accessories": [],
        "Gaskets": []
    }
    
    aktivna_sekcija = None

    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            vrijednost = row[1]

            # Preskoci prazne redove
            if vrijednost is None:
                continue

            tekst = str(vrijednost).strip()

            # Provjeri je li ovo naziv sekcije
            if tekst in SEKCIJE:
                aktivna_sekcija = tekst
                continue

            # Preskoci header redove i footer
            if not aktivna_sekcija:
                continue
            if "Quantity" in tekst or "Logikal" in tekst or "Page:" in tekst:
                continue

            # Izvuci sifru
            sifra = row[5]
            if not sifra:
                continue
            sifra = str(sifra).strip()

            # Izvuci kolicinu ovisno o sekciji
            if aktivna_sekcija == "Profiles":
                kolicina = _izvuci_kolicinu_zagrade(tekst)
                boja = str(row[7]).strip() if row[7] else ""
                if kolicina:
                    rezultati["Profiles"].append({
                        "sifra": sifra,
                        "kolicina": kolicina,
                        "boja": boja
                    })

            elif aktivna_sekcija == "Hardware":
                kolicina = _izvuci_kolicinu_pc(tekst)
                boja = str(row[7]).strip() if row[7] else ""
                if kolicina:
                    rezultati["Hardware"].append({
                        "sifra": sifra,
                        "kolicina": kolicina,
                        "boja": boja
                    })

            elif aktivna_sekcija in ("Accessories", "Gaskets"):
                kolicina = _izvuci_kolicinu_zagrade(tekst)
                if not kolicina:
                    kolicina = _izvuci_kolicinu_pc(tekst)
                if kolicina:
                    rezultati[aktivna_sekcija].append({
                        "sifra": sifra,
                        "kolicina": kolicina
                    })

    return rezultati


if __name__ == "__main__":
    putanja = pronadi_stock_listu()
    if putanja:
        podaci = citaj_stock_listu(putanja)
        print(f"Projekt: {podaci['projekt']}")
        for sekcija, stavke in podaci.items():
            if sekcija == "projekt":
                continue
            print(f"\n--- {sekcija} ({len(stavke)}) ---")
            for s in stavke:
                print(s)