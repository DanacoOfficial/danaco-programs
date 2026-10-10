---
name: playwright-mcp
description: "Serwer MCP Playwright 1.63 (stdio albo HTTP): bezgłowy Chromium jako 24 narzędzia agenta (44 z --caps vision,pdf,devtools) — nawigacja, migawka drzewa dostępności z odnośnikami ref, klikanie, formularze, dialogi, czekanie na tekst, konsola, żądania sieciowe, zrzuty, JavaScript w stronie. Uczy pętli migawka, akcja, weryfikacja i testu dymnego strony po zmianie kodu. Używaj zawsze, gdy agent ma przejść przez stronę jak człowiek (formularz, logowanie, aplikacja po renderze JS), sprawdzić stronę po wdrożeniu, zebrać błędy konsoli i 404, zrobić zrzut do raportu albo zdiagnozować narzędzia mcp__playwright__*, także gdy użytkownik nie wymienia Playwright."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1096
  program: playwright-mcp
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "1.63.0"
---

# playwright-mcp — przeglądarka jako narzędzie agenta

`playwright-mcp` to nakładka na `playwright mcp` (Playwright 1.63 z `kod/node`, Chromium
z `web/playwright`): długo żyjący serwer JSON-RPC po stdio albo HTTP. Klient łączy się raz i woła
kolejne narzędzia w jednej sesji przeglądarki. Narzędzia `mcp__playwright__*` w sesjach Claude to
ten sam serwer, już podłączony. Najważniejsza cecha: **drzewo dostępności zamiast pikseli** —
`browser_snapshot` zwraca YAML z rolami, nazwami i odnośnikami `[ref=eN]`, a akcje wskazują element
przez `ref` albo selektor, bez modelu wizyjnego i zgadywania współrzędnych.

Nakładka dodaje `--headless --isolated --output-dir "$TMPDIR/playwright-mcp" --browser=chromium`
(kanału `chrome` nie ma na serwerze), a przy `TMPDIR` dłuższym niż 40 znaków daje przeglądarce
krótki katalog `/tmp/playwright-mcp-<uid>` (inaczej `Socket path too long`).

## Kiedy playwright-mcp, a kiedy inny program

- **playwright-mcp** — interaktywna sesja agenta: formularz, logowanie, aplikacja z JavaScriptem,
  test dymny po wdrożeniu, błędy konsoli i sieci, zrzut do raportu.
- **shot-scraper**, **chrome** — jeden zrzut, PDF albo DOM po renderze bez sesji.
- **puppeteer-node**, **playwright** — odtwarzalny skrypt testu w repozytorium, setki stron.
- **vnu**, **html-validate** — poprawność HTML; **achecker**, **pa11y** — dostępność z raportem;
  **lighthouse** — wydajność; **lychee** — martwe odnośniki całej witryny.
- **dembrandt-mcp** — tokeny projektowe strony.

## Zasady pracy

1. **Pętla: migawka → element po roli i nazwie → akcja → weryfikacja → nowa migawka.** Decyzje
   podejmuj na `browser_snapshot`, zrzut ekranu jest dla człowieka.
2. **Element wskazuje pole `target`**: `eN` z migawki albo unikalny selektor (`#usun`,
   `text=Wyślij`). Stary zapis `{"ref": …}` kończy się błędem walidacji. Pole `element` to krótki opis
   dla człowieka.
3. **`ref` żyje do zmiany strony.** Po nawigacji albo przerenderowaniu: `Ref eN not found in the
   current page snapshot` — weź nową migawkę zamiast ponawiać akcję.
4. **Czekaj na stan, nie na czas:** `browser_wait_for text=…` (domyślny limit akcji 5 s).
5. **Weryfikuj trzema źródłami:** tekst na stronie, `browser_network_requests` (czy poszło żądanie
   i z jakim kodem), `browser_console_messages` (nowe błędy). Licznik `Console: N errors` jest
   w każdej odpowiedzi akcji — czytaj go.
6. **Dialog JS blokuje stronę.** Odpowiedź akcji z sekcją `### Modal state` wymaga
   `browser_handle_dialog accept=true|false`; bez dialogu to narzędzie zwraca błąd.
7. **Odpowiedzi akcji nie zawierają migawki w treści** — tylko odnośnik do `page-*.yml`
   w `$TMPDIR/playwright-mcp` (katalog wspólny dla sesji konta; przy pracy równoległej podaj własny
   `--output-dir`). Pełną migawkę daje `browser_snapshot` (`depth`, `target` dla poddrzewa),
   wyszukiwanie — `browser_find`.
8. **Jedna sesja naraz, zamknięta po zadaniu** (`browser_close` albo koniec procesu) — Chromium
   zajmuje od kilkudziesięciu do ponad 150 MB na kontekst.

## Przepisy

Uścisk dłoni, lista narzędzi i migawka strony próbnej (pola formularza z nazwami dostępnymi):

```bash przepis
S="$SKILL_DIR/assets/strona-proba"
python3 "$SKILL_DIR/scripts/mcp-sesja.py" --lista --katalog "$S" browser_navigate '{"url":"{URL}/"}' browser_snapshot '{}' > wynik.txt
grep -o 'serwer: Playwright 1.63.0' wynik.txt
grep -o 'narzędzia: 24' wynik.txt
grep -o 'textbox "E-mail" \[ref=e[0-9]*\]' wynik.txt | sed 's/e[0-9]*\]/eN]/'
grep -o 'Console: 2 errors' wynik.txt | head -1
# oczekiwane: serwer: Playwright 1.63.0
# oczekiwane: narzędzia: 24
# oczekiwane: textbox "E-mail" [ref=eN]
# oczekiwane: Console: 2 errors
```

Test dymny formularza: wypełnienie jednym wywołaniem, wysłanie, czekanie na komunikat, żądania
sieciowe i błędy konsoli:

```bash przepis
S="$SKILL_DIR/assets/strona-proba"
POLA='{"fields":[{"name":"Imię","type":"textbox","target":"#imie","value":"Anna"},{"name":"E-mail","type":"textbox","target":"#email","value":"anna@example.com"},{"name":"Termin","type":"combobox","target":"#termin","value":"19.10"},{"name":"Zgoda","type":"checkbox","target":"#zgoda","value":"true"}]}'
python3 "$SKILL_DIR/scripts/mcp-sesja.py" --katalog "$S" browser_navigate '{"url":"{URL}/"}' browser_fill_form "$POLA" \
  browser_click '{"element":"Wyślij","target":"text=Wyślij"}' browser_wait_for '{"text":"Dziękujemy za zapis"}' \
  browser_network_requests '{}' browser_console_messages '{}' > wynik.txt
grep -o 'Waited for Dziękujemy za zapis' wynik.txt
grep -oE '/(api.json|brak.png) => \[[0-9]+\]' wynik.txt
grep -o '\[ERROR\] test-blad-konsoli' wynik.txt
# oczekiwane: Waited for Dziękujemy za zapis
# oczekiwane: /brak.png => [404]
# oczekiwane: /api.json => [200]
# oczekiwane: [ERROR] test-blad-konsoli
```

Dialog `confirm()`, sprawdzenie JavaScriptem i nieaktualny odnośnik:

```bash przepis
S="$SKILL_DIR/assets/strona-proba"
python3 "$SKILL_DIR/scripts/mcp-sesja.py" --katalog "$S" browser_navigate '{"url":"{URL}/"}' \
  browser_click '{"element":"Usuń","target":"#usun"}' browser_handle_dialog '{"accept":false}' \
  browser_evaluate '{"function":"() => [...document.images].filter(i => !i.alt).length + \" obraz bez alt, \" + document.getElementById(\"wynik\").textContent"}' \
  browser_click '{"element":"x","target":"e99"}' > wynik.txt || echo "kod $?"
grep -o '\["confirm" dialog with message "Na pewno?"\]' wynik.txt
grep -o '1 obraz bez alt, Anulowano' wynik.txt
grep -o 'Ref e99 not found in the current page snapshot' wynik.txt
# oczekiwane: ["confirm" dialog with message "Na pewno?"]
# oczekiwane: 1 obraz bez alt, Anulowano
# oczekiwane: Ref e99 not found in the current page snapshot
```

## Podłączenie i opcje

```bash
claude mcp add playwright -- playwright-mcp --viewport-size 1440x900
```

| Opcja | Działanie |
|---|---|
| `--viewport-size 390x844`, `--device "iPhone 15"` | rozmiar okna albo profil urządzenia |
| `--caps vision,pdf,devtools` | dodatkowe grupy narzędzi (współrzędne, PDF, śledzenie) |
| `--output-dir KATALOG` | migawki, logi i zrzuty bez jawnej nazwy |
| `--secrets plik.env` | model podaje nazwę sekretu, serwer wstawia wartość i maskuje ją |
| `--storage-state plik` | zapisany stan logowania (ciasteczka — chroń jak hasło) |
| `--port N --host 127.0.0.1` | tryb HTTP dla wielu klientów; łącz się przez `localhost` |
| `--timeout-action ms` | limit akcji (domyślnie 5000) |

Kontrakt narzędzi, tryb HTTP, sekrety, wydajność i tabela błędów: `references/praca-z-przegladarka.md`.

## Pułapki

- `playwright mcp` bez nakładki: `Chromium distribution 'chrome' is not found` albo `Socket path too long`.
- Zrzut z jawną nazwą (`filename`) zapisuje się względem katalogu roboczego procesu serwera, nie
  `--output-dir`.
- `browser_network_requests` domyślnie ukrywa udane zasoby statyczne (`static: true` — wszystkie).
- `browser_run_code_unsafe` wykonuje dowolny kod w procesie serwera — tylko na zaufanych stronach.
- W `$TMPDIR/playwright-mcp` przybywa plików z każdej akcji — sprzątaj po pracy.

## Weryfikacja wyniku

Każda teza z dowodem: fragment migawki, kod HTTP żądania, treść błędu konsoli, plik zrzutu; stan
końcowy sprawdzony po akcji (`wait_for`, `evaluate`); sesja zamknięta, pliki wynikowe uprzątnięte.

## Pliki paczki

- `scripts/mcp-sesja.py [--katalog DIR] [--limit S] [--lista] [NARZĘDZIE 'JSON' …]` — klient próbny
  jednej sesji: serwuje katalog lokalnie (`{URL}`), woła narzędzia po kolei; użyj do sprawdzenia
  argumentów narzędzi i diagnozy serwera poza hostem agenta.
- `assets/strona-proba/index.html` — formularz z etykietami, żądanie `fetch` z opóźnionym
  komunikatem, `confirm()`, obraz bez pliku i błąd konsoli; cel testów dymnych.
- `assets/strona-proba/api.json` — odpowiedź dla `fetch` strony próbnej (komunikat po wysłaniu).
- `references/praca-z-przegladarka.md` — czytaj przy pracy z formularzami i logowaniem, trybie HTTP,
  sekretach, grupach `--caps` i przy diagnozie błędów narzędzi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright-mcp` · danaco-id-1096 · plik `SKILL.md`
