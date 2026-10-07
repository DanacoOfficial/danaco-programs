from dataclasses import dataclass
from typing import Optional

@dataclass
class Klient:
    nazwa: str
    nip: Optional[str] = None

def dlugosc_nip(k: Klient) -> int:
    return len(k.nip)                       # 1: Optional bez sprawdzenia None

def rabat(kwota: float, procent: int) -> float:
    return kwota * procent / 100

wynik = rabat("100", 5)                     # 2: str zamiast float

def nazwa_duza(k: Klient) -> str:
    return k.nazwaa.upper()                 # 3: literówka w atrybucie

def kategoria(kwota: float) -> str:
    if kwota > 1000:
        return "duża"                       # 4: brak return w drugiej ścieżce

class Baza:
    def zapisz(self, dane: dict[str, int]) -> None: ...

class Plik(Baza):
    def zapisz(self, dane: str) -> None: ...   # 5: niezgodne nadpisanie (LSP)

lista: list[int] = [1, 2, "3"]              # 6: zły element listy
