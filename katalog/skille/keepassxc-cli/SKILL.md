---
name: keepassxc-cli
description: "Wiersz poleceń KeePassXC (`keepassxc-cli`, KeePassXC 2.7.10) do pracy z bazami haseł w formacie KDBX: tworzenie baz, dodawanie/odczyt/edycja/usuwanie wpisów, generator haseł z polityką znaków, grupy, wyszukiwanie, eksport do CSV/XML/HTML, scalanie baz, ocena jakości i statystyki haseł (powtórzone, słabe, krótkie). Użyj tego skilla, gdy zadanie klienta wymaga zarządzania hasłami bez interfejsu graficznego: migracja haseł z arkusza CSV do bazy KDBX, audyt jakości haseł w istniejącej bazie, wygenerowanie zestawu silnych haseł według polityki, automatyczne odczytanie pojedynczego sekretu do wstrzyknięcia w innym poleceniu, przygotowanie bazy startowej dla klienta. Sięgaj po ten skill przy słowach „baza haseł\", „KeePass\", „KDBX\", „menedżer haseł z linii poleceń\", „wygeneruj silne hasło\", „audyt haseł\"."
license: >
  KeePassXC — GNU General Public License w wersji 2 lub (do wyboru) 3 (GPL-2.0-or-later /
  GPL-3.0-or-later) — pakiet systemowy `keepassxc-minimal` 2.7.10+dfsg1. To licencja copyleft: dotyczy
  dystrybucji zmodyfikowanych binarek programu, NIE dotyczy zwykłego korzystania z gotowego programu
  ani baz danych, które on tworzy (te są własnością użytkownika, format KDBX jest otwarty). Nie
  rozprowadzaj zmodyfikowanej binarki `keepassxc-cli` bez zachowania warunków GPL.
---

# keepassxc-cli — bazy haseł KDBX bez interfejsu graficznego

## 1. Co to jest i kiedy sięgać

`keepassxc-cli` 2.7.10 tworzy i zmienia bazy KDBX (KeePass 2.x), które klient otworzy potem w
KeePassXC, KeePass, KeePassDX (Android) czy Strongbox (iOS). Podpolecenia: `db-create`, `db-info`,
`db-edit`, `add`, `edit`, `show`, `ls`, `search`, `mkdir`, `mv`, `rm`, `rmdir`, `generate`,
`diceware`, `estimate`, `analyze`, `import` (XML), `export` (xml/csv/html), `merge`,
`attachment-*`, `clip`. Komunikaty po polsku, opisy opcji częściowo po angielsku.

**Kiedy nie:** sekrety serwera Nexusa (klucze programów) → nie przez KDBX tworzone przez agenta,
nigdy nie czytaj `/etc/danaco/klucze`; jednorazowe hasło bez zapisu → `keepassxc-cli generate`;
synchronizacja między urządzeniami → warstwa plików (Syncthing, Nextcloud) poza tym programem;
cudza baza bez polecenia i jawnie przekazanego hasła — nigdy.

## 2. Zasady obchodzenia się z sekretami (obowiązkowe)

- Hasło główne zawsze z **pliku 0600 przez przekierowanie** (`< glowne`), nie jako argument
  (argumenty widać w `ps`). `db-create`/`import` pytają dwa razy — plik z hasłem w dwóch wierszach.
  ```bash
  umask 077
  python3 -c "import secrets;print(secrets.token_urlsafe(16))" > glowne   # albo hasło od klienta
  printf '%s\n%s\n' "$(< glowne)" "$(< glowne)" > glowne2
  ```
  Sekret czytaj przez `$(< plik)` / `< plik`; `cat plik_z_haslem` blokuje straż sekretów powłoki.
- Odczytane hasła nigdy na ekran ani do odpowiedzi; `show -s -a Password` tylko w podstawieniu
  `$(…)` do kolejnego polecenia. `export -f csv` i `show -s` ujawniają hasła jawnym tekstem —
  tylko na wyraźne polecenie, wynik w pliku 0600.
- Jawne pliki z hasłami (CSV klienta, eksport) twórz jak najrzadziej: konwersję rób w potoku
  (przepis B). Pamiętaj, że `rm` na tym serwerze **przenosi do kosza** `/danaco/kosz` (opróżniany
  po dobie) — jawny plik z hasłami poleży tam; zgłoś właścicielowi, jeśli trzeba go usunąć od razu.
- Baza dla klienta + hasło główne przekazywane **różnymi kanałami**.

## 3. Wiedza: co czyni bazę i hasła mocnymi

### Wyprowadzenie klucza (KDF) — zmierzone 01.10.2026
| Tworzenie | KDF w `db-info` | Czas otwarcia |
|---|---|---|
| `db-create -p` (domyślnie) | AES, **1 000 000** rund | **0,05 s** |
| `db-create -p -t 1000` | AES, 63 829 788 rund | 0,79 s |
| `import -p -t 1000` | AES, 81 081 080 rund | ~0,8 s |
Czas otwarcia = koszt każdej próby zgadnięcia hasła głównego. Domyślne 0,05 s jest ~16× słabsze
niż cel ~1 s, który ustawia graficzny KeePassXC. **Zawsze `-t 1000`** (cel w ms) dla baz
oddawanych klientowi. CLI nie przełącza na Argon2 — jeśli klient chce Argon2id, zmieni to w
KeePassXC (Baza danych → Ustawienia → Bezpieczeństwo); w CLI zostaje AES-KDF z dużą liczbą rund.
Koszt: każde polecenie na takiej bazie otwiera ją od nowa (~0,8 s) — pętla 100 × `add` to ponad
minuta; masowe wpisy rób importem XML (przepis B).

### Siła haseł — jak czytać `estimate`
`estimate -a` używa zxcvbn (słowniki angielskie). Zmierzone:
| Hasło | Długość | Entropia wg `estimate` | Ocena realna |
|---|---|---|---|
| `Haslo123!` | 9 | 27,8 bit | słabe — wzorzec słowo+cyfry+znak |
| `Wiosna2026` | 10 | 29,0 bit | słabe — pora roku + rok |
| `Tr0ub4dor&3` | 11 | 46,7 bit | słabe — podmiany liter znane łamaczom |
| `zazolcgeslajazn` | 15 | **67,6 bit** | **zawyżone** — polskie słowa są dla zxcvbn „losowe” |
| `generate -L 16 -l -U -n -s --every-group` | 16 | 105,1 bit | mocne |
| `diceware -W 4` | ~33 | 91,8 bit | **zawyżone** — faktycznie 4 × 12,9 = 51,7 bit |
| `diceware -W 6` | ~40 | 123,0 bit | faktycznie 6 × 12,9 = 77,5 bit — mocne |
Wnioski: dla haseł **wygenerowanych** licz entropię teoretycznie: długość × log2(alfabet)
(16 znaków z ~90 symboli ≈ 104 bit; diceware: słowa × 12,9 bit dla listy EFF 7776 słów);
`estimate` traktuj jako górną granicę i sygnał ostrzegawczy dla haseł **wymyślonych przez ludzi**
(polskie hasła ocenia za wysoko).

Polityka, którą proponuj klientowi:
- hasła do systemów (nikt ich nie przepisuje): `generate -L 20 -l -U -n -s --every-group` (≥ 120 bit);
- hasła przepisywane ręcznie / dyktowane: `--exclude-similar` (bez `0/O`, `1/l/I`) albo diceware;
- hasło główne bazy: diceware **≥ 6 słów** (≥ 77 bit) — da się zapamiętać, trudno złamać;
- każde konto osobne hasło (audyt: „Powtarzalne hasła: 0”).

## 4. Przepisy

### A. Nowa baza dla klienta
```bash
keepassxc-cli db-create -p -q -t 1000 klient.kdbx < glowne2
keepassxc-cli mkdir -q klient.kdbx "Serwery" < glowne
keepassxc-cli add -q -g -L 20 -l -U -n -s --every-group -u admin --url https://www.example.com \
  klient.kdbx "Serwery/Serwer WWW" < glowne            # hasło wygenerowane, nie pojawia się na ekranie
printf '%s\n%s\n' "$(< glowne)" "$(< haslo_od_klienta)" | keepassxc-cli add -q -p -u jan klient.kdbx "Poczta/Skrzynka" 
keepassxc-cli ls -R -q klient.kdbx < glowne
```
Przy `add -p` pierwszy wiersz stdin odblokowuje bazę, drugi to hasło wpisu. `mv BAZA WPIS GRUPA`
— trzeci argument to sama grupa (`"Serwery/Serwer WWW"` jako cel → „Nie można odnaleźć grupy”).

### B. Migracja z arkusza CSV — import XML w jednym kroku (sprawdzone 01.10.2026)
`keepassxc-cli import` przyjmuje tylko XML KeePass 2. Konwerter `references/csv2xml.py` (kolumny
`grupa,tytul,login,haslo,url,notatki`) i import bez pliku pośredniego (podstawienie procesu):
```bash
P=/danaco/programy/katalog/skille/keepassxc-cli/references/csv2xml.py
keepassxc-cli import -p -q -t 1000 <(python3 $P dane.csv /dev/stdout) klient.kdbx < glowne2
keepassxc-cli db-info -q klient.kdbx < glowne | /usr/bin/grep -E 'wpisów|grup|Powtarzalne|słabych'
```
Wynik próby (5 wierszy, polskie znaki, „cudzysłowy” w notatkach): 2,05 s, `Liczba grup: 4`
(korzeń + 3), `Liczba wpisów: 5`, `Powtarzalne hasła: 1`, `Liczba słabych haseł: 5`; `show -a
UserName -a Notes` zwraca `właściciel` i `hasło z „cudzysłowem”` bez strat. Kontrola: liczba wpisów =
liczba wierszy CSV; losowe 2–3 wpisy porównane polami (bez wyświetlania haseł:
`[ "$(keepassxc-cli show -q -s -a Password …)" = "$(oczekiwane)" ] && echo zgodne`).

### C. Audyt bazy klienta
```bash
keepassxc-cli db-info -q baza.kdbx < glowne
```
Raport: liczba wpisów/grup, `Powtarzalne hasła`, `Maksymalne ponowne użycie hasła`, `Liczba krótkich
haseł`, `Liczba słabych haseł`, `Średnia długość hasła`, KDF z liczbą rund. W próbie z sekcji 4B
słabe były **wszystkie 5** — także `zazolcgeslajazn`, które `estimate` wyceniło na 67 bit
(`db-info` używa ostrzejszego progu niż sama entropia). Raport dla klienta: liczby + lista wpisów do
zmiany (tytuły, nie hasła) + zalecenie KDF (`-t 1000`, sekcja 3). `analyze` wymaga lokalnego pliku
skrótów HIBP (`-H plik`); bez niego kończy się błędem — na tym serwerze takiego pliku nie ma, więc
wycieki sprawdza się tylko na wyraźne polecenie i z plikiem dostarczonym przez właściciela.

### D. Scalanie baz — tylko spokrewnionych
```bash
keepassxc-cli merge -s -d baza.kdbx kopia.kdbx < glowne     # -s: to samo hasło; -d: podgląd
```
Scalanie dopasowuje wpisy po **UUID** i bierze nowszą wersję. Sprawdzone: kopia tej samej bazy ze
zmienionym wpisem i jednym nowym → `Synchronizacja z nowszego źródła Serwer WWW`, `Tworzenie
brakującego Nowy wpis`. Dwie bazy zaimportowane osobno z tego samego CSV (różne UUID) →
`Tworzenie brakującego …` dla **każdego** wpisu = duplikaty. Bazy z różnych źródeł łącz ręcznie
(eksport XML, deduplikacja po tytule+loginie, import), nie `merge`. Zawsze najpierw `-d`.

### E. Sekret do innego polecenia
```bash
curl -u "admin:$(keepassxc-cli show -q -s -a Password klient.kdbx 'Serwery/Serwer WWW' < glowne)" https://…
```
TOTP: `show -t` wypisuje bieżący kod. `rm` wpisu przenosi go do grupy „Kosz” bazy (drugi `rm` na
`Kosz/<nazwa>` usuwa trwale).

## 5. Pułapki

| Objaw | Przyczyna | Działanie |
|---|---|---|
| „Hasła nie są zgodne” przy `db-create`/`import` | hasło podane raz | dwa wiersze (`glowne2`) |
| baza otwiera się w 0,05 s | domyślny KDF 1 mln rund | `-t 1000` przy tworzeniu/imporcie |
| pętla `add` trwa minutami | każde polecenie otwiera bazę z KDF | import XML |
| duplikaty po `merge` | różne UUID | sekcja 4D |
| `analyze` → brak pliku HIBP | tryb wymaga `-H` | `db-info` |
| `--no-password` w `add` „nie działa” | to opcja zabezpieczenia **bazy** | wpis bez hasła = bez `-p`/`-g` |
| `mv` „nie można odnaleźć grupy” | cel z nazwą wpisu | sam cel-grupa |

## 6. Weryfikacja i łączenie

- `file klient.kdbx` → `Keepass password database 2.x KDBX`; `db-info` (liczby, KDF); `ls -R`
  (struktura grup zgodna z ustaleniami).
- CSV od klienta oczyść przed konwersją (`mlr`, `qsv`, `duckdb`); kodowanie polskie potwierdź
  skryptem ze skilla `dane-narzedzia-python` (przepis A).
- Przekazanie: plik `.kdbx` jednym kanałem, hasło główne innym; opcjonalnie dodatkowe szyfrowanie
  pliku (`gpg --symmetric`, `age`).

## 7. Licencja

KeePassXC — GPL-2.0-or-later / GPL-3.0-or-later; dotyczy rozpowszechniania zmienionego programu,
nie tworzonych baz. KDBX to format otwarty.
