---
skill: ffmpeg
danaco-id: danaco-id-1130
program: ffmpeg
plik: references/formaty-spolecznosciowe.md
temat: "Formaty 9:16, 1:1, 4:5 pod media społecznościowe: pola bezpieczne, tło i kadr, napisy, parametry"
---

# Formaty społecznościowe

## Kiedy czytać ten plik

Gdy film poziomy ma trafić do Reels, TikToka, Stories, Shorts albo do feedu (kwadrat, 4:5), i gdy materiał
powstaje od razu w pionie.

## Parametry

| Format | Proporcje | Wymiary | Zastosowanie | Czas |
|---|---|---|---|---|
| pion pełnoekranowy | 9:16 | 1080×1920 | Reels, TikTok, Stories, Shorts | do 60–90 s (zależnie od platformy) |
| kwadrat | 1:1 | 1080×1080 | feed | do 60 s |
| pion w feedzie | 4:5 | 1080×1350 | feed (największa powierzchnia) | do 60 s |
| poziom | 16:9 | 1920×1080 | YouTube, strona | dowolny |

Limity platform zmieniają się; sprawdź aktualne w momencie dostawy. Wspólne parametry: H.264 High, `yuv420p`, 25–30 kl./s,
`-crf 20–22`, AAC 48 kHz, `-g` = 2 × kl./s, `-movflags +faststart`, `setsar=1`, głośność −14 LUFS (`glosnosc-i-kolor.md`).
Platformy i tak przekodowują plik, więc oddaj jakość wysoką (CRF 20) zamiast „wycelować” w ich limit rozmiaru.

## Dwa sposoby z poziomu na pion

| Sposób | Kiedy | Polecenie |
|---|---|---|
| tło rozmyte, kadr w całości | tekst, ekran, wiele obiektów, nie wiadomo, gdzie jest treść | `scripts/format-spolecznosciowy.sh we.mp4 wy.mp4 9x16 tlo` |
| kadr z przycięciem | jeden wyraźny obiekt (osoba, produkt), treść w stałym miejscu | `SRODEK_X=0.35 scripts/format-spolecznosciowy.sh we.mp4 wy.mp4 9x16 kadr` |

`SRODEK_X` to położenie obiektu w poziomie (0–1). Przy ruchomym obiekcie przycięcie na stałej pozycji utnie go w trakcie;
wtedy tło rozmyte, albo ręczny kadr z `crop=…:x='…wyrażenie od t…'`, albo osobne ujęcie pionowe. Poziomy film na
pełnym pionie w rozmytej ramce zajmuje ok. 31% wysokości — jeśli to za mało, rozważ kadr i przesunięcie punktu.

## Pola bezpieczne w 9:16

Interfejs aplikacji zasłania: górne ~10% (nazwa konta, nawigacja), dolne ~20–22% (opis, przyciski), prawą stronę
w dolnej połowie (reakcje). Tekst i twarze zostaw w polu środkowym: od 10% do 78% wysokości i od 6% do 80%
szerokości. W 1080×1920 to prostokąt około 65–864 px w poziomie, 192–1500 px w pionie.

## Napisy na social

Wypalone (platformy nie wczytują ścieżek), pogrubiony bezszeryfowy krój, FontSize ≈ 3% wysokości w pikselach z `PlayRes`
równym wymiarom filmu, `MarginV` ≥ 21% wysokości; do 28 znaków w linii (`napisy.md`). Pierwsze 2 s decydują o oglądaniu:
zdanie otwierające w kadrze od klatki 0, nie po wprowadzeniu.

## Kolejność przy wielu formatach

Najpierw montaż w jednym formacie źródłowym (bez strat albo CRF 12), potem warianty z niego (`przeplyw-pracy.md`).
Napisy dla każdego wariantu wypal osobno, bo pola bezpieczne i rozmiary są inne. Sprawdź każdy wariant arkuszem klatek.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `references/formaty-spolecznosciowe.md`
