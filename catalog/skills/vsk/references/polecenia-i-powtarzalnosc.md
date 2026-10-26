---
skill: vsk
danaco-id: danaco-id-0624
program: vsk
plik: references/polecenia-i-powtarzalnosc.md
temat: "Polecenia vsk, serie wariantów i powtarzalność wyników"
---

# Polecenia vsk, serie wariantów i powtarzalność wyników

## Kiedy czytać ten plik

Czytaj go, gdy generujesz serię wariantów (zakres ziaren, lista parametrów), chcesz odtworzyć wynik co do geometrii, musisz wybrać katalog wyjściowy, pracujesz bez sieci
(`vsk init` pobiera szablon z GitHuba) albo ograniczasz użycie rdzeni na wspólnym serwerze.

## Spis treści

- Polecenia
- Opcje vsk save
- Serie wariantów
- Powtarzalność
- Praca bez sieci i zamknięty katalog domowy
- Dopracowywanie wzoru liczbami

## Polecenia

| Polecenie | Działanie |
|---|---|
| `vsk init [--page-size A5] [--landscape\|--portrait] KATALOG` | nowy projekt z szablonu pobieranego z GitHuba; pyta o orientację, więc w skryptach `echo n \| vsk init …` |
| `vsk run [PLIK\|KATALOG]` | podgląd interaktywny z przeładowaniem; bez okna na serwerze bezużyteczny |
| `vsk save [PLIK\|KATALOG]` | główne polecenie na serwerze: renderuje i zapisuje SVG do `output/` |

## Opcje vsk save

| Opcja | Znaczenie |
|---|---|
| `-s N` lub `-s PIERWSZE..OSTATNIE` | ziarno albo zakres ziaren (jeden plik na ziarno) |
| `-p NAZWA WARTOŚĆ` | parametr: `40`, `10,40,80` albo `0..100..10`; powtarzalne, wynik to iloczyn kartezjański |
| `-n NAZWA` | nazwa pliku wynikowego bez rozszerzenia (nie liczba wariantów) |
| `-c KONFIG` | zapisana konfiguracja parametrów (nazwa albo plik JSON) |
| `-d KATALOG` | katalog wyjściowy; musi istnieć |
| `-m` | wymusza wieloprocesowość; domyślnie włącza się sama powyżej 4 plików i zajmuje wszystkie rdzenie |

Nazwy plików składają się z nazwy szkicu, parametrów i ziarna (`kola_testowe_liczba_10_s0.svg`). Na wspólnym serwerze przy większych seriach dodaj `nice -n 10`;
wieloprocesowość wyłącza zmienna `VSK_MULTIPROCESSING=0`.

## Serie wariantów

`vsk save -s 0 --param liczba 10,40,80 .` daje trzy pliki w jednym przebiegu (1,4 s; renderowanie geometrii jest praktycznie darmowe, dominuje start interpretera). Rozmiar plików rośnie
w przybliżeniu liniowo z liczbą elementów (10 elementów: 18 KB, 40: 70 KB, 80: 140 KB). Do wyboru najlepszego wariantu zrób siatkę podglądów: `magick` rasteryzuje SVG, a `montage` składa arkusz.

## Powtarzalność

To samo `-s` daje identyczną geometrię: dwa przebiegi `vsk save -s 0 -n dup1` i `-n dup2` różnią się wyłącznie znacznikiem `<dc:date>`. Porównanie:
`diff <(grep -v dc:date a.svg) <(grep -v dc:date b.svg)` ma być puste. Zapisuj ziarno i parametry razem z plikiem wynikowym.

## Praca bez sieci i zamknięty katalog domowy

`vsk init` woła `cookiecutter`, który klonuje szablon z GitHuba; bez sieci kończy się `CalledProcessError … 128` i kodem 1. Szablon tworzy trzy pliki i `scripts/nowy-szkic.sh` składa je lokalnie
(`sketch_NAZWA.py`, `config/.gitignore` z `/*.json`, pusty `output/.gitignore`); `vsk save` działa na takim katalogu identycznie. Nakładka `vsk` kieruje konfigurację cookiecutter do
`$XDG_CACHE_HOME/cookiecutter`, więc zamknięty `~` nie przeszkadza.

## Dopracowywanie wzoru liczbami

Cykl: zmień parametr, `vsk save -s 0 --param liczba START..KONIEC..KROK .`, dla każdego wariantu `vpype-vsketch read plik.svg stat`, wybierz wariant o najlepszym stosunku długości linii do
przejazdów pen-up zamiast oceniać wyłącznie na oko.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vsk` · danaco-id-0624 · plik `references/polecenia-i-powtarzalnosc.md`
