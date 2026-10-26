---
skill: mcp
danaco-id: danaco-id-0041
program: mcp
plik: references/projektowanie-serwera.md
temat: "Projektowanie serwera FastMCP: narzędzia, zasoby, opisy, schematy, błędy, stdout i stderr, transport"
---

# Projektowanie serwera MCP w FastMCP

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz własny serwer MCP w pakiecie Python `mcp` (FastMCP) i chcesz,
żeby model potrafił z niego korzystać: dobierasz opisy narzędzi, typy argumentów, sposób
zgłaszania błędów, kształt wyniku albo wybierasz transport. Uruchamianie poleceń `mcp` jest w
`references/polecenia-mcp.md`, a test klientem w `references/klient-i-testy.md`.

## Spis treści

1. Co model widzi z serwera
2. Narzędzia
3. Opis i schemat
4. Błędy
5. Kształt wyniku
6. Zasoby
7. stdout, stderr i logi
8. Transport
9. Wzorzec z paczki

## 1. Co model widzi z serwera

Model nie widzi kodu serwera. Widzi tylko nazwę narzędzia, jego opis i schemat argumentów,
a po wywołaniu wynik lub komunikat błędu. Jakość serwera zależy więc w całości od tych czterech
rzeczy. Serwer z poprawnym kodem, ale z niejasnym opisem, będzie wywoływany błędnie albo wcale.

## 2. Narzędzia

Narzędzie to funkcja zarejestrowana dekoratorem `@serwer.tool()`, gdzie `serwer` to obiekt
`FastMCP("nazwa-serwera")`. Reguły:

- nazwa narzędzia mówi, co robi (`brutto`, `netto_z_brutto`), bez skrótów i bez numerów;
- jedno narzędzie wykonuje jedną czynność; osobne czynności to osobne narzędzia;
- narzędzie nie zależy od stanu z poprzednich wywołań, chyba że opis to wyraźnie mówi.

## 3. Opis i schemat

- **Opis** to tekst, który przeczyta model. Zapisz w nim, co narzędzie robi, w jakich
  jednostkach przyjmuje wartości i jakie wartości są dopuszczalne (w przykładzie stawki 23,
  8, 5 i 0). Opis podajesz docstringiem funkcji albo parametrem `description` dekoratora.
  Skrypt `$SKILL_DIR/scripts/serwer-mcp.py` używa parametru `description`.
- **Schemat argumentów** powstaje z adnotacji typów funkcji (`netto: float`, `stawka: int`).
  Bez adnotacji schemat jest ubogi, a model gorzej dobiera wartości.
- **Wartości domyślne** (`stawka: int = 23`) trafiają do schematu i oznaczają argument
  opcjonalny. Test pokazuje je w polu `default`.

Przykład schematu zwracanego dla narzędzia `brutto`:

```
{"netto": {"type": "number"}, "stawka": {"default": 23, "type": "integer"}}
```

## 4. Błędy

Błąd zgłaszaj wyjątkiem z czytelnym komunikatem po polsku:

```python
raise ValueError(f"nieznana stawka VAT: {stawka}")
```

Klient dostaje wtedy wynik z `isError: True` i treścią `Error executing tool brutto: nieznana
stawka VAT: 7`. Model może na tej podstawie poprawić wywołanie, a sesja nie zostaje zerwana.
Nie zwracaj błędu jako zwykłego tekstu sukcesu i nie połykaj wyjątków: klient nie odróżni wtedy
porażki od wyniku.

## 5. Kształt wyniku

Zwracaj wynik strukturalny (słownik), a nie zdanie. Program kliencki i model łatwiej użyją
`{"netto": 100.0, "vat": 23.0, "brutto": 123.0, "stawka": 23}` niż napisu „brutto wynosi 123”.
Liczby zwracaj jako liczby, nie jako napisy z jednostką.

## 6. Zasoby

Zasób to dane tylko do odczytu, identyfikowane adresem: `@serwer.resource("stawki://vat")`.
Funkcja zwraca tekst. Zasoby nadają się do stałych opisów, słowników i konfiguracji, które model
ma przeczytać, a nie wywołać. Odczyt w kliencie: `read_resource("stawki://vat")`.

## 7. stdout, stderr i logi

W transporcie stdio **stdout należy do protokołu**: przechodzą nim komunikaty między klientem a
serwerem. Dlatego:

1. Nie używaj `print` w serwerze. W wersji 1.29 `print` w narzędziu został po cichu odrzucony
   przez klienta (tekst zniknął), a inni klienci mogą zerwać sesję.
2. Loguj przez `logging` na stderr: `logging.basicConfig(stream=sys.stderr)`.
3. Nie zostawiaj w serwerze kodu diagnostycznego po zakończeniu prac.

## 8. Transport

`serwer.run()` bez argumentów uruchamia serwer w trybie stdio: proces uruchamia klient i
rozmawia z nim przez standardowe wejście i wyjście. Dlatego serwera stdio nie startuje się
ręcznie bez klienta, bo proces będzie czekał na wejście. Ten tryb wystarcza dla klientów
lokalnych, które uruchamiają serwer jako proces potomny (aplikacja desktopowa, Danaco Code CLI,
test z paczki).

## 9. Wzorzec z paczki

Skrypt `$SKILL_DIR/scripts/serwer-mcp.py` zawiera:

| Element | Nazwa | Uwagi |
|---|---|---|
| serwer | `kalkulator-vat` | nazwa widoczna w `initialize` |
| narzędzie | `brutto` | netto na brutto, argument `stawka` domyślnie 23 |
| narzędzie | `netto_z_brutto` | kwota brutto na netto |
| zasób | `stawki://vat` | opis stawek |
| walidacja | `sprawdz_stawke` | wspólna dla obu narzędzi, zgłasza `ValueError` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mcp` · danaco-id-0041 · plik `references/projektowanie-serwera.md`
