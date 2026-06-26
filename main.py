from parser import pronadi_stock_listu, citaj_stock_listu
from logika import obradi_stock_listu
from export import exportaj_narudzbu, exportaj_rezervaciju

print("=" * 50)
print("       MRP - Obrada Stock Liste")
print("=" * 50)

# Odabir proizvođača
print("\nOdaberi proizvođača:")
print("  1. feal")
print("  2. schuco")
print("  3. wicona")
print("  4. reynaers")
proizvodac = input("\nUpiši naziv: ").strip().lower()

if proizvodac not in ("feal", "schuco", "wicona", "reynaers"):
    print("Nepoznat proizvođač. Zatvaram.")
    exit()

# Pronađi stock listu
putanja = pronadi_stock_listu()
if not putanja:
    exit()

# Čitaj stock listu
print(f"\nČitam: {putanja}")
podaci = citaj_stock_listu(putanja)
print(f"Projekt: {podaci['projekt']}")
print(f"  Profiles:    {len(podaci['Profiles'])} artikala")
print(f"  Hardware:    {len(podaci['Hardware'])} artikala")
print(f"  Accessories: {len(podaci['Accessories'])} artikala")
print(f"  Gaskets:     {len(podaci['Gaskets'])} artikala")

# Obrada
print(f"\nUspoređujem s bazom ({proizvodac})...")
narudzba, rezervacija = obradi_stock_listu(podaci, proizvodac)

print(f"\nRezultat:")
print(f"  Za naručiti:   {len(narudzba)} artikala")
print(f"  Za rezervirati: {len(rezervacija)} artikala")

# Export
print("\nExportiram...")
exportaj_narudzbu(narudzba, proizvodac, podaci["projekt"], output_folder="output/narudzbe")
exportaj_rezervaciju(rezervacija, proizvodac, podaci["projekt"], output_folder="output/rezervacije")

print("\nGotovo!")
print("=" * 50)