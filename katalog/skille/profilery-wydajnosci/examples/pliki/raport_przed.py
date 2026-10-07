import random, re, json
random.seed(1)
def wczytaj(n):
    return [{"id": i, "email": f"user{random.randint(0, n)}@example.com", "kwota": random.random() * 100} for i in range(n)]
def unikalne(rekordy):                       # O(n²): sprawdzanie w liście
    widziane, wynik = [], []
    for r in rekordy:
        if r["email"] not in widziane:
            widziane.append(r["email"]); wynik.append(r)
    return wynik
def suma_kwot(rekordy):
    s = ""
    for r in rekordy:                          # składanie tekstu w pętli
        s += f"{r['kwota']:.2f};"
    return sum(float(x) for x in s.split(";") if x)
def waliduj(rekordy):
    return [r for r in rekordy if re.match(r"^[a-z0-9]+@[a-z]+\.[a-z]+$", r["email"])]
dane = wczytaj(int(__import__("os").environ.get("N", "12000")))
u = unikalne(dane)
print(len(u), round(suma_kwot(u), 2), len(waliduj(u)))
