---
skill: zbarimg
danaco-id: danaco-id-0474
program: zbarimg
plik: references/diagnostyka-i-integracje.md
temat: "Diagnostyka nieudanego odczytu zbarimg, przygotowanie obrazu magick, bramki w skryptach, współpraca z qrencode zint pdftoppm python-formaty"
---

# Diagnostyka odczytu i współpraca z innymi programami

## Kiedy czytać ten plik

Czytaj go, gdy `zbarimg` nie odczytuje kodu (kod wyjścia 4), gdy odczyt zwraca inną treść niż oczekiwana, gdy kod trzeba przygotować przed odczytem, albo gdy
budujesz bramkę kontrolną w skrypcie lub łączysz odczyt z generatorami kodów. Opcje i format wyniku opisuje `references/odczyt-kodow.md`.

## Drzewo diagnostyczne przy kodzie wyjścia 4

1. Sprawdź, czy plik jest obrazem i czy się otwiera: `identify plik.png` podaje format i wymiary.
2. Sprawdź, czy kod jest w pełni widoczny, z jasnym marginesem wokół modułów.
3. Sprawdź kontrast: ciemne moduły na jasnym tle. Kod odwrócony (jasny na ciemnym) nie jest odczytywany.
4. Sprawdź symbolikę: Micro QR nie jest odczytywany; zwykły QR, EAN, UPC, Code 128 i Code 39 tak.
5. Sprawdź rozdzielczość: moduł kodu powinien mieć kilka pikseli; zdjęcie kodu z dużej odległości trzeba przyciąć i powiększyć.
6. Sprawdź, czy kod nie jest obrócony lub zniekształcony perspektywą; wyprostuj obraz.
7. Wygeneruj kod kontrolny tym samym środowiskiem (`qrencode`) i odczytaj go, żeby wykluczyć usterkę środowiska.

## Przygotowanie obrazu przed odczytem

| Problem | Zabieg | Narzędzie |
|---|---|---|
| kod odwrócony | negacja obrazu | `magick wejscie.png -negate wyjscie.png` |
| kod za mały | powiększenie | `magick wejscie.png -resize 300% wyjscie.png` |
| kod w tle zdjęcia | kadrowanie | `magick wejscie.png -crop SZERxWYS+X+Y wyjscie.png` |
| niski kontrast | normalizacja | `magick wejscie.png -normalize wyjscie.png` |
| kod w PDF | renderowanie stron | `pdftoppm -r 300 -png` |

Po każdym zabiegu odczytaj obraz ponownie i porównaj z treścią oczekiwaną. Zabiegi nie gwarantują odczytu: nieostry lub mocno uszkodzony kod pozostaje
nieczytelny.

## Odczyt jako bramka w skrypcie

Kod wyjścia 0 przy odczycie i 4 przy braku pozwalają stawiać bramki. Przykład kontroli, że wygenerowany kod zawiera oczekiwany adres:

```bash
oczekiwane="https://danaco-group.pl/oferta"
qrencode -o kod.png "$oczekiwane"
odczyt=$(zbarimg --raw -q kod.png) || { echo "kod nie odczytany" >&2; exit 1; }
[ "$odczyt" = "$oczekiwane" ] || { echo "treść kodu inna niż oczekiwana" >&2; exit 1; }
```

Porównanie z oczekiwaną treścią jest silniejsze niż samo sprawdzenie kodu wyjścia, bo wyłapuje kod odczytany, ale błędny.

## Współpraca z generatorami

| Program | Rola |
|---|---|
| `qrencode` | generuje kody QR; `zbarimg` weryfikuje je odczytem |
| `zint` | generuje kody kreskowe i inne symboliki; odczyt sprawdza je `zbarimg`, o ile jest to obsługiwana symbolika |
| `segno`, `qr-marka` | generują QR wektorowe i w kolorach marki; odczyt potwierdza skanowalność |
| `magick` | składa i przygotowuje obrazy do odczytu |
| `pdftoppm` | renderuje strony PDF do obrazów |
| `python-formaty` | odczyt w kodzie Pythona przez zxing-cpp, bez wywołania zewnętrznego procesu |

## Odczyt w skrypcie Pythona

Gdy kod ma być odczytywany z poziomu programu napisanego w Pythonie, nie wywołuj `zbarimg` jako zewnętrznego procesu. Użyj biblioteki zxing-cpp z paczki
`python-formaty`: unikasz uruchamiania procesu dla każdego obrazu i parsowania tekstu wyniku. Dla jednorazowej kontroli w powłoce wystarcza `zbarimg`.

## Ograniczenia

- Program nie dekoduje Micro QR ani kodów odwróconych.
- Program czyta tylko obrazy; PDF wymaga wcześniejszego renderowania.
- Odczyt potwierdza poprawność struktury kodu, ale nie jego czytelność w telefonie w docelowym rozmiarze i oświetleniu; ostateczny test wykonuje człowiek.
- Treść odczytanego kodu może być poufna (hasła Wi-Fi, dane osobowe); nie umieszczaj jej w raportach bez potrzeby.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zbarimg` · danaco-id-0474 · plik `references/diagnostyka-i-integracje.md`
