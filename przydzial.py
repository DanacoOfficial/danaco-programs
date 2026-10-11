"""Przydział programów miejsca: które programy katalogu widzi i może uruchomić serwer MCP danaco-programs.

Plik przydziału (JSON) składa `danaco-code-cli` z pola `programy` pliku miejsca i podaje serwerowi w zmiennej
DANACO_PRZYDZIAL (ścieżka do pliku):

    {"dziedziny": ["devops", "bezpieczenstwo"], "programy": ["ffmpeg9"], "wszystkie": false}

- `dziedziny`  nazwy całych dziedzin katalogu (wielkość liter i polskie znaki bez znaczenia);
- `programy`   nazwy pojedynczych poleceń katalogu, dodawane do dziedzin;
- `wszystkie`  true: cały katalog, listy są pomijane.

Brak zmiennej albo pusta wartość oznacza cały katalog (sesje, które nie mają przydziału, działają jak dotąd).
Zmienna ustawiona na plik nieczytelny albo niepoprawny daje katalog pusty z opisem błędu: przydział, którego nie da się
odczytać, nie może otwierać dostępu.
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
from dataclasses import dataclass, field

ZMIENNA = "DANACO_PRZYDZIAL"
# Znaki rozdzielające słowa polecenia powłoki: odstępy, operatory, nawiasy, przekierowania, cudzysłowy, podstawienia.
ROZDZIELACZE = re.compile(r"[\s;&|()<>`'\"$]+")


def zloz(tekst: str) -> str:
    """Małe litery bez polskich znaków - „dźwięk” pasuje do „dzwiek”."""
    tekst = tekst.lower().replace("ł", "l")
    return "".join(z for z in unicodedata.normalize("NFKD", tekst) if not unicodedata.combining(z))


@dataclass(frozen=True)
class Przydzial:
    wszystkie: bool = True
    dziedziny: frozenset[str] = field(default_factory=frozenset)
    programy: frozenset[str] = field(default_factory=frozenset)
    blad: str = ""

    @property
    def ogranicza(self) -> bool:
        return not self.wszystkie

    def dopuszcza(self, nazwa: str, dzial: str) -> bool:
        return self.wszystkie or nazwa in self.programy or zloz(dzial) in self.dziedziny

    def poza_przydzialem(self, polecenie: str, katalog: dict[str, str], aliasy: dict[str, str] | None = None) -> list[str]:
        """Programy katalogu (nazwa -> dział) użyte w poleceniu powłoki, których przydział nie obejmuje.

        Słowo polecenia liczy się jako program po odcięciu ścieżki (`/…/bin/ffmpeg9` to `ffmpeg9`). Nakładka z `aliasy`
        (nazwa nakładki -> pozycja główna) podlega przydziałowi swojej pozycji głównej. To dodatkowa kontrola komunikatu,
        nie granica bezpieczeństwa: granicę stanowi ścieżka poleceń miejsca.
        """
        if self.wszystkie:
            return []
        aliasy = aliasy or {}
        slowa = {s.rsplit("/", 1)[-1] for s in ROZDZIELACZE.split(polecenie) if s}
        glowne = {s: aliasy.get(s, s) for s in slowa}
        return sorted(s for s, g in glowne.items() if g in katalog and not self.dopuszcza(g, katalog[g]))


def wczytaj(sciezka: str | None) -> Przydzial:
    """Przydział z pliku o podanej ścieżce; brak ścieżki daje cały katalog."""
    if not sciezka:
        return Przydzial()
    try:
        with open(sciezka, encoding="utf-8") as plik:
            dane = json.load(plik)
    except (OSError, ValueError) as blad:
        return _zamkniety(f"nie da się odczytać pliku przydziału {sciezka}: {blad}")
    if not isinstance(dane, dict):
        return _zamkniety(f"plik przydziału {sciezka} nie jest obiektem JSON")
    wszystkie = dane.get("wszystkie", False)
    if not isinstance(wszystkie, bool):
        return _zamkniety(f"plik przydziału {sciezka}: pole `wszystkie` musi być prawdą albo fałszem")
    listy = {}
    for klucz in ("dziedziny", "programy"):
        lista = dane.get(klucz, [])
        if not isinstance(lista, list) or not all(isinstance(e, str) for e in lista):
            return _zamkniety(f"plik przydziału {sciezka}: pole `{klucz}` musi być listą nazw")
        listy[klucz] = lista
    return Przydzial(wszystkie=wszystkie,
                     dziedziny=frozenset(zloz(d) for d in listy["dziedziny"]),
                     programy=frozenset(listy["programy"]))


def z_otoczenia() -> Przydzial:
    return wczytaj(os.environ.get(ZMIENNA))


def _zamkniety(blad: str) -> Przydzial:
    return Przydzial(wszystkie=False, blad=blad)
