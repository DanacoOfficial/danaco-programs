import csv
from faker import Faker

f = Faker("pl_PL")
Faker.seed(99)

with open("zamowienia.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "klient", "nip", "produkt", "kwota", "data"])
    for i in range(1, 8):
        w.writerow([
            i,
            f.name(),
            f.nip(),
            f.word(),
            f.pydecimal(left_digits=3, right_digits=2, positive=True),
            f.date_this_year(),
        ])
print("zapisano zamowienia.csv")
