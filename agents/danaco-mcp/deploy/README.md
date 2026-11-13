# Wdrożenie serwerów MCP — kontrola rejestracji w profilach kont

| | |
|---|---|
| **Nazwa** | Wdrożenie serwerów MCP — kontrola rejestracji w profilach kont |
| **Grupa** | Danaco Programs / Agents |
| **Opis** | Katalog skryptu danaco-mcp-deploy, który porównuje serwery MCP<br>z pliku servers.tsv z sekcją mcp_servers pliku launch.json<br>profili głównych kont Danaco Code CLI (danaco-official i<br>danaco-agent) i usuwa rejestracje zakresu user z pliku<br>.claude.json kont. Tryb --check zgłasza różnice i kończy się<br>kodem 1, a opcja --account-config pozwala uruchomić skrypt<br>na koncie próbnym bez uprawnień roota. Skrypt nie kopiuje<br>plików serwerów i nie zapisuje plików launch.json. |
| **Producent** | Danaco Holding Group Sp. z o.o. |
| **Twórca** | Dariusz Naharnowicz |
| **Data** | 2026-11-03 |

**Identyfikacja dokumentu**

| | |
|---|---|
| **Ścieżka** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy` |
| **Zależności** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/servers.tsv` (wykaz serwerów)<br>`/danaco-nexus/danaco-services/danaco-code-cli/profiles/danaco-official` (pliki `launch.json` profili kont, dawny układ)<br>`/etc/danaco/<konto>/danaco-official/<konto>` (pliki `launch.json` profili kont, wdrożony układ)<br>`danaco-code-cli-admin render` (tworzy sekcję `mcp_servers` pliku `launch.json`)<br>`/usr/bin/python3` i `sudo` (odczyt plików kont) |
| **Dokumenty powiązane** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/README.md`<br>`/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/README.md` |
| **Źródła normatywne** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/servers.tsv`<br>`/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy/danaco-mcp-deploy` |
| **Zasada nadrzędna** | przy rozbieżności rozstrzyga wynik polecenia `danaco-mcp-deploy --check` |
| **Zapisał** | `Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official, 2026-11-03` |
| **Autoryzował** | `oczekuje na zatwierdzenie Danaco Official` |

## Spis treści

1. [Przeznaczenie i zakres](#1-przeznaczenie-i-zakres)
2. [Architektura](#2-architektura)
3. [Role i kontrola dostępu](#3-role-i-kontrola-dostępu)
4. [Struktura zawartości](#4-struktura-zawartości)
5. [Przepływy danych](#5-przepływy-danych)
6. [Bezpieczeństwo](#6-bezpieczeństwo)
7. [Cykl życia](#7-cykl-życia)
8. [Eksploatacja i utrzymanie](#8-eksploatacja-i-utrzymanie)
9. [Elementy zależne](#9-elementy-zależne)
10. [Diagnostyka i usuwanie awarii](#10-diagnostyka-i-usuwanie-awarii)
11. [Weryfikacja i kryteria odbioru](#11-weryfikacja-i-kryteria-odbioru)
12. [Rejestr zmian](#12-rejestr-zmian)

---

## 1. Przeznaczenie i zakres

Katalog `/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy` zawiera skrypt
`danaco-mcp-deploy`, który porównuje serwery MCP z pliku
`/danaco-nexus/danaco-programs/agents/danaco-mcp/servers.tsv` z sekcją `mcp_servers` pliku
`launch.json` profili głównych kont Danaco Code CLI i usuwa rejestracje zakresu user z pliku
`.claude.json` katalogu konfiguracji konta.

Terminy dokumentu:

- **serwer MCP** — proces stdio, który udostępnia modelowi narzędzia; każdy serwer ma nazwę i plik w
  katalogu `/danaco-nexus/danaco-programs/agents/danaco-mcp`
- **profil główny** — profil Danaco Code CLI konta `danaco-official` albo `danaco-agent`, zapisany w
  `/danaco-nexus/danaco-services/danaco-code-cli/profiles/danaco-official/<konto>` (dawny układ) albo
  `/etc/danaco/<konto>/danaco-official/<konto>` (wdrożony układ); skrypt używa pierwszego istniejącego
  pliku `launch.json`, a gdy nie ma żadnego, porównanie zgłasza wpis `null`
- **`launch.json`** — plik uruchomienia profilu; sekcja `mcp_servers` wymienia serwery MCP, które
  launcher podaje sesji przez `--mcp-config`
- **wzorzec wpisu** — oczekiwany wpis serwera w `launch.json` z polami `alwaysLoad` równym `true`,
  `type` równym `stdio` i `command` równym
  `/<serwer>/danaco-services/danaco-code-cli/bin/<plik serwera>`
- **rejestracja zakresu user** — wpis `mcpServers` w pliku `.claude.json` katalogu konfiguracji
  konta; serwery trafiają do sesji wyłącznie z `launch.json`, a skrypt usuwa takie wpisy
- **różnica** — brak wpisu serwera w `launch.json` albo wpis inny niż wzorzec

Zakres: skrypt nie kopiuje plików serwerów, nie tworzy dowiązań i nie zapisuje `launch.json`; plik
`launch.json` tworzy polecenie `danaco-code-cli-admin render`.

---

## 2. Architektura

- **Wejście:** `servers.tsv` (kolumny rozdzielone tabulatorem: nazwa serwera, plik w katalogu
  nadrzędnym; wiersze puste i zaczynające się od `#` są pomijane)
- **Obiekty porównania:** plik `launch.json` każdego konta z listy `--accounts` albo, przy
  `--account-config`, pliki `launch.json` i `.claude.json` wskazanego katalogu próbnego
- **Wzorzec wpisu:** `command` jest ścieżką
  `/<serwer>/danaco-services/danaco-code-cli/bin/<plik serwera>`, gdzie `<serwer>` to `danaco-nexus`
  albo `danaco-server`
- **Wyjście:** wiersze różnic na standardowym wyjściu, wiersz `Różnic: N.` w trybie `--check`, kod
  wyjścia

Przebieg skryptu:

```
servers.tsv ─► wzorzec wpisu na serwer MCP
                      │
launch.json konta ────┼─► różnica (brak albo inny wpis)
.claude.json konta ───┴─► rejestracja zakresu user
                      │
          --check ◄───┴───► tryb zapisu
     (raport, kod 0|1)   (usunięcie rejestracji
                          zakresu user)
```

---

## 3. Role i kontrola dostępu

- **Konto `danaco-official`:** uruchamia skrypt przez `sudo`; tryb zapisu bez `--account-config`
  wymaga uprawnień roota
- **Odczyt plików kont:** skrypt czyta pliki profili i katalogów konfiguracji kont przez `sudo -n`,
  jeżeli proces nie działa jako root i nie użyto `--account-config`
- **Konto próbne:** z opcją `--account-config KATALOG` skrypt działa bez uprawnień roota na katalogu
  wskazanym przez wywołującego

Macierz uprawnień:

```
Tryb                       Root  Zapis
-------------------------  ----  -----
--check                    nie   brak
--check --account-config   nie   brak
zapis                      tak   tak
zapis --account-config     nie   tak
```

---

## 4. Struktura zawartości

Wszystkie pozycje leżą w `/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy`:

- `README.md` — ten opis · tworzy: danaco-official · trwały: tak
- `danaco-mcp-deploy` — porównanie serwerów MCP z `servers.tsv` z plikami `launch.json` profili kont i usunięcie rejestracji zakresu user · tworzy: danaco-official · trwały: tak

---

## 5. Przepływy danych

- **Wzorce wpisów:** dla każdego wiersza `servers.tsv` skrypt sprawdza istnienie pliku serwera w
  katalogu `/danaco-nexus/danaco-programs/agents/danaco-mcp` i buduje wzorzec wpisu; brak
  pliku serwera kończy skrypt komunikatem `Brak programu serwera MCP NAZWA: ŚCIEŻKA` i kodem 1
- **Porównanie:** dla każdego konta i każdego serwera skrypt odczytuje wpis
  `mcp_servers.mcpServers.NAZWA` pliku `launch.json` (klucze posortowane) i porównuje go ze wzorcem;
  brak pliku `launch.json` daje wartość `null`, plik nieczytelny daje wartość `nieczytelny`; obie
  wartości są różnicą
- **Rejestracje zakresu user:** skrypt odczytuje klucz `mcpServers` pliku `.claude.json` konta
  (`$ROOT/danaco-cache/accounts/<konto>/code-cli/.claude.json`); niepusty zbiór nazw jest wpisem rejestracji zakresu user
- **Raport:** wiersz `Serwer: SERWER; repozytorium: KATALOG`, po jednym wierszu na różnicę
  (`różnica (launch.json): NAZWA w PLIK (WARTOŚĆ) <- WZORZEC; naprawa: danaco-code-cli-admin render`)
  i na rejestrację zakresu user (`dawna rejestracja zakresu user: NAZWY w PLIK`)
- **Zapis:** poza trybem `--check` skrypt zeruje klucz `mcpServers` w każdym pliku `.claude.json` z
  rejestracją zakresu user i wypisuje `Dawne rejestracje zakresu user usunięte: PLIK`

---

## 6. Bezpieczeństwo

- **Zakres zapisu:** skrypt zapisuje wyłącznie pliki `.claude.json` kont (klucz `mcpServers`); pliku
  `launch.json` nie zapisuje
- **Tryb `--check`:** niczego nie zmienia
- **Uprawnienia:** zapis na kontach wymaga roota; bez roota i bez `--account-config` skrypt kończy
  się komunikatem `Rejestracja na kontach wymaga roota (sudo) albo --account-config KATALOG.` i
  kodem 1
- **Dane wrażliwe:** skrypt nie czyta ani nie wypisuje poświadczeń; wypisuje wpisy serwerów MCP z
  `launch.json`
- **Serwer:** wartości `--server` inne niż `danaco-nexus` i `danaco-server` kończą skrypt kodem 64

---

## 7. Cykl życia

```
launch.json bez serwerów ──render──► launch.json zgodny
        ▲                                   │
        └──── zmiana servers.tsv ◄──────────┘
```

- **Dodanie serwera:** wiersz `nazwa<TAB>plik` w `servers.tsv`, potem
  `danaco-code-cli-admin render`, potem `danaco-mcp-deploy --check`
- **Usunięcie rejestracji zakresu user:** `sudo danaco-mcp-deploy` na każdym serwerze (nexus i
  server)
- **Stan docelowy:** `--check` kończy się wierszem `Różnic: 0.` i kodem 0

---

## 8. Eksploatacja i utrzymanie

Katalog roboczy poleceń: `/danaco-nexus/danaco-programs/agents/danaco-mcp`.

Opcje:

- **`--check`:** tylko porównanie; kod wyjścia 0 przy braku różnic, 1 przy różnicach
- **`--server NAZWA`:** `danaco-nexus` albo `danaco-server` (domyślnie nazwa hosta); wyznacza korzeń
  ścieżek profili
- **`--accounts`:** lista kont profili głównych rozdzielona spacjami (domyślnie
  `danaco-official danaco-agent`)
- **`--account-config KATALOG`:** katalog próbny z plikami `launch.json` i `.claude.json` zamiast
  kont
- **`-h`, `--help`:** wypisuje wiersze 2–12 skryptu (opis i opcje), kod 0
- **opcja nieznana:** komunikat `Nieznana opcja: OPCJA`, kod 2

Polecenia:

```bash
R=/danaco-nexus/danaco-programs/agents/danaco-mcp
"$R/deploy/danaco-mcp-deploy" --check
sudo "$R/deploy/danaco-mcp-deploy"
"$R/deploy/danaco-mcp-deploy" --help
```

Skrypt niczego nie tworzy poza zmianą pliku `.claude.json` kont.

---

## 9. Elementy zależne

- **Kontrola `danaco-config-drift-check`:** uruchamia `--check` programów wdrożenia
- **Test `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/test_deploy.sh`:** sprawdza
  skrypt na koncie próbnym (`--account-config`)
- **Polecenie `danaco-code-cli-admin render`:** tworzy sekcję `mcp_servers` pliku `launch.json`;
  naprawia różnice zgłoszone przez skrypt
- **Konto `danaco-official`:** uruchamia skrypt przez `sudo`

---

## 10. Diagnostyka i usuwanie awarii

Kody wyjścia:

- **0:** brak różnic (`--check`) albo zapis wykonany
- **1:** różnice w trybie `--check`; brak pliku serwera MCP z `servers.tsv`; brak uprawnień roota w
  trybie zapisu; `launch.json` różni się od `servers.tsv` po zapisie
- **2:** opcja nieznana
- **64:** wartość `--server` nieobsługiwana

Objawy:

- **`Różnic: 8.` przed wdrożeniem** — przyczyna: serwery `danaco-files-mcp`, `danaco-shell-mcp`,
  `danaco-web-mcp` i `danaco-tasks-mcp` nie występują w `launch.json` profili `danaco-official` i
  `danaco-agent` do czasu wdrożenia (4 serwery × 2 profile); wartość oczekiwana przed wdrożeniem;
  kod wyjścia `--check` wynosi 1; naprawa: `danaco-code-cli-admin render`, potem `--check`
- **`różnica (launch.json): NAZWA w PLIK (null)`** — przyczyna: brak wpisu serwera w `launch.json`;
  naprawa: `danaco-code-cli-admin render`
- **`różnica (launch.json): … (nieczytelny)`** — przyczyna: plik `launch.json` nie jest poprawnym
  JSON albo brak uprawnień odczytu; diagnoza: odczyt pliku przez `sudo`
- **`dawna rejestracja zakresu user: NAZWY w PLIK`** — przyczyna: niepusty klucz `mcpServers` w
  `.claude.json`; naprawa: `sudo danaco-mcp-deploy`
- **`Brak programu serwera MCP NAZWA`** — przyczyna: plik z `servers.tsv` nie istnieje w katalogu
  `/danaco-nexus/danaco-programs/agents/danaco-mcp`; naprawa: przywrócenie pliku albo
  usunięcie wiersza z `servers.tsv`
- **`Nieobsługiwany serwer: NAZWA`** — przyczyna: wartość `--server` poza `danaco-nexus` i
  `danaco-server`

---

## 11. Weryfikacja i kryteria odbioru

Kryteria odbioru po wdrożeniu (po `danaco-code-cli-admin render` na obu serwerach):

- **Zgodność profili z `servers.tsv`:**
  `/danaco-nexus/danaco-programs/agents/danaco-mcp/deploy/danaco-mcp-deploy --check` · wynik
  oczekiwany: wiersz `Różnic: 0.` i kod wyjścia 0
- **Brak rejestracji zakresu user:** to samo polecenie · wynik oczekiwany: brak wierszy
  `dawna rejestracja zakresu user`
- **Skrypt na koncie próbnym:**
  `bash /danaco-nexus/danaco-programs/agents/danaco-mcp/tests/test_deploy.sh` · wynik
  oczekiwany: kod wyjścia 0
- **Opis katalogu:**
  `/usr/local/sbin/danaco-directory-check --no-report --scope /danaco-nexus/danaco-programs/agents/danaco-mcp`
  · wynik oczekiwany: `spoza wykazu 0`, `wpisy bez pliku 0`, `niezgodne 0`

Stan przed wdrożeniem: `--check` zgłasza `Różnic: 8.` i kończy się kodem 1 (rozdział „Diagnostyka i usuwanie awarii”).

---

## 12. Rejestr zmian

Nie dotyczy: katalog nie jest odrębnym elementem z rejestrem zmian, a historię zmian prowadzi
repozytorium git. Katalog został przeniesiony z repozytorium danaco-config (ostatni stan tam:
`49d47f23`); historia została zachowana przez `git subtree`.

---

## Cel

Katalog zawiera skrypt `danaco-mcp-deploy`, który porównuje serwery MCP z `servers.tsv` z plikami
`launch.json` profili głównych kont Danaco Code CLI i usuwa dawne rejestracje zakresu user.

## Kto korzysta

Administrator uruchamia skrypt przez `sudo` (`--check` bez zmian), a kontrola
`danaco-config-drift-check` uruchamia `--check`. Test `tests/test_deploy.sh` sprawdza skrypt na koncie
próbnym.

## Wykaz

Pełny wykaz stoi w rozdziale „Struktura zawartości”:

- `danaco-mcp-deploy` — skrypt porównania i usunięcia rejestracji zakresu user · tworzy: danaco-official · trwały: tak
- `README.md` — ten opis · tworzy: danaco-official · trwały: tak

## Sprzątanie

Skrypt nie tworzy plików w tym katalogu. Wyniki prób (`--account-config`) trafiają do katalogu próbnego w
`$TMPDIR`, który wywołujący usuwa po próbie. Nowy plik dopisuje się do wykazu w rozdziale „Struktura zawartości”.

---

*Koniec dokumentu. Wdrożenie serwerów MCP — kontrola rejestracji w profilach kont, 2026-11-03.*

---
*Autoryzował: oczekuje na zatwierdzenie Danaco Official.*
*© 2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone — Dariusz Naharnowicz.*
*Warunki korzystania: `/danaco-nexus/danaco-services/LICENSE.md`. Kontakt: support@danaco-group.pl*
