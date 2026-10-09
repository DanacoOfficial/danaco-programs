# vale — pełny wykaz reguł w pakietach na dysku i gotowy słownik Danaco

## Pakiet `write-good` (8 reguł, styles/write-good/)

| Plik | Typ | Co łapie |
|---|---|---|
| `Cliches.yml` | existence | angielskie frazesy/utarte zwroty |
| `E-Prime.yml` | existence | formy czasownika „być" (is/was/were) — zachęca do czynnej strony |
| `Illusions.yml` | existence | powtórzone sąsiadujące słowa („the the", „very very") |
| `Passive.yml` | existence | strona bierna („was written by") |
| `So.yml` | existence | zdanie zaczynające się od „So" |
| `ThereIs.yml` | existence | konstrukcje „there is/are" (słabe otwarcie zdania) |
| `TooWordy.yml` | substitution | rozwlekłe frazy z gotową krótszą wersją |
| `Weasel.yml` | existence | słowa-wytrychy bez treści („very", „really", „basically") |

## Pakiet `proselint` (30 reguł, styles/proselint/) — skrót

| Plik | Typ | Co łapie |
|---|---|---|
| `Airlinese.yml` | existence | żargon lotniczy/korporacyjny w prozie |
| `AnimalLabels.yml` | substitution | niewłaściwe określenia zwierząt |
| `Annotations.yml` | existence | pozostawione znaczniki TODO/FIXME/XXX w tekście |
| `Apologizing.yml` | existence | nadmierne przepraszanie w tekście („I'm sorry, but") |
| `Archaisms.yml` | existence | archaizmy językowe |
| `But.yml` | existence | akapit zaczynający się od „But" |
| `Cliches.yml` | existence | frazesy (szerszy zestaw niż write-good) |
| `CorporateSpeak.yml` | existence | korpomowa („synergy", „leverage") |
| `Currency.yml` | existence | zły zapis symboli walut |
| `Cursing.yml` | existence | wulgaryzmy |
| `DateCase/Midnight/Redundancy/Spacing.yml` | existence | konwencje zapisu dat i godzin |
| `DenizenLabels.yml` | substitution | błędne nazwy mieszkańców/narodowości |
| `Diacritical.yml` | substitution | brakujące znaki diakrytyczne w zapożyczeniach |
| `GenderBias.yml` | substitution | język neutralny płciowo |
| `GroupTerms.yml` | substitution | poprawne określenia grup zbiorowych |
| `Hedging.yml` | existence | języki asekuracyjny („it seems that") |
| `Hyperbole.yml` | existence | przesada |
| `Jargon.yml` | existence | żargon branżowy bez wyjaśnienia |
| `LGBTOffensive.yml` / `LGBTTerms.yml` | existence/substitution | język inkluzywny |
| `Malapropisms.yml` | existence | pomylone podobnie brzmiące słowa |
| `Needless.yml` | substitution | zbędne słowa do usunięcia |
| `Nonwords.yml` | substitution | nie-słowa („irregardless") |
| `Oxymorons.yml` | existence | oksymorony |
| `P-Value.yml` | existence | zbyt mało miejsc po przecinku przy p-value (teksty naukowe) |
| `RASSyndrome.yml` | existence | zbędna redundancja skrótowców („PIN number") |
| `Skunked.yml` | existence | słowa sporne stylistycznie |
| `Spelling.yml` | consistency | niespójna pisownia tego samego słowa w dokumencie |
| `Typography.yml` | substitution | typografia (np. `...` → `…`) |
| `Uncomparables.yml` | existence | przymiotniki nieporównywalne w stopniu wyższym |
| `Very.yml` | existence | słowo „very" do usunięcia |

Obie tabele przydatne przy wyborze, które reguły włączyć per typ dokumentu — np. dla treści
marketingowych sensowne jest wyłączenie `P-Value` i `Currency` (nieistotne), a włączenie
`CorporateSpeak`, `Hyperbole`, `Cliches`.

## Wyłączanie pojedynczych reguł z pakietu

```ini
[*.md]
BasedOnStyles = write-good, proselint
write-good.So = NO
proselint.Very = NO
```

## Szkielet słownika terminów Danaco (do rozbudowy)

```yaml
# styles-danaco/Danaco/Terminologia.yml
extends: substitution
message: "Użyj '%s' zamiast '%s' (słownik terminów Danaco)."
level: error
ignorecase: true
swap:
  'agent AI': 'agent'
  'sztuczna inteligencja': 'AI'          # spójność skrótu w materiałach technicznych
  'setup': 'ustawienia'
  'customowy': 'niestandardowy'
  'feature': 'funkcja'
  'user': 'użytkownik'
  'dashboard': 'pulpit'
  'callback': 'wywołanie zwrotne'
```

```yaml
# styles-danaco/Danaco/ZakazaneObietnice.yml — reguła prawna/marketingowa (existence, bez zamiennika)
extends: existence
message: "Nieuzasadnione twierdzenie bez pokrycia: '%s'. Sprawdź z przeglądem marki."
level: error
ignorecase: true
tokens:
  - 'gwarantujemy 100%'
  - 'zawsze działa bezbłędnie'
  - 'nigdy się nie myli'
  - 'najlepszy na rynku'
```

```yaml
# styles-danaco/Danaco/SpojnyZapis.yml — consistency, jeden dokument = jeden wybrany wariant
extends: consistency
message: "Niespójny zapis: wybierz jeden wariant, '%s' albo '%s'."
level: warning
ignorecase: true
nonword: false
either:
  e-mail: email
  Nexus: NEXUS
```

## `.vale.ini` produkcyjny dla katalogu dokumentacji Danaco

```ini
StylesPath = /danaco-nexus/danaco-programs/dokumenty/vale/program/styles
StylesPath = styles-danaco
MinAlertLevel = suggestion

[*.{md,mdx}]
BasedOnStyles = Danaco
# angielskie pakiety tylko dla treści oznaczonych jako EN, patrz katalog osobny poniżej

[docs-en/*.md]
BasedOnStyles = Danaco, write-good, proselint
```
Uwaga (poprawiona, sprawdzona na tym serwerze): `StylesPath` w Vale 3.19 **NIE przyjmuje** kilku
katalogów rozdzielonych `:` w jednym wierszu — `StylesPath = .../styles:styles-danaco` kończy się
`E201 Invalid value … The path '.../styles:styles-danaco' does not exist`, kod wyjścia 2 (sprawdzone:
Vale traktuje cały ciąg ze znakiem `:` jako jedną, nieistniejącą ścieżkę). Działający sposób na
kilka katalogów stylów naraz to **powtórzenie klucza `StylesPath =` w osobnych wierszach** (jak
wyżej) — Vale scala je w listę; sprawdzone: obie sekcje (`Danaco` z `styles-danaco` i
`write-good`/`proselint` z katalogu programu) działają jednocześnie w jednym pliku `.vale.ini` bez
kopiowania czy dowiązań plików.

## Typowe pułapki przy pisaniu własnych reguł `substitution`

1. **Brak `ignorecase: true`** — reguła nie złapie wariantu na początku zdania (wielka litera).
2. **Zbyt ogólny wzorzec w `existence`/`substitution`** — pojedyncze słowo bez granic wyrazu (`\b`)
   złapie też fragment dłuższego słowa. Dla reguł spoza `swap` (czyli `tokens` w typie `existence`)
   `vale` domyślnie dodaje granice wyrazu, ale przy wzorcach ze spacjami wewnątrz (fraza
   wielowyrazowa) warto to zweryfikować na przykładzie z podobnym, ale innym słowem obok.
2. **Reguła `level: error` na regule, która ma być tylko poradą** — zawyża liczbę błędów blokujących
   publikację; rozważ `warning`/`suggestion` dla reguł niepewnych/dyskusyjnych.
3. **Testowanie nowej reguły na całym repo od razu** — zawsze najpierw mały plik testowy z jednym
   celowym złamaniem reguły i jednym poprawnym zdaniem obok, potem dopiero pełny skan.
