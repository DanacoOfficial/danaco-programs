# transicc — format CGATS i katalog profili na serwerze

Materiał uzupełniający do `SKILL.md`.

## Pełny poprawny szablon pliku CGATS wejściowego

```
KolorMarki
NUMBER_OF_FIELDS 4
BEGIN_DATA_FORMAT
SAMPLE_ID RGB_R RGB_G RGB_B
END_DATA_FORMAT
NUMBER_OF_SETS 3
BEGIN_DATA
1 11 11 18
2 75 59 255
3 255 255 255
END_DATA
```

Zasady sprawdzone w próbie:
- Pierwsza linia to dowolny identyfikator/nazwa zestawu (nie jest interpretowana jako dane, ale musi być obecna).
- `NUMBER_OF_FIELDS` **musi** dokładnie odpowiadać liczbie kolumn w `BEGIN_DATA_FORMAT` (tu: `SAMPLE_ID`, `RGB_R`, `RGB_G`, `RGB_B` = 4 pola) — pominięcie tej linii albo błędna liczba kończy się błędem `Wrong NUMBER_OF_FIELDS` i **całkowitym odrzuceniem pliku** jako nierozpoznanego CGATS, nie tylko błędem tej jednej linii.
- `NUMBER_OF_SETS` musi zgadzać się z liczbą wierszy danych między `BEGIN_DATA`/`END_DATA`.
- Nazwy kolumn dla wejścia RGB: `RGB_R RGB_G RGB_B` (wartości 0–255). Dla wejścia CMYK: `CMYK_C CMYK_M CMYK_Y CMYK_K` (wartości 0–100). Dla Lab: `LAB_L LAB_A LAB_B`.
- Kodowanie pliku: ASCII/UTF-8 bez BOM działa bez problemu.

## Struktura pliku wyjściowego (co dostajesz z powrotem)

```
CGATS.17
ORIGINATOR	"icctrans"
#
# Data follows
#
NUMBER_OF_SETS	3
NUMBER_OF_FIELDS	5
BEGIN_DATA_FORMAT
 SAMPLE_ID	CMYK_C	CMYK_M	CMYK_Y	CMYK_K
END_DATA_FORMAT
BEGIN_DATA
 1	26.83	17.8	49.76	97.97
 2	78.46	62.8	0	0
 3	0	0	0.001526	0.001526
END_DATA
```

Separator kolumn: tabulator. `SAMPLE_ID` z pliku wejściowego jest zachowywany w wyjściu — dzięki temu można łatwo połączyć (`join`/`paste`) wejście i wyjście po tym samym ID do raportu „przed/po”. Parsowanie w Pythonie: `pandas.read_csv(plik, sep='\t', skiprows=8, skipfooter=1, engine='python')` (dostosuj `skiprows` do faktycznej liczby linii nagłówka).

## Katalog profili ICC dostępnych na serwerze (przykłady, nie wyczerpująca lista)

Profile dołączone do Krity (`/danaco-nexus/danaco-programs/grafika/krita/program/app/usr/share/color/icc/krita/`) — wolne do użytku ogólnego, ale **nie są profilami konkretnej drukarni**:

| Plik | Przestrzeń | Zastosowanie testowe |
|---|---|---|
| `cmyk.icm` | CMYK | ogólny profil wyjściowy CMYK — przykład, nie profil realnej maszyny drukarskiej |
| `sRGB-elle-V2-g10.icc` | RGB | sRGB alternatywny wobec wbudowanego `*sRGB` |
| `Gray-D50-elle-V2-g22.icc` / `-g18.icc` | Gray | skala szarości o różnej gammie (2.2 vs 1.8) |
| `Rec2020-elle-V4-g10.icc` | RGB | szeroki gamut wideo HDR (Rec.2020) |
| `Lab-D50-Identity-elle-V2.icc` | Lab | tożsamościowy — do testów samego mechanizmu konwersji |
| `XYZ-D50-Identity-elle-V4.icc` | XYZ | jw. |

**Do pracy produkcyjnej z realną drukarnią**: poproś dział DTP/drukarnię o właściwy profil (typowo FOGRA39/FOGRA51 dla offsetu europejskiego, SWOP/GRACoL dla USA, albo profil dedykowany konkretnej maszynie) i użyj go zamiast przykładów z Krity. Wartości liczbowe konwersji **różnią się odczuwalnie** między profilami generycznymi a rzeczywistym profilem maszyny.

## Skrypt: konwersja palety marki z pliku YAML/JSON do CGATS i z powrotem

Do zautomatyzowania sprawdzania całej palety marki (np. wpisów tokenów kolorów z `terrazzo`/`style-dictionary`) najprościej:

1. Wyeksportuj listę kolorów marki jako `nazwa,R,G,B` (CSV).
2. Przekształć do CGATS (nagłówek jak w szablonie wyżej, `SAMPLE_ID` = kolejny numer, osobno zachowaj mapowanie numer→nazwa).
3. `transicc -i*sRGB -o PROFIL.icc -t1 -b wejście.cgats wyjście.cgats`.
5. Sparsuj wyjście, dołącz z powrotem nazwy kolorów po `SAMPLE_ID`, zapisz jako raport (Markdown/CSV) do dokumentacji marki.

Ten wzorzec jest szybszy i mniej podatny na pomyłki niż pętla powłoki wywołująca `transicc` osobno dla każdego koloru marki.
