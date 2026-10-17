---
name: ocrmypdf
description: "Szybki OCR setek stron słabych skanów po polsku (OCRmyPDF 16.13): przeszukiwalny PDF/A-2b z niewidoczną warstwą tekstu, tekst do pliku (--sidecar), potok szybkiego przebiegu całości Tesseractem i ponownego OCR najtrudniejszych stron silnikiem mocniejszym (paddleocr jako wtyczka), z pomiarem błędu znakowego CER i czasu na stronę dla Tesseract, paddleocr i ocr-vlm na zdegradowanych skanach. Używaj zawsze, gdy pada: OCR PDF, przeszukiwalny PDF ze skanu, partia skanów, słaby skan, skan umowy lub faktury bez tekstu, archiwizacja skanów w PDF/A, nie da się zaznaczyć tekstu w PDF, także gdy nikt nie wspomina o ocrmypdf. Pismo odręczne odczytuje ocr-vlm, tabele ze skanu docling."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (ocrmypdf pakiet systemowy; skrypty paczki przez python-dokumenty-2 i system python3; modele paddleocr i ocr-vlm z dysku, CPU, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0423
  program: ocrmypdf
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "16.13.0"
---

# ocrmypdf: szybki OCR partii słabych skanów z kontrolą wyniku

OCRmyPDF dokłada do skanu niewidoczną warstwę tekstu i zapisuje PDF/A-2b; strona wygląda jak skan, a tekst można
wyszukać i skopiować. Ta paczka uczy trzech rzeczy, których agent sam z siebie nie robi:

1. **Wybierać silnik z pomiaru, nie z nazwy programu.** Na zdegradowanych skanach polskiego tekstu (próba 10.10.2026)
   Tesseract ma CER 36,75 % i na jednej z trzech stron zwraca zero znaków z kodem 0, `paddleocr` 3,43 %, `ocr-vlm` 0,26 %.
   Czas na stronę: 3,6 s, 23 s, 141 s. Reguła wyboru: najniższy CER spośród silników mieszczących się w budżecie czasu
   (`references/pomiar-silnikow.md`).
2. **Robić całość szybko, a drogi silnik dawać tylko słabym stronom.** Przebieg 1 Tesseractem na całość, ocena stron,
   przebieg 2 `paddleocr` na strony podejrzane, wycinki krytyczne `ocr-vlm` (`references/przeplyw-pracy.md`).
3. **Nie wierzyć kodowi wyjścia.** Pusta strona, bełkot i nieobrócona strona kończą się kodem 0. Dowodem jest liczba
   znaków, udział słów nieznanych `hunspell`, CER na stronach ze wzorcem i drugi odczyt pól krytycznych.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/ocrmypdf` → `/usr/bin/ocrmypdf` (pakiet systemowy) |
| wersja | 16.13.0+dfsg1; zależności: Tesseract, Ghostscript, qpdf |
| języki Tesseract | tylko `pol`, `eng`, `osd` |
| silnik domyślny | Tesseract (przebieg 1); drugi przebieg i słabe strony: `paddleocr` (wtyczka paczki) |
| wynik domyślny | PDF/A-2b („Output file is a PDF/A-2b (as expected)") |

## Kiedy co

| Zadanie | Sięgnij po |
|---|---|
| partia skanów, setki stron, część stron słaba | `scripts/potok-ocr.sh` (`references/przeplyw-pracy.md`) |
| wybór silnika, budżet czasu, pomiar na własnych stronach | `scripts/pomiar-silnikow.sh` (`references/pomiar-silnikow.md`) |
| jeden czysty skan do PDF/A | `ocrmypdf -l pol --skip-text` (przepisy niżej) |
| strona słaba po `paddleocr`, pismo odręczne, jedna kwota lub data | `ocr-vlm` na wycinku, z drugim odczytem |
| tabele, kwoty, struktura dokumentu ze skanu | `docling`, `paddleocr` (`pp_structurev3`) |
| PDF ma już tekst | `pdftotext` — OCR niepotrzebny |
| skan krzywy powyżej 2–3° albo z czarnymi brzegami | `unpaper` przed OCR |
| obrót stron, łączenie, usuwanie pustych stron partii | `pdfcpu` (paczka wiodąca `pdfcpu`) |
| źródło to DOCX, XLSX, PPTX | `libreoffice` do PDF (paczka wiodąca `libreoffice`); OCR zbędny |
| kontrola zgodności PDF/A | `verapdf` |

## Jak myśleć o zadaniu

1. **Czy to w ogóle skan.** `pdftotext plik.pdf - | wc -w`; kilkaset słów na stronę oznacza tekst natywny.
2. **Ile stron i ile czasu.** `strony × s na stronę ≤ 8 h`. Tesseract 3,6 s, `paddleocr` 23 s, `ocr-vlm` 141 s.
3. **Najpierw szybko, potem selektywnie.** Przebieg 1 całości, przebieg 2 tylko stron, które `ocena-stron.py` uznał za słabe.
4. **Wzorzec na kilku stronach.** Trzy–pięć stron wpisanych ręcznie to jedyny sposób, by znać prawdziwy CER partii.
5. **Pola krytyczne dwa razy.** Kwoty, NIP, numery kont, daty i sygnatury porównaj z drugim silnikiem i z obrazem.

## Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-l pol` / `-l pol+eng` | język OCR; bez `pol` znikają polskie znaki |
| `--sidecar PLIK.txt` | dodatkowo sam tekst do pliku (strony rozdzielone znakiem `\f`) |
| `--skip-text` | pomija strony z tekstem (dokumenty mieszane); przy PDF z tekstem daje samo PDF/A |
| `--redo-ocr` | wymienia tylko starą warstwę OCR, resztę zostawia (używa go wtyczka paczki) |
| `--force-ocr` | rasteryzuje stronę i robi OCR od nowa (traci natywny tekst i wektory) |
| `--deskew`, `--clean` | prostowanie i czyszczenie obrazu; tylko dla skanów wyraźnie krzywych albo brudnych |
| `--rotate-pages` | obrót według `osd`, tylko przy wystarczającej pewności |
| `--image-dpi N` | rozdzielczość obrazu wejściowego bez zapisanej DPI |
| `--output-type pdf` | zwykły PDF zamiast PDF/A |
| `--jobs N`, `--pages 1-3` | strony równolegle (Tesseract 4–8), zakres stron |
| `--plugin PLIK.py --pdf-renderer hocr` | silnik zamiast Tesseract (wtyczka `scripts/silnik-paddleocr.py`) |

## Przepisy

### Miara CER: jeden błędny znak na dziesięć

```bash przepis
printf 'abcdefghij\n' > wzorzec.txt
printf 'abcdefghik\n' > wynik.txt
python3 "$SKILL_DIR/scripts/cer.py" wzorzec.txt wynik.txt
# oczekiwane: 10.00	1	10
```

Trzy kolumny: CER w procentach, liczba błędów, długość wzorca. Wielkość liter i polskie znaki się liczą.

### Słabe skany próbne: Tesseract nie czyta jednej strony i nie zgłasza błędu

```bash przepis
python-dokumenty-2 "$SKILL_DIR/scripts/generuj-skany-proby.py" "$SKILL_DIR/assets/tekst-wzorcowy.txt" skany > /dev/null
for n in 1 3; do
  ocrmypdf -l pol --jobs 1 --sidecar t$n.txt skany/strona-$n.png t$n.pdf > /dev/null 2>&1; echo "strona $n kod=$?"
  python3 "$SKILL_DIR/scripts/cer.py" skany/wzorzec-$n.txt t$n.txt | cut -f1
done
# oczekiwane: strona 1 kod=0
# oczekiwane: 0.98
# oczekiwane: strona 3 kod=0
# oczekiwane: 100.00
# limit: 300
```

Strona 3 (rozmycie 2,2 px, szum 38, obrót 4°, kontrast 60 %) daje pusty plik tekstu i kod 0. To powód, dla którego po
przebiegu Tesseract zawsze następuje ocena stron.

### Ocena stron: pusta strona trafia do ponownego OCR

```bash przepis
{ printf 'Umowa najmu lokalu użytkowego zawarta w Łodzi pomiędzy stronami zgodnie z przepisami kodeksu cywilnego. %.0s' 1 2 3 4; printf '\f'
  printf 'Czynsz płatny jest do dziesiątego dnia każdego miesiąca na rachunek wskazany przez wynajmującego w umowie. %.0s' 1 2 3 4; printf '\f'; } > sidecar.txt
python3 "$SKILL_DIR/scripts/ocena-stron.py" sidecar.txt --stron 3 | tail -n 4
# oczekiwane: 3	0	0	0.0	0.0	tak
# oczekiwane: DO_POWTORKI=3
```

Ostatnia pusta strona nie ma własnego separatora `\f`, dlatego liczba stron pochodzi z `pdfinfo` (`--stron`).

### Potok na całej partii próbnej: Tesseract, ocena, paddleocr na stronie 3

```bash przepis-bez-uruchomienia
# powód: model paddleocr ładuje się przy każdej stronie, kilka minut na serwerze obciążonym; sprawdzone 10.10.2026 (references/przeplyw-pracy.md)
python-dokumenty-2 "$SKILL_DIR/scripts/generuj-skany-proby.py" "$SKILL_DIR/assets/tekst-wzorcowy.txt" skany
OCR_WATKI=4 PADDLE_WATKI=8 ciezka-proba.sh bash "$SKILL_DIR/scripts/potok-ocr.sh" skany/skan.pdf potok
```

### Pomiar trzech silników na stronach próbnych

```bash przepis-bez-uruchomienia
# powód: ocr-vlm to ponad 2 minuty na stronę; wyniki w references/pomiar-silnikow.md
OMP_NUM_THREADS=8 ciezka-proba.sh bash "$SKILL_DIR/scripts/pomiar-silnikow.sh" skany pomiar
```

### Skan → przeszukiwalny PDF/A z tekstem obok

```bash przepis
bash "$SKILL_DIR/scripts/skan_proba.sh" skan.png "Umowa najmu nr 42/2026" "Najemca: Zakład Usług Łódź" "Kwota: 3 500,00 zł miesięcznie"
ocrmypdf -l pol --jobs 2 --sidecar skan.txt skan.png skan-ocr.pdf 2>&1 | tail -n 1
pdftotext skan-ocr.pdf - | grep Najemca
grep Kwota skan.txt
# oczekiwane: Output file is a PDF/A-2b (as expected)
# oczekiwane: Najemca: Zakład Usług Łódź
# oczekiwane: Kwota: 3 500,00 zł miesięcznie
```

`pdftotext wynik.pdf -` to kontrola: pusty wynik albo bezsensowny ciąg znaków oznacza, że OCR się
nie udał, nawet gdy kod wyjścia to 0.

### Plik z tekstem: kod 6 i dwa wyjścia

```bash przepis
bash "$SKILL_DIR/scripts/skan_proba.sh" skan.png "Faktura VAT nr 7/10/2026"
ocrmypdf -l pol skan.png ocr.pdf > /dev/null 2>&1
ocrmypdf -l pol ocr.pdf ponownie.pdf > /dev/null 2> blad.txt || echo "kod=$?"
grep -o 'PriorOcrFoundError' blad.txt
ocrmypdf -l pol --skip-text ocr.pdf pominiete.pdf 2>&1 | grep -o 'skipping all processing'
# oczekiwane: kod=6
# oczekiwane: PriorOcrFoundError
# oczekiwane: skipping all processing
```

Program celowo nie dubluje warstwy tekstu. Wybierz świadomie: `--skip-text` (dokument mieszany),
`--redo-ocr` (poprawa starego OCR) albo `--force-ocr` (wszystko od nowa).

### Język decyduje o polskich znakach

```bash przepis
bash "$SKILL_DIR/scripts/skan_proba.sh" skan.png "Najemca: Zakład Usług Łódź"
ocrmypdf -l eng --sidecar eng.txt skan.png eng.pdf > /dev/null 2>&1
ocrmypdf -l pol --sidecar pol.txt skan.png pol.pdf > /dev/null 2>&1
cat eng.txt pol.txt
ocrmypdf -l deu skan.png deu.pdf > /dev/null 2>&1 || echo "deu kod=$?"
# oczekiwane: Zaktad Ustug
# oczekiwane: Zakład Usług Łódź
# oczekiwane: deu kod=3
```

Bez `-l pol` „Łódź” staje się „£6dz”, a „ł” — „t”. Język spoza `pol` i `eng` kończy się kodem 3
(„does not have language data”); doinstalowanie danych Tesseract wymaga zgody właściciela.

### Obrót: niska pewność oznacza brak obrotu

```bash przepis
OBROT=90 bash "$SKILL_DIR/scripts/skan_proba.sh" obrocony.png "Umowa najmu nr 42/2026" "Najemca: Zakład Usług Łódź"
ocrmypdf -l pol --rotate-pages obrocony.png wynik.pdf 2>&1 | grep -o 'confidence too low to rotate'; echo "kod=${PIPESTATUS[0]}"
# oczekiwane: confidence too low to rotate
# oczekiwane: kod=0
```

`--rotate-pages` przy niskiej pewności nie obraca strony, a kod wyjścia to 0. W pracy wsadowej
szukaj w logu frazy `confidence too low` i obracaj takie strony ręcznie przed OCR
(`pdfcpu rotate`, `magick -rotate`).


## Jakość na prawdziwych dokumentach (pomiar 01.10.2026)

Oferta z listą, tabelą cen i warunkami jako skan czysty (200 dpi) i „brudny” (150 dpi, obrót 1,2°,
szum, JPEG q70); miara: słowa wzorca nieobecne w wyniku, bez kary za inną kolejność komórek tabeli:
`python3 -c "import sys,collections as c; w=c.Counter(open(sys.argv[1]).read().split()); b=w-c.Counter(open(sys.argv[2]).read().split()); print(sum(b.values()), '/', sum(w.values()), list(b)[:6])" wzor.txt skan.txt`.

| Wariant | Brakujące słowa | Czas |
|---|---|---|
| czysty, `-l pol` | 11/55 | 0,8 s |
| brudny, `-l pol` | 7/55 | 1,6 s |
| brudny, `--deskew --clean` | 10/55 | 3,7 s |
| brudny, `--deskew --clean --oversample 300` | 12/55 | 10,0 s |

Błędy dotyczą głównie punktorów (`•` → `*`), linii tabel (`|`) i **kwot** (`4 900,00 zł` →
`4900,00zł`); słowa w akapitach i polskie znaki są poprawne. `--deskew`, `--clean` i `--oversample`
przy lekkim przekrzywieniu nie pomogły, a wydłużyły czas do sześciu razy — włączaj je dla skanów
wyraźnie krzywych (powyżej 2–3°) albo bardzo zabrudzonych i sprawdzaj na próbce. Kwoty po OCR
zawsze sprawdź: `grep -nE '[0-9],[0-9]{2}zł|[0-9]{4},[0-9]{2}' skan.txt`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `PriorOcrFoundError`, kod 6 | PDF ma już tekst | `--skip-text`, `--redo-ocr` albo `--force-ocr` |
| strona ma 0 znaków, kod 0 | blada, obrócona lub bardzo zaszumiona strona (próba: obrót 4°, kontrast 60 %) | `ocena-stron.py` i przebieg 2 `paddleocr` |
| polskie znaki zniekształcone | brak `-l pol` | `-l pol` albo `-l pol+eng` |
| kod 3, „does not have language data" | język inny niż pol, eng | `paddleocr`, `ocr-vlm` |
| tekst bez sensu, kod 0 | strona obrócona, „confidence too low to rotate" | obrót ręczny przed OCR |
| odmowa konwersji obrazu | obraz bez zapisanej DPI | `--image-dpi 300` |
| `UnsupportedImageFormatError`, kod 2 | plik nie jest PDF ani obrazem | sprawdź plik (`file`) |
| z `--pages` sidecar ma mniej wpisów niż stron | pominięte strony zlepione w jeden wpis „[OCR skipped on page(s) …]" | tekst stron z wtyczki: `PADDLE_TEKSTY`, jak w `potok-ocr.sh` |
| ostatnia pusta strona „znika" z sidecara | brak separatora po ostatniej stronie | `ocena-stron.py --stron N` |
| ostrzeżenie o Ghostscript 10.6 i JPEG | znany błąd wersji systemowej; program go łagodzi | informacyjne; przy drobnych detalach obejrzyj wynik |
| kwoty bez spacji | OCR skleja `zł` z liczbą | kontrola wyrażeniem regularnym albo `docling` |
| `ocr-vlm` zmyśla zdanie | konfabulacja pod znakiem wodnym lub na zabrudzonym tle | drugi silnik, obraz |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/przeplyw-pracy.md` | na początku zlecenia: kolejność kroków, decyzje na rozwidleniach, przykład rozpracowany |
| `references/pomiar-silnikow.md` | wybór silnika, wyniki CER i czasu, reguła wyboru domyślnego, granice pomiaru |
| `references/kryteria-jakosci.md` | przed oddaniem: progi liczbowe i lista kontrolna |
| `references/bledy-typowe-agenta.md` | gdy wynik „zapisał się", a nie masz dowodu, że jest dobry |
| `references/integracje.md` | potok z `libreoffice`, `pdfcpu`, `unpaper`, `verapdf`, `ocr-vlm` |
| `scripts/potok-ocr.sh` | cała partia: przebieg 1, ocena, przebieg 2 `paddleocr`, wynik PDF/A i tekst |
| `scripts/ocena-stron.py` | wskazanie stron podejrzanych z pliku `--sidecar` (bez wzorca) |
| `scripts/silnik-paddleocr.py` | wtyczka `ocrmypdf --plugin`: warstwa tekstu z `paddleocr` w PDF/A |
| `scripts/pomiar-silnikow.sh` | pomiar CER i czasu trzech silników na stronach z wzorcem |
| `scripts/generuj-skany-proby.py` | trzy zdegradowane strony próbne z tekstu wzorcowego |
| `scripts/cer.py` | błąd znakowy CER dwóch plików tekstowych |
| `scripts/skan_proba.sh` | pojedynczy czysty skan A4 (także obrócony) do prób ustawień |
| `assets/tekst-wzorcowy.txt` | polski tekst wzorcowy (3 strony: umowa, protokół, pismo) dla generatora i pomiaru |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ocrmypdf` · danaco-id-0423 · plik `SKILL.md`
