---
skill: copy-ton
danaco-id: danaco-id-0386
program: copy-ton
plik: references/profil-tonu-marki.md
temat: "Profil dziesięciu tonów marki: lista tonów, z-wynik, opcja --cel, własne wzorce przez --prototypy, skrypt przygotuj-prototypy.py"
---

# Profil tonu marki

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy sprawdzasz, czy tekst brzmi jak marka (przyjazny, luksusowy, urzędowy, pilny), porównujesz
warianty nagłówka albo budujesz własny profil tonu na zdaniach z najlepszych tekstów marki.

## Spis treści

1. Dziesięć tonów
2. Z-wynik
3. Opcja --cel
4. Porównanie wariantów
5. Własny ton marki
6. Skrypt przygotuj-prototypy.py
7. Skrypt raport-tonu.sh
8. Typowe błędy

## 1. Dziesięć tonów

| Ton | Przykład zastosowania |
|---|---|
| pilny-promocyjny | „Tylko dziś”, wyprzedaże |
| urzędowy-formalny | komunikaty, regulaminy |
| luksusowy-elegancki | marki premium |
| przyjazny-swobodny | marki lifestylowe i usługowe |
| ekspercki-rzeczowy | poradniki, B2B |
| zabawny-żartobliwy | kampanie z humorem |
| empatyczny-troskliwy | zdrowie, opieka |
| inspirujący-motywujący | sport, rozwój |
| techniczny-specyfikacja | opisy parametrów |
| ekologiczny-naturalny | produkty naturalne |

Każdy ton ma w pliku `ton-prototypy.json` programu 6–7 wzorcowych zdań. Profil tekstu to jego podobieństwo do tych
zdań, liczone na osadzeniach MMLW.

## 2. Z-wynik

| Wartość | Znaczenie |
|---|---|
| powyżej +1 | ton wyraźny |
| około 0 | ton przeciętny |
| poniżej 0 | ton przeciwny |

Z-wynik jest względny wobec pozostałych tonów, więc zestaw tonów w pliku wzorców musi zawierać także kontrastowe.

## 3. Opcja --cel

```
copy-ton opis.txt --cel przyjazny-swobodny
```

Cel jest spełniony (TRAFIA), gdy ton docelowy jest w pierwszych dwóch i ma z-wynik powyżej 0,5. W przeciwnym
razie wynik to NIE TRAFIA, z podaniem miejsca tonu docelowego wśród dziesięciu.

Zmierzone dla trzech wersji opisu biura rachunkowego:

| Wersja | Ton główny (z) | Cel „przyjazny-swobodny” |
|---|---|---|
| przed | urzędowy +1,6, empatyczny +1,2, przyjazny +0,9 | miejsce 3 z 10, NIE TRAFIA |
| po redakcji stylu | empatyczny +1,4, urzędowy +1,1, przyjazny +0,9 | miejsce 3 z 10, NIE TRAFIA |
| przyjazna | empatyczny +1,3, przyjazny +1,3, urzędowy +1,1 | miejsce 2 z 10, TRAFIA |

## 4. Porównanie wariantów

```
printf 'Wariant 1\nWariant 2\n' | copy-ton - --warianty
```

Z `--warianty` każdy wiersz wejścia to osobny wariant. Zmierzone: nagłówek promocyjny „Tylko dziś -50% na wszystko!
Kup teraz, zanim znikną.” daje pilny-promocyjny +2,4; „Odkryj ponadczasową elegancję ręcznie szytych butów.” daje
luksusowy-elegancki +2,6; „Uprzejmie informujemy o zmianie regulaminu sklepu.” daje urzędowy-formalny +1,9. Sentyment
trzech wariantów: +0,70, +0,91, +0,09. Użyj tego, by sprawdzić, czy nagłówek marki premium nie „krzyczy” promocją.

## 5. Własny ton marki

Plik JSON z kluczem tonu marki i 6–10 zdaniami z jej najlepszych tekstów (różne tematy):

```json
{"aroma-marka": ["Kawa, która zna Twój poranek.", "Mielimy ziarna tuż przed parzeniem.", "..."],
 "pilny-promocyjny": ["Tylko do północy! Ostatnia szansa...", "..."]}
```

```
copy-ton nowy-tekst.txt --prototypy ton-marki.json --cel aroma-marka
```

Zostaw w pliku co najmniej 3–4 tony kontrastowe z oryginalnego `ton-prototypy.json`, bo z-wynik jest względny.

## 6. Skrypt przygotuj-prototypy.py

```
python3 $SKILL_DIR/scripts/przygotuj-prototypy.py zdania-marki.txt aroma-marka ton-marki.json
```

Skrypt czyta zdania marki (jedno w wierszu, co najmniej sześć), dołącza cztery pierwsze tony wzorcowe z pliku
programu (tylko do odczytu) i zapisuje plik JSON gotowy dla `--prototypy`. Odmawia nazwy tonu marki zgodnej z
nazwą tonu wzorcowego i pliku z mniejszą niż sześć zdań liczbą zdań. Plik wynikowy leży w katalogu projektu.

## 7. Skrypt raport-tonu.sh

```
bash $SKILL_DIR/scripts/raport-tonu.sh przyjazny-swobodny opis-uslugi.txt opis-uslugi-po.txt
```

Skrypt uruchamia `copy-ton --cel` dla każdego pliku i wypisuje wyniki pod nagłówkiem `=== plik (cel: ...)`; zapisuje je
też w plikach `NAZWA.ton.txt`. Służy do porównania tonu przed i po redakcji.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| cel „NIE TRAFIA” mimo przyjaznego tekstu | ton tematu ciągnie w stronę urzędowego | zmień konstrukcje (pytania, „Ty”, potoczne zwroty) |
| ton marki zawsze na pierwszym miejscu | brak tonów kontrastowych w pliku wzorców | dołącz 3–4 tony z oryginału |
| wyniki niestabilne | zbyt mało zdań wzorcowych | 6–10 zdań z różnych tekstów |
| `--cel` nie rozpoznaje nazwy | zła nazwa tonu | nazwy z listy w sekcji 1 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-ton` · danaco-id-0386 · plik `references/profil-tonu-marki.md`
