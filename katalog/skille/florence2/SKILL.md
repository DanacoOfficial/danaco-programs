---
name: florence2
description: "Florence-2 large (Microsoft, MIT) lokalnie na CPU: model wizyjny do opisu obrazu (krótki, szczegółowy, bardzo szczegółowy), wykrywania obiektów z ramkami, znajdowania ramki dla frazy (grounding), opisów regionów i OCR z ramkami. Wyniki po angielsku, ramki w JSON we współrzędnych oryginalnego obrazu. OBOWIĄZKOWO użyj przy zleceniach: opisz zdjęcie, zrób alt-tekst, co jest na obrazie, katalogowanie i tagowanie zdjęć, znajdź na zdjęciu logo albo produkt i podaj współrzędne, ramki obiektów do kadrowania. Działa bez chmury i bez klucza. Nie do polskiego OCR (paddleocr, tesseract), nie do pytań o obraz (moondream), nie do rozpoznawania marek i osób, bo model zmyśla nazwy własne."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Model Florence-2 large: MIT; transformers: Apache-2.0; PyTorch: BSD-3-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie florence2; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0034
  program: florence2
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "Florence-2 large"
---

# florence2: opis obrazu, obiekty, grounding i OCR

Polecenie `florence2` uruchamia lokalnie model Florence-2 large (Microsoft, 2024), jeden model
wizyjno-językowy o 0,77 mld parametrów, sterowany tokenem zadania. Ten sam model opisuje obraz,
wykrywa obiekty, szuka ramki dla podanej frazy, opisuje regiony i czyta tekst. Na serwerze
danaco-nexus działa jako krótki skrypt nad `transformers` 5.17 i torch 2.14 (CPU): bez sieci, bez
klucza, bez zapisów do `$HOME`.

Ten plik jest rdzeniem paczki. Tabele wyników, ustawienia środowiska, pomiary jakości OCR i
szczegółowe pułapki leżą w plikach z sekcji „Pliki paczki”.

## 1. Kiedy florence2, a kiedy inny program

Mocne strony:

- szkic alt-tekstu i opisów do katalogowania zdjęć (krótki opis w około 4 s, szczegółowy w 7–9 s);
- precyzyjny grounding frazy: „the cat's eyes” daje osobne ramki każdego oka, „spoon” daje ramkę
  łyżki. Nadaje się do automatycznego kadrowania, znajdowania produktu lub logo i masek dla
  `iopaint` oraz `sam3`;
- ramki obiektów w JSON w pikselach oryginalnego obrazu (zadania `od`, `regiony`, `fraza`);
- OCR z ramkami linii (`ocr-ramki`) dla napisów na plakatach, zrzutach i banerach;
- praca w pełni offline z modelu na dysku.

Kiedy nie używać:

| Zadanie | Wybór |
|---|---|
| polski tekst z dokumentu lub skanu | `paddleocr`, `tesseract -l pol`, `ocr-vlm` |
| odpowiedź na pytanie o obraz („jaki kolor ma…”) | `moondream` |
| opis po polsku wprost | `florence2` i tłumaczenie (`translateLocally`, `argos-translate`) |
| rozpoznanie marki, logo, osoby, miejsca | żaden: model zmyśla nazwy własne |
| dokładne maski piksel po pikselu | `sam3` (ramka z florence2 jako podpowiedź), `rembg`, `transparent-background` |
| dokumenty z układem i tabele | `docling` |
| ocena estetyki i jakości zdjęcia | `ocena-estetyki` |

## 2. Uruchamianie na serwerze

```bash
florence2 OBRAZ [--zadanie ZADANIE] [--tekst FRAZA] [--watki N]
```

- Polecenie `florence2` to nakładka `/danaco-nexus/danaco-programs/bin/florence2`. Ustawia `HF_HUB_OFFLINE=1`,
  `TRANSFORMERS_VERBOSITY=error` i `PYTHONWARNINGS=ignore` oraz uruchamia skrypt
  `/danaco-nexus/danaco-programs/obraz/florence2/program/florence2.py` w środowisku `python-obrazy`
  (`/danaco-nexus/danaco-programs/obraz/python-obrazy/srodowisko/bin/python`).
- Model leży w `/danaco-nexus/danaco-programs/modele/obraz/florence-2-large-hf/` (1,5 GB, tylko do odczytu).
  Inny katalog modelu wskazuje zmienna `FLORENCE2_MODEL`.
- Wynik trafia na standardowe wyjście (tekst albo JSON), czas zadania na stderr w postaci
  `[zadanie, X s]`. Dlatego w potokach dodawaj `2>/dev/null`.
- Program nie ma opcji `--version`; wersje: transformers 5.17.0, torch 2.14.0+cpu.
- Zasoby: około 5,0 GB pamięci RSS i około 6 rdzeni przez kilka sekund. Uruchamiaj pojedynczo.

Szczegóły środowiska, piaskownicy i generacji: `references/zadania-i-srodowisko.md`.

## 3. Zadania

| `--zadanie` | Co robi | Postać wyniku |
|---|---|---|
| `krotki-opis` | jedno zdanie | tekst |
| `opis` | 2–4 zdania | tekst |
| `dlugi-opis` (domyślne) | akapit | tekst |
| `od` | obiekty z ramkami | JSON `bboxes` i `labels` |
| `regiony` | gęste opisy regionów | JSON `bboxes` i `labels` |
| `fraza` z `--tekst "…"` | ramka dla frazy | JSON `bboxes` i `labels` |
| `ocr` | tekst z obrazu | linie rozdzielone znakiem nowej linii |
| `ocr-ramki` | linie tekstu z czworokątami | JSON `quad_boxes` i `labels` |

Generacja jest deterministyczna: ten sam obraz daje zawsze ten sam wynik. Opcja `--tekst` działa
tylko dla zadania `fraza` i musi być po angielsku. Wielkość obrazu wejściowego nie ma znaczenia,
bo model zawsze widzi obraz przeskalowany do 768 × 768 (bez zachowania proporcji).

## 4. Przepisy

Wszystkie przepisy tworzą dane wejściowe same. Zmienna `PY` wskazuje Pythona środowiska obrazów.
Wyniki modelu zależą od obrazu, więc wiersze `# oczekiwane:` dotyczą wyłącznie postaci wyniku,
która wynika z opisu zadania, albo sprawdzenia, że plik powstał.

**Krótki opis: podpis, nazwa pliku, tag**

```bash przepis
magick rose: -resize 400% roza.png
florence2 roza.png --zadanie krotki-opis 2>/dev/null > opis.txt
test -s opis.txt && echo opis-zapisany
# oczekiwane: opis-zapisany
```

**Obiekty z ramkami w JSON**

```bash przepis
magick rose: -resize 400% roza.png
florence2 roza.png --zadanie od 2>/dev/null > od.json
/usr/bin/grep -o '"bboxes"' od.json
# oczekiwane: "bboxes"
```

**Ramka dla frazy (grounding): znajdź element na obrazie**

```bash przepis
magick rose: -resize 400% roza.png
florence2 roza.png --zadanie fraza --tekst "a rose" 2>/dev/null > fraza.json
/usr/bin/grep -o '"bboxes"' fraza.json
# oczekiwane: "bboxes"
```

**OCR napisu bez polskich znaków**

```bash przepis
magick -size 600x120 xc:white -font DejaVu-Sans-Bold -pointsize 36 -fill black \
  -gravity center -annotate +0+0 "Start misji 2026" plakat.png
florence2 plakat.png --zadanie ocr 2>/dev/null > tekst.txt
test -s tekst.txt && echo tekst-zapisany
# oczekiwane: tekst-zapisany
```

**OCR z ramkami linii**

```bash przepis
magick -size 600x120 xc:white -font DejaVu-Sans-Bold -pointsize 36 -fill black \
  -gravity center -annotate +0+0 "Faktura nr 123" faktura.png
florence2 faktura.png --zadanie ocr-ramki 2>/dev/null > ramki.json
/usr/bin/grep -o '"quad_boxes"' ramki.json
# oczekiwane: "quad_boxes"
```

**Wiele obrazów jednym ładowaniem modelu**

```bash przepis
PY=/danaco-nexus/danaco-programs/obraz/python-obrazy/srodowisko/bin/python
magick rose: -resize 400% roza.png
magick -size 300x200 gradient:white-blue gradient.png
HF_HUB_OFFLINE=1 "$PY" "$SKILL_DIR/scripts/florence2_wsad.py" roza.png gradient.png \
  --zadania krotki-opis --beams 1 2>/dev/null > opisy.jsonl
/usr/bin/grep -c '"wynik"' opisy.jsonl
# oczekiwane: 2
```

**Podgląd ramek na obrazie**

```bash przepis
PY=/danaco-nexus/danaco-programs/obraz/python-obrazy/srodowisko/bin/python
magick -size 200x200 xc:white obraz.png
echo '{"bboxes": [[10, 10, 120, 100]], "labels": ["obiekt"]}' > od.json
"$PY" "$SKILL_DIR/scripts/rysuj_ramki.py" obraz.png od.json podglad.png
# oczekiwane: 1 ramek
```

**Odsetek błędów OCR względem wzorca**

```bash przepis
printf 'Wyprzedaż -40%%\n' > wzorzec.txt
printf 'Wyprzedaz -40%%\n' > wynik.txt
python3 "$SKILL_DIR/scripts/cer.py" wzorzec.txt wynik.txt
# oczekiwane: CER 7.1%
```

**Alt-tekst po polsku: łańcuch florence2 i tłumaczenia**

```bash przepis-bez-uruchomienia
# powód: wynik zależy od modelu tłumaczącego en-pl-tiny w translateLocally i od treści zdjęcia
florence2 zdjecie.jpg --zadanie opis 2>/dev/null | translateLocally -m en-pl-tiny
```

Wynik jest szkicem do redakcji: tłumaczenie bywa nieporadne gramatycznie. Skróć je do jednego lub
dwóch zdań i usuń zwroty typu „Obraz pokazuje”.

**Drobny tekst w długim pasku: obejście kaflem**

```bash przepis-bez-uruchomienia
# powód: wymaga paska z drobnym drukiem (około 900 x 60 px), którego paczka nie zawiera
florence2 drobny.png --zadanie ocr 2>/dev/null
magick drobny.png -depth 8 -crop 450x60+0+0 +repage -resize 200% \
  -background white -gravity center -extent 900x300 PNG24:kafel.png
florence2 kafel.png --zadanie ocr 2>/dev/null
```

## 5. Najczęstsze pułapki

1. Polskie znaki w OCR znikają (Wyprzedaż zamienia się w Wyprzedaz). Polski tekst czytaj w
   `paddleocr` albo `tesseract -l pol`.
2. Frazy dla zadania `fraza` po polsku nie działają: model zwraca ramki prawie całego obrazu.
   Frazy zawsze po angielsku.
3. Obraz jest skalowany do 768 × 768 bez zachowania proporcji, więc drobny tekst w długich paskach
   ginie. Długie paski i panoramy tnij na kafle o proporcjach od 1:1 do 3:1.
4. Model zmyśla nazwy własne (logo opisał jako „Instagram logo”). Z opisów usuwaj każdą nazwę
   własną, której nie potwierdza kontekst zadania.
5. Zadanie `od` potrafi pominąć główny obiekt kadru. Gdy wiesz, czego szukasz, użyj `fraza`; gdy nie,
   użyj `regiony`.
6. Szczegóły kolorów między zadaniami bywają sprzeczne. Sprawdzaj je na obrazie.
7. Ramka pokrywająca ponad 90% obrazu w wyniku `fraza` oznacza, że model nie znalazł frazy.
8. Proces potrzebuje około 5 GB pamięci; w piaskownicy z limitem poniżej 6 GB zostanie zabity.

Pełny katalog pułapek z przykładami: `references/jakosc-i-pulapki-opisow.md`
oraz `references/ocr-i-polskie-znaki.md`.

## 6. Weryfikacja wyniku

- Ramki: narysuj je skryptem `rysuj_ramki.py` i obejrzyj podgląd; liczbę obiektów daje
  `jq '.bboxes|length'`.
- Opis: porównaj wzrokowo kolory, liczby i nazwy własne z obrazem.
- JSON parsuj z ostatniej linii standardowego wyjścia; czas zadania jest na stderr.
- Alt-tekst według WCAG: co jest na obrazie i po co (kontekst strony), zwykle do 125 znaków, bez
  zwrotu „zdjęcie przedstawia”.

## 7. Łączenie z innymi programami

Alt-teksty dla strony: wsad opisów, tłumaczenie `translateLocally -m en-pl-tiny`, redakcja, wpis do
`alt`. Katalogowanie: `krotki-opis` jako tytuł, `od` jako lista obiektów, zapis metadanych przez
`exiftool`. Kadrowanie na produkt: ramka z `fraza`, potem `magick -crop`. Maski: ramka z `fraza`,
potem `sam3`. Szczegóły: `references/wsad-wydajnosc-integracje.md`.

## 8. Licencja programu

Model Florence-2 large (`microsoft/Florence-2-large`, wariant `-hf` natywny dla transformers): MIT
(karta modelu na dysku: `license: mit`). Użycie komercyjne jest dozwolone; przy redystrybucji wag
zachowaj informację o licencji. transformers: Apache-2.0, PyTorch: BSD-3-Clause. Wygenerowane
opisy nie podlegają ograniczeniom licencyjnym, ale za ich prawdziwość (nazwy marek, osób)
odpowiada użytkownik.

## Pliki paczki

- [references/zadania-i-srodowisko.md](references/zadania-i-srodowisko.md): sięgnij po parametry
  generacji, czasy zadań, ustawienia środowiska, piaskownicę, zużycie zasobów i przykładowe wyniki.
- [references/ocr-i-polskie-znaki.md](references/ocr-i-polskie-znaki.md): sięgnij, gdy trzeba czytać
  tekst z obrazu, porównać jakość OCR z `tesseract` albo odczytać drobny druk.
- [references/jakosc-i-pulapki-opisow.md](references/jakosc-i-pulapki-opisow.md): sięgnij przy
  redagowaniu opisów i alt-tekstów, wyborze między `od`, `regiony` i `fraza` oraz przy halucynacjach.
- [references/wsad-wydajnosc-integracje.md](references/wsad-wydajnosc-integracje.md): sięgnij, gdy
  przetwarzasz wiele zdjęć, stroisz wątki i beamy albo łączysz `florence2` z innymi programami.
- [scripts/florence2_wsad.py](scripts/florence2_wsad.py): wiele obrazów i zadań przy jednym
  ładowaniu modelu, wynik JSONL.
- [scripts/rysuj_ramki.py](scripts/rysuj_ramki.py): rysuje ramki z wyniku `od`, `regiony`, `fraza`
  i `ocr-ramki` do kontroli wzrokowej.
- [scripts/cer.py](scripts/cer.py): odsetek błędów znaków OCR względem wzorca i liczba polskich znaków.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `florence2` · danaco-id-0034 · plik `SKILL.md`
