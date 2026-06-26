import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
import os
from datetime import datetime


def exportaj_narudzbu(narudzba, proizvodac, output_folder="."):
    if not narudzba:
        print("Nema ništa za naručiti.")
        return

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Narudžba"

    # Zaglavlje
    ws["A1"] = "Sekcija"
    ws["B1"] = "Šifra"
    ws["C1"] = "Boja"
    ws["D1"] = "Količina za naručiti"
    ws["E1"] = "Napomena"

    # Stil zaglavlja
    header_font = Font(bold=True)
    header_fill = PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")
    for col in ["A", "B", "C", "D", "E"]:
        ws[f"{col}1"].font = header_font
        ws[f"{col}1"].fill = header_fill
        ws[f"{col}1"].alignment = Alignment(horizontal="center")

    # Podaci
    red = 2
    for stavka in narudzba:
        ws[f"A{red}"] = stavka["sekcija"]
        ws[f"B{red}"] = stavka["sifra"]
        ws[f"C{red}"] = stavka.get("boja", "")
        ws[f"D{red}"] = stavka["naruci"]
        ws[f"E{red}"] = stavka["napomena"]
        red += 1

    # Širina stupaca
    ws.column_dimensions["A"].width = 15
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 22
    ws.column_dimensions["E"].width = 30

    # Naziv fajla s datumom i proizvođačem
    datum = datetime.now().strftime("%Y-%m-%d_%H-%M")
    naziv = f"narudzba_{proizvodac}_{datum}.xlsx"
    putanja = os.path.join(output_folder, naziv)

    wb.save(putanja)
    print(f"Narudžba exportana → {naziv} ({red - 2} artikla)")
    return putanja