---
name: ruby-lsp
description: "Serwer języka Ruby (Ruby LSP 0.26.11 od Shopify, Ruby 3.4.11) po stdio: symbole pliku, przejście do definicji, odwołania, hover z dokumentacją, diagnostyka składni Prism, formatowanie przez RuboCop z bundla projektu, indeks całego projektu. Używaj, gdy pada „ruby-lsp”, „serwer języka Ruby”, „gdzie jest zdefiniowana ta metoda Ruby”, „kto wywołuje tę metodę”, „struktura klasy Ruby”, „LSP dla Rails”, „podłącz edytor albo agenta do kodu Ruby”, także przy budowie narzędzia, które rozmawia z serwerem LSP."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/ruby-lsp); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0855
  program: ruby-lsp
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.26.11"
---

# ruby-lsp — serwer języka Ruby

Ruby LSP mówi wyłącznie protokołem LSP (JSON-RPC z nagłówkami `Content-Length`) na stdin/stdout.
Uruchomiony bez klienta czeka bez końca. Do pracy agenta służy `scripts/lsp-sesja.py`: otwiera sesję,
wysyła wybrane żądania dla jednego pliku i wypisuje wyniki w zwykłym tekście.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ruby-lsp` → nakładka `bin/ruby-lsp` → gemy w `/danaco-nexus/danaco-programs/kod/ruby-lsp/srodowisko` |
| wersja | Ruby LSP 0.26.11, Ruby 3.4.11, parser Prism |
| pierwszy start w katalogu | zakłada `.ruby-lsp/` (Gemfile, Gemfile.lock) i składa bundle: projekt + `ruby-lsp` + `debug`; przy gemach dostępnych lokalnie działa bez sieci (~10 s) |
| diagnostyka | model „pull” (`textDocument/diagnostic`), nie powiadomienia `publishDiagnostics` |

`.ruby-lsp/` zawiera własny `.gitignore`, ale dopisz go też do `.gitignore` projektu. Gdy projekt wymaga
gemów, których nie ma lokalnie, Ruby LSP wywoła `bundle install` z siecią do rubygems.org.

## Przepisy

### Struktura pliku i przejście do definicji

```bash przepis
# limit: 300
cat > faktura.rb <<'RB'
class Faktura
  def initialize(netto) = @netto = netto
  def brutto = (@netto * 1.23).round(2)
end
f = Faktura.new(100)
puts f.brutto
RB
python3 "$SKILL_DIR/scripts/lsp-sesja.py" faktura.rb --symbole --definicja 6:8 -- ruby-lsp
# oczekiwane: serwer: Ruby LSP 0.26.11
# oczekiwane: symbol:   brutto (rodzaj 6, wiersz 3)
# oczekiwane: definicja: faktura.rb:3:7
```

Pozycje podajesz jako `wiersz:kolumna` liczone od 1 (`6:8` to `brutto` w `puts f.brutto`). Rodzaje
symboli według LSP: 5 klasa, 6 metoda, 8 pole, 9 konstruktor.

### Odwołania do metody

```bash przepis
# limit: 300
printf 'def suma(a, b) = a + b\nputs suma(1, 2)\nputs suma(3, 4)\n' > liczby.rb
python3 "$SKILL_DIR/scripts/lsp-sesja.py" liczby.rb --odwolania 1:5 -- ruby-lsp
# oczekiwane: odwołanie: liczby.rb:1:5
# oczekiwane: odwołanie: liczby.rb:3:6
```

### Diagnostyka błędów składni

```bash przepis
# limit: 300
printf 'def suma(a\n  a +\nend\n' > zly.rb
python3 "$SKILL_DIR/scripts/lsp-sesja.py" zly.rb --diagnostyka -- ruby-lsp
# oczekiwane: diagnostyka: 2: Prism
# oczekiwane: expected a `)` to close the parameters
```

### Projekt z Gemfile

```bash przepis
# limit: 300
printf 'source "https://rubygems.org"\ngem "minitest"\n' > Gemfile
bundle install --local > /dev/null
printf 'require "minitest"\nclass Vat; def stawka = 0.23; end\nVat.new.stawka\n' > vat.rb
python3 "$SKILL_DIR/scripts/lsp-sesja.py" vat.rb --definicja 3:9 -- ruby-lsp
head -4 .ruby-lsp/Gemfile | tail -1
# oczekiwane: definicja: vat.rb:2:16
# oczekiwane: eval_gemfile(File.expand_path("../Gemfile", __dir__))
```

W projekcie z `Gemfile` Ruby LSP dołącza go przez `eval_gemfile` — indeksuje gemy projektu i, jeśli jest
w nim `rubocop`, zgłasza naruszenia RuboCopa jako diagnostykę i formatuje nim kod.

## Opcje programu

| Wywołanie | Do czego |
|---|---|
| `ruby-lsp` | serwer na stdio — tylko z klientem (edytor, `scripts/lsp-sesja.py`) |
| `ruby-lsp --doctor` | indeksuje projekt i wypisuje problemy środowiska |
| `ruby-lsp --time-index` | czas i statystyka indeksowania (liczby klas, metod, aliasów) |
| `ruby-lsp --version` | wersja |

## Pułapki

- **Bez klienta proces wisi** — nigdy nie uruchamiaj gołego `ruby-lsp` w agencie; zawsze przez skrypt
  sesji albo z `timeout`.
- **Diagnostyka „pull”** — klient, który czeka tylko na `publishDiagnostics`, nie dostanie nic; skrypt
  paczki wysyła `textDocument/diagnostic`.
- **Formatowanie i naruszenia stylu tylko z RuboCopem w bundlu projektu** — bez niego `formatting` zwraca
  0 zmian. Samodzielny lint rób `rubocop`.
- **Liczenie pozycji** — LSP liczy od 0 i w jednostkach UTF-16; skrypt przyjmuje wiersze i kolumny od 1.
  W wierszach z polskimi literami przed symbolem kolumna to numer znaku, nie bajtu.
- **Pierwszy start w dużym projekcie Rails** indeksuje wszystkie gemy (dziesiątki sekund) — dawaj
  `--limit` w skrypcie albo `# limit:` w przepisach.
- **`GEM_HOME` w `~`** — nie ustawiaj; gemy konta leżą w `/danaco-nexus/danaco-cache/konta/<konto>`.

## Kiedy nie ruby-lsp

- lint i autokorekta stylu — `rubocop`; składnia jednego pliku — `ruby -c`;
- uruchamianie kodu i testów — `ruby`, `rake`, `bundle exec`;
- szybkie obejrzenie metod obiektu — `irb` (`ls OBIEKT`);
- wyszukiwanie tekstu w repozytorium — `rg`.

## Pliki paczki

- `scripts/lsp-sesja.py` — klient LSP po stdio: `PLIK [--symbole] [--definicja W:K] [--odwolania W:K]
  [--hover W:K] [--diagnostyka] [--formatowanie] [--limit S] -- POLECENIE`; sięgaj po niego przy każdej
  pracy z serwerem, także jako wzór własnego klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ruby-lsp` · danaco-id-0855 · plik `SKILL.md`
