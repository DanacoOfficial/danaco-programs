"""Przydział programów miejsca: które programy katalogu widzi i może uruchomić serwer MCP danaco-programs.

Plik przydziału (JSON) składa `danaco-code-cli` z pola `programy` pliku miejsca i podaje serwerowi w zmiennej
DANACO_ASSIGNMENT (ścieżka do pliku; dawna nazwa zmiennej DANACO_PRZYDZIAL jest nadal przyjmowana):

    {"categories": ["devops", "security"], "programs": ["ffmpeg9"], "all": false}

- `categories`  nazwy całych kategorii katalogu (wielkość liter i polskie znaki bez znaczenia; dawne polskie nazwy
                kategorii, np. `bezpieczenstwo`, `kod`, `dzwiek`, są równoważne nowym: `security`, `code`, `audio`);
- `programs`    nazwy pojedynczych poleceń katalogu, dodawane do kategorii;
- `all`         true: cały katalog, listy są pomijane.

Do zamknięcia zmiany nazw plik może mieć dawne klucze `dziedziny`, `programy`, `wszystkie`; są one równoważne
nowym, a jeśli plik ma oba zestawy, listy się sumują.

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

ENV_VARIABLES = ("DANACO_ASSIGNMENT", "DANACO_PRZYDZIAL")
# Znaki rozdzielające słowa polecenia powłoki: odstępy, operatory, nawiasy, przekierowania, cudzysłowy, podstawienia.
SEPARATORS = re.compile(r"[\s;&|()<>`'\"$]+")
# Dawne polskie nazwy kategorii katalogu -> nazwy obecne (kategorie 3d, ai, danaco, devops i web nie zmieniły nazw).
CATEGORY_RENAMES = {
    "bezpieczenstwo": "security",
    "dane": "data",
    "diagnostyka": "diagnostics",
    "dokumenty": "documents",
    "dzwiek": "audio",
    "grafika": "graphics",
    "kod": "code",
    "mobilne": "mobile",
    "obraz": "images",
    "testy": "tests",
    "wideo": "video",
}


def fold(text: str) -> str:
    """Małe litery bez polskich znaków - „dźwięk” pasuje do „dzwiek”."""
    text = text.lower().replace("ł", "l")
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def category_key(name: str) -> str:
    """Klucz porównania kategorii: forma bez polskich znaków, dawna nazwa zamieniona na obecną."""
    folded = fold(str(name))
    return CATEGORY_RENAMES.get(folded, folded)


@dataclass(frozen=True)
class Assignment:
    all: bool = True
    categories: frozenset[str] = field(default_factory=frozenset)
    programs: frozenset[str] = field(default_factory=frozenset)
    error: str = ""

    @property
    def restricts(self) -> bool:
        return not self.all

    def allows(self, name: str, category: str) -> bool:
        return self.all or name in self.programs or category_key(category) in self.categories

    def outside_assignment(self, command: str, catalog: dict[str, str], aliases: dict[str, str] | None = None) -> list[str]:
        """Programy katalogu (nazwa -> kategoria) użyte w poleceniu powłoki, których przydział nie obejmuje.

        Słowo polecenia liczy się jako program po odcięciu ścieżki (`/…/bin/ffmpeg9` to `ffmpeg9`). Wrapper z `aliases`
        (nazwa wrappera -> pozycja główna) podlega przydziałowi swojej pozycji głównej. To dodatkowa kontrola komunikatu,
        nie granica bezpieczeństwa: granicę stanowi ścieżka poleceń miejsca.
        """
        if self.all:
            return []
        aliases = aliases or {}
        words = {w.rsplit("/", 1)[-1] for w in SEPARATORS.split(command) if w}
        main = {w: aliases.get(w, w) for w in words}
        return sorted(w for w, m in main.items() if m in catalog and not self.allows(m, catalog[m]))


def load(path: str | None) -> Assignment:
    """Przydział z pliku o podanej ścieżce; brak ścieżki daje cały katalog."""
    if not path:
        return Assignment()
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, ValueError) as error:
        return _closed(f"nie da się odczytać pliku przydziału {path}: {error}")
    if not isinstance(data, dict):
        return _closed(f"plik przydziału {path} nie jest obiektem JSON")
    everything = [data[key] for key in ("all", "wszystkie") if key in data]
    if not all(isinstance(value, bool) for value in everything):
        return _closed(f"plik przydziału {path}: pole `all` (dawniej `wszystkie`) musi być prawdą albo fałszem")
    lists: dict[str, list[str]] = {"categories": [], "programs": []}
    for target, keys in (("categories", ("categories", "dziedziny")), ("programs", ("programs", "programy"))):
        for key in keys:
            value = data.get(key, [])
            if not isinstance(value, list) or not all(isinstance(e, str) for e in value):
                return _closed(f"plik przydziału {path}: pole `{key}` musi być listą nazw")
            lists[target] += value
    return Assignment(all=any(everything),
                      categories=frozenset(category_key(c) for c in lists["categories"]),
                      programs=frozenset(lists["programs"]))


def from_environment() -> Assignment:
    for variable in ENV_VARIABLES:
        if os.environ.get(variable):
            return load(os.environ[variable])
    return Assignment()


def _closed(error: str) -> Assignment:
    return Assignment(all=False, error=error)
