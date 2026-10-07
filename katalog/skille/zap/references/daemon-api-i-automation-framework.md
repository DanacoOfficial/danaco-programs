# zap — tryb daemon z REST API i Automation Framework (plan YAML)

Treść tego pliku opisuje udokumentowany (z README instalacji programu i oficjalnej dokumentacji ZAP)
sposób pracy z trybem `-daemon` i planami Automation Framework — tryb `-cmd -quickurl` (SKILL.md
przepis 5.2) został w pełni zweryfikowany żywym testem w tej sesji; poniższe wzorce API/planu YAML
opierają się na tej samej, potwierdzonej rodzinie flag (`-daemon`, `-host`, `-port`, `-config`), ale
same wywołania REST API nie zostały osobno wykonane w tej sesji z powodów opisanych w SKILL.md
przepis 5.7 — traktuj to jako gotowy, wiarygodny materiał do wykorzystania, wymagający własnej
weryfikacji na konkretnym zadaniu.

## Uruchomienie trybu daemon z kluczem API wyłączonym (do testów lokalnych)

```bash
timeout 60 zap -daemon -host 127.0.0.1 -port 18993 -dir "$PWD/.ZAP" \
  -config api.disablekey=true &
sleep 15   # inicjalizacja trwa dluzej niz -cmd, jak przy kazdym pierwszym starcie ZAP
curl -s "http://127.0.0.1:18993/JSON/core/view/version/"
```

**Zawsze reużywaj już zainicjalizowanego katalogu `-dir`** (z wcześniejszego udanego `-cmd`/`-daemon`)
zamiast zakładać nowy — patrz SKILL.md przepis 5.7 dla uzasadnienia (nowy katalog wywołuje pełne,
powtórne pobranie dziesiątek dodatków).

## Kluczowe endpointy REST API (schemat `/JSON/{komponent}/{action|view}/{nazwa}/`)

| Endpoint | Działanie |
|---|---|
| `/JSON/core/view/version/` | wersja ZAP |
| `/JSON/core/action/newSession/` | zakłada nową, czystą sesję (zamiast domyślnej) |
| `/JSON/spider/action/scan/?url=CEL` | uruchamia pająka na wskazanym URL-u |
| `/JSON/spider/view/status/?scanId=N` | postęp pająka (0–100) |
| `/JSON/ascan/action/scan/?url=CEL` | uruchamia skan aktywny |
| `/JSON/ascan/view/status/?scanId=N` | postęp skanu aktywnego |
| `/JSON/core/view/alerts/?baseurl=CEL` | lista wszystkich znalezionych ustaleń w formacie JSON |
| `/JSON/core/action/generateReport/?type=html` | generuje raport w wybranym formacie |
| `/JSON/core/action/shutdown/` | grzeczne zamknięcie procesu ZAP przez API |

Sekwencja typowego skanu przez API (odpowiednik tego, co `-cmd -quickurl` robi jednym poleceniem, ale
z pełną kontrolą nad każdym krokiem osobno):
```bash
BASE="http://127.0.0.1:18993"
curl -s "$BASE/JSON/spider/action/scan/?url=http://127.0.0.1:18097/"
# odpytuj status co kilka sekund az 100
curl -s "$BASE/JSON/spider/view/status/?scanId=0"
curl -s "$BASE/JSON/ascan/action/scan/?url=http://127.0.0.1:18097/"
curl -s "$BASE/JSON/ascan/view/status/?scanId=0"
curl -s "$BASE/JSON/core/view/alerts/?baseurl=http://127.0.0.1:18097/" | jq .
curl -s "$BASE/JSON/core/action/shutdown/"
```

## Klucz API — zasada obsługi zgodna z regułami serwera

Tryb `-daemon` domyślnie generuje losowy klucz API wymagany w każdym żądaniu (`?apikey=...` albo
nagłówek `X-ZAP-API-Key`) — dla PRACY AUTOMATYCZNEJ agenta w piaskownicy jednego zadania
(gdzie proces i tak żyje tylko przez czas zadania, na `127.0.0.1`, niedostępny z zewnątrz),
`-config api.disablekey=true` jest uzasadnionym uproszczeniem. **Jeśli zadanie wymaga połączenia się
z ISTNIEJĄCĄ, prawdziwą instancją ZAP klienta (nie własną, tymczasową)** — klucz API tej instancji to
sekret klienta, pobierany ze zmiennej środowiskowej/pliku wskazanego `<ZMIENNA>_FILE`/
`/etc/danaco/klucze/`, nigdy wpisywany na stałe ani wypisywany w logu, zgodnie z ogólną zasadą
obsługi kluczy API na tym serwerze.

## Automation Framework — plan YAML jako alternatywa dla `-quickurl`

Dla powtarzalnych, bardziej złożonych scenariuszy (uwierzytelnianie przed skanem, wiele celów,
niestandardowe progi alertów) właściwym narzędziem jest plan Automation Framework zamiast pojedynczej
flagi `-quickurl`:

```yaml
# plan.yaml
env:
  contexts:
    - name: "Kontekst-Klienta"
      urls: ["http://127.0.0.1:18097/"]
jobs:
  - type: spider
    parameters:
      context: "Kontekst-Klienta"
      url: "http://127.0.0.1:18097/"
  - type: activeScan
    parameters:
      context: "Kontekst-Klienta"
  - type: report
    parameters:
      template: "modern-html"
      reportDir: "/pelna/sciezka/wyniku"
      reportFile: "raport-automation"
```
```bash
timeout 120 zap -cmd -autorun "$PWD/plan.yaml" -dir "$PWD/.ZAP"
```

Plan YAML pozwala też zdefiniować krok `passiveScan-wait` (poczekaj, aż skaner pasywny przetworzy
wszystkie zebrane żądania przed wygenerowaniem raportu) i krok `alertFilter` (świadome wyciszenie
konkretnych, znanych/zaakceptowanych ustaleń, żeby nie zaśmiecały raportu przy powtarzalnych
uruchomieniach na tym samym, znanym środowisku).

## Uwierzytelnianie przed skanem — kiedy jest potrzebne

Domyślny `-quickurl`/prosty plan skanuje TYLKO to, co dostępne bez logowania. Dla aplikacji klienta
wymagającej uwierzytelnienia do przetestowania stron za logowaniem, Automation Framework ma
dedykowany typ zadania `authentication` (formularz/HTTP/skrypt/JSON) w sekcji `env.contexts` —
znacznie bardziej złożona konfiguracja niż zakres przetestowany w tej sesji; przy realnym zadaniu tego
typu zacznij od dokumentacji ZAP Automation Framework (`zap -cmd -help` sekcja autorun, albo
oficjalna dokumentacja projektu) i zweryfikuj krok uwierzytelniania osobno, PRZED uruchomieniem
pełnego skanu na stronach chronionych logowaniem.

## Dlaczego skan na WŁASNYM, minimalnym celu testowym nie zastępuje audytu prawdziwej aplikacji

Wyniki z SKILL.md (trzy niskie/średnie ustalenia na jednostronicowej, statycznej stronie HTML) są
oczekiwanie skromne — prawdziwa aplikacja klienta z formularzami, parametrami URL, API JSON i logiką
serwerową ma nieporównanie większą powierzchnię do przetestowania. Traktuj testy tego skilla jako
potwierdzenie POPRAWNOŚCI DZIAŁANIA narzędzia (prawidłowa składnia wywołania, realny skan, realny
raport) — nie jako demonstrację pełnego zakresu tego, co `zap` wykrywa na złożonej aplikacji
produkcyjnej.

## Interpretacja poziomów ryzyka w raporcie

ZAP klasyfikuje każde ustalenie w skali czterech poziomów: **High** (poważna, wykorzystywalna luka —
np. potwierdzone wstrzyknięcie SQL), **Medium** (istotny problem konfiguracji — np. brak CSP,
potwierdzone w tej sesji), **Low** (drobne niedociągnięcie — np. brakujący nagłówek
informacyjny, też potwierdzone), **Informational** (fakt wart odnotowania, niekoniecznie luka — np.
ujawniona wersja serwera w nagłówku). Przy budowaniu automatycznej bramki jakości ("czy strona jest
gotowa do produkcji") rozsądny próg to: żadnego `High`, a `Medium` do świadomej akceptacji/naprawy
przed wdrożeniem — `Low`/`Informational` zwykle nie blokują wdrożenia, ale warto je odnotować w
dokumentacji przekazywanej klientowi.

## Eksport ustaleń do formatu innego niż HTML

```bash
timeout 60 zap -cmd -port 18994 -dir "$PWD/.ZAP" -quickurl http://127.0.0.1:18097/ \
  -quickout "$PWD/raport.json" -quickprogress
```
Rozszerzenie pliku w `-quickout` (`.html` kontra `.json`/`.xml`/`.md`) determinuje format
wygenerowanego raportu — ZAP rozpoznaje docelowy format po rozszerzeniu ścieżki wyjściowej. Format
JSON jest właściwym wyborem, gdy raport ma być dalej przetwarzany programowo (np. `jq` do
wyciągnięcia tylko ustaleń `High`/`Medium` do zwięzłego podsumowania), HTML — gdy ma być czytany
bezpośrednio przez człowieka.

## Ograniczenia skanu automatycznego względem ręcznego testu penetracyjnego

Skan automatyczny ZAP (nawet pełny `-cmd -quickurl` z pająkiem i skanem aktywnym) wykrywa GŁÓWNIE
problemy o rozpoznawalnym, mechanicznym wzorcu (brakujące nagłówki, podstawowe wstrzyknięcia,
znane sygnatury podatności). NIE zastępuje ręcznego testu penetracyjnego dla: złożonej logiki
biznesowej (np. czy użytkownik A może zobaczyć dane użytkownika B przez manipulację ID w URL-u —
IDOR), wielokrokowych scenariuszy ataku, czy subtelnych błędów autoryzacji wymagających zrozumienia
kontekstu aplikacji. Dla klientów z wysokimi wymaganiami bezpieczeństwa (dane wrażliwe, sektor
finansowy/medyczny) traktuj wynik `zap` jako pierwszy, automatyczny przesiew, nie jako kompletny
audyt bezpieczeństwa zastępujący pracę specjalisty.
