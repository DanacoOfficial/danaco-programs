---
skill: inkscape
danaco-id: danaco-id-0572
program: inkscape
plik: references/bledy-typowe-agenta.md
temat: "Czego agent zwykle nie robi przy znakach i grafice wektorowej"
---

# Błędy typowe agenta przy znakach i grafice wektorowej

## Kiedy czytać ten plik

Przed oddaniem znaku, ikony lub ilustracji wektorowej, i gdy wynik „wygląda poprawnie, ale jakoś pusto”.

| # | Błąd | Dlaczego szkodzi | Zamiast tego |
|---|---|---|---|
| 1 | rysowanie od razu, bez rdzenia i idei | znak poprawny, ale wymienny z tysiącem innych | `koncepcja-znaku.md`: rdzeń, 3-5 idei, tabela „element → znaczenie” przed pierwszą ścieżką |
| 2 | gradient lub cień jako „charakter” | gradient maskuje brak formy; w 16 px znika, w druku zamienia się w raster | najpierw znak w jednej barwie; gradient dopiero jako druga warstwa decyzji (Nexus: gradient ma opis „ciepło po stronie człowieka, chłód po stronie technologii”) |
| 3 | współrzędne „na oko” (11,3; 7,9) | niespójne odstępy, nie do odtworzenia | relacje z jednej grubości (`konstrukcja-i-progi.md`) |
| 4 | pomniejszanie sygnetu do favicon | kreski na ułamkach piksela; zmierzone iou_16 0,78 wobec 0,86 dla rysunku na siatce | osobny rysunek 16 i 32 px |
| 5 | cienka kreska (1 px przy 24 px) w znaku | znika w 32 px, w druku poniżej 0,25 pt wypada | kreska co najmniej 1/8 pola, w 16 px co najmniej 2 px |
| 6 | trzy warianty tego samego pomysłu różniące się kolorem | brak wyboru | warianty zmieniają jedną relację geometryczną |
| 7 | ocena „wygląda ładnie” bez obejrzenia planszy | błędy sylwetki widać dopiero w 16 px na obu tłach | `plansza-wariantow.py`, Read na PNG, odczytaj sylwetkę bez podpisu |
| 8 | napis jako `<text>` w pliku oddawanym | podmiana kroju u odbiorcy | `-T` (tekst na krzywe) po sprawdzeniu `fc-match`; źródło z tekstem zostaje u siebie |
| 9 | `--export-margin` na pliku „do eksportu z marginesem” | ignorowany w 1.4.3, margines nie powstaje | viewBox albo `magick -border` |
| 10 | eksport po błędnym id i brak kontroli | Inkscape kończy kodem 0 bez pliku | po każdym eksporcie sprawdź `test -s plik`; id z `--query-all` |
| 11 | wektoryzacja przez akcję `object-trace` | crash programu | skrypty `wektoryzuj*.sh` |
| 12 | nazwa wymyślona w pliku („SmartMark_v2”) | obce terminy w dostawie | nazwy rzeczowe: `sygnet-kolor.svg`, `sygnet-mono-bialy.svg` |
| 13 | pominięcie wariantów mono, negatywu i pola ochronnego | klient zderza się z pierwszym ciemnym tłem | zestaw wariantów i pole ochronne (wzorzec Nexusa: 1/4 boku kafla z każdej strony) i rozmiary minimalne |
| 14 | ocena kontrastu znaku na gradiencie jedną wartością | gradient ma jasny i ciemny koniec | mierz na najjaśniejszym fragmencie pod znakiem (Nexus: 2,95-3,28, czyli na granicy) |

## Lista przed oddaniem

1. Zdanie rdzenia i tabela elementów istnieją (zapisane w pliku roboczym lub w dostawie).
2. Relacje wymiarów sprawdzone skryptem; `--query-all` potwierdza obrys.
3. Plansza obejrzana, sylwetka 16 px rozpoznawalna bez podpisu.
4. `test-znaku.py`: zalicza; `kreska_16` co najmniej 1,5 px.
5. Wariant jednobarwny czarny i biały istnieje i został obejrzany.
6. Pliki oddawane: tekst w krzywych, `svgo` przeszedł, `kontrola-svg.sh` bez błędów (`potok-wydania.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape` · danaco-id-0572 · plik `references/bledy-typowe-agenta.md`
