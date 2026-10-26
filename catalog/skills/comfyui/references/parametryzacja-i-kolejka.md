---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/parametryzacja-i-kolejka.md
temat: "Parametryzacja przepływu (podmiana pól grafu JSON skryptem), plan zadań w pliku JSONL i kolejka wielu zadań z postępem i recepturami"
---
# Parametryzacja przepływu i kolejka zadań

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy ten sam przepływ ma pójść z różnymi tekstami, ziarnami, rozmiarami albo obrazami wejściowymi, albo gdy zleceń jest kilka i mają się policzyć jedno po drugim bez Twojego pilnowania.

## Zasada: graf jest szablonem, zadanie to lista podmian

Graf w `assets/` zostaje nietknięty. Każde zadanie to ten sam szablon z kilkoma podmienionymi polami. Skutki: jedno miejsce poprawki, receptura zadania to szablon plus lista podmian,
a seria wariantów różni się tym, czym ma się różnić (ziarno, kierunek), a nie przypadkowo.

Pola do podmiany wskaż skryptem, zamiast zgadywać numery węzłów:

```bash
python3 "$SKILL_DIR/scripts/przeplyw.py" parametry "$SKILL_DIR/assets/graf-z-image-inpaint.json"
# 5.text   CLIPTextEncode   "…"        tekst
# 8.seed   KSampler         42         ziarno
# 8.steps  KSampler         8          kroki
# 11.image LoadImage        "podstawa.png"   obraz wejściowy
```

Numery węzłów w grafach z `assets/` są stałe i opisane w `_plik.opis` każdego pliku: `5` tekst, `7` rozmiar, `8` lub `12` próbnik, `10` lub `14` zapis. Własny graf zapisz tak samo
(numery stałe, rozpoznawalne), bo wtedy plan zadań czyta się bez otwierania grafu.

## Kontrola grafu przed wysłaniem

```bash
python3 "$SKILL_DIR/scripts/przeplyw.py" sprawdz GRAF.json --port "$PORT"
# PROBLEM: węzeł 2.model_name: wartość 'Real_HAT_GAN.pth' spoza listy (6 pozycji, np. ['1xDeJPG_realplksr_otf.safetensors', …])
# sprawdzono 5 węzłów, problemów: 1
```

Skrypt pyta serwer o każdą klasę węzła i sprawdza: czy klasa istnieje, czy są wszystkie wymagane wejścia, czy odwołania `["id", n]` wskazują istniejące węzły i czy nazwy modeli
są na liście serwera. Pole `image` węzłów `LoadImage` i `LoadImageMask` jest pomijane, bo lista powstaje dopiero po wgraniu pliku. `--offline` sprawdza tylko odwołania, bez serwera.
Kod wyjścia 1 przy problemach, więc sprawdzenie można wstawić przed kolejką.

## Plan zadań

Plik `plan.jsonl`, jedno zadanie w wierszu (wzór: `assets/plan-kolejki-wzor.jsonl`):

| Pole | Znaczenie |
|---|---|
| `graf` | ścieżka szablonu |
| `ustaw` | słownik `"ID.pole": wartość`, np. `{"5.text": "…", "7.width": 512}` |
| `ziarno` | wpisywane do pierwszego `KSampler`; seria wariantów to kilka wierszy z różnym ziarnem |
| `obrazy` | słownik `"ID.pole": "ścieżka.png"`; plik jest wgrywany do serwera (`/upload/image`), a w pole trafia jego nazwa |
| `nazwa` | przedrostek pliku wyniku (`filename_prefix` węzłów `SaveImage`) |

Wiersz zaczynający się od `#` jest pomijany. Podgląd planu bez serwera: `przeplyw.py kolejka plan.jsonl --sucho`.

## Kolejka

```bash
python3 "$SKILL_DIR/scripts/przeplyw.py" kolejka plan.jsonl --port "$PORT" --limit 7200 > receptury.jsonl 2> kolejka.log
```

Skrypt otwiera websocket, wysyła wszystkie zadania naraz (serwer ustawia je w kolejce i liczy po kolei), a potem czeka na komplet: postęp kroków i wyniki idą na stderr (`kolejka.log`),
na stdout po jednym wierszu receptury na zadanie (nazwa, stan, sekundy, pliki, błąd, pełny graf po podmianach). Obrazy leżą w `output/` katalogu zadania.
Zadanie odrzucone przy walidacji (`node_errors`) nie blokuje reszty: jest zapisane ze stanem `odrzucone`, a pozostałe liczą się dalej. Kod wyjścia 1, gdy którekolwiek zadanie nie skończyło się `success`.

Dla zleceń trwających ponad kilka minut uruchom kolejkę w tle i pracuj nad tekstem lub koncepcją; wynik odbierz z `kolejka.log` i `receptury.jsonl`.

## Kolejność w kolejce ma znaczenie

| Decyzja | Powód |
|---|---|
| zadania tego samego modelu obok siebie | zmiana modelu to wczytanie nawet kilkunastu GB; kolejność Z-Image, Z-Image, edycja Qwen, edycja Qwen oszczędza dwa wczytania |
| najpierw szkice małe, potem finał | szkic 512 × 320 pokazuje, czy idea działa, zanim zajmiesz serwer na kwadrans |
| zadanie ciężkie (Qwen) w osobnej kolejce, w tle | blokuje serwer na kilkadziesiąt minut; szkice Z-Image czekałyby za nim |
| zmiana tylko jednego pola między wierszami serii | wynik różni się tym polem; dwa pola naraz uniemożliwiają wniosek |

Zatrzymanie: `POST /queue` z `{"delete": ["PROMPT_ID"]}` usuwa czekające zadanie, `POST /interrupt` przerywa liczące się (zob. `references/rest-i-websocket.md`).

## Receptura i powtarzalność

Wiersz receptury zawiera graf po podmianach, więc `jq -c .graf` odtwarza zadanie bez planu. Do karty koncepcji (`assets/karta-koncepcji.yaml`) wpisz plik receptury,
ziarno wybranego wariantu i nazwę modelu. Ziarno daje ten sam obraz tylko przy tym samym rozmiarze, modelu i grafie.

## Powiązane

`references/rest-i-websocket.md` (protokół pod spodem), `references/seria-i-ocena.md` (co zrobić z wynikami serii), `scripts/comfy.py` (prosta seria ziaren jednego grafu).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/parametryzacja-i-kolejka.md`
