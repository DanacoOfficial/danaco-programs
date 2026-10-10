---
name: num2words
description: "num2words 0.5.14: liczby słownie w 56 językach, po polsku liczebniki główne, porządkowe i lata, a przez API Pythona kwoty w złotych, euro i dolarach z poprawną odmianą (złote, złotych, grosze). Paczka daje skrypt kwoty słownie do faktur i umów (także zapis 56/100). Używaj zawsze, gdy trzeba zapisać kwotę słownie na fakturze, w umowie albo przelewie, liczbę albo rok słownie, liczebnik porządkowy, albo przygotować liczby słownie w tekście dla lektora przed syntezą mowy. Uwaga: w wierszu poleceń --to currency daje euro, a liczba całkowita w API waluty jest liczona w groszach. Typografię liczb robi typograf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0421
  program: num2words
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.5.14"
---

# num2words

Biblioteka num2words zamienia liczby na słowa według reguł języka. Polecenie `num2words` jest jej
wierszem poleceń ze środowiska Pythona lektorów (`dzwiek/glos/srodowisko`); pełne możliwości —
kwoty w złotych, odmiana walut, opcje separatora — daje dopiero API Pythona tego środowiska.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `num2words` → `bin/num2words` → `dzwiek/glos/srodowisko/bin/num2words` |
| Python z biblioteką | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python` (w paczce: `PY`) |
| wersja | 0.5.14 |
| konwertery | `cardinal`, `ordinal`, `ordinal_num`, `year`, `currency` (`--list-converters`) |
| waluty w polskim | `PLN`, `EUR`, `USD`; inne (`CHF`, `GBP`, `CZK`) → `NotImplementedError` |
| szum na stderr | `SyntaxWarning: invalid escape sequence` z biblioteki docopt — nieszkodliwy, `2>/dev/null` |

Kiedy co innego: typografia liczb w tekście (twarde spacje, zapis kwot cyframi) — `typograf`;
odmiana wyrazów obok liczebnika — `odmiana`; cały tekst dla lektora — skill lektora, a tu tylko liczby.

## Przepisy

### Liczebniki główne, porządkowe i lata

```bash przepis
num2words 1234 --lang pl 2>/dev/null
num2words 22 --lang pl --to ordinal 2>/dev/null
num2words 2026 --lang pl --to year 2>/dev/null
num2words 1234.56 --lang pl 2>/dev/null
# oczekiwane: tysiąc dwieście trzydzieści cztery
# oczekiwane: dwudziesty drugi
# oczekiwane: dwa tysiące dwadzieścia sześć
# oczekiwane: tysiąc dwieście trzydzieści cztery przecinek pięćdziesiąt sześć
```

Liczebnik porządkowy jest w rodzaju męskim mianownika („trzeci”); inne przypadki i rodzaje dobierz
w redakcji (`odmiana`). `--to ordinal_num` po polsku nie działa (wypisuje pomoc).

### Kwota w złotych: skrypt paczki zamiast --to currency

```bash przepis
PY=/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
num2words 1234.56 --lang pl --to currency 2>/dev/null
"$PY" "$SKILL_DIR/scripts/kwota_slownie.py" "1 234,56"
"$PY" "$SKILL_DIR/scripts/kwota_slownie.py" 1234,56 --faktura
"$PY" "$SKILL_DIR/scripts/kwota_slownie.py" 2
# oczekiwane: euro, pięćdziesiąt sześć centów
# oczekiwane: tysiąc dwieście trzydzieści cztery złote, pięćdziesiąt sześć groszy
# oczekiwane: tysiąc dwieście trzydzieści cztery złote 56/100
# oczekiwane: dwa złote, zero groszy
```

Wiersz poleceń nie ma opcji waluty i zawsze podaje euro. Skrypt przyjmuje przecinek, kropkę i spacje
(także twarde), zaokrągla do groszy po zasadach handlowych i obsługuje `--waluta EUR|USD`.

### Pułapki API: liczba całkowita to grosze, float zaokrągla źle

```bash przepis
PY=/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
"$PY" -W ignore -c "
from decimal import Decimal
from num2words import num2words as n
print('int 101:', n(101, lang='pl', to='currency', currency='PLN'))
print('Decimal 101:', n(Decimal('101.00'), lang='pl', to='currency', currency='PLN'))
print('float 1.005:', n(1.005, lang='pl', to='currency', currency='PLN'))"
"$PY" "$SKILL_DIR/scripts/kwota_slownie.py" 1,005
# oczekiwane: int 101: jeden złoty, jeden grosz
# oczekiwane: Decimal 101: sto jeden złotych, zero groszy
# oczekiwane: float 1.005: jeden złoty, zero groszy
# oczekiwane: jeden złoty, jeden grosz
```

Z `to='currency'` liczba całkowita jest liczona w najmniejszej jednostce (101 = 1,01 zł). Podawaj
zawsze `Decimal` z dwoma miejscami po przecinku, nigdy float — 1,005 jako float daje „zero groszy”.

### Liczby ujemne i opcje kwoty

```bash przepis
PY=/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
num2words -5 --lang pl > u.txt 2>&1 || echo "ujemna w CLI: kod=$?"
"$PY" "$SKILL_DIR/scripts/kwota_slownie.py" -- -12,30
"$PY" -W ignore -c "
from decimal import Decimal
from num2words import num2words as n
k = Decimal('1234.56')
print(n(k, lang='pl', to='currency', currency='PLN', separator=' i'))
print(n(k, lang='pl', to='currency', currency='PLN', cents=False))"
# oczekiwane: ujemna w CLI: kod=1
# oczekiwane: minus dwanaście złotych, trzydzieści groszy
# oczekiwane: złote i pięćdziesiąt sześć groszy
# oczekiwane: złote, 56 groszy
```

Wiersz poleceń bierze `-5` za opcję, a polski konwerter w API kończy się `ValueError` dla liczby
ujemnej — skrypt dopisuje „minus” sam. `separator` zmienia łącznik złotych i groszy, `cents=False`
zostawia grosze cyframi.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „… euro, … centów” zamiast złotych | wiersz poleceń zna tylko euro | `scripts/kwota_slownie.py` albo API z `currency='PLN'` |
| „jeden złoty, jeden grosz” dla 101 | liczba całkowita w `to='currency'` to grosze | `Decimal('101.00')` |
| zgubiony grosz | float (1,005) | `Decimal` z `quantize(Decimal('0.01'), ROUND_HALF_UP)` |
| `ValueError: invalid literal … '-'` | liczba ujemna po polsku | wartość bezwzględna i „minus” |
| `NotImplementedError` dla `CHF` | polski zna tylko PLN, EUR, USD | nazwę waluty dopisz ręcznie do kwoty słownie |
| pomoc zamiast wyniku | `-5` jako opcja albo `--to ordinal_num` | patrz wyżej |
| `SyntaxWarning` na stderr | stara biblioteka docopt | `2>/dev/null` albo `python -W ignore` |

Odmiana, rodzaje i liczby w tekście dla lektora: `references/polski-odmiana-i-lektor.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/kwota_slownie.py` | kwota słownie na fakturę, umowę albo przelew (PLN, EUR, USD; zapis NN/100; kwoty ujemne) |
| `references/polski-odmiana-i-lektor.md` | gdy liczba stoi w zdaniu (przypadek, rodzaj), przy datach i godzinach oraz przy przygotowaniu tekstu dla lektora |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `num2words` · danaco-id-0421 · plik `SKILL.md`
