---
name: mcp
description: "mcp: wiersz poleceń pakietu Python MCP (Model Context Protocol) w wersji 1.29.0 ze środowiska semgrep, z podpoleceniami mcp version, run, dev i install, oraz biblioteka FastMCP do pisania serwerów MCP i klient stdio do ich testowania. Sięgaj po ten skill przy zleceniach: napisz własny serwer MCP, uruchom serwer FastMCP z pliku, przetestuj serwer MCP prawdziwym klientem, sprawdź listę narzędzi z opisami i schematami, dopisz serwer do konfiguracji klienta MCP, dlaczego model źle wywołuje moje narzędzie, błąd isError. Gotowe serwery MCP Danaco są w katalogu programów."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program mcp (pakiet Python MCP SDK): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie mcp; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0041
  program: mcp
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "1.29.0"
---

# mcp — własne serwery Model Context Protocol

Polecenie `mcp` to wiersz poleceń pakietu Python `mcp`, czyli zestawu SDK dla protokołu Model
Context Protocol (MCP). Protokół pozwala modelowi wywoływać narzędzia i czytać zasoby
udostępniane przez serwer. Pakiet zawiera bibliotekę `FastMCP` do pisania serwerów, klienta
stdio do ich testowania oraz polecenie `mcp` z podpoleceniami `version`, `run`, `dev` i
`install`.

Ten plik jest rdzeniem paczki: mówi, kiedy sięgnąć po `mcp`, jak pisać i testować serwer, co
decyduje o jego jakości i jakie są pułapki. Szczegóły tematyczne i skrypty są wymienione w
sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `mcp`

- Serwer FastMCP z pliku w trybie deweloperskim (`mcp dev`) i uruchomieniowym (`mcp run`).
- Wpis serwera MCP do konfiguracji aplikacji desktopowej z klientem MCP (`mcp install`).
- Pisanie własnego serwera: narzędzia (funkcje wywoływane przez model) i zasoby (dane do odczytu).
- Test serwera prawdziwym klientem stdio: lista narzędzi, wywołanie, błąd, zasób.

Mocne strony:

- Serwer z kilku funkcji i dekoratorów: schemat narzędzia powstaje z adnotacji typów.
- Wbudowany klient pozwala przetestować serwer bez aplikacji z klientem MCP.
- Błędy zgłoszone wyjątkiem trafiają do klienta jako `isError: True` z treścią, bez zrywania
  sesji.

## 2. Kiedy inny program zamiast `mcp`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Gotowe serwery MCP Danaco | katalog programów (serwery dziedzin) | nie trzeba pisać własnych |
| Własny serwer od projektu do wdrożenia | skill `mcp-builder` | prowadzi cały proces budowy |
| Lekki agent z narzędziami MCP | `tiny-agents` | uruchamia model z narzędziami z serwerów MCP |
| Uruchamianie narzędzi Pythona w izolacji | `uvx` | osobne środowisko dla programu |
| Zwykły serwer REST | `python-web` | MCP to protokół dla modeli, nie API REST |
| Interfejs WWW do funkcji | `gradio` | ekran w przeglądarce zamiast protokołu |

Wybieraj `mcp`, gdy odbiorcą funkcji ma być model albo aplikacja z klientem MCP.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `mcp`, plik `/danaco-nexus/danaco-programs/bin/mcp` |
| Środowisko | `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko` |
| Interpreter środowiska | `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python` |
| Wersja pakietu | 1.29.0 |
| Zależność CLI | `typer` (zainstalowany) |
| Dział | ai |
| Wywołanie | `mcp dev serwer.py` |
| Sprawdzenie działania | `mcp version` |
| Serwer | tylko danaco-nexus |

Polecenie przyszło jako zależność środowiska `semgrep`, więc aktualizacja albo przebudowa tego
środowiska może je zmienić lub usunąć. Nie instaluj pakietów w tym środowisku; zależności
własnego serwera trzymaj w osobnym środowisku projektu.

Zapisy wykonuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do
zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
mcp version
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
$S/python $SKILL_DIR/scripts/test-mcp.py $SKILL_DIR/scripts/serwer-mcp.py
```

Pierwszy wiersz sprawdza polecenie. Drugi wiersz ustawia katalog interpretera, a trzeci
uruchamia klienta, który sam startuje serwer z paczki i wypisuje listę narzędzi, wyniki
wywołań i zasób.

## 5. Polecenia `mcp`

| Podpolecenie | Wywołanie | Uwagi dla danaco-nexus |
|---|---|---|
| `version` | `mcp version` | sprawdzenie działania |
| `run` | `mcp run serwer.py` | właściwy wybór na serwerze; serwer stdio czeka na klienta |
| `dev` | `mcp dev serwer.py` | uruchamia Inspector przez `npx`: wymaga sieci i przeglądarki, na serwerze bez okna nie używaj |
| `install` | `mcp install serwer.py` | zapisuje do konfiguracji aplikacji desktopowej w katalogu użytkownika; na serwerze katalog domowy jest zamknięty do zapisu |

Szczegóły, konfiguracja klienta i ograniczenia: `references/polecenia-mcp.md`.

## 6. Minimalny serwer

Skrypt `$SKILL_DIR/scripts/serwer-mcp.py` to serwer `kalkulator-vat`. Jego rdzeń:

```python
from mcp.server.fastmcp import FastMCP

serwer = FastMCP("kalkulator-vat")

@serwer.tool(description="Przelicza kwotę netto na brutto według polskiej stawki VAT (23, 8, 5 lub 0 procent).")
def brutto(netto: float, stawka: int = 23) -> dict:
    sprawdz_stawke(stawka)
    vat = round(netto * stawka / 100, 2)
    return {"netto": netto, "vat": vat, "brutto": round(netto + vat, 2), "stawka": stawka}
```

Zasób i uruchomienie:

```python
@serwer.resource("stawki://vat")
def stawki() -> str:
    return "23 – podstawowa; 8 i 5 – obniżone; 0 – eksport/WDT"

if __name__ == "__main__":
    serwer.run()
```

| Element | Zawartość |
|---|---|
| Serwer | `kalkulator-vat` |
| Narzędzie `brutto` | netto na brutto, `stawka` domyślnie 23 |
| Narzędzie `netto_z_brutto` | brutto na netto, argument `brutto_kwota` |
| Zasób `stawki://vat` | opis stawek |
| Błąd | `ValueError("nieznana stawka VAT: ...")` dla stawki spoza listy |

Serwer uruchamia klient MCP jako proces potomny. Ręczne uruchomienie bez klienta zostawi
proces czekający na wejście.

## 7. Co decyduje o jakości serwera

Model widzi tylko nazwę narzędzia, opis i schemat argumentów, a po wywołaniu wynik albo
komunikat błędu. Z tego wynikają reguły:

1. Opis narzędzia mówi, co robi, w jakich jednostkach przyjmuje wartości i jakie wartości są
   dopuszczalne (w przykładzie stawki 23, 8, 5, 0).
2. Typy argumentów z adnotacji tworzą schemat JSON; wartości domyślne trafiają do schematu.
3. Błąd zgłaszaj wyjątkiem z czytelnym komunikatem po polsku. Klient dostaje `isError: True`
   i treść, więc model może poprawić wywołanie, a sesja nie zostaje zerwana.
4. Zwracaj wynik strukturalny (słownik), nie zdanie.
5. **stdout należy do protokołu.** Logi wypisuj na stderr przez `logging`, nie przez `print`.
   W wersji 1.29 `print` w narzędziu został po cichu odrzucony przez klienta (tekst zniknął),
   a inni klienci mogą zerwać sesję.
6. Testuj zawsze prawdziwym klientem. Samo „serwer się uruchamia” nic nie mówi o tym, co
   zobaczy model.

Pełne omówienie: `references/projektowanie-serwera.md`.

## 8. Test klientem

Skrypt `$SKILL_DIR/scripts/test-mcp.py` uruchamia serwer jako proces potomny tym samym
interpreterem, przechodzi `initialize`, `list_tools`, `call_tool` (poprawne i błędne) oraz
`read_resource`. Użycie:

```bash
$S/python $SKILL_DIR/scripts/test-mcp.py $SKILL_DIR/scripts/serwer-mcp.py
```

Wyjście (skrót, kolejność jak w skrypcie):

```
serwer: kalkulator-vat
narzędzie: brutto | opis: Przelicza kwotę netto na brutto ... | schemat: {"netto": {"type": "number"}, "stawka": {"default": 23, "type": "integer"}}
wynik: {"netto": 100.0, "vat": 23.0, "brutto": 123.0, "stawka": 23} isError: False
błąd: Error executing tool brutto: nieznana stawka VAT: 7 isError: True
zasób: 23 – podstawowa; 8 i 5 – obniżone; 0 – eksport/WDT
```

Skrypt ma wpisane na stałe nazwy narzędzi z serwera paczki. Dla własnego serwera zmień
wywołania w funkcji `sprawdz_serwer`. Opis kroków protokołu, odczyt wyników i typowe
nieprawidłowości: `references/klient-i-testy.md`.

## 9. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna
`SKILL_DIR` wskazuje katalog tej paczki. Zmienna `S` to katalog interpretera środowiska
`semgrep`, w którym jest pakiet `mcp`.

### Przepis 1: polecenie działa

```bash przepis
mcp version >/dev/null 2>&1 && echo mcp-dziala
# oczekiwane: mcp-dziala
```

### Przepis 2: wersja pakietu

```bash przepis
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
$S/python -c "import importlib.metadata as m; print('mcp', m.version('mcp'))"
# oczekiwane: mcp 1.29.0
```

### Przepis 3: lista narzędzi z opisami i schematem

Klient uruchamia serwer z paczki i wypisuje narzędzia. Model zobaczy dokładnie te opisy i
schematy.

```bash przepis
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
timeout 120 $S/python $SKILL_DIR/scripts/test-mcp.py $SKILL_DIR/scripts/serwer-mcp.py
# oczekiwane: serwer: kalkulator-vat
# oczekiwane: narzędzie: brutto
# oczekiwane: narzędzie: netto_z_brutto
# oczekiwane: "default": 23
```

### Przepis 4: wywołanie poprawne

Netto 100 zł i domyślna stawka 23% dają brutto 123,00 zł.

```bash przepis
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
timeout 120 $S/python $SKILL_DIR/scripts/test-mcp.py $SKILL_DIR/scripts/serwer-mcp.py
# oczekiwane: "brutto": 123.0
# oczekiwane: isError: False
```

### Przepis 5: błąd zgłoszony wyjątkiem

Stawka 7 nie jest na liście. Klient dostaje `isError: True` i treść błędu, a sesja trwa
dalej: po błędzie test odczytuje jeszcze zasób.

```bash przepis
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
timeout 120 $S/python $SKILL_DIR/scripts/test-mcp.py $SKILL_DIR/scripts/serwer-mcp.py
# oczekiwane: nieznana stawka VAT: 7
# oczekiwane: isError: True
# oczekiwane: zasób: 23
```

### Przepis 6: drugie narzędzie i odczyt zasobu

Brutto 123 zł przy stawce 23% to netto 100 zł. Zasób `stawki://vat` zwraca opis stawek.

```bash przepis
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
timeout 120 $S/python $SKILL_DIR/scripts/test-mcp.py $SKILL_DIR/scripts/serwer-mcp.py
# oczekiwane: "netto": 100.0
# oczekiwane: eksport/WDT
```

### Przepis 7: kopia serwera w katalogu roboczym

Serwer skopiowany do bieżącego katalogu działa tak samo, więc test nie zależy od położenia
pliku. Wzorzec dla własnych serwerów tworzonych w katalogu projektu.

```bash przepis
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
cp $SKILL_DIR/scripts/serwer-mcp.py ./moj-serwer.py
timeout 120 $S/python $SKILL_DIR/scripts/test-mcp.py ./moj-serwer.py
# oczekiwane: serwer: kalkulator-vat
```

### Przepis 8: serwer w trybie uruchomieniowym

Polecenie `mcp run` startuje serwer FastMCP z pliku. Serwer stdio czeka na klienta, więc
przepis nie ma wyniku do sprawdzenia bez klienta.

```bash przepis-bez-uruchomienia
# powód: serwer stdio uruchomiony bez klienta czeka na wejście i nie kończy się sam
mcp run $SKILL_DIR/scripts/serwer-mcp.py
```

### Przepis 9: tryb deweloperski i instalacja w kliencie

```bash przepis-bez-uruchomienia
# powód: mcp dev wymaga przeglądarki i sieci (npx), mcp install zapisuje do katalogu użytkownika
mcp dev $SKILL_DIR/scripts/serwer-mcp.py
mcp install $SKILL_DIR/scripts/serwer-mcp.py
```

## 10. Konfiguracja klienta MCP

Aplikacja z klientem MCP uruchamia serwer stdio na podstawie wpisu w pliku konfiguracji. Wzór
jest w `$SKILL_DIR/assets/konfiguracja-klienta.json`:

```json
{
  "mcpServers": {
    "kalkulator-vat": {
      "command": "/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python",
      "args": ["/sciezka/do/projektu/serwer-mcp.py"]
    }
  }
}
```

Zasady:

- w `command` podaj pełną ścieżkę interpretera, który ma pakiet `mcp`;
- w `args` podaj pełną ścieżkę pliku serwera;
- jeden wpis to jeden serwer, nazwa wpisu to nazwa widoczna w kliencie;
- po zmianie pliku serwera uruchom klienta od nowa, bo proces serwera startuje przy połączeniu;
- plik wzorcowy ma dodatkowe pola opisowe (`skill`, `danaco-id`, `licencja`); do konfiguracji
  klienta przenieś wyłącznie klucz `mcpServers`.

Aplikacja desktopowa działa na komputerze użytkownika, nie na danaco-nexus. Plik serwera
trzeba wtedy dostarczyć na ten komputer razem z interpretera mającego pakiet `mcp`.

## 11. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Tekst z `print` w narzędziu znika | stdout należy do protokołu | `logging` na stderr |
| `ModuleNotFoundError: No module named 'mcp'` | interpreter bez pakietu `mcp` | użyj interpretera środowiska `semgrep` albo środowiska projektu z zainstalowanym `mcp` |
| `mcp dev` nie otwiera nic na serwerze | Inspector wymaga `npx`, sieci i przeglądarki | użyj `mcp run` i `test-mcp.py` |
| Polecenie `mcp` zniknęło po aktualizacji | należy do środowiska `semgrep` | zgłoś brak, nie instaluj pakietów w tym środowisku |
| Test wisi bez końca | serwer uruchomiony ręcznie albo pętla w narzędziu | serwer startuje tylko przez klienta; `timeout` w poleceniu |
| Model źle wywołuje narzędzie | niejasny opis albo brak adnotacji typów | opis z jednostkami i dopuszczalnymi wartościami, typy w sygnaturze |
| Klient dostaje zwykły tekst zamiast błędu | błąd zwrócony jako sukces | zgłoś `ValueError` z komunikatem |
| `mcp install` nie działa na serwerze | katalog domowy zamknięty do zapisu | wpis wykonaj na komputerze użytkownika |
| `tiny-agents` nie widzi serwera | środowisko `wiedza` nie ma pakietu `mcp` | osobne środowisko dla agenta (skill `tiny-agents`) |
| Nowe narzędzie niewidoczne | stary proces serwera | uruchom test albo klienta od nowa |

## 12. Weryfikacja wyniku

1. `mcp version` kończy się bez błędu.
2. Test klienta wypisuje wiersz `serwer:` z nazwą serwera.
3. Każde narzędzie ma w teście opis z jednostkami i schemat z typami.
4. Wywołanie poprawne zwraca wynik strukturalny i `isError: False`.
5. Wywołanie błędne zwraca czytelny komunikat po polsku i `isError: True`.
6. Zasób zwraca oczekiwany tekst.
7. Serwer nie wypisuje niczego na stdout poza protokołem.
8. W katalogu projektu nie zostały pliki tymczasowe; nic nie zapisano w `~` ani w
   `/danaco-nexus/danaco-programs`.

## 13. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Napisz serwer MCP z narzędziem do ...” | serwer FastMCP według sekcji 6 i 7, test `test-mcp.py` |
| „Dlaczego model źle wywołuje moje narzędzie?” | `list_tools` w teście: opis, jednostki, dopuszczalne wartości, typy |
| „Sprawdź ten cudzy serwer MCP” | uruchom `test-mcp.py` jego interpreterem i dostosuj wywołania |
| „Dodaj serwer do aplikacji z klientem MCP” | wpis według `assets/konfiguracja-klienta.json` na komputerze użytkownika |
| „Serwer gubi komunikaty” | wyszukaj `print` w kodzie i zamień na `logging` na stderr |
| „Uruchom serwer na serwerze” | `mcp run` albo klient, nie `mcp dev` |
| „Potrzebuję agenta z narzędziami MCP” | skill `tiny-agents` |

## 14. Własny serwer krok po kroku

1. Ustal, co ma robić każde narzędzie, i nazwij je czynnością (`brutto`, `netto_z_brutto`).
2. Utwórz plik serwera w katalogu projektu (nie w `~` ani w `/danaco-nexus/danaco-programs`) i zacznij od
   kopii `scripts/serwer-mcp.py` jako wzorca struktury: obiekt `FastMCP`, funkcje pomocnicze
   do walidacji, narzędzia, zasoby, wywołanie `serwer.run()` w bloku `__main__`.
3. Każde narzędzie opisz parametrem `description` albo docstringiem: co robi, jednostki,
   dopuszczalne wartości.
4. Typy argumentów podaj w sygnaturze; wartości domyślne ustaw tam, gdzie argument jest opcjonalny.
5. Walidację wykonuj wspólną funkcją pomocniczą, żeby każde narzędzie zgłaszało ten sam
   komunikat błędu dla tej samej nieprawidłowości.
6. Zamień wszystkie `print` na `logging` kierowane na stderr.
7. Zmień wywołania w `test-mcp.py` (funkcja `sprawdz_serwer`) na własne narzędzia i uruchom
   test interpretera, który ma pakiet `mcp`.
8. Sprawdź cztery rzeczy z sekcji 12: opisy, wynik poprawny, błąd, zasób.
9. Dopiero potem dopisz serwer do konfiguracji klienta (sekcja 10).

## 15. Zasoby i dane tylko do odczytu

Zasób identyfikuje adres (`stawki://vat`), a funkcja zwraca tekst. Model czyta zasób, nie
wywołuje go. Zasoby nadają się do:

- słowników i list dopuszczalnych wartości, które narzędzia przyjmują jako argumenty;
- stałych opisów, regulaminów i konfiguracji;
- wyników, które nie zależą od argumentów.

Gdy dane zależą od argumentów, napisz narzędzie, a nie zasób. Opis zasobu powinien mówić,
jaki ma format. Odczyt w teście: `read_resource("stawki://vat")` i pole `contents[0].text`.

## 16. Transport i uruchamianie serwera

`serwer.run()` bez argumentów uruchamia serwer w trybie stdio. Klient uruchamia proces
serwera, zapisuje komunikaty na jego standardowe wejście i czyta odpowiedzi ze standardowego
wyjścia. Konsekwencje:

| Sytuacja | Skutek |
|---|---|
| uruchomienie serwera stdio w terminalu bez klienta | proces czeka na wejście i nic nie wypisuje |
| `print` w kodzie serwera | tekst miesza się z protokołem i może zostać odrzucony albo zerwać sesję |
| zmiana pliku serwera podczas pracy klienta | klient widzi starą wersję do ponownego połączenia |
| wiele klientów naraz | każdy klient uruchamia własny proces serwera |

Klienci lokalni (aplikacja desktopowa, `tiny-agents`, `test-mcp.py`) korzystają z tego trybu.
Serwer dostępny przez sieć wymagałby innego transportu i uwierzytelniania; na danaco-nexus
nie wystawiaj serwerów MCP poza `127.0.0.1` bez decyzji właściciela.

## 17. Lista kontrolna przed oddaniem serwera

1. Nazwy narzędzi opisują czynności i nie zawierają skrótów ani numerów.
2. Każdy opis zawiera jednostki i dopuszczalne wartości.
3. Argumenty mają adnotacje typów; opcjonalne mają wartości domyślne.
4. Błędy to wyjątki z komunikatem po polsku, a nie tekst sukcesu.
5. Wyniki są strukturalne.
6. W serwerze nie ma `print` ani kodu diagnostycznego; logi idą na stderr.
7. Test prawdziwym klientem przechodzi dla wywołania poprawnego, błędnego i zasobu.
8. W konfiguracji klienta są pełne ścieżki interpretera i pliku serwera.
9. Nie zapisano nic w `~`, w `/danaco-nexus/danaco-programs` ani w środowisku `semgrep`.

## 18. Opisy narzędzi: dobry i zły przykład

Opis jest jedyną wskazówką, którą model dostaje przed wywołaniem. Porównaj:

| Opis | Ocena |
|---|---|
| „Oblicza.” | zły: nie mówi, co oblicza, w jakich jednostkach ani z jakich wartości |
| „Kalkulator VAT.” | zły: nazwa kategorii zamiast opisu czynności |
| „Przelicza kwotę netto na brutto według polskiej stawki VAT (23, 8, 5 lub 0 procent).” | dobry: czynność, kierunek przeliczenia, dopuszczalne wartości |

Pytania kontrolne do każdego opisu:

1. Czy po przeczytaniu wiadomo, kiedy narzędzie wywołać, a kiedy nie?
2. Czy podano jednostki (złote, procenty, sekundy)?
3. Czy podano dopuszczalne wartości albo zakres?
4. Czy opis zgadza się z komunikatem błędu, który zobaczy model po złej wartości?
5. Czy opis nie obiecuje więcej, niż narzędzie robi?

Jeśli odpowiedź na któreś pytanie brzmi „nie”, popraw opis, zanim ruszysz kod. Test
`test-mcp.py` wypisuje opisy w wierszach `narzędzie:`, więc od razu widać, co zobaczy model.

## 19. Zakres odpowiedzialności serwera

- Serwer wykonuje czynność i zwraca wynik; nie decyduje, kiedy model ma go wywołać.
- Serwer nie przechowuje sekretów w kodzie; klucze i tokeny podawaj zmiennymi środowiska
  w konfiguracji klienta, a nie w pliku serwera i nie w repozytorium.
- Serwer nie wykonuje operacji nieodwracalnych bez jawnego argumentu potwierdzającego,
  opisanego w opisie narzędzia.
- Serwer nie zakłada, że wywołania przychodzą w określonej kolejności.
- Wynik nie zawiera danych, których model nie powinien zobaczyć.

## 20. Licencja programu

- Pakiet Python `mcp` (MCP SDK): licencja MIT.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 21. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/projektowanie-serwera.md](references/projektowanie-serwera.md) | gdy piszesz serwer FastMCP: narzędzia, opisy, schematy, błędy, zasoby, stdout |
| [references/klient-i-testy.md](references/klient-i-testy.md) | gdy testujesz serwer klientem stdio i czytasz wyniki |
| [references/polecenia-mcp.md](references/polecenia-mcp.md) | gdy używasz samego polecenia `mcp` albo konfigurujesz klienta |
| [scripts/serwer-mcp.py](scripts/serwer-mcp.py) | gdy potrzebujesz gotowego serwera jako wzorca albo do próby |
| [scripts/test-mcp.py](scripts/test-mcp.py) | gdy chcesz sprawdzić serwer prawdziwym klientem |
| [assets/konfiguracja-klienta.json](assets/konfiguracja-klienta.json) | gdy dopisujesz serwer do konfiguracji aplikacji z klientem MCP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mcp` · danaco-id-0041 · plik `SKILL.md`
