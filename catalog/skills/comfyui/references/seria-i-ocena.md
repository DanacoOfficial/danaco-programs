---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/seria-i-ocena.md
temat: "Seria wariantów z ziarnami z kolejki, ocena wzrokiem i python-ocena, wybór i finał: pętla z progami i warunkami stopu"
---
# Seria wariantów, ocena i wybór

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy z kolejki wróciło kilka obrazów i trzeba wybrać jeden do finału, albo gdy masz poprawić obraz „do progu”, a nie do pierwszego, który wygląda w porządku.
Metryki, skrypty i progi opisuje paczka `python-ocena`; tutaj jest kolejność ich użycia dla obrazów z ComfyUI. Nie powtarzam tamtych tabel.

## Pętla

1. **Kontrakt przed serią**: zapisz w karcie koncepcji, co obraz ma mówić (jedno zdanie), gdzie ma być wolne pole na tekst i co dyskwalifikuje wariant (ucięty podmiot, zniekształcona ręka lub napis, obcy kolor marki).
2. **Seria**: kierunki o różnych ideach × 2–3 ziarna, w 512 × 320 albo 576 × 320, jednym planem (`references/parametryzacja-i-kolejka.md`). Warianty różnią się ideą lub ziarnem, nigdy jednocześnie kilkoma ustawieniami.
3. **Oko, każdy obraz osobno** (Read, pełny plik). Dla każdego wpisz jedno zdanie: co widać, co przeczy kontraktowi. Dopiero po tym kroku włączasz miary, bo miara nie widzi idei.
4. **Odsiew techniczny i zgodność** (tanio): `python-ocena` `ocena-obrazu.py` wykrywa uszkodzenia (czarny lub jednolity kadr), `zgodnosc.py` mierzy, czy obraz odpowiada krótkiemu opisowi po angielsku.
5. **Ranking serii** (tylko przy co najmniej czterech obrazach): `rankinguj-warianty.py OBRAZY --opis "…"`. Wynik to odchylenia względem serii, nie ocena bezwzględna: progi zdjęć mylą dla obrazów z generatora (w pomiarze paczki `python-ocena` stół bez krzesła miał najlepsze miary techniczne i został najgorszym wariantem).
6. **Wolne pole na tekst**: `miejsce-na-tekst.py OBRAZ --okno 0.5,0.4` dla banera i hero; wymagany kontrast tekstu co najmniej 4,5 (zwykły) lub 3 (nagłówek od 24 px).
7. **Wybór**: jeden obraz z uzasadnieniem w karcie (który kierunek, które ziarno, co go odróżnia). Wybór oparty na samej miarze jest błędem; miara odsiewa, oko rozstrzyga.
8. **Poprawka jednej wady** na wybranym ziarnie (prompt albo maska albo `img2img`), powrót do kroku 3. Najwyżej trzy iteracje w kierunku: dwie bez poprawy wracają do koncepcji, nie do ustawień.
9. **Finał**: powiększenie siecią (`references/powiekszanie-modelem.md`), napisy w `magick`, formaty, ocena finału tym samym kontraktem.

## Warunki stopu

| Sygnał | Decyzja |
|---|---|
| wszystkie punkty kontraktu spełnione i obejrzane w 100% oraz w miniaturze 160 px | oddaj |
| ranking: wybrany wariant w górnej połowie serii i oko się zgadza | idź do finału |
| ranking i oko się nie zgadzają | wygrywa oko; zapisz powód w karcie |
| trzy iteracje bez poprawy tej samej wady | zmień kierunek (inna idea), nie próbnik |
| wszystkie warianty serii mają tę samą wadę | wada jest w prompcie lub koncepcji; przepisz opis sceny |

## Czego nie robić

| Błąd | Skutek | Poprawka |
|---|---|---|
| wybór po najwyższej estetyce | model estetyki nagradza gładki, „ładny” obraz, także banalny | estetyka tylko jako remis, po oku |
| ocena jednego obrazu progiem zdjęć | obraz z generatora „odpada” mimo dobrego wyglądu | ranking w serii i zgodność z opisem |
| seria z dziesięcioma ziarnami jednego promptu | kosztuje serwer, a nie zmienia idei | cztery kierunki × dwa ziarna |
| zmiana promptu i ziarna naraz | nie wiadomo, co zadziałało | jedna zmiana na próbę |
| oglądanie tylko planszy miniatur | niewidoczne artefakty dłoni, krawędzi i napisów | każdy obraz w pełnym rozmiarze |

## Przykład wywołań

```bash
python-ocena "$PYTHON_OCENA_SKILL/scripts/ocena-obrazu.py" "$COMFYUI_KATALOG"/output/kubek-*.png          # uszkodzenia
printf 'kubek-a_00001_.png\ta blue ceramic mug on a windowsill, empty plaster wall\n' > opisy.tsv
python-ocena "$PYTHON_OCENA_SKILL/scripts/zgodnosc.py" opisy.tsv --modele clip                              # zgodność z opisem
python-ocena "$PYTHON_OCENA_SKILL/scripts/miejsce-na-tekst.py" wybrany.png --okno 0.5,0.4 --rysuj podglad.png # miejsce na nagłówek
```

`PYTHON_OCENA_SKILL` to katalog `/danaco-nexus/danaco-programs/catalog/skills/python-ocena`. Pamięć: ImageReward, HPS i LAION razem to ok. 12 GB, więc nie uruchamiaj ich obok serwera ComfyUI z Qwen (kilkadziesiąt GB).

## Powiązane

`python-ocena` (miary i progi), `ocena-estetyki` (ranking jednym poleceniem), `references/kryteria-jakosci.md` (lista oglądania obrazu), `references/koncepcja-obrazu.md` (kontrakt i karta).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/seria-i-ocena.md`
