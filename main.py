from parser import pronadi_stock_listu, citaj_stock_listu
from logika import obradi_stock_listu
from export import exportaj_narudzbu

# Odabir proizvođača
print("Odaberi proizvođača: feal / schuco / wicona / reynaers")
proizvodac = input("Proizvođač: ").strip().lower()

if proizvodac not in ("feal", "schuco", "wicona", "reynaers"):
    print("Nepoznat proizvođač.")
    exit()

# Pronađi stock listu
putanja = pronadi_stock_listu()
if not putanja:
    exit()

# Čitaj i obradi
print(f"\nČitam stock listu: {putanja}")
podaci = citaj_stock_listu(putanja)

for sekcija, stavke in podaci.items():
    print(f"  {sekcija}: {len(stavke)} artikala")

# Usporedi s bazom i rezerviraj
print(f"\nUspoređujem s bazom ({proizvodac})...")
narudzba = obradi_stock_listu(podaci, proizvodac)

# Export
exportaj_narudzbu(narudzba, proizvodac)