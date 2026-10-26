---
skill: florence2
danaco-id: danaco-id-0034
program: florence2
plik: references/ocr-i-polskie-znaki.md
temat: "OCR we florence2: polskie znaki, porównanie z tesseract, proporcje obrazu, drobny druk i kafle"
---

# OCR we florence2: polskie znaki, proporcje i drobny druk

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zlecenie dotyczy odczytania tekstu z obrazu, gdy tekst zawiera polskie
znaki, gdy wynik `ocr` jest pusty albo okaleczony, gdy czytasz drobny druk w długim pasku albo gdy
decydujesz, czy do danego obrazu użyć `florence2`, `paddleocr` czy `tesseract`.

## Zasada: polski tekst nie jest zadaniem dla florence2

Florence-2 gubi polskie znaki: „Wyprzedaż” zamienia w „Wyprzedaz”, „ciągu” w „cięgu”, „przesyłki”
w „przesyki”, a „z o.o.” myli z „Z 0.0.0”. Nie czyta też drobnego druku w długich paskach. Dlatego
polski tekst z dokumentu, skanu czy zdjęcia czytaj innym programem, a `florence2` zostaw do opisu,
wykrywania obiektów i ramek.

Wybór programu do OCR:

| Obraz | Program |
|---|---|
| skan lub zrzut dokumentu z polskim tekstem | `tesseract obraz.png wynik -l pol` (dane `pol` są zainstalowane) |
| zdjęcia i trudny układ z polskim tekstem | `paddleocr` albo `ocr-vlm` |
| krótki napis bez polskich znaków (plakat, baner, zrzut) | `florence2 --zadanie ocr` |
| położenie linii tekstu (ramki) | `florence2 --zadanie ocr-ramki`, tekst z `tesseract` |

Przykład połączenia: `ocr-ramki` dostarcza współrzędne linii, a dokładny polski tekst do tych linii
czyta `tesseract` albo `paddleocr`.

## Pomiar jakości na polskim tekście (02.10.2026)

Próba: trzy linie polskiego tekstu zawierające 13 liter z ogonkami. CER to odsetek błędnych znaków,
liczony skryptem `$SKILL_DIR/scripts/cer.py WZORZEC.txt WYNIK.txt`.

| Obraz | florence2 `ocr` | `tesseract -l pol` |
|---|---|---|
| czysty, 1200 × 300 | CER 8,8%, ogonki 6 z 13, 19,5 s | CER 0,8%, ogonki 13 z 13, poniżej 1 s |
| obrócony, z perspektywą, szumem i rozmyciem | CER 10,4%, ogonki 3 z 13 („Zážótć géšla jázř”) | CER 2,4%, ogonki 13 z 13 |

Wniosek: dla polskiego tekstu `florence2` jest około dziesięć razy gorszy w CER i do tego wolniejszy.
Skrypt `cer.py` wypisuje także liczbę polskich znaków we wzorcu i w wyniku, więc od razu widać, czy
program je zgubił:

```bash
printf 'Wyprzedaż -40%%\n' > wzorzec.txt
printf 'Wyprzedaz -40%%\n' > wynik.txt
python3 "$SKILL_DIR/scripts/cer.py" wzorzec.txt wynik.txt
```

Wynik: `CER 7.1%  polskie znaki we wzorcu 1, w wyniku 0`.

## Przykłady z prób

**Baner „Wyprzedaż -40%”** (5,9 s): `florence2 baner.png --zadanie ocr` zwraca „Wyprzedaz -40%”.
`paddleocr` i `tesseract -l pol` czytają „ż” poprawnie.

**Faktura z ramkami linii** (`ocr-ramki`, 10,4 s / 8,4 s): cztery czworokąty `quad_boxes` i etykiety
„Faktura nr FV/2026/09/123”, „Sprzedawca: Danaco Sp. Z 0.0.0”, „NIP: 123-456-78-90”,
„Kwota: 1 234,56 zł”. Ramki są poprawne, tekst gorszy niż w `paddleocr`, który dał „Sp. z o.o.”.

**Plakat „Start misji 2026”** (6,0 s / 3,9 s): odczytany dokładnie, bo nie ma polskich znaków.

## Proporcje obrazu i drobny druk

Procesor modelu skaluje każdy obraz do 768 × 768 bez zachowania proporcji. Pasek o proporcjach 15:1
zostaje więc ściśnięty w pionie i drobny tekst znika. Próba na pasku 900 × 60 px z drukiem 11 pt:
zadanie `ocr` zwróciło tylko „-” (nic, 3,9 s).

Obejście to cięcie na kafle o proporcjach bliskich 1:1 do 3:1, powiększenie i dopełnienie tłem:

```bash
magick drobny.png -depth 8 -crop 450x60+0+0 +repage -resize 200% \
  -background white -gravity center -extent 900x300 PNG24:kafel.png
florence2 kafel.png --zadanie ocr 2>/dev/null
```

Kafel (połowa paska, powiększona dwukrotnie i dopełniona do proporcji 3:1) dał: „Regulamin: zwrot
towaru w cięgu 14 dni od doreczenia przesyki, ul. Zrodlan” (7,7 s). Tekst jest czytelny, ale bez
ogonków. Dla całego paska powtórz operację dla kolejnych odcinków (`-crop 450x60+450+0` i dalsze).

Ta sama zasada dotyczy panoram i bardzo długich banerów: zamiast jednego wywołania na cały obraz
rób kilka wywołań na kafle.

## Czego nie oczekiwać od zadania ocr

- Zadanie `ocr` zwraca czysty tekst bez informacji o układzie. Układ daje `ocr-ramki`.
- Tabele i dokumenty z kolumnami wymagają `docling`.
- Rozpoznanie tekstu nie jest weryfikacją treści: numery NIP, kwoty i daty z faktur zawsze porównuj
  z drugim źródłem, bo model myli cyfry i skróty form prawnych.

## Lista kontrolna przed użyciem wyniku OCR

1. Czy tekst zawiera polskie znaki? Jeśli tak, użyj `tesseract -l pol` albo `paddleocr`.
2. Czy obraz jest paskiem węższym niż 1:3? Jeśli tak, potnij go na kafle.
3. Czy wynik jest pusty? Sprawdź proporcje obrazu i rozmiar druku.
4. Czy potrzebne są położenia linii? Użyj `ocr-ramki` i narysuj ramki skryptem
   `$SKILL_DIR/scripts/rysuj_ramki.py`.
5. Czy tekst ma wartość prawną lub finansową? Zweryfikuj go drugim programem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `florence2` · danaco-id-0034 · plik `references/ocr-i-polskie-znaki.md`
