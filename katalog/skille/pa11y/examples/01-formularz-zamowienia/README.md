# Przykład 01: formularz zamówienia – audyt dwoma silnikami, test klawiatury, raport dla klienta

**Zadanie.** Strona `przed/index.html` (typowy formularz z szablonu): brak `lang`, logo bez `alt`,
ikona koszyka jako jedyna treść linku, pola tylko z `placeholder`, wymagalność oznaczona kolorem,
szary tekst, „przycisk” z `div onclick`, przycisk-ikona bez nazwy, `outline:none`, nagłówki ze `span`,
link „kliknij tutaj”, tabela bez nagłówków. Zrobić audyt, raport dla klienta i wersję poprawioną.

**Polecenia (sprawdzone 02.10.2026; pa11y 10.0.0, axe 4.13, Playwright 1.63).**
```bash
P=/danaco-nexus/danaco-programs/katalog/skille/pa11y; E=$P/examples/01-formularz-zamowienia
python3 -m http.server 19040 --bind 127.0.0.1 --directory $E >/dev/null 2>&1 & SRV=$!
$P/scripts/audyt-a11y.sh http://127.0.0.1:19040/przed/index.html http://127.0.0.1:19040/po/index.html
node $P/scripts/test-klawiatury.mjs http://127.0.0.1:19040/przed/index.html
node $P/scripts/test-klawiatury.mjs http://127.0.0.1:19040/po/index.html
kill $SRV
```

**Wyniki.**
| Miara | przed | po |
|---|---|---|
| ustalenia surowe (htmlcs + axe) | 25 (htmlcs 14, axe 11) | 0 |
| po deduplikacji (jeden wiersz na element) | 12: P1 = 9, P2 = 3 | 0 |
| test klawiatury | 13 problemów: `div.przycisk „Zamów”` nieosiągalny, fokus niewidoczny ×8, element bez nazwy ×5 | 0 problemów, 10 elementów w logicznej kolejności |
| czas | audyt 2 stron 3,2 s; klawiatura 0,3 s | |

Raport Markdown z tego przebiegu: `raport-przed.md` (tabela priorytet / kryterium / problem / element / silniki).

**Czego nie wykrył żaden automat** (znalezione przeglądem ręcznym, poprawione w `po/`): nagłówki
udawane `span` (1.3.1), wymagalność tylko kolorem (1.4.1), „kliknij tutaj” (2.4.4), tabela bez `th`
(1.3.1), brak komunikatu błędu powiązanego z polem (3.3.1). axe nie zgłosił pól z samym `placeholder`
(uznaje go za nazwę) – zgłosił je htmlcs i test klawiatury.

**Poprawki (`po/index.html`):** `lang="pl"`, `viewport`, `header/nav/main`, `h1`, `<label for>` dla każdego
pola + `autocomplete`, gwiazdka i tekst zamiast koloru, błąd przez `aria-describedby` + `aria-invalid`,
prawdziwe `<button>`, `aria-label` dla przycisku-ikony (obraz `alt=""`), `:focus-visible` 3 px,
kontrast ≥ 4,5:1, cele ≥ 44 px, opisowy link do PDF z rozmiarem, tabela z `caption` i `th scope`.
