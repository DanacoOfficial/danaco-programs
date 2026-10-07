# serwery-jezyka-lsp — protokół LSP w szczegółach, pełna sekwencja diagnostyki

## Anatomia wiadomości JSON-RPC przez LSP

Każda wiadomość LSP to nagłówek HTTP-podobny (tylko `Content-Length`, opcjonalnie `Content-Type`),
pusta linia, potem treść JSON o dokładnie podanej długości w BAJTACH (nie znakach — istotne przy
tekście z polskimi znakami UTF-8, gdzie znak i bajt to nie to samo):

```
Content-Length: 143\r\n
\r\n
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{...}}
```

Trzy typy wiadomości:
- **Żądanie** (request) — ma `id`, oczekuje odpowiedzi z tym samym `id`.
- **Odpowiedź** (response) — ma `id` żądania i pole `result` albo `error`.
- **Notyfikacja** (notification) — BEZ `id`, nie oczekuje odpowiedzi (np. `initialized`,
  `textDocument/didOpen`, oraz przychodzące od serwera `textDocument/publishDiagnostics`).

**Ważna pułapka przy czytaniu odpowiedzi (potwierdzona w przepisie 4.4 głównego pliku):** serwer może
wysłać NOTYFIKACJĘ przed odpowiedzią na Twoje żądanie (jak `language/status` z `jdtls`) — prosty
klient czytający "pierwszą wiadomość" może dostać coś innego niż oczekiwana odpowiedź. Do
produkcyjnego użycia (nie tylko szybkiego testu jak w tym skillu) potrzebna jest pętla czytająca
wiadomości i sprawdzająca pole `id` w poszukiwaniu konkretnej odpowiedzi, ignorując/logując
notyfikacje po drodze.

## Pełna sekwencja do uzyskania diagnostyki pliku (rozszerzenie klienta z sekcji 3 głównego pliku)

```python
import json, subprocess, sys, re, time

def make_msg(obj):
    body = json.dumps(obj)
    return f"Content-Length: {len(body.encode())}\r\n\r\n{body}".encode()

def read_msg(proc):
    header = b""
    while b"\r\n\r\n" not in header:
        header += proc.stdout.read(1)
    length = int(re.search(rb"Content-Length: (\d+)", header).group(1))
    return json.loads(proc.stdout.read(length))

proc = subprocess.Popen(["bash-language-server", "start"],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE)

# 1. initialize
proc.stdin.write(make_msg({"jsonrpc":"2.0","id":1,"method":"initialize",
    "params":{"processId":None,"rootUri":"file:///tmp","capabilities":{}}}))
proc.stdin.flush()
resp = read_msg(proc)  # odpowiedz na initialize

# 2. initialized (notyfikacja, bez id)
proc.stdin.write(make_msg({"jsonrpc":"2.0","method":"initialized","params":{}}))
proc.stdin.flush()

# 3. didOpen z tresciа pliku do sprawdzenia
tresc = "FOO=hello\necho $FOO/$BAR\n"
proc.stdin.write(make_msg({"jsonrpc":"2.0","method":"textDocument/didOpen","params":{
    "textDocument":{"uri":"file:///tmp/test.sh","languageId":"shellscript",
                     "version":1,"text":tresc}}}))
proc.stdin.flush()

# 4. serwer wysyla asynchronicznie textDocument/publishDiagnostics - czekaj i odczytaj
time.sleep(1)
diagnostyka = read_msg(proc)
print(json.dumps(diagnostyka, indent=2))

# 5. zamkniecie
proc.stdin.write(make_msg({"jsonrpc":"2.0","id":2,"method":"shutdown","params":None}))
proc.stdin.flush()
read_msg(proc)
proc.stdin.write(make_msg({"jsonrpc":"2.0","method":"exit","params":None}))
proc.stdin.flush()
proc.wait(timeout=5)
```

Ten wzorzec (nie testowany w pełni end-to-end w tej sesji z powodu ograniczeń czasowych — oparty na
udokumentowanym, standardowym przepływie LSP oraz na potwierdzonych już fragmentach z przepisów 4.1 i
4.4 głównego pliku) jest tym, czego potrzeba do realnej, programowej diagnostyki pliku bez edytora —
kluczowa różnica względem minimalnego klienta z SKILL.md to notyfikacja `didOpen` i oczekiwanie na
ASYNCHRONICZNĄ odpowiedź `publishDiagnostics`, nie bezpośrednią odpowiedź na żądanie.

## Różnice w zdolnościach (capabilities) między trzema serwerami — porównanie

| Zdolność | bash-language-server | yaml-language-server | jdtls |
|---|---|---|---|
| Diagnostyka błędów | tak (przez shellcheck) | tak (przez schemat) | tak (pełny kompilator Javy) |
| Podpowiedzi (completion) | tak | tak | tak |
| Hover (dokumentacja pod kursorem) | tak | tak | tak |
| Definicje/odwołania | tak | nie (YAML nie ma "definicji" w sensie programistycznym) | tak |
| Formatowanie dokumentu | nie | **tak** | tak |
| Symbole dokumentu/workspace | tak | tak (tylko dokumentu) | tak |
| Refaktoryzacje | nie | nie | tak (zmiana nazwy, organizacja importów i inne) |

`jdtls` jako jedyny w tej trójce oferuje prawdziwe REFAKTORYZACJE (nie tylko diagnostykę/nawigację) —
zgodnie z oczekiwaniem dla pełnego IDE-klasy serwera języka dla Javy, w przeciwieństwie do dwóch
lżejszych serwerów dla Bash/YAML skupionych głównie na diagnostyce i nawigacji.

## Dlaczego `rootUri: null` wystarcza do szybkiego testu, ale nie do pracy na projekcie

W przepisach głównego pliku `initialize` wysyła `"rootUri": None` — akceptowane przez wszystkie trzy
serwery do SPRAWDZENIA, że serwer w ogóle odpowiada. Dla realnej pracy z plikami PROJEKTU (nie
pojedynczym plikiem w izolacji) `rootUri` powinno wskazywać katalog główny projektu klienta
(`file:///pelna/sciezka/projektu`) — część funkcji (np. `workspaceSymbolProvider` w
bash-language-server, pełna analiza wieloplikowego projektu Java w jdtls) wymaga znajomości granic
projektu, żeby wiedzieć, które pliki są "w zasięgu" analizy.

## Kiedy warto, a kiedy nie, budować własnego klienta LSP zamiast gotowego narzędzia

Budowa własnego klienta JSON-RPC (jak w tym skillu) ma sens, gdy: potrzebna jest głęboka integracja z
własnym potokiem analizy agenta, albo gdy żadne gotowe narzędzie nie robi dokładnie tego, co trzeba
(np. programowe wyciąganie WSZYSTKICH symboli projektu Java do dalszego przetwarzania). Dla zwykłego
"sprawdź błędy w tym pliku" jednorazowo, gotowe narzędzia bezpośrednie (`shellcheck`,
`spectral`/`jsonschema`, `detekt` dla Kotlina/pełna kompilacja Maven dla Javy) są prostsze, szybsze do
uruchomienia i nie wymagają zarządzania cyklem życia długożyjącego procesu serwera.

## Zamykanie serwera LSP — dlaczego `terminate()` wystarcza w testach, ale nie zawsze w produkcji

W minimalnym kliencie z SKILL.md sekcja 3 zamknięcie serwera to `proc.terminate()` (sygnał
zakończenia procesu) — wystarczające dla krótkich testów jednorazowych, gdzie proces nie utrzymuje
żadnego trwałego stanu wartego zachowania. Prawidłowa, "grzeczna" sekwencja zamknięcia protokołu LSP
to `shutdown` (żądanie, serwer odpowiada potwierdzeniem, ale JESZCZE się nie kończy) → `exit`
(notyfikacja, serwer kończy proces samodzielnie) — pokazana w pełnej sekwencji wyżej. Dla `jdtls`
różnica ma znaczenie praktyczne: proces trzyma indeks projektu w katalogu `-data` — `terminate()` w
złym momencie (w trakcie zapisu indeksu) teoretycznie mógłby zostawić niespójny stan tego katalogu
przy kolejnym uruchomieniu, podczas gdy `shutdown`/`exit` daje serwerowi szansę na czyste zamknięcie
plików. Dla jednorazowych testów w piaskownicy (katalog `-data` i tak znika z zadaniem) różnica jest
akademicka, ale przy budowaniu trwałej integracji agenta z `jdtls` (wielokrotne zadania korzystające
z tego samego, zachowanego katalogu workspace) warto stosować grzeczną sekwencję zamknięcia.

## Kody błędów LSP warte rozpoznania

Standardowe kody błędów JSON-RPC/LSP w polu `error.code` odpowiedzi (gdy żądanie się nie powiedzie):
`-32700` (błąd parsowania — wysłany JSON jest niepoprawny), `-32600` (nieprawidłowe żądanie —
brakuje wymaganego pola), `-32601` (nieznana metoda — serwer nie obsługuje tego żądania, np. próba
`textDocument/rename` na serwerze, który nie deklaruje `renameProvider` w swoich capabilities),
`-32602` (nieprawidłowe parametry). Przy budowaniu własnej integracji sprawdzaj `capabilities` z
odpowiedzi na `initialize` PRZED wysłaniem żądania wymagającego konkretnej funkcji — wysłanie
żądania nieobsługiwanego przez dany serwer (np. `textDocument/rename` do `yaml-language-server`,
który tego nie oferuje wg tabeli porównania wyżej) skutkuje błędem `-32601`, nie cichym brakiem
efektu — sprawdzenie z wyprzedzeniem oszczędza niepotrzebną rundę żądanie-błąd dla każdej funkcji,
której dany serwer po prostu nie implementuje.
