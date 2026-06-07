from parser import citaj_gaskets, provjeri_listu, exportaj_narudzbu, pronadi_najnoviji_fajl

putanja = pronadi_najnoviji_fajl()

print("Čitam stock listu iz Logikala...")
stavke = citaj_gaskets(putanja)
print(f"Pronađeno {len(stavke)} brtvi\n")

provjeri_listu(stavke)
exportaj_narudzbu(stavke)