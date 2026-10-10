---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa: budowa, ładowarki, wykresy, układ i zrzuty"
---

# Diagnoza

## Kiedy czytać ten plik

Gdy raport zachowuje się inaczej, niż zakładasz: budowa pada, wykres wygląda drobno, liczby się nie zmieniają, audyt zgłasza błąd.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| strona bez stylów (lista numerowana, niebieskie linki) | `style:` zastępuje motyw | zaimportuj `observablehq:default.css` i motyw w pliku stylów |
| pismo wykresu wygląda drobno, choć kod mówi 13 px | wykres narysowany na szerokość kolumny i zmniejszony | `resize((width) => …)` |
| `<rect> attribute width: A negative value` w konsoli | wykres rysowany przy szerokości 0 przed układem | `width: Math.max(width, 320)` |
| liczby w raporcie nie zmieniają się po zmianie danych | `[using stale]`, cache ładowarki | `rm -r …/src/.observablehq/cache/data` |
| `observable build` pada przy pobieraniu | brak sieci do cdn.jsdelivr.net | proxy `HTTPS_PROXY`; po pierwszej budowie importy są w cache |
| ładowarka `.sh` nie tworzy pliku | brak `chmod +x` albo błąd SQL | `bash src/data/x.csv.sh | head`, `set -euo pipefail` |
| etykiety osi zlewają się przy 375 px | zbyt wiele znaczników | rzedź: `width < 500 && n % 2 === 0 ? "" : …` |
| liczby w komórkach mapy nachodzą na siebie | gęsta siatka na wąskim ekranie | etykiety tylko przy `width >= 700` i górnym kwartylu |
| wykres z `sql` pusty | `BigInt` | `Number(…)` |
| podkatalog: brak danych i stylów | brak `base` | `base: "/raporty/"` |
| audyt: cele dotyku < 24 px | kotwica nagłówka ma kilka pikseli | `.observablehq-header-anchor {min-width: 24px; min-height: 24px}` |
| audyt: tekst poniżej 12 px | pismo 10 px Plot lub legendy | `main svg text {font-size: 13px}` |
| audyt: obcy host w zapytaniach | czcionka Google | `globalStylesheets: []` |
| nagłówek wyśrodkowany na telefonie | `text-align: center` na kotwicy nagłówka | usuń centrowanie |
| port 3000 zajęty | podgląd domyślny | `--port` powyżej 20000 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `references/diagnoza.md`
