# Przykład 02: stany po interakcji – menu i okno modalne

**Zadanie.** Strona konta (`index.html`): menu rozwijane przyciskiem i okno potwierdzenia usunięcia
konta. Problemy kryją się w stanach niewidocznych przy załadowaniu. Wykryć je i naprawić (`index-po.html`).

**Polecenia (sprawdzone 02.10.2026).**
```bash
P=/danaco-nexus/danaco-programs/katalog/skille/pa11y; E=$P/examples/02-stany-interakcji
python3 -m http.server 19041 --bind 127.0.0.1 --directory $E >/dev/null 2>&1 & SRV=$!
U=http://127.0.0.1:19041
pa11y --runner axe --runner htmlcs --reporter json $U/index.html                         # stan po załadowaniu
pa11y --runner axe --runner htmlcs --config $E/pa11y-menu.json --reporter json $U/index.html   # akcja: otwórz menu (telefon)
pa11y --runner axe --runner htmlcs --config $E/pa11y-okno.json --reporter json $U/index.html   # akcja: otwórz okno + zrzut
node $P/scripts/test-klawiatury.mjs $U/index.html --klik '#usun-konto' --kontener '#tlo'
# po poprawkach:
pa11y --runner axe --runner htmlcs --config $E/pa11y-okno-po.json $U/index-po.html
node $P/scripts/test-klawiatury.mjs $U/index-po.html --klik '#usun-konto' --kontener '#okno'
kill $SRV
```

**Wyniki `index.html`.**
| Stan | axe | htmlcs |
|---|---|---|
| po załadowaniu | 0 | 5: 3× `NoSuchID` (linki menu do nieistniejących kotwic), pole hasła w UKRYTYM oknie bez etykiety (H91, F68) |
| menu otwarte (akcje, 390 px) | **3× color-contrast** (linki `#aaa`) | + 3× G18 kontrast |
| okno otwarte | 0 (placeholder „Hasło” uznany za nazwę) | jak po załadowaniu |

Test klawiatury okna: `fokus ucieka z okna #tlo pod spód: <button> „Menu”`, `okno #tlo bez role="dialog"`,
pole bez nazwy – kod 1. Kontrast menu wyszedł dopiero po akcji `click element #otworz-menu`; axe
pomija elementy ukryte, htmlcs sprawdza też ukryte (stąd różnice).

**Poprawki (`index-po.html`):** menu z `hidden` i `aria-expanded`, kontrast linków 8,3:1 (#1f4f8a na białym; było #aaa – 2,3:1), kotwice
istnieją; okno jako natywny `<dialog>` + `showModal()` (tło nieaktywne, fokus wewnątrz, Escape),
`aria-labelledby`, `<label>` dla hasła, powrót fokusu do wyzwalacza po zamknięciu.

**Wyniki `index-po.html`:** wszystkie trzy stany – 0 błędów (oba silniki), test klawiatury okna –
0 problemów (fokus po ostatnim przycisku wraca do pola w oknie).
