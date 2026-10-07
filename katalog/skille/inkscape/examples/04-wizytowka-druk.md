# Przykład 4: wizytówka do drukarni (CMYK, spad 3 mm)

**Zadanie.** Wizytówka 85×55 mm z ciemnym tłem do krawędzi (`wizytowka.svg`, jednostka = 1 mm,
tło `x=-3 y=-3 91×61`), PDF do offsetu.

**Polecenia.**
```bash
bash scripts/druk-cmyk.sh examples/wizytowka.svg $TMPDIR/wiz.pdf 3
bash scripts/druk-cmyk.sh examples/logo-wzor.svg  $TMPDIR/logo-druk.pdf 3   # dla porównania
```

**Wynik (01.10.2026):**
```
wizytówka: strona 257.95 x 172.91 pts | fonty 0 | obrazy 0
           pokrycie C 70.7 M 55.3 Y 69.0 K 65.1 % | TAC max 273% | spad: zadrukowany (74%)
logo:      strona 377.01 x 137.01 pts | fonty 0 | obrazy 1 (gradient zrastrowany przez gs)
           TAC 273% | spad: BIAŁY (grafika nie wychodzi za stronę w źródle)
```

**Ocena.** Format 91×61 mm (85×55 + 2×3 mm spadu) – zgodny. Fonty 0 – tekst w krzywych. TAC 273%
dla tła #1E2A23: dopuszczalne na papierze powlekanym (≤ 300%), na niepowlekanym (eko, 260–280%)
graniczne – przy papierze niepowlekanym zaproponuj tło C70 M40 Y60 K80 (~250%) albo poproś drukarnię
o konwersję ich profilem. Dla logo skrypt poprawnie ostrzegł, że spad będzie biały – logo nie ma
tła do krawędzi, więc w tym przypadku to nie błąd. Tekst kontaktowy 3 mm (≈ 8,5 pt) w kontrze –
powyżej minimum 6 pt.
