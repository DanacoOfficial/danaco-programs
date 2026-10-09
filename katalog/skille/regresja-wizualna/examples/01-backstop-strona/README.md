# Przykład 01: BackstopJS – strona oferty, stabilizacja, regresja 3 px

**Zadanie.** Strona oferty (`strona/`) ma elementy zmienne (data i godzina, losowy licznik odwiedzin)
i animowany baner. Ustawić regresję wizualną dla całej strony i sekcji kart w dwóch szerokościach,
tak by była stabilna, i sprawdzić, czy wykrywa drobną zmianę CSS.

**Pliki.** `backstop.json` (2 scenariusze × 2 viewporty, `hideSelectors` dla `#data` i `#licznik`,
`misMatchThreshold` 0,1 % dla strony i 0 dla kart, `requireSameDimensions`, raporty CI + JSON),
`engine_scripts/onReady.js` (wyłącza animacje/przejścia/kursor, czeka na fonty).

**Polecenia (sprawdzone 02.10.2026, BackstopJS 6.3.25).**
```bash
R=/danaco-nexus/danaco-programs/katalog/skille/regresja-wizualna/examples/01-backstop-strona
W=$TMPDIR/bs && mkdir -p $W && cp -a $R/. $W/ && cd $W
python3 -m http.server 19045 --bind 127.0.0.1 --directory strona >/dev/null 2>&1 & SRV=$!
env -u DISPLAY backstop reference --config=backstop.json          # 4 wzorce, 1,9 s
env -u DISPLAY backstop test --config=backstop.json               # ×3
sed -i 's/padding:.6rem 1.2rem/padding:.7rem 1.2rem/' strona/styl.css   # przycisk wyższy o 3,2 px (0,1 rem × 2)
env -u DISPLAY backstop test --config=backstop.json; echo $?
kill $SRV
```

**Wyniki.**
| Przebieg | Wynik |
|---|---|
| 3 × test bez zmian | 4 Passed / 0 Failed, kod 0 (stabilnie) |
| ta sama konfiguracja bez `hideSelectors` i `onReady.js` | kod 1: desktop całej strony `size: isDifferent, content: 0.29 %` – sama zmiana zegara i licznika |
| padding przycisku 0,6 → 0,7 rem | kod 1, 4/4 Failed: strona telefon 5,98 %, desktop 0,67 %; karty telefon 7,67 %, desktop 2,30 %, wszędzie `size: isDifferent` |

Raporty: `wyniki/ci_report/xunit.xml` (JUnit), `wyniki/json_report/jsonReport.json` (`status`,
`misMatchPercentage`, ścieżka obrazu różnicy). Podgląd różnicy kart (desktop):
`miniatura-roznica-karty-desktop.png` – różowe obrysy przycisków przesuniętych w dół.

**Wnioski.** Bez stabilizacji test jest bezużyteczny (czerwony bez zmian w kodzie). Próg 0 % dla
komponentu i zrzut selektora (`.karty`) dają najczulszy sygnał; dla całej strony próg 0,1 % i
`requireSameDimensions` – zmiana wysokości strony zawsze jest błędem do obejrzenia.
