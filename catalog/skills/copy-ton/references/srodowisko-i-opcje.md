---
skill: copy-ton
danaco-id: danaco-id-0386
program: copy-ton
plik: references/srodowisko-i-opcje.md
temat: "Środowisko i opcje copy-ton: ścieżki, modele, czas pierwszego uruchomienia, wejście, opcje, wynik JSON, współpraca z copy-styl i czytelnosc"
---

# Środowisko i opcje copy-ton

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy uruchamiasz `copy-ton` po raz pierwszy, gdy polecenie trwa długo, gdy potrzebujesz wyniku w
JSON do porównań albo gdy ustalasz miejsce `copy-ton` w całym procesie redakcji tekstu.

## Spis treści

1. Ścieżki i środowisko
2. Czas uruchomienia
3. Wejście
4. Opcje
5. Wynik JSON
6. Miejsce w procesie redakcji
7. Zasoby i prywatność
8. Typowe błędy

## 1. Ścieżki i środowisko

| Rzecz | Wartość |
|---|---|
| Polecenie | `copy-ton`, plik `/danaco-nexus/danaco-programs/bin/copy-ton` |
| Program | `/danaco-nexus/danaco-programs/content/warsztat-copy/program/ton.py` |
| Środowisko | `tresci/nlp-pl` (torch CPU, transformers, sentence-transformers, spaCy `pl_core_news_lg`) |
| Modele | `/danaco-nexus/danaco-programs/models/tekst/copy-ton/` oraz `mmlw-retrieval-roberta-large` |
| Wzorce tonów | `warsztat-copy/dane/reguly/ton-prototypy.json` (10 tonów po 6–7 zdań) |
| Słownik emocji | `warsztat-copy/dane/leksykon.sqlite` (Słowosieć 4.2, plWordNet-emo) |

Wszystko działa lokalnie, bez sieci. Pliki wzorców i słownika są tylko do odczytu; własne wzorce zapisuj w katalogu
projektu i przekazuj przez `--prototypy`.

## 2. Czas uruchomienia

Pierwsze uruchomienie trwa 5–10 sekund (ładowanie modeli), potem około 1 sekundy na tekst. Aby przyspieszyć:

- `--bez-tonu` pomija profil tonu (bez osadzeń MMLW), zostawiając sentyment, emocje i słowa nacechowane;
- wiele wariantów podawaj w jednym pliku z `--warianty`, zamiast uruchamiać polecenie osobno dla każdego;
- ciężkie serie uruchamiaj kolejkowo (`flock`, `nice -n 19`), bo modele zajmują pamięć.

## 3. Wejście

Plik UTF-8, `-` (standardowe wejście) albo `--tekst "..."`. Język jest wykrywany automatycznie; `--en` wymusza
angielski. Z `--warianty` każdy wiersz wejścia to osobny wariant.

## 4. Opcje

| Opcja | Znaczenie |
|---|---|
| `--cel TON` | czy ton docelowy jest w pierwszych dwóch i ma z-wynik powyżej 0,5 (TRAFIA) |
| `--zdania` | wyniki dla pojedynczych zdań |
| `--warianty` | każdy wiersz wejścia to wariant |
| `--prototypy plik.json` | własne wzorce tonu marki |
| `--bez-tonu` | bez profilu tonu (szybciej) |
| `--en` | wymusza język angielski |
| `--json` | wynik w JSON |

Dla dłuższych serii sprawdzaj kod wyjścia każdego uruchomienia i zapisuj wynik do pliku.

## 5. Wynik JSON

```
copy-ton --tekst "Tylko dziś -50%!" --json
```

Wynik JSON służy do porównań wersji w skryptach. Schemat pól sprawdzaj na własnym wyniku, zanim zbudujesz na nim
parser. Poprawność JSON sprawdzisz poleceniem:

```
copy-ton --tekst "Świetna kawa, polecam!" --bez-tonu --json | python3 -c "import json,sys; json.load(sys.stdin)"
```

Do raportów „przed i po” zapisuj wyniki obu wersji do plików JSON.

## 6. Miejsce w procesie redakcji

| Krok | Polecenie | Pytanie |
|---|---|---|
| 1 | `copy-styl` | czy styl jest żywy i konkretny |
| 2 | `czytelnosc` | czy odbiorca zrozumie |
| 3 | `copy-ton` | czy brzmi jak marka |
| 4 | `copy-sprawdz` | czy tekst jest poprawny językowo |
| 5 | `copy-claimy` | czy tekst jest zgodny z prawem reklamy |
| 6 | `typografia-pl` | czy wygląda profesjonalnie |

`copy-ton` jest trzecim krokiem. Szczegółowe polecenia pozostałych kroków mają własne skille.

## 7. Zasoby i prywatność

- Teksty klienta nie opuszczają serwera: modele i słowniki są lokalne.
- Wyniki z tekstami klienta zapisuj w katalogu projektu, nie w `~`.
- Pliki `NAZWA.ton.txt` z `raport-tonu.sh` zawierają wyniki, nie samą treść; usuń je po pracy, jeśli nie są częścią
  raportu.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pierwsze uruchomienie trwa 5–10 s | ładowanie modeli | to norma; `--warianty`, `--bez-tonu` |
| „złość” w neutralnym tekście | model emocji trenowany na tweetach | sentyment i profil tonu jako podstawa |
| `--cel` nie rozpoznaje tonu | zła nazwa | nazwa z listy tonów |
| brak słów nacechowanych | tekst angielski | warstwa tylko dla PL |
| brak pamięci przy wielu uruchomieniach naraz | modele w pamięci | uruchamiaj kolejkowo |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-ton` · danaco-id-0386 · plik `references/srodowisko-i-opcje.md`
