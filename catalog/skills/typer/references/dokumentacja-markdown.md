---
skill: typer
danaco-id: danaco-id-0902
program: typer
plik: references/dokumentacja-markdown.md
temat: "typer utils docs: generowanie dokumentacji Markdown aplikacji Typer, opcje --name, --output i --title, struktura wyniku, pułapka flagi -o"
---

# Dokumentacja Markdown aplikacji Typer

**Kiedy czytać ten plik.** Sięgnij po niego, gdy chcesz wygenerować README albo sekcję dokumentacji z samej struktury komend i opcji aplikacji Typer, albo gdy zapis dokumentacji kończy się błędem `No such option: -o`. Wyniki sprawdzono 28.09.2026 i 01.10.2026 (typer 0.27.2).

## Polecenie

```
typer PLIK.py utils docs [--name NAZWA] [--output PLIK] [--title TYTUŁ]
```

| Opcja | Działanie |
|---|---|
| `--name NAZWA` | nazwa polecenia pokazywana w dokumentacji |
| `--output PLIK` | zapis do pliku zamiast na standardowe wyjście |
| `--title TYTUŁ` | tytuł dokumentu |

Przykład:

```
typer aplikacja.py utils docs --name moja-appka --output dokumentacja.md
```

## Struktura wyniku

Dokumentacja zawiera:

- nagłówek z nazwą polecenia;
- sekcję **Usage** z przykładowym wywołaniem (`$ moja-appka [OPTIONS] COMMAND [ARGS]...`);
- opcje globalne (`--install-completion`, `--show-completion`, `--help`);
- listę komend;
- osobną sekcję dla każdej komendy z jej `Usage`, argumentami (`[required]`) i opcjami (`[default: 1]`).

Fragment wyniku dla komendy z opcją:

```
## `moja-appka powitaj`

**Usage**:

$ moja-appka powitaj [OPTIONS] {imie}

**Arguments**:

* `imie`: [required]

**Options**:

* `--razy <int>`: [default: 1]
* `--help`: Show this message and exit.
```

## Pułapka: flaga zapisu

- Wyjście zapisuje się flagą `--output`, a nie `-o`.
- Próba `-o PLIK` kończy się błędem `No such option: -o`.
- Sprawdź `typer PLIK utils docs --help` zamiast zgadywać skrót po wzorcu innych narzędzi.

## Jak używać gotowej dokumentacji

- Wynik nadaje się od razu jako README albo sekcja dokumentacji projektu z CLI zbudowanym na Typer.
- Regeneruj plik po każdej zmianie zestawu komend, żeby dokumentacja nie rozjechała się z rzeczywistością.
- Opisy komend w dokumentacji pochodzą z parametru `help` komendy albo jej docstringu; uzupełnij je w kodzie, a nie w wygenerowanym pliku.
- Opcje są pokazane z typami (`<int>`) i wartościami domyślnymi.

## Skąd pochodzą opisy w dokumentacji

- Opis aplikacji pochodzi z parametru `help` w `typer.Typer(help="…")`.
- Opis komendy pochodzi z parametru `help` w `@app.command(help="…")` albo z docstringu funkcji.
- Nazwy argumentów i opcji pochodzą z sygnatury funkcji, a typy (`<int>`) z adnotacji.
- Wartości domyślne opcji pojawiają się jako `[default: …]`, a brak wartości domyślnej jako `[required]`.
- Po zmianie opisu w kodzie wygeneruj dokumentację ponownie, żeby plik nie zawierał starego tekstu.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No such option: -o` | skrót nie istnieje | użyj `--output` |
| dokumentacja bez opisów komend | brak `help` i docstringów | dodaj `help="…"` w `@app.command` |
| dokumentacja z nieaktualną listą komend | plik nie został wygenerowany ponownie | uruchom `utils docs` po zmianie kodu |
| nazwa polecenia w dokumentacji to nazwa pliku | brak `--name` | podaj `--name` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typer` · danaco-id-0902 · plik `references/dokumentacja-markdown.md`
