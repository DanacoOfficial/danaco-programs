---
skill: mcp
danaco-id: danaco-id-0041
program: mcp
plik: references/klient-i-testy.md
temat: "Test serwera MCP prawdziwym klientem stdio: sesja, lista narzędzi, wywołania, błędy, zasoby, interpretacja wyników"
---

# Klient MCP i test serwera

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy sprawdzasz serwer MCP (własny albo cudzy) bez aplikacji z klientem
MCP: chcesz zobaczyć listę narzędzi z opisami i schematami, wywołać narzędzie, sprawdzić
ścieżkę błędu albo odczytać zasób. Projektowanie serwera opisuje `references/projektowanie-serwera.md`.

## Spis treści

1. Dlaczego prawdziwy klient
2. Przebieg testu
3. Skrypt test-mcp.py
4. Odczyt wyników
5. Typowe nieprawidłowości
6. Dlaczego nie mcp dev
7. Serwery w innych środowiskach

## 1. Dlaczego prawdziwy klient

Informacja „serwer się uruchamia” nic nie mówi o tym, co zobaczy model. Prawdziwy klient
przechodzi cały protokół: negocjację, listę narzędzi, wywołanie i odczyt zasobu. Dopiero to
pokazuje, czy opisy są czytelne, schematy poprawne, a błędy zgłaszane we właściwy sposób.

## 2. Przebieg testu

1. `StdioServerParameters(command=sys.executable, args=[skrypt])` opisuje, jak uruchomić
   serwer jako proces potomny tym samym interpreterem.
2. `stdio_client(parametry)` uruchamia proces i daje strumienie odczytu i zapisu.
3. `ClientSession(odczyt, zapis)` obsługuje protokół.
4. `await sesja.initialize()` wymienia informacje o wersji i możliwościach; wynik zawiera
   `serverInfo.name`.
5. `await sesja.list_tools()` zwraca narzędzia z nazwą, opisem i `inputSchema`.
6. `await sesja.call_tool(nazwa, argumenty)` wywołuje narzędzie; wynik ma `content` i `isError`.
7. `await sesja.read_resource(adres)` odczytuje zasób; treść jest w `contents[0].text`.

Interpreter musi mieć pakiet `mcp`. Na serwerze jest nim interpreter środowiska `semgrep`
(`/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python`).

## 3. Skrypt test-mcp.py

```
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
$S/python $SKILL_DIR/scripts/test-mcp.py $SKILL_DIR/scripts/serwer-mcp.py
```

Skrypt wypisuje kolejno wiersze: `serwer:`, `narzędzie:` (dla każdego narzędzia, z opisem i
schematem), `wynik:` (wywołanie poprawne), `odwrotnie:` (drugie narzędzie), `błąd:` (wywołanie
ze złą stawką) i `zasób:`. Wywołania i nazwy narzędzi są wpisane na stałe pod serwer z paczki. Dla
własnego serwera zmień je w skrypcie w jednym miejscu: w funkcji `sprawdz_serwer`.

## 4. Odczyt wyników

Wyjście dla serwera z paczki (kolejność jak w skrypcie):

```
serwer: kalkulator-vat
narzędzie: brutto | opis: Przelicza kwotę netto na brutto ... | schemat: {"netto": {"type": "number"}, "stawka": {"default": 23, "type": "integer"}}
wynik: {"netto": 100.0, "vat": 23.0, "brutto": 123.0, "stawka": 23} isError: False
błąd: Error executing tool brutto: nieznana stawka VAT: 7 isError: True
zasób: 23 – podstawowa; 8 i 5 – obniżone; 0 – eksport/WDT
```

Co sprawdzać:

| Wiersz | Oczekiwanie |
|---|---|
| `narzędzie:` | opis zawiera jednostki i dopuszczalne wartości; schemat ma typy i wartości domyślne |
| `wynik:` | strukturalny wynik, `isError: False` |
| `błąd:` | czytelny komunikat, `isError: True`, sesja trwa dalej |
| `zasób:` | zwrócony tekst zgodny z oczekiwanym |

## 5. Typowe nieprawidłowości

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tekst z `print` w narzędziu nie dociera do klienta | `print` pisze na stdout, a stdout należy do protokołu | `logging` na stderr |
| `ModuleNotFoundError: No module named 'mcp'` | interpreter bez pakietu `mcp` | użyj interpretera środowiska `semgrep` |
| test wisi bez końca | serwer uruchomiony ręcznie albo pętla w narzędziu | uruchamiaj serwer wyłącznie przez klienta; dodaj limit czasu `timeout` |
| `isError: True` dla poprawnego wywołania | niezgodne typy argumentów | porównaj argumenty ze schematem z `list_tools` |
| klient nie widzi nowego narzędzia | stary proces serwera | uruchom test od nowa; każdy test startuje serwer od początku |

## 6. Dlaczego nie mcp dev

`mcp dev` uruchamia Inspector przez `npx`, co wymaga sieci i przeglądarki. W pracy bez okna
na serwerze używaj klienta z `test-mcp.py`. Polecenia `mcp` opisuje `references/polecenia-mcp.md`.

## 7. Serwery w innych środowiskach

Gdy serwer MCP wymaga innych bibliotek niż te w środowisku `semgrep`, utwórz osobne środowisko
w katalogu projektu, zainstaluj w nim pakiet `mcp` i potrzebne biblioteki i uruchom
`test-mcp.py` interpreterem tego środowiska. Klient i serwer muszą działać tym samym
interpreterem, bo `test-mcp.py` uruchamia serwer przez `sys.executable`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mcp` · danaco-id-0041 · plik `references/klient-i-testy.md`
