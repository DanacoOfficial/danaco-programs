---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/diagnosis.md
temat: "Diagnoza błędów środowiska oceny i skryptów paczki: objaw, przyczyna, naprawa"
---
# Diagnoza

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy skrypt oceny kończy się błędem, zwraca puste albo podejrzane liczby, albo działa nieoczekiwanie długo.

## Środowisko i modele

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd z `cuda` albo cichy zły wynik | metryka utworzona bez urządzenia | `pyiqa.create_metric(nazwa, device="cpu")`; skrypty paczki robią to same |
| `torch._C._LinAlgError` w NIQE | obraz zdegenerowany: gładki gradient, jednolite bloki, czarny kadr | oceniaj prawdziwy obraz; plansza z jednolitymi polami nie ma statystyki naturalności |
| na początku TSV stoją wiersze `Loading pretrained model …` | pyiqa pisze komunikaty na stdout | `ocena-obrazu.py` kieruje je na stderr; przy własnym kodzie `contextlib.redirect_stdout(sys.stderr)` albo `grep -P '\t'` |
| próba pobrania wag, brak sieci | domyślne ścieżki bibliotek | jawne ścieżki z `/danaco-nexus/danaco-programs/models/ocena`, `HF_HUB_OFFLINE=1` (ustawia `zgodnosc.py`) |
| HPSv2: `expected … 3 channels` | PNG z kanałem alfa | `Image.open(p).convert("RGB")` (robi `zgodnosc.py`) |
| ImageReward: ostrzeżenie `gemm_4bit_forward` o module `kernels` | brak opcjonalnego modułu | ignoruj, wynik jest poprawny |
| brak pamięci, proces zabity | ImageReward, HPS i LAION naraz (ok. 12 GB) | `zgodnosc.py` ładuje modele po kolei i zwalnia; nie łącz tego z `ocena-estetyki` w tej samej chwili |
| bardzo długo na wsadzie | jeden proces na obraz albo serwer obciążony | wszystkie obrazy jednym wywołaniem; `nice -n 10`; `OMP_NUM_THREADS=4` |

## Mapa uwagi

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `UNISAL:` z końcem komunikatu błędu | brak katalogu `images` albo plik nie jest obrazem | używaj skryptów paczki, które budują katalog tymczasowy; ręcznie: `KATALOG/images/*.png` |
| mapa o innych wymiarach niż zrzut | wejście z kanałem alfa lub miniaturą | skrypty konwertują do RGB; mapa ma wymiary wejścia |
| bardzo wysokie `uwaga_cta` na pustej stronie | średnia mapy bliska zera | miary uwagi tylko względnie, między wariantami (`references/mapa-uwagi.md`) |

## Zrzuty

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `zrzut-ramki.mjs`: brak silnika przeglądarki | zmienna `PLAYWRIGHT_BROWSERS_PATH` wskazuje katalog bez Chromium | skrypt wraca do `/danaco-nexus/danaco-programs/web/playwright`; sprawdź ścieżkę |
| zrzut bez kroju strony, fałszywa regresja | zrzut przed załadowaniem kroju | skrypt czeka na `networkidle` i `document.fonts.ready`; strony z modułami ES i `fetch` wymagają serwera HTTP, nie `file://` |
| plik `.json` bez `naglowek` | na stronie nie ma `h1` ani `h2` w pierwszym ekranie | podaj `--cel SELEKTOR` albo uzupełnij `.json` ręcznie |
| `ocena-ekranu.py` bez miar uwagi i kontrastu | brak pliku `.json` obok PNG | wygeneruj PNG przez `zrzut-ramki.mjs` |
| `przepelnienie_px` większe od 0 mimo poprawnej strony | element wystaje w kontenerze, którego `overflow-x` nie jest `auto`, `scroll`, `hidden` ani `clip` | obejrzyj zrzut; popraw układ albo nadaj kontenerowi przewijanie |

## Porównania i znaki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `regresja-wizualna.py` kod 2 `wymiary … różne` | różne szerokości okna albo długość strony | te same `--szer` i `--wys`, zrzut pierwszego ekranu |
| `ssimulacra2` pusty wynik w regresji | program nieobecny w `PATH` albo różne wymiary | `ssimulacra2` jest w `/danaco-nexus/danaco-programs/bin`; kolumna pokaże `nan`, pozostałe liczby są ważne |
| `test-znaku.py`: `resvg:` z komunikatem | niepoprawny SVG; komentarz zawierający `--` w XML | popraw plik; w komentarzach XML nie wolno `--` |
| napis w SVG znika w teście znaku | `resvg` nie ma kroju z `font-family` | zamień tekst na krzywe albo podaj prawdziwy krój (`resvg`: `--sans-serif-family`) |
| `test-znaku.py` PNG bez alfa: sylwetka cała ramka | tło w narożnikach nie jest jednolite | wyeksportuj znak na przezroczystym tle albo przekaż `--tlo` i PNG z alfą |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/diagnosis.md`
