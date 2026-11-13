---
skill: cspell
danaco-id: danaco-id-0387
program: cspell
plik: references/configuration-and-dictionaries.md
temat: "Konfiguracja cspell dla polskich tekstów: import konfiguracji serwera, words, trace i suggestions, zgubione ogonki, cspell-esm"
---

# Konfiguracja cspell dla polskich tekstów

## Kiedy czytać ten plik

Czytaj go, gdy `cspell` w projekcie zgłasza dziesiątki błędów w poprawnym polskim tekście, gdy trzeba dopisać nazwy własne i
terminy firmowe, gdy chcesz sprawdzić, w którym słowniku jest dane słowo, albo gdy zgłoszeń jest podejrzanie wiele po wklejeniu
tekstu z innego systemu. Opisano `cspell` 10.3.x ze słownikiem `pl_PL` (SGJP, z odmianą) na danaco-nexus.

## Spis treści

1. Konfiguracja domyślna nakładki
2. Własny cspell.json i pułapka importu
3. Słowa własne
4. Trace i suggestions
5. Zgubione ogonki
6. Pliki, wzorce i kod wyjścia
7. cspell-esm

## 1. Konfiguracja domyślna nakładki

Polecenie `cspell` na serwerze to nakładka. Bez własnej konfiguracji używa pliku `cspell.json` z katalogu `cspell-pl` w
drzewie programów (`/danaco-nexus/danaco-programs/content/cspell-pl/cspell.json`; w rejestrze zapisany jako
`dokumenty/cspell-pl/cspell.json`). Plik zawiera słowniki polski (z odmianą), angielski i SGJP, więc polskie i angielskie
słowa w jednym tekście są przyjmowane naraz. Przykład z prób: tekst „Zażółć gęślą jaźń. Klijent kupił ekspress.” dał
zgłoszenia tylko dla „Klijent” i „ekspress”, a polskie słowa zostały przyjęte; kod wyjścia 1.

## 2. Własny cspell.json i pułapka importu

Jakikolwiek plik `cspell.json` w katalogu (albo opcja `-c`) wyłącza konfigurację domyślną nakładki. Z `"language": "en"` ten sam
tekst miał 22 zgłoszenia zamiast 3, bo wszystkie polskie słowa stały się błędami. Konfiguracja projektu musi importować polską
konfigurację:

```json
{
  "version": "0.2",
  "import": ["/danaco-nexus/danaco-programs/content/cspell-pl/cspell.json"],
  "words": ["Danaco", "Kubernetes"]
}
```

Ścieżka importu musi być bezwzględna. Względna ścieżka ze wzorca (`./program/node_modules/…`) w projekcie kończy się błędem
`Failed to resolve configuration file`. Skrypt `scripts/konfiguracja-projektu.sh` zapisuje taki plik, wybierając istniejącą
ścieżkę polskiej konfiguracji, i dopisuje podane słowa do `words`.

## 3. Słowa własne

Nazwy własne, nazwy marek i terminy firmowe dopisuj do listy `words` w `cspell.json` projektu. Kod wyjścia jest różny od zera
przy każdym nieznanym słowie, więc bez wpisów program nie przejdzie jako kontrola w CI. Zasady:

- dopisuj tylko słowa, które naprawdę są poprawne (nazwy, terminy), nie literówki;
- trzymaj `words` w jednym pliku projektu i wersjonuj go razem z tekstami;
- słowa w różnych formach odmiany dopisuj pojedynczo albo użyj słownika pl_PL, który zna odmianę słów pospolitych.

## 4. Trace i suggestions

```bash
cspell trace usługi          # w którym słowniku jest słowo albo „No matches found”
cspell suggestions usugi     # propozycje poprawki
```

`trace` pomaga rozstrzygnąć spór o poprawność słowa: jeśli słownik pl_PL go zna, jest poprawne w polszczyźnie ogólnej.
`suggestions` podaje najbliższe poprawne wyrazy, co przyspiesza korektę literówek.

## 5. Zgubione ogonki

Duża liczba zgłoszeń w tekście wklejonym z innego systemu to zwykle zgubione ogonki (`uslugi` zamiast `usługi`), a nie
literówki. Napraw kodowanie źródła (UTF-8 z polskimi znakami) zamiast dopisywać te słowa do `words`. Po naprawie kodowania
liczba zgłoszeń powinna spaść do kilku prawdziwych błędów.

## 6. Pliki, wzorce i kod wyjścia

- Wzorce plików podawaj w cudzysłowie (`"src/**/*.{md,mdx,astro,tsx,html}"`), żeby rozwinął je `cspell`, a nie powłoka.
- Wspierane typy plików obejmują Markdown, MDX, Astro, TSX i HTML; w kodzie sprawdzane są komentarze i napisy.
- Kod wyjścia 0 oznacza brak błędów, 1 co najmniej jedno nieznane słowo.
- `--no-progress` wyłącza pasek postępu, co jest potrzebne w skryptach i logach.

## 7. cspell-esm

`cspell-esm` to CSpell bez nakładki, z samymi słownikami angielskimi. Używaj go do projektów z własną, kompletną konfiguracją.
W pozostałych przypadkach używaj `cspell` z nakładką.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cspell` · danaco-id-0387 · plik `references/configuration-and-dictionaries.md`
