import json
from faker import Faker

f = Faker("pl_PL")
Faker.seed(123)

klienci = []
for _ in range(5):
    klienci.append({
        "nazwa_firmy": f.company(),
        "nip": f.nip(),
        "regon": f.regon(),
        "adres": f.address(),
        "email": f.company_email(),
        "telefon": f.phone_number(),
        "osoba_kontaktowa": f.name(),
    })

with open("klienci.json", "w", encoding="utf-8") as fh:
    json.dump(klienci, fh, ensure_ascii=False, indent=2)
print("zapisano", len(klienci), "klientow")
