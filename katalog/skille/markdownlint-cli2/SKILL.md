---
name: markdownlint-cli2
description: "Sprawdza pliki Markdown regułami MD001–MD060 (markdownlint-cli2 0.23.3, silnik markdownlint 0.41.1): nagłówki i odstępy wokół nich, listy, bloki kodu bez języka, długość linii, gołe adresy, puste i nieopisowe linki, kotwice spisu treści, tabele, spacje na końcu; poprawia mechanicznie (--fix, --format ze stdin), konfiguracja .markdownlint-cli2.jsonc z globami i wykluczeniami, własne reguły JS. Używaj zawsze przy pisaniu i przeglądzie README, dokumentacji, skilli i plików .md przed publikacją oraz jako kontroli stylu Markdown w haku i CI."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/markdownlint-cli2, Node.js), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0781
  program: markdownlint-cli2
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.23.3"
---

# markdownlint-cli2 — linter plików Markdown

Pilnuje struktury i spójności dokumentów `.md`: pusta linia wokół nagłówków, list i bloków kodu,
jeden nagłówek pierwszego poziomu, jednolity znacznik list, język bloku kodu, brak gołych adresów
i pustych linków, poprawne kotwice, długość linii, styl tabel. Część reguł naprawia sam (`--fix`),
decyzje treściowe zostawia człowiekowi. Węzeł Node.js, offline, około 0,2 s na plik.

## Kiedy sięgać, a kiedy po inny program

- README, dokumentacja projektu, dzienniki zmian, skille i standardy przed publikacją; kontrola stylu
  w haku i CI.
- Pisownia i gramatyka polska — `copy-sprawdz`, `languagetool`, `hunspell`; styl i terminologia —
  `vale`; literówki angielskie w kodzie i README — `typos`.
- Formatowanie całych plików (wyrównanie tabel, listy) — `prettier --write`, potem markdownlint jako
  kontrola.
- Czy odnośniki działają (sieć) — `lychee`; markdownlint sprawdza tylko kotwice wewnątrz pliku.
- Podpowiedzi w edytorze i nawigacja po dokumentacji — `marksman`.

## Sposób użycia

Wynik (lista uwag) idzie na **stderr**, nagłówek z wersją na stdout — w skryptach przekierowuj
`2>&1`. Format wiersza: `plik:wiersz[:kolumna] error MDxxx/nazwa Opis [Context: "…"]`.

```bash przepis
printf '#Zly\nTekst\n- a\n* b\n\n```\nx\n```\nhttp://example.com\n' > a.md
markdownlint-cli2 a.md 2>&1 || echo "kod=$?"
# oczekiwane: MD018/no-missing-space-atx
# oczekiwane: MD004/ul-style Unordered list style [Expected: dash; Actual: asterisk]
# oczekiwane: MD040/fenced-code-language
# oczekiwane: MD034/no-bare-urls
# oczekiwane: kod=1
```

Kody wyjścia: 0 — brak uwag, 1 — są uwagi, 2 — błąd (np. nieczytelna konfiguracja). Plik, który nie
istnieje, albo glob bez dopasowań daje `Linting: 0 files` i **kod 0** — w kontroli sprawdzaj, czy liczba
plików jest większa od zera. `--version` nie jest opcją: zostaje potraktowane jak wzorzec.

### Poprawki automatyczne

`--fix` zmienia pliki w miejscu (bez kopii — pracuj na czystym drzewie git i przejrzyj `git diff`).
Naprawia odstępy, znaczniki list, gołe adresy (`<https://…>`), spacje na końcu. Robi jeden przebieg:
poprawka jednej reguły może odsłonić inną (np. po dodaniu spacji w `#Zly` wychodzi MD022), więc
uruchom `--fix` drugi raz.

```bash przepis
printf '#Zly\nTekst\n- a\n* b\n' > b.md
markdownlint-cli2 --fix b.md >/dev/null 2>&1 || true
markdownlint-cli2 --fix b.md >/dev/null 2>&1 && echo "po dwóch przebiegach: czysto"
cat b.md
# oczekiwane: po dwóch przebiegach: czysto
# oczekiwane: # Zly
# oczekiwane: - b
```

`--format` to filtr stdin → stdout: poprawia Markdown generowany skryptem przed zapisem.
`-` jako wzorzec sprawdza stdin bez poprawiania.

```bash przepis
printf '# A\ntekst\n*  x\n' | markdownlint-cli2 --format > wynik.md
cat wynik.md
# oczekiwane: * x
```

### Konfiguracja projektu

`.markdownlint-cli2.jsonc` w korzeniu repozytorium (wzór: `assets/markdownlint-cli2.jsonc`) ustala
reguły (`config`), wzorce (`globs`) i wykluczenia (`ignores`); wtedy samo `markdownlint-cli2` bez
argumentów sprawdza całe repozytorium. Domyślna długość linii 80 znaków to trzy czwarte uwag
w polskiej dokumentacji — wzór podnosi ją do 120 i wyłącza dla tabel i kodu. Domyślna lista MD059
jest angielska; własna lista **zastępuje** domyślną, więc wzór zawiera słowa polskie i angielskie.

```bash przepis
cp "$SKILL_DIR/assets/markdownlint-cli2.jsonc" .markdownlint-cli2.jsonc
mkdir -p docs node_modules/pakiet
printf '# T\n\nSzczegóły [tutaj](https://example.com).\n' > README.md
python3 -c "print('# D\n\n' + 'słowo ' * 19 + 'koniec')" > docs/a.md
printf '#Zly\n' > node_modules/pakiet/x.md
markdownlint-cli2 2>&1 || echo "kod=$?"
# oczekiwane: Linting: 2 files
# oczekiwane: README.md:3:12 error MD059/descriptive-link-text
# oczekiwane: kod=1
```

Wzorce podawaj w cudzysłowie (`"**/*.md" "#node_modules"`), żeby nie rozwinęła ich powłoka;
do wykluczeń używaj `#` zamiast `!` (bash interpretuje `!`). Kropka (`markdownlint-cli2 .`) oznacza
tylko pliki `*.md` bieżącego katalogu, nie całe drzewo. `.markdownlint.jsonc` w podkatalogu nadpisuje
reguły dla plików w nim; `--config plik` ustala konfigurację bazową.

### Wyłączenia w dokumencie

```markdown
<!-- markdownlint-disable-next-line MD013 -->
Bardzo długa linia — cytat z umowy.
<!-- markdownlint-disable MD033 -->  …  <!-- markdownlint-enable MD033 -->
<!-- markdownlint-disable-file MD041 -->
```

`"noInlineConfig": true` w konfiguracji zabrania takich wyłączeń.

## Pułapki

- `--fix` w haku bez dodania poprawionych plików do indeksu zostawia poprawkę tylko w katalogu
  roboczym — w lefthook ustaw `stage_fixed: true`.
- Wzorzec `**` bez wykluczeń wchodzi do `node_modules` — zawsze `"#node_modules"` albo `ignores`.
- Tabele najłatwiej utrzymać `prettier --write`; MD060 zostaw jako strażnika.
- MD013 nie zgłasza linii bez spacji za limitem (długie adresy, ścieżki) — nie potrzebują wyjątków.
- Raporty zapisuj w `$TMPDIR` albo katalogu CI; `~` jest zamknięty do zapisu.

## Pliki paczki

- `references/reguly-i-integracje.md` — czytaj, gdy trzeba zinterpretować albo naprawić konkretną
  regułę MD (ściąga), ustawić hak lefthook lub pre-commit, poprawić hurtowo istniejącą dokumentację
  bez zmiany treści albo dodać własną regułę.
- `assets/markdownlint-cli2.jsonc` — konfiguracja projektu dla dokumentacji po polsku (skopiuj jako
  `.markdownlint-cli2.jsonc`).
- `scripts/zakazane-slowa.mjs` — gotowa reguła własna zgłaszająca słowa z listy; podłącz przez
  `"customRules"`, gdy firma ma listę zakazanych zwrotów lub nazw.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `markdownlint-cli2` · danaco-id-0781 · plik `SKILL.md`
