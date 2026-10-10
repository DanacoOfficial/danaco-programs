---
name: pdfcpu
description: "pdfcpu 0.15 (Go) wykonuje szybkie operacje na gotowych PDF: walidacja relaxed i strict, scalanie i dzielenie, znaki wodne i stemple z numeracją stron (polskie znaki tylko z fontem TrueType, np. Roboto-Regular), ramki druku TrimBox i BleedBox w mm, n-up i broszura na A4, szyfrowanie AES-256 z uprawnieniami, formularze z JSON, optymalizacja, obrót i wyciąganie obrazów. Używaj zawsze, gdy pada: dodaj numerację stron albo znak wodny WERSJA ROBOCZA, ustaw spady i TrimBox pod drukarnię, 4 strony na arkuszu A4, broszura do zszycia, zabezpiecz PDF hasłem, sprawdź poprawność PDF przed wysyłką. Raster i redakcję robi mutool, CMYK i kompresję zdjęć gs, bezstratne scalanie z zakładkami qpdf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie pdfcpu; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0429
  program: pdfcpu
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.15.0"
---

# pdfcpu — oznaczenia, ramki druku i przygotowanie PDF

`pdfcpu` operuje na strukturze istniejącego PDF: strony, ramki, nakładki, szyfrowanie, metadane, formularze.
Operacja na typowym dokumencie trwa kilkadziesiąt milisekund. Nie renderuje, nie zmienia kolorów i nie edytuje
tekstu strony.

## 1. Kiedy pdfcpu, a kiedy inny program

| Zadanie | Program |
|---|---|
| znak wodny, stempel, numeracja stron, ramki druku, n-up, broszura, hasło, formularz | `pdfcpu` |
| podgląd strony, redakcja danych | `mutool` |
| zmniejszenie zdjęć, CMYK z profilem, PDF/A | `gs` |
| scalanie z zachowaniem zakładek, linearyzacja, naprawa | `qpdf` |
| impozycja zaawansowana (składki, arkusze drukarskie) | `pdfimpose` |
| zgodność PDF/A i PDF/UA | `verapdf` |

## 2. Uruchamianie

- `pdfcpu version` (0.15.0). Konfiguracja i fonty użytkownika: `~/.config/pdfcpu/` (`config.yml`, `fonts/`).
  Na kontach admin i agent jest font **Roboto-Regular** z polskimi znakami (`pdfcpu fonts list`).
- Opisy (`"klucz:wartość, …"`) podawaj po `--`: `pdfcpu stamp add -- "tekst" "opis" we.pdf wy.pdf`. Klucze pisz
  w pełni (`scale:`, `rot:`, `op:`); skrót `sc:` daje `ambiguous parameter prefix`. Tryb stempla to `-m text`.
- Jednostki: domyślnie punkty; `-u mm` (także `cm`, `in`) dla ramek i marginesów. `"3mm"` w opisie to błąd.
- Katalog docelowy `split` i `extract` musi istnieć.
- Istniejący plik wyjściowy nie jest nadpisywany (`refusing to overwrite existing file`, kod 1); dodaj `--force`.
- Komunikaty `writing …`, `optimizing…` idą na standardowe wyjście; w skryptach kieruj je do `/dev/null`.

## 3. Polskie znaki w nakładkach

Znaki wodne i stemple domyślnie używają fontów standardowych PDF (Helvetica, Times, Courier) bez polskich liter:
„KOPIA – zażółć” zamienia się po cichu w „KOPIA – za ó”. Każda nakładka z polskim tekstem musi mieć `fontname:`
fontu TrueType z polskimi znakami (`fontname:Roboto-Regular` albo krój marki po `pdfcpu fonts install kroj.ttf`).
Tekst nakładki odczytasz `mutool draw -F txt` (`pdftotext` go nie widzi).

## 4. Ramki druku i spady

- **MediaBox** to cały arkusz pliku, **TrimBox** format netto po obcięciu, **BleedBox** obszar spadu.
- Spad musi być w treści: dokument A4 przygotuj jako 216 × 303 mm (w typst `#set page(width: 216mm, height:
  303mm)`), potem ustaw TrimBox 3 mm do środka. `trim:3` na zwykłym A4 daje format netto 204 × 291 mm — zły produkt.
- Spad, margines bezpieczny i format podaje drukarnia.

## 5. Przepisy

### Przepis 1: bramka poprawności

```bash przepis
printf '#set text(lang: "pl")\n= Oferta\nTreść.\n' > o.typ
typst compile o.typ oferta.pdf
pdfcpu validate oferta.pdf
pdfcpu validate --mode strict oferta.pdf 2>&1 | grep -o 'invalid date' || true
# oczekiwane: validation ok
# oczekiwane: invalid date
```

Tryb relaxed traktuj jako twardą bramkę. Tryb strict zgłasza w plikach z typst i img2pdf daty w postaci
`D:20261010…Z` (kod 1), choć są poprawne w PDF 2.0; uszkodzone obiekty, brak fontów i błędny xref naprawiaj
(`qpdf`, `mutool clean`).

### Przepis 2: numeracja stron i stempel z polskimi znakami

```bash przepis
printf '= Raport\n#pagebreak()\n= Część druga\n' > r.typ
typst compile r.typ raport.pdf
pdfcpu stamp add -- "Strona %p z %P" "fontname:Roboto-Regular, points:9, pos:bc, off:0 20, scale:1 abs, rot:0" raport.pdf num.pdf > /dev/null
pdfcpu stamp add -- "KOPIA – zażółć" "fontname:Roboto-Regular, scale:0.5 rel, rot:45, op:0.3" num.pdf kopia.pdf > /dev/null
mutool draw -F txt -o - kopia.pdf 2>/dev/null | grep -E 'Strona 2 z 2|KOPIA' | sort -u
# oczekiwane: Strona 2 z 2
# oczekiwane: KOPIA – zażółć
```

`stamp` rysuje nad treścią, `watermark` pod treścią (zasłaniają go zdjęcia i tła). Nakładkę usuwa
`pdfcpu stamp remove` albo `watermark remove`.

### Przepis 3: spady pod drukarnię

```bash przepis
printf '#set page(width: 216mm, height: 303mm)\n= Ulotka\n' > u.typ
typst compile u.typ ulotka.pdf
pdfcpu boxes add -u mm -- "trim:3" ulotka.pdf ulotka-boxy.pdf > /dev/null
pdfcpu boxes list -u mm ulotka-boxy.pdf | grep TrimBox
# oczekiwane: w=210.00 h=297.00
```

### Przepis 4: 4 strony na arkuszu i broszura

```bash przepis
printf '= 1\n#pagebreak()\n= 2\n#pagebreak()\n= 3\n#pagebreak()\n= 4\n' > c.typ
typst compile c.typ katalog.pdf
pdfcpu nup -- "form:A4, border:off, margin:5" podglad-4up.pdf 4 katalog.pdf > /dev/null
pdfcpu booklet -- "formsize:A4" broszura.pdf 2 katalog.pdf > /dev/null
echo "nup=$(pdfinfo podglad-4up.pdf | awk '/^Pages/ {print $2}') broszura=$(pdfinfo broszura.pdf | awk '/^Pages/ {print $2}')"
# oczekiwane: nup=1 broszura=2
```

Zawsze podawaj format arkusza (`form:`, `formsize:`), inaczej pdfcpu weźmie wymiar pierwszej strony. Broszura
wymaga liczby stron podzielnej przez 4 (dopełnij: `pdfcpu pages insert -p 4 -m after we.pdf wy.pdf`); strony A4
na broszurze A4 są zmniejszane do A5.

### Przepis 5: hasło dla klienta z prawem druku

```bash przepis
printf '= Oferta poufna\n' > p.typ
typst compile p.typ oferta.pdf
HASLO=odczyt-2026
pdfcpu encrypt --key 256 --upw "$HASLO" --opw wlasciciel-2026 --perm print oferta.pdf oferta-haslo.pdf > /dev/null
pdfcpu info --upw "$HASLO" oferta-haslo.pdf | grep Encrypted
pdfcpu decrypt --upw "$HASLO" oferta-haslo.pdf oferta-jawna.pdf > /dev/null
pdfcpu info oferta-jawna.pdf | grep Encrypted
# oczekiwane: Encrypted: Yes
# oczekiwane: Encrypted: No
```

Domyślne uprawnienia to `none`: klient otworzy plik, ale program może odmówić druku — szyfruj z `--perm print`
albo `--perm all`. Hasła są opcjami długimi (`--upw`; `-upw` daje `unknown shorthand flag`). W pracy z klientem
hasło trzymaj w zmiennej albo pliku 0600 i przekaż innym kanałem niż plik. Szyfrowanie po podpisie unieważnia podpis.

### Przepis 6: scalanie z zakładkami i dzielenie

```bash przepis
printf '= A\n' > a.typ
printf '= B\n#pagebreak()\n= C\n' > b.typ
typst compile a.typ a.pdf
typst compile b.typ b.pdf
pdfcpu merge -- razem.pdf a.pdf b.pdf > /dev/null
mkdir -p strony
pdfcpu split razem.pdf strony > /dev/null
echo "strony=$(pdfinfo razem.pdf | awk '/^Pages/ {print $2}') pliki=$(ls strony | wc -l)"
# oczekiwane: strony=3 pliki=3
```

`merge` w tej wersji tworzy zakładki z nazw plików; `-m append` dokleja do istniejącego. Na końcu łańcucha operacji
`pdfcpu optimize` usuwa zdublowane zasoby.

### Przepis 7: formularze

```bash przepis-bez-uruchomienia
# powód: wymaga formularza PDF klienta z polami AcroForm
pdfcpu form list formularz.pdf
pdfcpu form export formularz.pdf pola.json
pdfcpu form fill formularz.pdf dane.json wypelniony.pdf
pdfcpu form lock wypelniony.pdf zablokowany.pdf
```

Masowe wypełnianie z CSV: `pdfcpu form multifill`. Polskie znaki w polach wymagają fontu pola z tymi znakami;
sprawdź wynik podglądem. Spłaszczenie pól do treści: `mutool bake`.

## 6. Błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak ż, ł, ć w znaku wodnym albo stemplu | font standardowy | `fontname:Roboto-Regular` lub `fonts install` |
| znak wodny niewidoczny na zdjęciach | `watermark` jest pod treścią | `stamp … op:0.3` |
| `parsing "3mm": invalid syntax` | jednostka w opisie | `-u mm` i same liczby |
| format netto 204 × 291 zamiast A4 | TrimBox na dokumencie bez spadu | dokument 216 × 303, potem `trim:3` |
| n-up w rozmiarze pierwszej strony | brak `form:` | `form:A4` |
| `refusing to overwrite existing file` | plik wyjściowy istnieje | `--force` albo nowa nazwa |
| `mode must be one of` | `-mode text` | `-m text` |
| strict: `invalid date` | pedantyczna kontrola dat | zwykle bez znaczenia (przepis 1) |

## 7. Kontrola wyniku

1. Kod wyjścia 0, `pdfcpu info`: liczba i rozmiar stron, `Encrypted`, formularz.
2. Podgląd strony z nakładką: `mutool draw -q -r 80 -o podglad.png wynik.pdf 1`.
3. Numeracja i nakładki: `mutool draw -F txt -o - wynik.pdf`.
4. Ramki: `pdfcpu boxes list -u mm` — TrimBox równy zamówionemu formatowi.

## 8. Pliki paczki

- `references/opisy-i-polecenia.md` — sięgnij po pełną tabelę podkomend (adnotacje, załączniki, zakładki, collect,
  crop, poster, resize, properties) i dokładną składnię opisów nakładek, układów i ramek.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfcpu` · danaco-id-0429 · plik `SKILL.md`
