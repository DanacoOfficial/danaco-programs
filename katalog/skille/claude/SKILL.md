---
name: claude
description: "Klient Claude Code w wierszu poleceń na danaco-nexus (jedna instalacja kont admin i agent: /danaco-nexus/danaco-services/claude-code, polecenie bin/claude; tę samą uruchamia aplikacja Claude przez ~/.claude/remote/ccd-cli) — programowe uruchomienie kolejnej instancji Claude ze skryptu w trybie `-p`/`--print` z wyjściem text/JSON/stream-json. Sięgaj po ten skill, gdy zadanie wymaga wywołania Claude jako podprocesu (druga opinia, sesja pomocnicza o zawężonych uprawnieniach, wsad promptów) — NIE gdy zadanie samo JEST już sesją Claude Code. Zweryfikowane 03.10.2026: które `claude` trafia do PATH (sesja aplikacji desktop vs logowanie), gdzie jest konfiguracja konta (~/.claude, ~/.claude.json, ustawienia zarządzane /etc/claude-code), stan logowania samodzielnego `claude -p` na kontach admin i agent (sprawdzaj `claude auth status` przed planowaniem `-p`)."
---

# claude — Claude Code jako podproces z wiersza poleceń

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

`claude` to ten sam klient Claude Code, którym posługuje się agent Danaco (albo bliski wariant) —
wywoływalny jako zwykły program, z trybem `-p`/`--print` kończącym się po jednej odpowiedzi zamiast
otwierać sesję interaktywną. Pozwala jednemu zadaniu **programowo uruchomić kolejną, niezależną
instancję Claude** — z własnym zestawem narzędzi, uprawnieniami i budżetem — i odebrać wynik
strukturalnie (JSON). Wersje na serwerze — sekcja 2 (zmieniają się codziennie; sprawdzaj `--version`).

**Zastosowania w architekturze wieloagentowej Danaco (por. skill `orkiestracja-agentow`):**
- **Druga, niezależna opinia** — `claude -p` z osobnym, czystym kontekstem jako „kontroler"
  sprawdzający pracę głównej sesji (zasada „weryfikator nie słabszy": ten sam model, czysty kontekst).
- **Sesja o zawężonych uprawnieniach** — `--allowedTools`/`--disallowedTools`/`--permission-mode`
  odpalają pod-agenta bez dostępu do narzędzi wykonujących kod, nawet gdy główna sesja by je miała.
- **Przetwarzanie wsadowe** — pojedyncze `-p` z różnymi promptami dla wielu niezależnych mikro-zadań,
  bez stanu (`--no-session-persistence`).

**Kiedy NIE używać i czym zastąpić:**
- Główna pętla agenta Danaco **JUŻ jest** sesją Claude Code — nie wołaj samego siebie rekurencyjnie
  przez CLI zamiast kontynuować własne rozumowanie/narzędzia.
- Do zadań w tle w TEJ SAMEJ rozmowie — natywne mechanizmy (subagenci, `spawn_task`) są właściwsze
  niż ręczne odpalanie osobnego procesu `claude`.
- **Gdy `claude auth status` daje `loggedIn: false`** (sekcja 2) — `-p` kończy się błędem
  uwierzytelnienia; nie planuj na nim zadania, dopóki konto nie ma działającego logowania.

## 2. Instalacja, wersje i logowanie (instalacja sprawdzona 04.10.2026, logowanie 03.10.2026)

Jedna instalacja dla kont `admin` i `agent`: `/danaco-nexus/danaco-services/claude-code` (polecenie właściciela
z 04.10.2026; opis: `README.md` tamże). Innych instalacji dla kont się nie zakłada. Code CLI Nexusa ma
osobną instalację i osobny plan. Wpisu `claude` w rejestrze programów nie ma (usunięty 04.10.2026 na
polecenie właściciela).

| Element | Wartość |
|---|---|
| Polecenie | `/danaco-nexus/danaco-services/claude-code/bin/claude` → `../ccd-cli/<nazwa>` (04.10.2026: wydanie 2.1.289 pod nazwą `2.1.286`) |
| Pliki programu | `/danaco-nexus/danaco-services/claude-code/ccd-cli/<nazwa>` — nazwa to wersja, której oczekuje aplikacja Claude; treść to wydanie Anthropic z jedną zmianą: limit agentów orkiestracji 1000 (suma SHA-256 po odwróceniu tej zmiany = manifest) |
| Sesje aplikacji Claude | `~/.claude/remote/ccd-cli` w obu kontach to dowiązanie do `/danaco-nexus/danaco-services/claude-code/ccd-cli`; uruchamia je serwer zdalny aplikacji `~/.claude/remote/srv/<id>/server` |
| Strażnik | `/usr/local/sbin/danaco-claude-code-pilnuj`: dowiązania, prawa, suma z manifestem, `bin/claude`, `stan.json`; raz na dobę nowsze wydanie z kanału latest, bez poprzednich wersji; `--najnowsza`, `--wersja X.Y.Z` |

**Które `claude` dostajesz w Bash.** `PATH` z `/etc/environment` zaczyna się od
`/danaco-nexus/danaco-services/claude-code/bin` (od 04.10.2026). W sesji aplikacji Claude `PATH` pochodzi
z serwera zdalnego aplikacji i nie zawiera katalogu Claude Code. Zawsze działa ścieżka bezwzględna
`/danaco-nexus/danaco-services/claude-code/bin/claude`.

**Logowanie samodzielnego `claude -p`.** Sesja aplikacji desktop uwierzytelnia się przez aplikację
(host), nie przez pliki konta — to, że bieżąca sesja działa, nie znaczy, że zadziała `claude -p`
uruchomione z jej powłoki. Stan 03.10.2026: `claude auth status` na kontach `admin` i `agent` →
`"loggedIn": false, "authMethod": "none"`; `claude -p` na koncie admin kończy się
`"is_error": true, "terminal_reason": "api_error"`, wynik „Failed to authenticate: OAuth session expired
and could not be refreshed” (zapis logowania w `~/.claude/.credentials.json` wygasł). Działa bez
logowania: `--version`, `--help`, `auth status`. Przywrócenie logowania konta należy do właściciela
(`claude auth login` w jego terminalu); sekretów nie wypisujesz i nie kopiujesz między kontami.

## 3. Pliki tymczasowe, cache i konfiguracja

- **Konfiguracja konta:** `~/.claude/` (`CLAUDE_CONFIG_DIR` nieustawione) — `settings.json`
  (ustawienia użytkownika), `.credentials.json` (0600: logowanie i tokeny serwerów MCP — sprawdzaj
  tylko obecność kluczy, nigdy wartości), `projects/` (transkrypty), `plugins/` (wtyczki marketplace
  danaco i ich dane), `CLAUDE.md` (dowiązanie do `~/CLAUDE.md`); stan konta i serwery MCP użytkownika
  — `~/.claude.json` (w `~`, nie w `~/.claude`). Ustawienia zarządzane serwera: `/etc/claude-code`
  (niezmienne, chronione strażą pakietów — nie zmieniasz ich).
- **Wyniki `-p` i dane wejściowe wsadu** kieruj do **`$TMPDIR`** = `/danaco-nexus/danaco-cache/konta/<konto>/tmp`,
  nie do `~`. Prompty z plików, odpowiedzi JSON, logi — tam.
- **`--add-dir`** rozszerza dostęp narzędzi pod-agenta o wskazane katalogi — używaj świadomie, tylko
  te potrzebne zadaniu (zasada najmniejszych uprawnień).
- **`--no-session-persistence`** dla wsadu, by nie zaśmiecać `projectsDirectory` setkami sesji.
- **`--bare`** pomija hooki, LSP, auto-CLAUDE.md, keychain — minimalne, przewidywalne środowisko do
  skryptu; wtedy auth WYŁĄCZNIE przez `ANTHROPIC_API_KEY`/`apiKeyHelper`.

## 4. Przegląd opcji dla trybu nieinteraktywnego (`-p`)

**Rdzeń skryptowy:** `-p`/`--print` (jedna odpowiedź i koniec), `--output-format text|json|stream-json`
(tylko z `--print`), `--input-format` (tylko z `--print`; do stream-json na wejściu). **Uprawnienia
i narzędzia:** `--allowedTools`/`--allowed-tools` (lista dozwolonych, np. `"Bash(git *)" Edit`),
`--disallowedTools`/`--disallowed-tools`, `--permission-mode <tryb>`, `--allow-dangerously-skip-permissions`
(tylko piaskownica bez sieci), `--add-dir`. **Model i budżet:** `--model`, `--effort <poziom>`,
`--max-budget-usd <kwota>` (twardy limit kosztu API). **Kontekst:** `--append-system-prompt`,
`--agents <json|plik>` (definicje własnych pod-agentów), `--mcp-config <pliki>` (serwery MCP),
`--settings`. **Sesje:** `-c`/`--continue`, `--resume <id>`, `--fork-session`, `--no-session-persistence`,
`-n`/`--name`, `--bg`/`--background` (zwraca id do `attach`/`logs`/`stop`/`rm`). **Chmura:** `--cloud`,
`--environment`, `--from-pr`.

## 5. Przepisy (`-p` wymaga działającego logowania konta — sekcja 2)

Wyniki do `$TMPDIR`. Przepis 1 sprawdzony 03.10.2026; przepisy z `-p` to wzorce poleceń — działają, gdy
`auth status` daje `loggedIn: true`.

### Przepis 1 — sprawdzenie stanu (sprawdzone)
```bash
/danaco-nexus/danaco-services/claude-code/bin/claude --version   # 04.10.2026: 2.1.289 (Claude Code)
claude auth status | jq '{loggedIn, authMethod}'   # tylko pola stanu, bez danych konta
```
`auth status` to pierwszy krok — przy `loggedIn: false` nie uruchamiaj `-p`, zgłoś brak logowania
właścicielowi.

### Przepis 2 — jednorazowa odpowiedź tekstowa (`-p`) — WZORZEC
```bash
claude -p 'Streść README.md w trzech zdaniach' --output-format text
```
Tryb nieinteraktywny: jeden prompt → jedna odpowiedź na stdout → koniec. `--output-format text` daje
czysty tekst do potoku/pliku. To wzorzec z rejestru; wymaga auth.

### Przepis 3 — odpowiedź strukturalna JSON — WZORZEC
```bash
claude -p 'Wypisz błędy w tym kodzie' --output-format json > "$TMPDIR/wynik.json"
jq '.result, .total_cost_usd' "$TMPDIR/wynik.json"
```
`--output-format json` zwraca obiekt z odpowiedzią, kosztem i metadanymi — do programistycznego
odbioru wyniku (bramka, agregacja). `stream-json` daje strumień zdarzeń na żywo (z `--input-format
stream-json` do dwukierunkowej wymiany).

### Przepis 4 — pod-agent o zawężonych uprawnieniach — WZORZEC
```bash
claude -p 'Przejrzyj diff i wypisz ryzyka' \
  --allowedTools "Read Grep" --disallowedTools "Bash Edit Write" \
  --permission-mode plan --max-budget-usd 0.20 --output-format json
```
Kontroler „tylko do odczytu": `--allowedTools` dopuszcza Read/Grep, `--disallowedTools` blokuje
wykonywanie/zapis, `--permission-mode plan` nie pozwala działać, `--max-budget-usd` ogranicza koszt.
Wzorzec „weryfikator" z `orkiestracja-agentow`.

### Przepis 5 — wsad wielu niezależnych promptów — WZORZEC
```bash
for f in "$TMPDIR"/zadania/*.txt; do
  claude -p "$(cat "$f")" --no-session-persistence --output-format json \
    --max-budget-usd 0.10 > "${f%.txt}.json"
done
```
`--no-session-persistence` nie zapisuje sesji (czysty wsad), `--max-budget-usd` per zadanie chroni
przed przepaleniem budżetu. Do wielu podobnych, niezależnych mikro-zadań.

### Przepis 6 — wybór modelu i wysiłku — WZORZEC
```bash
claude -p 'prompt' --model <model> --effort <poziom> --output-format text
```
`--model` wybiera model sesji, `--effort` poziom wysiłku (kompromis jakość/koszt/czas). Sprawdź
skill `claude-api` po aktualne identyfikatory modeli — nie wpisuj ich z pamięci.

### Przepis 7 — dodatkowy kontekst i katalogi — WZORZEC
```bash
claude -p 'prompt' --add-dir /sciezka/projektu --append-system-prompt 'Odpowiadaj po polsku.' \
  --output-format text
```
`--add-dir` udostępnia narzędziom pod-agenta wskazany katalog (najmniejsze potrzebne uprawnienia),
`--append-system-prompt` dokłada instrukcję do promptu systemowego (np. język, format).

### Przepis 8 — własne definicje pod-agentów (`--agents`) — WZORZEC
```bash
claude -p 'Zrób przegląd' --agents "$TMPDIR/agenci.json" --output-format json
# agenci.json: {"reviewer": {"description": "Reviews code", "prompt": "You are a code reviewer"}}
```
`--agents` (z `--print` to ŚCIEŻKA do pliku JSON) definiuje własnych pod-agentów o zadanych rolach/
promptach — do powtarzalnych ról w orkiestracji.

### Przepis 9 — serwery MCP (`--mcp-config`) — WZORZEC
```bash
claude -p 'prompt' --mcp-config "$TMPDIR/mcp.json" --output-format json
```
`--mcp-config` ładuje serwery MCP z pliku JSON — udostępnia pod-agentowi dodatkowe narzędzia
(zewnętrzne integracje) na czas sesji.

### Przepis 10 — minimalne, przewidywalne środowisko (`--bare`) — WZORZEC
```bash
ANTHROPIC_API_KEY=... claude --bare -p 'prompt' --add-dir . --output-format text
```
`--bare` pomija hooki, LSP, auto-wykrywanie CLAUDE.md, keychain — czyste środowisko do skryptu, w
którym auth to WYŁĄCZNIE `ANTHROPIC_API_KEY`/`apiKeyHelper`. Kontekst dostarczasz jawnie
(`--add-dir`, `--append-system-prompt`, `--mcp-config`).

### Przepis 11 — sesja w tle (`--bg`) — WZORZEC
```bash
id=$(claude --bg -p 'długie zadanie' --output-format json | jq -r '.session_id')
claude logs "$id"; claude stop "$id"      # zarządzanie sesją w tle
```
`--bg` startuje w tle i zwraca id do `attach`/`logs`/`stop`/`rm`; `claude agents` je listuje. Do
długich zadań, które nie mają blokować skryptu.

### Przepis 12 — kontynuacja/rozgałęzienie sesji — WZORZEC
```bash
claude -c -p 'kolejne pytanie'                    # kontynuuj ostatnią
claude --resume <id> --fork-session -p 'wariant'  # rozgałęź z zapisanej sesji
```
`-c`/`--continue` kontynuuje ostatnią rozmowę; `--resume <id>` wznawia konkretną, `--fork-session`
tworzy kopię (nowe id) — do eksplorowania wariantów bez psucia oryginału.

## 5a. Model uwierzytelnienia i konfiguracji (jak to działa)

Claude Code uwierzytelnia się na kilka sposobów, a `claude auth status` (JSON) mówi, który jest aktywny:
`authMethod` = `none`/OAuth/`apiKey`, `apiProvider` = `firstParty` (Anthropic) lub 3P (Bedrock/Vertex/
Foundry). Stan kont admin i agent — sekcja 2 (`none`: wygasłe logowanie). W trybie `--bare` liczy się
WYŁĄCZNIE `ANTHROPIC_API_KEY`/`apiKeyHelper` — OAuth i keychain są ignorowane, co w skrypcie daje
przewidywalność, ale wymaga klucza w środowisku procesu (z pliku 0600, nigdy w poleceniu ani w logu).

Konfiguracja i historia sesji żyją w `~/.claude` (`configDirectory`) i `~/.claude.json` — jedyne
elementy, które należą do `~`. Reszta pracy (prompty, wyniki, dane wsadu) idzie do `$TMPDIR`.
Rozdzielenie jest istotne: config to tożsamość i ustawienia konta, a artefakty zadania to dane robocze
(`$TMPDIR`, sprzątane).

## 5b. Formaty wyjścia i tryb nieinteraktywny (jak odbierać wynik)

Trzy formaty `--output-format` (tylko z `-p`/`--print`) różnią się przeznaczeniem. `text` — czysta
odpowiedź na stdout, do wklejenia/potoku, gdy interesuje tylko treść. `json` — jeden obiekt z polami
m.in. odpowiedzi, kosztu (`total_cost_usd`), metadanych; do programistycznego odbioru, agregacji,
bramki kosztowej (`jq` po koszcie/treści). `stream-json` — strumień zdarzeń na żywo (przydatny dla
długich zadań, gdzie chcesz widzieć postęp), a w parze z `--input-format stream-json` daje kanał
dwukierunkowy (podajesz kolejne wiadomości na stdin). Dla skryptu wsadowego najbezpieczniejszy jest
`json`: masz i wynik, i koszt, i status w jednym miejscu, więc łatwo zbudować bramkę „przerwij, jeśli
koszt przekroczył próg" albo „odrzuć, jeśli odpowiedź pusta".

Kluczowa zasada nieinteraktywności: `-p` NIE zadaje pytań ani nie czeka na potwierdzenia — dlatego
uprawnienia trzeba ustawić z góry (`--allowedTools`/`--disallowedTools`/`--permission-mode`), a nie
liczyć na interaktywne „czy pozwolić?". W skrypcie zawsze łącz `-p` z jawnym zestawem narzędzi i
`--max-budget-usd`, żeby pod-agent nie zrobił więcej, niż zamierzasz, i nie przepalił budżetu. Kod
wyjścia procesu `claude -p` sygnalizuje powodzenie — sprawdzaj go w skrypcie (a przy `--output-format
json` dodatkowo pole statusu/kosztu).

## 5c. Wzorzec kontrolera i „generuj → sprawdź" (orkiestracja przez CLI)

Najczęstszy sensowny powód, by z jednej sesji wołać `claude -p`, to wprowadzenie NIEZALEŻNEGO,
czystego kontekstu — bo pod-agent nie widzi Twojego rozumowania ani Twoich założeń, więc jego ocena
nie jest skażona. Wzorzec „kontroler" wygląda tak: wykonawca (Ty) produkuje artefakt (kod, dokument,
plan), zapisuje go do `$TMPDIR`, a potem odpala kontrolera z zawężonymi uprawnieniami i osobnym
promptem systemowym, który dostaje TYLKO artefakt do oceny:
```bash
# 1) zapisz artefakt do oceny
cp zmiana.diff "$TMPDIR/do_oceny.diff"
# 2) kontroler tylko do odczytu, z budżetem, zwraca werdykt JSON
ANTHROPIC_API_KEY=... claude -p "Oceń diff w $TMPDIR/do_oceny.diff. Wypisz ryzyka i werdykt: OK/POPRAW." \
  --bare --add-dir "$TMPDIR" \
  --allowedTools "Read Grep" --disallowedTools "Bash Edit Write" \
  --permission-mode plan --max-budget-usd 0.20 --output-format json > "$TMPDIR/werdykt.json"
# 3) bramka: przerwij, jeśli kontroler zgłasza POPRAW albo koszt przekroczony
jq -e '.result | test("OK")' "$TMPDIR/werdykt.json" || echo "Kontroler odrzucił zmianę"
```
Ten schemat realizuje zasadę Danaco „weryfikator nie słabszy": ten sam (albo mocniejszy) model,
CZYSTY kontekst, brak narzędzi do modyfikacji (kontroler ma tylko czytać i oceniać, nie „naprawiać"
po cichu). `--permission-mode plan` dodatkowo gwarantuje, że nawet gdyby dostał narzędzia zapisu, nie
wykona zmian. Werdykt w JSON jest maszynowo sprawdzalny (`jq -e`), więc wpina się wprost w bramkę
akceptacji z `orkiestracja-agentow`.

Drugi wzorzec to „generuj → sprawdź bramką": pod-agent generuje kod, po czym w tej samej sesji (albo w
kolejnym kroku skryptu) uruchamiasz `bramka` na wyniku. Tu `claude -p` musi mieć `--allowedTools`
dopuszczające `Bash(bramka *)` i `Edit`/`Write` w katalogu roboczym, ale nadal z `--max-budget-usd`
i najlepiej `--add-dir` ograniczonym do katalogu zadania. Różnica wobec kontrolera: tu pod-agent MA
działać (pisze kod, uruchamia testy), więc uprawnienia są szersze — ale zawsze jawne, nigdy „wszystko",
bo `-p` nie zapyta o zgodę w trakcie. Kluczowa dyscyplina obu wzorców: uprawnienia i budżet ustalasz
PRZED uruchomieniem, wynik odbierasz jako JSON, a decyzję (akceptacja/odrzucenie) podejmuje sprawdzalny
warunek na tym JSON-ie, nie „wrażenie" z odpowiedzi.

## 6. Łączenie z innymi programami serwera

- **`orkiestracja-agentow`** (skill pluginu) — wzorce wielu modeli, role (koordynator/badacz/wykonawca/
  kontroler), budżety, bramki akceptacji; `claude -p` to techniczny sposób odpalenia takiej roli jako
  osobnego procesu.
- **`claude-api`** (skill) — aktualne identyfikatory modeli, ceny, parametry; sprawdzaj TAM, nie z
  pamięci, zanim wpiszesz `--model`.
- **`bramka`** — pod-agent `claude -p` może wołać `bramka` jako narzędzie (kontrola jakości kodu, który
  wygenerował); wzorzec „generuj → sprawdź bramką".
- **`jq`** — obróbka `--output-format json` (koszt, treść, status).
- **`git`/`gh`** — `--from-pr`/`--resume` wiążą sesje z PR; `--allowedTools "Bash(git *)"` zawęża do gita.
- **Weryfikacja wyniku:** `claude auth status` (czy w ogóle zadziała), kod wyjścia procesu, pole
  `total_cost_usd`/status w JSON, obecność niepustej odpowiedzi.

## 7. Wydajność i koszt

- **Koszt to główny „zasób"** — każde `-p` to zapytania do API płatne per token. `--max-budget-usd`
  jest twardym limitem; ustawiaj go ZAWSZE we wsadzie, by jedno zadanie nie przepaliło budżetu.
- **`--effort`/`--model`** to kompromis jakość↔koszt↔czas — dobierz do wagi zadania (kontroler może
  potrzebować mocniejszego modelu niż prosta ekstrakcja).
- **Wsad:** `--no-session-persistence` oszczędza I/O i porządkuje `projectsDirectory`; równolegle
  odpalaj z umiarem (`xargs -P`), bo każdy proces to osobne zapytania i koszt.
- **`--bg`** dla długich zadań, by nie blokować skryptu; zarządzaj przez `logs`/`stop`.
- **Zagnieżdżenie** ma realny narzut (osobny proces + kontekst) — nie wołaj `claude` rekurencyjnie tam,
  gdzie wystarczy kontynuacja własnej sesji.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `-p`: „Failed to authenticate: OAuth session expired and could not be refreshed” | wygasłe logowanie konta (`loggedIn: false`) | zgłoś właścicielowi (`claude auth login` w jego terminalu); sprawdź `auth status` |
| `claude: command not found` albo inna wersja niż oczekiwana | w sesji aplikacji Claude `PATH` nie zawiera katalogu Claude Code | ścieżka bezwzględna `/danaco-nexus/danaco-services/claude-code/bin/claude` |
| `--output-format` ignorowane | użyto bez `-p`/`--print` | działa TYLKO z `--print` |
| pod-agent zrobił za dużo (wykonał kod) | brak zawężenia narzędzi | `--allowedTools`/`--disallowedTools`/`--permission-mode plan` |
| przepalony budżet | brak limitu we wsadzie | `--max-budget-usd` per wywołanie |
| `--input-format` nie działa | użyte bez `--print`/nie stream-json | `--input-format stream-json` tylko z `--print` i `--output-format stream-json` |
| zbędne zagnieżdżenie/rekurencja | wołanie `claude` z wnętrza sesji Claude Code | kontynuuj własną sesję albo użyj subagentów/`spawn_task` |
| `projectsDirectory` puchnie od sesji wsadu | brak `--no-session-persistence` | dodaj `--no-session-persistence` do wsadu |
| nieprzewidywalne środowisko skryptu | hooki/CLAUDE.md/keychain wpływają na sesję | `--bare` + jawny kontekst (`--add-dir`/`--append-system-prompt`) |
| zły `--model` (nieznany id) | identyfikator z pamięci | sprawdź `claude-api` po aktualne id |

## 9. Checklista

1. `claude auth status` — jeśli `loggedIn: false`, nie planuj `-p`; zgłoś brak logowania właścicielowi.
2. `--output-format` (text/json/stream-json) tylko z `-p`; do skryptu zwykle `json` (wynik + koszt).
3. Uprawnienia z góry: `--allowedTools`/`--disallowedTools`/`--permission-mode` (nieinteraktywnie).
4. Budżet: `--max-budget-usd` per wywołanie, zwłaszcza we wsadzie.
5. Kontekst jawnie: `--add-dir`, `--append-system-prompt`, `--agents`, `--mcp-config`; rozważ `--bare`.
6. Wsad: `--no-session-persistence`; równoległość z umiarem; wyniki do `$TMPDIR`.
7. Model/wysiłek: `--model` (id z `claude-api`), `--effort` wg wagi zadania.
8. Nie zagnieżdżaj bez potrzeby (własna sesja/subagenci zamiast rekurencji).
9. Config w `~/.claude` (zostaw), artefakty w `$TMPDIR`.
10. Weryfikuj: kod wyjścia + pole statusu/kosztu w JSON.

## 10. Ścieżka nauki

1. **Stan i auth.** Przepis 1 + sekcja 2/5a: `--version`, które `claude` jest w PATH, `auth status` i
   dlaczego działająca sesja desktop nie oznacza działającego `claude -p`.
2. **Nieinteraktywność.** Sekcja 5b: `-p`, formaty wyjścia, brak pytań → uprawnienia z góry.
3. **Bezpieczny pod-agent.** Przepis 4: zawężenie narzędzi + budżet — wzorzec kontrolera.
4. **Wsad.** Przepis 5: pętla, `--no-session-persistence`, budżet per zadanie.
5. **Kontekst i rozszerzenia.** Przepisy 7–9: `--add-dir`, `--agents`, `--mcp-config`, `--bare`.
6. **Sesje.** Przepisy 11–12: tło (`--bg`), kontynuacja/rozgałęzienie.
7. **Miejsce w ekosystemie.** Sekcja 6: `orkiestracja-agentow` (role/budżety), `claude-api` (modele),
   `bramka` (kontrola kodu). Wołaj `claude` jako podproces świadomie, nie rekurencyjnie.

## Licencja

Claude Code to oprogramowanie Anthropic udostępniane na warunkach jego licencji użytkowej; korzystanie
z API wymaga uwierzytelnienia konta (sekcja 2).
