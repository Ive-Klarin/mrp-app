from parser import citaj_gaskets, provjeri_listu, exportaj_narudzbu

putanja = "Stock_List_from_6_4_2026.xlsx"

print("Čitam stock listu iz Logikala...")
stavke = citaj_gaskets(putanja)
print(f"Pronađeno {len(stavke)} brtvi\n")

provjeri_listu(stavke)
exportaj_narudzbu(stavke)