---
name: mutool
description: "MuPDF 1.27 (mutool) to szybki silnik PDF, XPS, EPUB i CBZ: prawdziwa redakcja i anonimizacja danych (mutool run ze skryptem JS, także na skanach), rasteryzacja stron do PNG, tekst z pozycjami i krojami (stext.json), łączenie z zakresami stron, zmniejszanie zdjęć (clean z próbkowaniem), wyciąganie fontów i obrazów, ramki stron, audyt rozmiaru, spłaszczanie formularzy. Używaj zawsze, gdy pada: zanonimizuj albo zaczerń dane w PDF, usuń nazwisko lub PESEL z dokumentu, podgląd strony jako obraz, tekst z pozycjami, połącz wybrane strony, dlaczego PDF jest taki duży, wyciągnij obrazy. CMYK z profilem ICC i PDF/A robi gs, a szyfrowanie i bezstratne scalanie qpdf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie mutool; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0420
  program: mutool
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.27.0"
---

# mutool — MuPDF: redakcja, podgląd i szybkie operacje na PDF

Operacje na typowym dokumencie trwają milisekundy. Główna przewaga nad resztą narzędzi serwera to `mutool run`:
skrypty JavaScript z pełnym API dokumentu, w tym **redakcja**, czyli fizyczne usunięcie treści ze strony.

## 1. Kiedy mutool, a kiedy inny program

| Zadanie | Program |
|---|---|
| anonimizacja, usunięcie danych osobowych z PDF | `mutool run scripts/redakcja.js frazy` |
| redakcja obszaru na skanie | `mutool run scripts/redakcja.js obszar` (tryb obrazów 2) |
| podgląd strony, miniatura | `mutool draw` (albo `pdftoppm`) |
| tekst z pozycjami i krojami | `mutool draw -F stext.json` |
| szybkie zmniejszenie zdjęć bez zmiany kolorów | `mutool clean` z próbkowaniem |
| zmniejszenie z kontrolą JPEG, CMYK, PDF/A | `gs` |
| scalanie z zachowaniem zakładek, szyfrowanie, linearyzacja | `qpdf` |
| spady, TrimBox, stemple | `pdfcpu` |
| tekst w układzie kolumn | `pdftotext -layout` |

## 2. Uruchamianie

- Wersja: `mutool -v` (1.27.0; `--version` kończy się kodem 1).
- Kompilacja bez obsługi ICC: przy rasteryzacji pojawia się `warning: ICC support is not available`. Nie blokuje
  pracy, ale kolory CMYK nie są zarządzane profilem; wierne kolory do druku daje `gs`.
- Większość podkomend przyjmuje `-o wyjście`; `clean` przyjmuje wejście i wyjście pozycyjnie
  (`mutool clean [opcje] we.pdf wy.pdf [strony]`).
- Numery stron podaje się po nazwie pliku (`dokument.pdf 1-3`, `N` to ostatnia strona); w nazwie wyniku wielu
  stron potrzebny jest `%d` albo `%02d`.

## 3. Redakcja — co chroni przed wyciekiem

- Czarny prostokąt narysowany na stronie nie usuwa tekstu: nadal kopiuje się go i wyciąga `pdftotext`. Redakcja
  musi usunąć znaki ze strumienia treści — robi to `applyRedactions`.
- Na skanach dane są pikselami obrazu. Tryb obrazów 0 zostawia oryginalny skan w pliku (wyciek przez `pdfimages`),
  tryb 1 usuwa cały obraz strony, tryb 2 zamazuje tylko piksele pod polem — właściwy wybór dla skanów.
- Dane bywają też w metadanych (`Title`, `Author`), zakładkach, komentarzach, załącznikach i warstwie OCR.
- Wyszukiwanie dotyczy dokładnego ciągu: NIP, PESEL i numery kont szukaj w różnych zapisach (ze spacjami i bez).
- Kontrola: `mutool grep` kończy się kodem 1 (brak trafień), `pdftotext` nie zawiera frazy, podgląd pokazuje pola.

## 4. Przepisy

### Przepis 1: anonimizacja fraz w dokumencie z tekstem

```bash przepis
printf '#set text(lang: "pl")\n= Umowa\nZawarta w Gdańsku z Janem Kowalskim, PESEL 85010112345.\n' > u.typ
typst compile u.typ umowa.pdf
mutool run $SKILL_DIR/scripts/redakcja.js frazy umowa.pdf umowa-anon.pdf "Janem Kowalskim" "85010112345"
mutool grep "Kowalskim" umowa-anon.pdf && echo znaleziono || echo brak-frazy
pdftotext umowa-anon.pdf - | grep -c "85010112345" || true
# oczekiwane: zredagowano: 2
# oczekiwane: brak-frazy
# oczekiwane: 0
```

### Przepis 2: redakcja obszaru na skanie bez pozostawienia danych w obrazie

```bash przepis
printf '#set page(width: 15cm, height: 5cm)\nDane klienta: Jan Kowalski\n' > s.typ
typst compile s.typ s.pdf
mutool draw -q -r 150 -o skan.png s.pdf 1 2>/dev/null
convert skan.png -density 150 -units PixelsPerInch skan.pdf
mutool run $SKILL_DIR/scripts/redakcja.js obszar skan.pdf tryb0.pdf 1 0 0 425 142 0
mutool run $SKILL_DIR/scripts/redakcja.js obszar skan.pdf tryb2.pdf 1 0 0 425 142 2
pdfimages -png tryb0.pdf o0
pdfimages -png tryb2.pdf o2
echo "zmienione piksele tryb 0: $(compare -metric AE skan.png o0-000.png null: 2>&1 | cut -d' ' -f1)"
echo "zmienione piksele tryb 2: $(compare -metric AE skan.png o2-000.png null: 2>&1 | cut -d' ' -f1)"
# oczekiwane: zmienione piksele tryb 0: 0
```

Tryb 0 zostawił skan bez zmian (dane do odzyskania przez `pdfimages`); tryb 2 zamazał piksele pod polem.
Współrzędne to punkty od lewego górnego rogu strony (piksel × 72 / DPI).

### Przepis 3: podgląd strony i tekst z krojami

```bash przepis
printf '#set text(lang: "pl")\n= Nagłówek raportu\nTreść akapitu.\n' > r.typ
typst compile r.typ raport.pdf
mutool draw -q -r 150 -o strona_%02d.png raport.pdf 2>/dev/null
file strona_01.png
mutool draw -F stext.json -o strona.json raport.pdf 1 2>/dev/null
python3 -c "import json; l=json.load(open('strona.json'))['pages'][0]['blocks'][0]['lines'][0]; print(l['text'], l['font']['weight'], l['font']['size'])"
# oczekiwane: 1241 x 1754
# oczekiwane: Nagłówek raportu bold
```

W `stext.json` każdy wiersz ma `text`, `bbox` (punkty) i `font` (`name`, `weight`, `size`); rozmiar i grubość
pozwalają odtworzyć hierarchię nagłówków. Pole `family` bywa zgadywane źle — opieraj się na `name`.

### Przepis 4: łączenie z zakresami stron

```bash przepis
printf '= A\n#pagebreak()\n= B\n#pagebreak()\n= C\n' > a.typ
printf '= Regulamin\n' > b.typ
typst compile a.typ oferta.pdf
typst compile b.typ regulamin.pdf
mutool merge -o pakiet.pdf oferta.pdf 2-3 regulamin.pdf
pdfinfo pakiet.pdf | grep Pages
# oczekiwane: Pages:           3
```

Zakładki źródeł nie przechodzą; scalanie z zachowaniem struktury robi `qpdf --empty --pages`.

### Przepis 5: szybkie zmniejszenie zdjęć

```bash przepis
# opcja-spoza-pomocy: --color-image-subsample-method — pomoc mutool clean zapisuje je wzorcem --{color,gray,bitonal}-image-…
# opcja-spoza-pomocy: --color-image-subsample-dpi — jw.
# opcja-spoza-pomocy: --color-image-recompress-method — jw.
convert -size 1800x1200 gradient:navy-orange zdjecie.jpg
printf '#image("zdjecie.jpg", width: 100%%)\n' > k.typ
typst compile k.typ katalog.pdf
mutool clean -gggz -Z --color-image-subsample-method bicubic --color-image-subsample-dpi 150 \
  --color-image-recompress-method jpeg:85 katalog.pdf katalog-maly.pdf
pdfimages -list katalog-maly.pdf | awk 'NR==3 {print "ppi=" $13}'
# oczekiwane: ppi=150
```

Pomiar z 01.10.2026 (katalog 2,74 MB): `clean` 0,26 s, 1,25 MB, SSIM 0,99; `gs` przy 200 ppi i q85 dał 547 KB
przy SSIM 0,97. Wybór: mutool — szybko i wyższa jakość, gs — mniejszy plik. Samo `clean -gggz` nie zmniejsza
zdjęć, a `clean` bez `-z` rozpakowuje strumienie i plik rośnie.

## 5. Inne polecenia

| Polecenie | Zastosowanie |
|---|---|
| `mutool audit -o audyt.html dokument.pdf` | udział fontów, obrazów i treści w rozmiarze pliku |
| `mutool info dokument.pdf` | fonty (osadzone, podzbiór), obrazy, liczba stron |
| `mutool pages dokument.pdf` | ramki MediaBox, TrimBox, BleedBox każdej strony |
| `mkdir zasoby && cd zasoby && mutool extract ../dokument.pdf` | fonty i obrazy do bieżącego katalogu |
| `mutool poster -x 2 -y 2 a1.pdf kafelki.pdf` | plakat na 4 arkusze |
| `mutool bake formularz.pdf plaski.pdf` | spłaszczenie pól formularza |
| `mutool recolor -c gray -o szary.pdf we.pdf` | szarość bez zarządzania kolorem |
| `mutool clean -D -p HASŁO we.pdf wy.pdf` | zdjęcie szyfrowania przy znanym haśle |
| `mutool grep "fraza" *.pdf` | szukanie w wielu PDF (kod 1 = brak trafień) |
| `mutool convert -F txt -o wy.txt we.epub` | tekst z EPUB, XPS, CBZ |

## 6. Błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „zaczernione” dane nadal w `pdftotext` | czarny prostokąt zamiast redakcji | przepis 1 |
| dane ze skanu do odzyskania po redakcji | tryb obrazów 0 | tryb 2 (przepis 2) |
| `zredagowano: 0` mimo widocznego tekstu | inny zapis frazy (spacje, łącznik) | sprawdź zapis w `mutool draw -F txt`; skrypt szuka w `toStructuredText()` |
| `unknown option` w `clean` z `-o` | `clean` ma argumenty pozycyjne | `mutool clean we.pdf wy.pdf` |
| plik po `clean` większy | brak `-z` | `-gggz` |
| kolejne strony nadpisują jeden PNG | brak `%d` w nazwie | `-o strona_%02d.png` |
| `warning: ICC support is not available` | MuPDF bez lcms | ignoruj; kolor do druku przez `gs` |

## 7. Pliki paczki

- `scripts/redakcja.js` — redakcja w dwóch trybach; sięgnij przy usuwaniu danych osobowych z PDF:
  `mutool run redakcja.js frazy we.pdf wy.pdf "fraza" …` usuwa wszystkie wystąpienia fraz na wszystkich stronach
  (obrazy pod polami zamazuje), a `mutool run redakcja.js obszar we.pdf wy.pdf STRONA X0 Y0 X1 Y1 TRYB` usuwa
  prostokąt (punkty od lewego górnego rogu) z trybem obrazów 0 (bez zmian), 1 (usuń obraz) albo 2 (zamaż piksele).
  Wypisuje `zredagowano: N`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mutool` · danaco-id-0420 · plik `SKILL.md`
