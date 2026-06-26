import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
import os
from datetime import datetime


def exportaj_narudzbu(narudzba, proizvodac, projekt, output_folder="."):
    if not narudzba:
        print("Nema ništa za naručiti.")
        return None

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Narudžba"

    # Naslov
    ws["A1"] = f"Narudžba materijala — {projekt}"
    ws["A1"].font = Font(bold=True, size=13)
    ws.merge_cells("A1:E1")
    ws["A2"] = f"Proizvođač: {proizvodac.upper()}   |   Datum: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
    ws.merge_cells("A2:E2")

    # Zaglavlje
    zaglavlje = ["Sekcija", "Šifra", "Boja", "Količina za naručiti", "Napomena"]
    for col, naziv in enumerate(zaglavlje, 1):
        cell = ws.cell(row=4, column=col, value=naziv)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")
        cell.alignment = Alignment(horizontal="center")

    # Podaci
    for red, stavka in enumerate(narudzba, 5):
        ws.cell(row=red, column=1, value=stavka["sekcija"])
        ws.cell(row=red, column=2, value=stavka["sifra"])
        ws.cell(row=red, column=3, value=stavka.get("boja", ""))
        ws.cell(row=red, column=4, value=stavka["naruci"])
        ws.cell(row=red, column=5, value=stavka["napomena"])

    # Širine
    ws.column_dimensions["A"].width = 15
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 22
    ws.column_dimensions["E"].width = 35

    datum = datetime.now().strftime("%Y-%m-%d_%H-%M")
    naziv = f"narudzba_{proizvodac}_{datum}.xlsx"
    putanja = os.path.join(output_folder, naziv)
    wb.save(putanja)
    print(f"Narudžba exportana → {naziv} ({len(narudzba)} artikla)")
    return putanja


def exportaj_rezervaciju(rezervacija, proizvodac, projekt, output_folder="."):
    if not rezervacija:
        print("Nema ništa za rezervaciju.")
        return None

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Rezervacija"

    # Naslov
    ws["A1"] = f"Lista za skladište — {projekt}"
    ws["A1"].font = Font(bold=True, size=13)
    ws.merge_cells("A1:E1")
    ws["A2"] = f"Proizvođač: {proizvodac.upper()}   |   Datum: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
    ws.merge_cells("A2:E2")

    # Zaglavlje
    zaglavlje = ["Sekcija", "Šifra", "Boja", "Količina za odvojiti", "Napomena"]
    for col, naziv in enumerate(zaglavlje, 1):
        cell = ws.cell(row=4, column=col, value=naziv)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
        cell.alignment = Alignment(horizontal="center")

    # Podaci
    for red, stavka in enumerate(rezervacija, 5):
        ws.cell(row=red, column=1, value=stavka["sekcija"])
        ws.cell(row=red, column=2, value=stavka["sifra"])
        ws.cell(row=red, column=3, value=stavka.get("boja", ""))
        ws.cell(row=red, column=4, value=stavka["kolicina"])
        ws.cell(row=red, column=5, value=stavka["napomena"])

    # Širine
    ws.column_dimensions["A"].width = 15
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 22
    ws.column_dimensions["E"].width = 40

    datum = datetime.now().strftime("%Y-%m-%d_%H-%M")
    naziv = f"rezervacija_{proizvodac}_{datum}.xlsx"
    putanja = os.path.join(output_folder, naziv)
    wb.save(putanja)
    print(f"Rezervacija exportana → {naziv} ({len(rezervacija)} artikla)")
    return putanja