---
skill: chrome-debug
danaco-id: danaco-id-1066
program: chrome-debug
plik: references/flagi-i-profil.md
temat: "Flagi Chrome przekazywane przez chrome-debug, profil tymczasowy, rozszerzenia i limity ścieżek"
---

# Flagi i profil

## Kiedy czytać ten plik

Gdy start się nie udaje, gdy przeglądarka ma mieć inny rozmiar okna, język lub agenta użytkownika, albo gdy potrzebny jest Chrome z rozszerzeniami.

## Jak chrome-debug traktuje argumenty

- `--port=N` jest czytany przez skrypt (port DevTools), pozostałe argumenty zaczynające się od `--` trafiają do Chrome bez zmian.
- Argument bez `--` to adres początkowy karty.
- `--enable-extensions` zdejmuje `--disable-extensions` z domyślnych flag `chrome-launcher`.
- Domyślne flagi `chrome-launcher` wyłączają m.in. rozszerzenia, okna powitalne i sprawdzanie domyślnej przeglądarki.

## Flagi sprawdzone na tym serwerze

| Flaga | Efekt (Chrome 153) |
|---|---|
| `--headless=new` | tryb bez okna nowej generacji; `cdp-chrome.sh start` dodaje go zawsze |
| `--no-sandbox` | konieczna pod rootem i w piaskownicy; dodawana przez skrypt |
| `--window-size=500,600` | okno 500 px szerokości (`innerWidth` 500, wysokość widoku 457) |
| `--user-agent=TestAgent/1.0` | `navigator.userAgent` zgodny z flagą |
| `--lang=pl-PL` | `navigator.language` równe `pl-PL` |
| `--ignore-certificate-errors` | pomija błędy certyfikatu stron próbnych |
| `--proxy-server=host:port` | ruch przez wskazany serwer pośredniczący |

Flagę sprawdź przed poleganiem: `ewaluuj PORT` na odpowiedniej właściwości (`innerWidth`, `navigator.*`).

## Profil

Przy starcie `chrome-launcher` zakłada profil `$TMPDIR/lighthouse.XXXX` i zapisuje w nim `chrome.pid` oraz `DevToolsActivePort` (pierwszy wiersz to port). `cdp-chrome.sh stop PORT` odnajduje profil po porcie, zamyka proces Chrome i usuwa katalog. Skrypt nie ruszy profilu innego portu, więc kilka przeglądarek obok siebie jest bezpieczne. Sesja logowania znika wraz z profilem; do trwałej sesji przekaż własny `--user-data-dir=KATALOG` w katalogu projektu z prawami 700 i usuń go po pracy (zawiera ciasteczka).

## Limity i typowe przyczyny nieudanego startu

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `chrome-debug nie wystawił portu CDP` | `$TMPDIR` dłuższy niż ok. 100 znaków: ścieżka gniazda Unix ma limit 107 bajtów | `TMPDIR=/tmp` dla tego uruchomienia |
| ten sam komunikat, krótki `$TMPDIR` | port zajęty przez inny proces | inny `--port` |
| skrypt wisi do końca czasu | `CHROME_PATH` wskazuje brakującą przeglądarkę | `echo "$CHROME_PATH"`, `chrome --version` |
| strona wymaga okna lub GPU | brak `--headless=new` | użyj `cdp-chrome.sh start` zamiast bezpośredniego `chrome-debug` |
| w `$TMPDIR` zostaje wiele `lighthouse.*` | przeglądarki zabite bez `stop` | używaj `trap ... stop` |

## Rozszerzenia

`cdp-chrome.sh start --port=N --enable-extensions --load-extension=/ścieżka/do/rozszerzenia` ładuje rozszerzenie rozpakowane. Tryb `--headless=new` obsługuje rozszerzenia, ale ich okna wyskakujące nie mają ekranu; sprawdzaj efekt przez `Runtime.evaluate` na stronie, nie przez zrzut okna rozszerzenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `chrome-debug` · danaco-id-1066 · plik `references/flagi-i-profil.md`
