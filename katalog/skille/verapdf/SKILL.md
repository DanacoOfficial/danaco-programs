---
name: verapdf
description: "veraPDF — referencyjny walidator PDF/A (profile 1–4, warianty a/b/u/f/e) i PDF/UA (dostępność, profile ua1/ua2) oraz WTPDF, z raportem tekstowym, XML, JSON albo HTML i trybem wsadowym/rekurencyjnym. Sięgaj po ten skill, gdy pada „sprawdź, czy ten PDF spełnia PDF/A\", „zwaliduj dostępność PDF (PDF/UA) przed publikacją\", „przygotuj dowód zgodności archiwalnej przed wysyłką do drukarni/urzędu\", „zbuduj raport walidacji wielu plików PDF naraz\", „jak wygenerować PDF/A, który przejdzie walidację\" — czyli formalna kontrola zgodności ISO gotowego pliku PDF, w odróżnieniu od ogólnej kontroli strukturalnej/naprawy (`pdfcpu`, `qpdf`) czy tworzenia PDF od zera."
license: veraPDF — podwójna licencja GNU General Public License v3 oraz Mozilla Public License v2 (lub późniejsza), do wyboru. Użycie komercyjne dozwolone pod warunkami jednej z tych licencji (MPL 2.0 jest zwykle wygodniejsza dla integracji z oprogramowaniem własnościowym niż GPL).
---

# veraPDF — walidacja PDF/A i PDF/UA oraz droga do zgodnego pliku

veraPDF 1.30.2 (`/danaco-nexus/danaco-programs/bin/verapdf`, Java) — walidator wzorcowy (używany przez archiwa
i urzędy). Sam niczego nie naprawia: mówi, które klauzule ISO plik łamie. Ten skill łączy walidację
z wiedzą, **jak wygenerować plik zgodny** w narzędziach serwera. Sprawdzone 02.10.2026 na
danaco-nexus (pliki próbne w `$TMPDIR`); walidacja jednej strony 0,8 s.

## 1. Który standard i profil

| Potrzeba | Profil (`--flavour`) | Co wymusza |
|---|---|---|
| archiwum, e-urząd, sąd, „PDF/A” bez szczegółów — nowy dokument | **`2b`** | osadzone kroje, profil kolorów (OutputIntent), metadane XMP zgodne z Info, brak szyfrowania, JS, treści zewnętrznych; dopuszcza przezroczystość i JPEG2000 |
| instytucja żąda „PDF/A-1” (starsze systemy) | `1b` | jak 2b, ale **bez przezroczystości** |
| dokument z załączonym plikiem źródłowym (XML e-faktury, arkusz) | `3b` | jak 2b + dowolne załączniki |
| archiwum z wyszukiwaniem i kopiowaniem tekstu | `2u` | 2b + mapa Unicode dla każdego znaku |
| archiwum dostępne (tagowanie, kolejność czytania) | `2a` | 2u + pełna struktura tagów |
| dostępność dokumentu publikowanego (EAA, administracja) | **`ua1`** (`ua2` dla PDF 2.0) | tagi, alternatywny tekst, język, tytuł wyświetlany |
| nie wiadomo | bez `--flavour` | veraPDF czyta deklarację z XMP; plik bez deklaracji → `1b` |

PDF/A i PDF/UA to **niezależne** zestawy reguł — plik może spełniać jeden, nie spełniać drugiego
(sprawdzone niżej). Gdy klient wymaga obu: generuj wariant łączony (`pdf/a-2a` lub `ua-1` + konwersja)
i waliduj **dwa razy**.

## 2. Jak uzyskać zgodny plik — zmierzone

| Źródło | Polecenie | Wynik veraPDF |
|---|---|---|
| WeasyPrint bez wariantu | `weasyprint a.html a.pdf` | FAIL 1b (8 reguł: brak XMP, ID, OutputIntent…) |
| WeasyPrint PDF/A-2b, HTML z obrazem | `weasyprint --pdf-variant pdf/a-2b a.html a.pdf` | **FAIL 2b**: 6.2.8-3 — obraz z `Interpolate true` |
| to samo + CSS `img{image-rendering:pixelated}` | | **PASS 2b** |
| WeasyPrint PDF/UA-1 | `weasyprint --pdf-variant pdf/ua-1 a.html a.pdf` | **PASS ua1**, FAIL 2b |
| Typst | `typst compile --pdf-standard a-2b d.typ` | **PASS 2b** |
| Typst PDF/UA | `typst compile --pdf-standard ua-1 d.typ` | **PASS ua1** |
| LibreOffice / carbone | `soffice --convert-to 'pdf:writer_pdf_Export:{"SelectPdfVersion":{"type":"long","value":"2"}}'` | **PASS 2b** (skill `carbone-render`) |
| LaTeX (tectonic) | `pdfx` nie działa → konwersja `gs` (skill `gs`, przepis PDF/A) | PASS 2b po konwersji, FAIL przed |
| dowolny PDF | `gs -dPDFA=2 …` z `PDFA_def.ps` i profilem sRGB (skill `gs`) | PASS 2b; gs przy braku profilu kończy się kodem 0 mimo porażki — zawsze waliduj |

Wniosek: **generuj od razu w wariancie PDF/A** (WeasyPrint, Typst, LibreOffice), a gs traktuj jako
konwersję ratunkową — przelicza kolory i przekodowuje obrazy (możliwa utrata jakości zdjęć).

## 3. Walidacja i raport

```bash
verapdf plik.pdf                                   # profil z deklaracji w pliku (lub 1b)
verapdf --flavour 2b plik.pdf                      # wskazany profil
verapdf --flavour 2b plik.pdf 2>/dev/null | python3 /danaco-nexus/danaco-programs/katalog/skille/verapdf/references/podsumuj_raport.py
verapdf --flavour ua1 --format html plik.pdf > raport.html     # raport dla klienta/audytora
verapdf --flavour 2b -r katalog/ 2>/dev/null | python3 …/podsumuj_raport.py   # wiele plików
verapdf --password HASLO plik.pdf                  # PDF z hasłem użytkownika
verapdf -l                                         # wszystkie profile (1a…4e, ua1, ua2, wt1r, wt1a)
```
`references/podsumuj_raport.py` zamienia raport XML na: plik, wynik, profil, liczba reguł i lista
niezaliczonych klauzul z liczbą wystąpień i opisem. Przykład (sprawdzony):
```
a2b.pdf: NIEZGODNY z PDF/A-2b validation profile (reguly: 143 OK, 1 bledne; kontrole bledne: 1)
  - ISO 19005-2:2011 6.2.8-3 [1x] If an Image dictionary contains the Interpolate key, its value shall be false…
```
Kod skryptu: 0 — wszystkie zgodne, 1 — niezgodne, 2 — błąd parsowania/szyfrowanie.

**Kody wyjścia veraPDF** (sprawdzone): 0 — zgodny, 1 — niezgodny, 4 — brak pliku, 7 — plik nie jest
poprawnym PDF. Przy potoku `verapdf … | grep` `$?` dotyczy `grep` — kod bierz z `> plik; echo $?`.

**Pułapki flag:** `-f` to `--flavour` (profil), nie format (`-f text` → `Illegal --flavour
argument:text`); format raportu tylko długo: `--format text|xml|json|html`. `-o` to `--off`
(wyłącza walidację), nie plik wyjściowy — raport zapisuj przekierowaniem `>`.

## 4. Najczęstsze niezgodności i naprawa

| Klauzula (PDF/A-1/2) | Znaczenie | Naprawa |
|---|---|---|
| 6.7.2 / 6.6.2 brak `Metadata` | brak XMP | generuj w wariancie PDF/A; gs z `PDFA_def.ps` |
| 6.7.3 Title/Producer ≠ XMP | Info i XMP rozbieżne | jw. — nie edytuj metadanych ręcznie po fakcie |
| 6.1.3 brak `ID` w trailerze | generator bez identyfikatora | jw.; `qpdf` nie wystarczy |
| 6.2.3 / 6.2.4 DeviceRGB bez OutputIntent | brak profilu kolorów | wariant PDF/A albo gs z sRGB |
| 6.3.x krój nieosadzony | `pdffonts` → `emb no` | osadzanie w generatorze; zamiana kroju |
| 6.2.8-3 `Interpolate` | wygładzanie obrazu | WeasyPrint: `image-rendering: pixelated` |
| 6.4 przezroczystość (tylko PDF/A-1) | cienie, półprzezroczyste obrazy | profil 2b albo spłaszczenie |
| 6.1.3 (Encrypt w trailerze) | PDF/A zabrania szyfrowania | `qpdf --decrypt` (za zgodą właściciela) |
| PDF/UA 7.1 `DisplayDocTitle` | tytuł nie wyświetlany | `<title>`/`set document(title:)` w źródle, wariant UA |
| PDF/UA 7.3 obraz bez `Alt` | brak tekstu alternatywnego | `alt` w HTML, opis obrazu w źródle |

## 5. Bramka przed wysyłką

```bash
for f in wyniki/*.pdf; do
  verapdf --flavour 2b "$f" > "$TMPDIR/v.xml" 2>/dev/null
  python3 /danaco-nexus/danaco-programs/katalog/skille/verapdf/references/podsumuj_raport.py < "$TMPDIR/v.xml" || echo "DO POPRAWY: $f"
done
```
Do dokumentacji dla klienta dołącz raport HTML i datę walidacji z wersją veraPDF (`verapdf --version`).

## 6. Łączenie z innymi programami

`weasyprint`, `typst`, `quarto` (format typst), `carbone-render`/`soffice`, `tectonic` + `gs` —
generowanie; `pdffonts`, `pdfinfo` (skill `pdftotext`) — szybka wstępna kontrola krojów i wersji;
`qpdf`/`pdfcpu` — naprawa struktury; `pa11y`/`axe` — dostępność HTML przed eksportem do PDF/UA.

Licencja: veraPDF — GPL-3.0+ lub MPL-2.0 (do wyboru); raporty i walidowane pliki nie podlegają licencji.
