---
skill: florence2
danaco-id: danaco-id-0034
program: florence2
plik: references/wsad-wydajnosc-integracje.md
temat: "Przetwarzanie wsadowe, wydajność i łączenie florence2 z innymi programami"
---

# Wsad, wydajność i integracje

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy opisujesz lub katalogujesz wiele zdjęć naraz, gdy trzeba skrócić czas
przetwarzania (wątki, beamy, jedno ładowanie modelu), gdy wynik `florence2` ma zasilić inny program
(alt-teksty, metadane, kadrowanie, maski) albo gdy planujesz potok z kilku programów.

## Wsad: jedno ładowanie modelu

Każde wywołanie `florence2` ładuje 1,5 GB wag, co kosztuje około 2 s. Skrypt
`$SKILL_DIR/scripts/florence2_wsad.py` ładuje model raz i przetwarza wiele plików i zadań.

```bash
PY=/danaco-nexus/danaco-programs/images/python-obrazy/srodowisko/bin/python
HF_HUB_OFFLINE=1 "$PY" "$SKILL_DIR/scripts/florence2_wsad.py" kawa.jpg kot.jpg rakieta.jpg \
  --zadania krotki-opis opis > opisy.jsonl
```

Opcje skryptu: wejścia (pliki albo katalogi), `--zadania` (jedno lub kilka z listy zadań), `--tekst`
(fraza dla zadania `fraza`, po angielsku), `--watki`, `--beams` i `--max-tokenow`. W katalogu
skrypt bierze pliki o rozszerzeniach png, jpg, jpeg, webp, bmp, tif i tiff, posortowane po nazwie.

Każdy wiersz wyniku to obiekt JSON z polami `plik`, `zadanie`, `wynik` i `s` (czas generacji w
sekundach), na przykład:

```json
{"plik": "kot.jpg", "zadanie": "krotki-opis", "wynik": "a close up of a cat with green eyes", "s": 3.9}
```

Pomiar: sześć generacji (trzy obrazy, dwa zadania) zajęło 33,7 s, w tym ładowanie modelu 0,6 s.
Oszczędność to około 2 s na każdym wywołaniu względem pętli po poleceniu `florence2`. Czas ładowania
modelu wypisuje na stderr wiersz `[model: X s]`.

## Szybszy wsad: --beams 1

Opcja `--beams 1` wyłącza przeszukiwanie wiązką. Pomiar na trzech zdjęciach i zadaniu `opis`: 17,1 s
zamiast około 19 s (opis kota 3,9 s wobec 5,5 s). Opisy są krótsze i nieco inne niż przy domyślnych
trzech wiązkach. Nie mieszaj obu ustawień w jednym katalogu, jeśli potrzebujesz jednolitego stylu.

## Wątki i pamięć

- Domyślnie 8 wątków (opcja `--watki` albo zmienna `FLORENCE2_WATKI`). Pomiar: 4 wątki 12,7 s,
  8 wątków około 8,5 s, 16 wątków 8,6 s. Powyżej 8 wątków zysku praktycznie nie ma, więc na
  współdzielonym serwerze zostań przy 8.
- Pamięć: około 5 GB RSS na instancję. Nie uruchamiaj kilku instancji naraz; wsad w jednym procesie
  jest tańszy niż równoległe polecenia.
- Przy długich seriach uruchamiaj przez `nice -n 19` i `timeout`, żeby nie blokować serwera.
- Nie zmniejszaj obrazów przed opisem: czas się nie zmienia, bo model i tak widzi 768 × 768.

## Skracanie czasu: ściąga

| Zabieg | Efekt |
|---|---|
| wsad zamiast pętli po `florence2` | około 2 s oszczędności na obraz |
| `--beams 1` | około 10–30% szybciej, inne sformułowania |
| `krotki-opis` zamiast `dlugi-opis` | 4 s zamiast 8–13 s |
| zmniejszanie obrazów | brak efektu |

## Potoki z innymi programami

### Alt-teksty dla strony

1. `florence2_wsad.py katalog/ --zadania opis` daje JSONL.
2. `jq -r .wynik` wyciąga opisy.
3. `translateLocally -m en-pl-tiny` tłumaczy na polski.
4. Redakcja: usunięcie nazw własnych, skrócenie, poprawki gramatyczne.
5. `typograf` poprawia typografię; wpis do atrybutu `alt`.
6. Kontrola dostępności gotowej strony: `pa11y` albo `axe`.

### Katalogowanie zdjęć

`krotki-opis` jako tytuł lub tag, `od` jako lista obiektów. Opis do metadanych pliku:
`exiftool -XMP-dc:Description="…" plik.jpg`. Do bazy: `sqlite-utils insert`.

### Kadrowanie na produkt

Ramka z `fraza --tekst "the bottle"` daje współrzędne `x1,y1,x2,y2`. Wycięcie:
`magick in.jpg -crop WxH+X+Y +repage out.jpg`, gdzie W = x2 − x1, H = y2 − y1. Dodaj margines
5–10% wokół ramki, bo ramki modelu bywają ciasne.

### Maska obiektu

Ramka z `fraza` trafia do `sam3`, który zwraca dokładną maskę od ramki. Maska służy dalej do
`iopaint` (usunięcie obiektu) albo do `rembg` i `transparent-background` (wycięcie tła).

### Tekst i opis razem

`paddleocr` czyta dokładny polski tekst, a `florence2 --zadanie opis` dodaje kontekst wizualny. Tak
powstaje na przykład opis plakatu z pełną treścią napisów.

### Pytania szczegółowe o obraz

Gdy trzeba zapytać o konkretny szczegół („Is the text readable?”), użyj `llama-mtmd-cli` z modelem Qwen2.5-VL albo Qwen3-VL.

## Sprawdzanie wyniku w potoku

- Ramki: `rysuj_ramki.py` i obejrzenie podglądu; `jq '.bboxes|length'` daje liczbę obiektów.
- Opisy: porównanie wzrokowe kolorów i liczb z obrazem, szczególnie przy automatycznym wsadzie.
- Kody wyjścia i stderr: czas zadania i komunikaty są na stderr, więc nie mieszaj ich z wynikiem
  (`2>/dev/null`) i nie parsuj JSON z mieszanego strumienia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `florence2` · danaco-id-0034 · plik `references/wsad-wydajnosc-integracje.md`
