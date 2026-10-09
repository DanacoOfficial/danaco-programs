---
skill: florence2
danaco-id: danaco-id-0034
program: florence2
plik: references/zadania-i-srodowisko.md
temat: "Zadania florence2, parametry generacji, środowisko na serwerze, piaskownica, zasoby i przykładowe wyniki"
---

# Zadania, środowisko i przykładowe wyniki

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy potrzebujesz dokładnej postaci wyniku każdego zadania, orientacyjnych
czasów, informacji o tym, skąd program bierze model i dokąd zapisuje, jak zachowuje się w
piaskownicy `run_program` albo ile pamięci i rdzeni zużywa. Zawiera też przykładowe wyniki z prób
na serwerze, żeby ocenić, czego się spodziewać.

## Zadania i token modelu

| `--zadanie` | Token modelu | Wynik na stdout | Typowy czas zadania |
|---|---|---|---|
| `krotki-opis` | `<CAPTION>` | jedno zdanie | 4 s |
| `opis` | `<DETAILED_CAPTION>` | 2–4 zdania | 6–8 s |
| `dlugi-opis` (domyślne) | `<MORE_DETAILED_CAPTION>` | akapit | 8–13 s |
| `od` | `<OD>` | `{"bboxes": [[x1,y1,x2,y2], …], "labels": […]}` | 4–5 s |
| `regiony` | `<DENSE_REGION_CAPTION>` | jak `od`, etykiety opisowe | 4 s |
| `fraza` z `--tekst "…"` | `<CAPTION_TO_PHRASE_GROUNDING>` | jak `od`, etykiety są fragmentami frazy | 4–5 s |
| `ocr` | `<OCR>` | tekst, linie rozdzielone znakiem nowej linii | 4 s |
| `ocr-ramki` | `<OCR_WITH_REGION>` | `{"quad_boxes": [[x1,y1,…,x4,y4]], "labels": […]}` | 8 s |

Czas całkowity polecenia to około 2 s (start i ładowanie 1,5 GB wag z pamięci podręcznej dysku)
plus czas zadania.

## Parametry generacji

- `num_beams=3`, `max_new_tokens=1024`, bez losowania. Ten sam obraz daje zawsze ten sam wynik.
- Współrzędne ramek są w pikselach oryginalnego obrazu. Skrypt przelicza je z układu 768 × 768, w
  którym model widzi obraz.
- Czworokąty `quad_boxes` mają osiem liczb: cztery wierzchołki po dwie współrzędne.
- Opcja `--tekst` ma znaczenie tylko dla zadania `fraza` i musi być po angielsku.
- Wynik JSON jest zapisany z `ensure_ascii=False`. Parsuj go `jq` z ostatniej linii stdout; czas
  zadania jest na stderr, więc w potokach dodawaj `2>/dev/null`.

## Środowisko na serwerze danaco-nexus

- Polecenie `florence2` to `/danaco-nexus/danaco-programs/bin/florence2`. Nakładka ustawia
  `HF_HUB_OFFLINE=1`, `TRANSFORMERS_VERBOSITY=error`, `PYTHONWARNINGS=ignore` i uruchamia
  `/danaco-nexus/danaco-programs/obraz/python-obrazy/srodowisko/bin/python
  /danaco-nexus/danaco-programs/obraz/florence2/program/florence2.py`.
- Wersje: transformers 5.17.0, torch 2.14.0+cpu (środowisko `python-obrazy`). Architektura
  `Florence2ForConditionalGeneration` jest natywna w transformers, więc nie potrzeba
  `trust_remote_code`. Program nie ma opcji `--version`.
- Model: `/danaco-nexus/danaco-programs/modele/obraz/florence-2-large-hf/` (1,5 GB, plik `model.safetensors`,
  tylko do odczytu). Zmienna `FLORENCE2_MODEL` wskazuje inny katalog modelu, na przykład wariant
  base, gdyby kiedyś trafił na dysk.
- Wątki: opcja `--watki N` albo zmienna `FLORENCE2_WATKI` (domyślnie 8).

## Piaskownica run_program

Piaskownica `run_program` to uruchomienie bez okna, na CPU, z zapisem tylko w katalogu roboczym,
z `HOME` w katalogu roboczym i siecią przez pośrednika. Wynik weryfikacji z `HOME` i `TMPDIR`
ustawionymi w katalogu prób: program działa bez żadnych dodatkowych flag.

- Model ładuje się ze ścieżki lokalnej, więc pamięć podręczna Hugging Face (`~/.cache/huggingface`)
  nie jest używana. Po 21 próbach `find` w `$HOME` nie znalazł żadnego pliku, także po uruchomieniu
  skryptu bez `HF_HUB_OFFLINE`.
- Jedyny zapis to pusty katalog `$TMPDIR/torchinductor_<użytkownik>/` (4 KB, tworzy go PyTorch).
- W skryptach własnych ustawiaj `HF_HUB_OFFLINE=1`, żeby nie powstawały żadne zapytania do
  huggingface.co przez pośrednika.

Sprawdzenie, że program nie zapisuje w katalogu domowym:

```bash
env HOME=$PWD/h TMPDIR=$PWD/h/tmp florence2 zdjecie.jpg --zadanie krotki-opis
find h
```

W katalogu `h/` powinien być tylko pusty `tmp/torchinductor_<użytkownik>/`.

## Zasoby

- Pamięć RSS: około 5,0 GB (pomiar: 4 997 284 kB).
- Procesor: około 6 rdzeni (615% CPU) przez kilka sekund.
- Uruchamiaj pojedynczo; dwie instancje to 10 GB pamięci.
- Pomiar pamięci: `/usr/bin/time -v florence2 zdjecie.jpg --zadanie krotki-opis`, wiersz „Maximum
  resident set size”.

## Przykładowe wyniki z prób

Obrazy próbne: JPG 400 × 267 (kawa, kot, rakieta), PNG z tekstem, logo 192 × 192. Czasy: pierwszy
to zegar ścienny polecenia, drugi czas zadania ze stderr.

**Krótki opis kawy** (6,2 s / 4,2 s): „a cup of coffee on a saucer with a spoon”. Małe litery, bez
kropki.

**Opis kawy** (9,4 s / 7,5 s): „The image shows a cup of espresso sitting on top of a wooden table,
with a saucer and spoon beside it. The cup is filled with a dark liquid, likely espresso, and the
saucer is a light color. The spoon is silver and has a curved handle.”

**Długi opis kawy, zadanie domyślne** (10,4 s / 8,5 s): akapit o kolorze filiżanki (biała z czerwonym
uchem), spodku, łyżce i „rustic and weathered” stole. W opisie zadania `opis` ten sam spodek był
„light color”, tu „red”: szczegóły kolorów między zadaniami bywają sprzeczne.

**Obiekty na zdjęciu kota** (5,7 s / 3,7 s): `{"bboxes": [[0, 0, 357, 264]], "labels": ["cat"]}`.

**Grounding „the cat's eyes”** (7,1 s): sześć ramek, w tym oczy razem `[117,73,308,147]` i każde oko
osobno `[118,74,186,131]` oraz `[260,96,306,146]`, plus ramki całego kota z etykietą „the cat”.
Etykiety są fragmentami frazy, więc wynik filtruj po etykiecie:

```bash
jq '[.labels, .bboxes] | transpose | map(select(.[0]=="eyes"))' fraza.json
```

**Grounding „spoon” na kawie** (7,4 s): `{"bboxes": [[215,42,283,218]], "labels": ["spoon"]}`.

**Regiony na zdjęciu rakiety** (6,3 s):
`{"bboxes": [[193,79,209,254],[43,216,55,266]], "labels": ["rocket","street light"]}`.

**OCR napisu „Start misji 2026”** (6,0 s / 3,9 s): odczytany dokładnie. Napisy bez polskich znaków
czyta dobrze.

**Duży obraz wejściowy**: kawa przeskalowana do 1600 px dała „A cup of coffee on a saucer with a
spoon.” w 6,6 s (4,3 s), czyli tak samo jak obraz 400 px. Nie trzeba zmniejszać zdjęć przed opisem,
a ramki wracają we współrzędnych dużego obrazu.

**Wątki:** 4 wątki dały 12,7 s zadania (całość 14,9 s), 16 wątków 8,6 s (10,8 s), domyślne 8 około
8,5 s. Tekst był identyczny. Osiem wątków to rozsądne maksimum na współdzielonym serwerze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `florence2` · danaco-id-0034 · plik `references/zadania-i-srodowisko.md`
