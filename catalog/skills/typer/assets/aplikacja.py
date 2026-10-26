# skill: typer
# danaco-id: danaco-id-0902
# program: typer
# plik: assets/aplikacja.py
"""Wzorcowa aplikacja Typer. Użycie: typer aplikacja.py run powitaj Danaco --razy 2"""
import typer

app = typer.Typer(help="Wzorcowa aplikacja z kilkoma komendami.")


@app.command(help="Wypisuje powitanie podaną liczbę razy.")
def powitaj(imie: str, razy: int = 1):
    for _ in range(razy):
        print(f"Czesc, {imie}!")


@app.command(help="Wypisuje pożegnanie.")
def zegnaj(imie: str):
    print(f"Do widzenia, {imie}!")


@app.command(help="Wypisuje sumę dwóch liczb całkowitych.")
def dodaj(a: int, b: int):
    print(a + b)


@app.command(help="Wypisuje iloczyn dwóch liczb pomnożony przez mnożnik.")
def pomnoz(a: int, b: int, mnoznik: int = 1):
    print(a * b * mnoznik)


@app.command(help="Wypisuje różnicę dwóch liczb całkowitych.")
def odejmij(a: int, b: int):
    print(a - b)


@app.command(help="Wypisuje iloraz dwóch liczb z podaną liczbą miejsc po przecinku.")
def podziel(a: float, b: float, miejsca: int = 2):
    if b == 0:
        raise typer.BadParameter("dzielnik nie może być zerem")
    print(f"{a / b:.{miejsca}f}")


# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `typer` · danaco-id-0902 · plik `assets/aplikacja.py`
