---
name: keepassxc-cli
description: "Wiersz poleceń KeePassXC (keepassxc-cli 2.7.10) do pracy z bazami haseł w formacie KDBX: tworzenie baz, dodawanie, odczyt, edycja i usuwanie wpisów, generator haseł z polityką znaków, grupy, wyszukiwanie, eksport do CSV, XML i HTML, scalanie baz, ocena jakości i statystyki haseł (powtórzone, słabe, krótkie). Sięgaj po keepassxc-cli, gdy zadanie wymaga zarządzania hasłami bez interfejsu graficznego: migracja haseł z arkusza CSV do bazy KDBX, audyt jakości haseł, wygenerowanie silnych haseł według polityki, odczyt pojedynczego sekretu do innego polecenia, baza startowa dla klienta. Słowa zlecenia: baza haseł, KeePass, KDBX, menedżer haseł z linii poleceń, wygeneruj silne hasło, audyt haseł."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program keepassxc-cli (KeePassXC 2.7.10): GPL-2.0-or-later lub GPL-3.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie (alias keepassxc); pozostałe serwery: serwer MCP danaco-bezpieczenstwo, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0069
  program: keepassxc-cli
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "2.7.10"
---

# keepassxc-cli — bazy haseł KDBX bez interfejsu graficznego

## Spis treści

1. Co to jest i kiedy sięgać
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Podpolecenia i najważniejsze opcje
5. Zasady obchodzenia się z sekretami
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Co to jest i kiedy sięgać

Polecenie `keepassxc-cli` w wersji 2.7.10 tworzy i zmienia bazy KDBX (KeePass 2.x).
Klient otworzy taką bazę potem w KeePassXC, KeePass, KeePassDX (Android) albo Strongbox (iOS).
Komunikaty programu są po polsku, a opisy opcji częściowo po angielsku.

### Kiedy użyć `keepassxc-cli`

- użytkownik przekazał bazę haseł KDBX;
- trzeba wygenerować silne hasło albo zestaw haseł według polityki;
- trzeba przenieść hasła z arkusza CSV do bazy KDBX;
- trzeba ocenić jakość haseł w istniejącej bazie (audyt);
- jedno hasło ma zostać odczytane i użyte w innym poleceniu;
- trzeba przygotować bazę startową dla klienta.

### Kiedy nie używać

- Sekrety aplikacji w repozytorium: `sops`.
- Sekrety serwera Nexusa (klucze programów): nie przez bazy KDBX tworzone przez agenta; nigdy nie czytaj `/etc/danaco/klucze`.
- Jednorazowe hasło bez zapisu: wystarczy `keepassxc-cli generate`.
- Synchronizacja bazy między urządzeniami: osobna warstwa plików poza tym programem.
- Cudza baza bez polecenia i jawnie przekazanego hasła: nigdy.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| Sekrety aplikacji w repozytorium | `sops` | szyfruje pliki konfiguracji |
| Szyfrowanie pojedynczego pliku z bazą | `age`, `gpg` | dodatkowa warstwa przy przekazaniu |
| Oczyszczenie CSV przed migracją | `mlr`, `qsv`, `duckdb` | przed konwersją do XML |
| Baza haseł KDBX, generator haseł, audyt | `keepassxc-cli` | ten skill |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/keepassxc-cli` |
| Alias | `keepassxc` |
| Pakiet systemowy | `keepassxc-minimal` 2.7.10+dfsg1 |
| Wersja | 2.7.10 (`keepassxc-cli --version`) |
| Opis w rejestrze | `danaco-id-0069`, dział `bezpieczenstwo` |

Program działa wyłącznie na danaco-nexus.
Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-bezpieczenstwo`.

## 4. Podpolecenia i najważniejsze opcje

| Podpolecenie | Do czego służy |
|---|---|
| `db-create` | tworzy nową bazę KDBX |
| `db-info` | pokazuje informacje i statystyki jakości haseł bazy |
| `db-edit` | zmienia ustawienia bazy |
| `add` | dodaje wpis |
| `edit` | zmienia wpis |
| `show` | pokazuje wpis; `-s` ujawnia chronione atrybuty, `-a` wybiera atrybut, `-t` pokazuje kod TOTP |
| `ls` | wypisuje wpisy i grupy; `-R` rekurencyjnie |
| `search` | wyszukuje wpisy |
| `mkdir`, `mv`, `rm`, `rmdir` | zarządzanie grupami i wpisami |
| `generate` | generuje hasło według polityki znaków |
| `diceware` | generuje hasło ze słów |
| `estimate` | szacuje entropię hasła |
| `analyze` | porównuje hasła z listą skrótów HIBP (`-H plik`) |
| `import` | importuje XML KeePass 2 |
| `export` | eksportuje do xml, csv albo html |
| `merge` | scala dwie bazy |
| `attachment-*` | zarządzanie załącznikami wpisów |
| `clip` | kopiuje do schowka; na serwerze bez schowka nie działa |

### Opcje używane w tej paczce

| Opcja | Znaczenie |
|---|---|
| `-q` | tryb cichy: bez monitu o hasło |
| `-p` | polecenie pyta o hasło wpisu lub bazy (z stdin) |
| `-t 1000` | cel czasu wyprowadzenia klucza w milisekundach przy tworzeniu i imporcie |
| `-g` | wygeneruj hasło wpisu |
| `-L N` | długość generowanego hasła |
| `-l -U -n -s` | małe litery, wielkie litery, cyfry, znaki specjalne |
| `--every-group` | hasło zawiera znak z każdej wybranej grupy |
| `--exclude-similar` | bez znaków łatwych do pomylenia (`0/O`, `1/l/I`) |
| `-u LOGIN`, `--url ADRES` | login i adres wpisu |
| `-s`, `-a ATRYBUT` | w `show`: ujawnij chronione i wybierz atrybut |
| `-d`, `-s` | w `merge`: podgląd oraz to samo hasło obu baz |
| `-f csv` | w `export`: format wyjścia |

### Wzorce wywołań

Wszystkie wzorce zakładają plik `glowne` z hasłem głównym (jeden wiersz) i `glowne2` (dwa wiersze).

Tworzenie bazy z celem czasu wyprowadzenia klucza około sekundy:

```
keepassxc-cli db-create -p -q -t 1000 klient.kdbx < glowne2
```

Utworzenie grupy:

```
keepassxc-cli mkdir -q klient.kdbx "Serwery" < glowne
```

Wpis z wygenerowanym hasłem:

```
keepassxc-cli add -q -g -L 20 -l -U -n -s --every-group -u admin --url https://www.example.com klient.kdbx "Serwery/Serwer WWW" < glowne
```

Wpis z hasłem podanym ręcznie (pierwszy wiersz odblokowuje bazę, drugi to hasło wpisu):

```
printf '%s\n%s\n' "$(< glowne)" "$(< haslo_wpisu)" | keepassxc-cli add -q -p -u jan klient.kdbx "Skrzynka"
```

Przeniesienie wpisu do grupy (trzeci argument to sama grupa):

```
keepassxc-cli mv klient.kdbx "Skrzynka" "Serwery" < glowne
```

Lista wpisów i grup:

```
keepassxc-cli ls -R -q klient.kdbx < glowne
```

Wyszukiwanie:

```
keepassxc-cli search klient.kdbx "serwer" < glowne
```

Pokazanie wpisu bez ujawniania hasła (pole `Password` ma wartość `PROTECTED`):

```
keepassxc-cli show klient.kdbx "Serwery/Serwer WWW" < glowne
```

Ujawnienie wybranego atrybutu:

```
keepassxc-cli show -q -s -a Password klient.kdbx "Serwery/Serwer WWW" < glowne
```

Statystyki i KDF bazy:

```
keepassxc-cli db-info -q klient.kdbx < glowne
```

Usunięcie wpisu (przenosi go do grupy „Kosz” bazy):

```
keepassxc-cli rm klient.kdbx "Serwery/Serwer WWW" < glowne
```

## 5. Zasady obchodzenia się z sekretami

Szczegóły i uzasadnienie: `references/sekrety-kdf-i-sila-hasel.md`.
Obowiązkowe skróty:

- hasło główne tylko z pliku 0600 przez przekierowanie (`< glowne`), nigdy jako argument;
- `db-create` i `import` pytają dwa razy, więc plik z hasłem ma dwa wiersze;
- sekret czytaj przez `$(< plik)`, a nie przez `cat`;
- odczytanych haseł nie wypisuj na ekran ani w odpowiedzi;
- `export -f csv` i `show -s` ujawniają hasła jawnym tekstem, więc tylko na wyraźne polecenie i do pliku 0600;
- `rm` przenosi do kosza `/danaco-nexus/danaco-trash`, więc jawny plik z hasłami poleży tam do opróżnienia;
- bazę i hasło główne przekazuj różnymi kanałami.

Przygotowanie plików z hasłem głównym:

```
umask 077
printf '%s\n' "$HASLO" > glowne
printf '%s\n%s\n' "$HASLO" "$HASLO" > glowne2
```

## 6. Przepisy

Przepisy tworzą własne pliki w bieżącym katalogu.
Hasła w przepisach są wyłącznie próbne i nie służą do niczego poza testem.

### 6.1. Wersja

```bash przepis
keepassxc-cli --version
# oczekiwane: 2.7.10
```

### 6.2. Nowa baza, grupa i wpis z wygenerowanym hasłem

```bash przepis
umask 077
printf '%s\n' 'TestoweHaslo123!' > glowne
printf '%s\n%s\n' 'TestoweHaslo123!' 'TestoweHaslo123!' > glowne2
keepassxc-cli db-create -p -q -t 1000 klient.kdbx < glowne2
keepassxc-cli mkdir -q klient.kdbx "Serwery" < glowne
keepassxc-cli add -q -g -L 20 -l -U -n -s --every-group -u admin --url https://www.example.com klient.kdbx "Serwery/Serwer WWW" < glowne
keepassxc-cli ls -R -q klient.kdbx < glowne
# oczekiwane: Serwer WWW
```

Hasło wpisu jest wygenerowane i nie pojawia się na ekranie.
Opcja `-t 1000` ustawia cel czasu wyprowadzenia klucza na około sekundę.

### 6.3. Wpis z hasłem podanym ręcznie i kontrola zgodności bez wyświetlania hasła

```bash przepis
umask 077
printf '%s\n' 'TestoweHaslo123!' > glowne
printf '%s\n%s\n' 'TestoweHaslo123!' 'TestoweHaslo123!' > glowne2
printf '%s\n' 'SekretneHaslo1' > haslo_wpisu
keepassxc-cli db-create -p -q -t 1000 klient.kdbx < glowne2
printf '%s\n%s\n' "$(< glowne)" "$(< haslo_wpisu)" | keepassxc-cli add -q -p -u jan klient.kdbx "Skrzynka"
keepassxc-cli show -q -a UserName klient.kdbx "Skrzynka" < glowne
[ "$(keepassxc-cli show -q -s -a Password klient.kdbx "Skrzynka" < glowne)" = "$(< haslo_wpisu)" ] && echo hasla-zgodne
# oczekiwane: jan
# oczekiwane: hasla-zgodne
```

Przy `add -p` pierwszy wiersz stdin odblokowuje bazę, a drugi to hasło wpisu.

### 6.4. Generator hasła z polityką

```bash przepis
keepassxc-cli generate -L 24 -U -l -n -s --exclude-similar | awk '{print "dlugosc=" length($0)}'
# oczekiwane: dlugosc=24
```

### 6.5. Szacowanie entropii

```bash przepis
printf '%s\n' 'Haslo123!' | keepassxc-cli estimate
# oczekiwane: Długość 9
```

Wynik `estimate` jest górną granicą dla haseł wymyślonych przez ludzi (opis w `references/sekrety-kdf-i-sila-hasel.md`).

### 6.6. Migracja z CSV przez import XML

```bash przepis
umask 077
printf '%s\n' 'TestoweHaslo123!' > glowne
printf '%s\n%s\n' 'TestoweHaslo123!' 'TestoweHaslo123!' > glowne2
cat > dane.csv <<'EOF'
grupa,tytul,login,haslo,url,notatki
Serwery,Serwer WWW,admin,Pierwsze-Haslo-1,https://www.example.com,główny serwer
Serwery,Serwer plików,operator,Drugie-Haslo-2,https://pliki.example.com,
Poczta,Skrzynka,jan,Trzecie-Haslo-3,https://poczta.example.com,konto "firmowe"
EOF
keepassxc-cli import -p -q -t 1000 <(python3 "$SKILL_DIR/scripts/csv2xml.py" dane.csv /dev/stdout) klient.kdbx < glowne2
keepassxc-cli db-info -q klient.kdbx < glowne | awk '/wpisów/'
# oczekiwane: Liczba wpisów: 3
```

Liczba wpisów po imporcie ma równać się liczbie wierszy CSV.

### 6.7. Sprawdzenie haseł względem listy HIBP

```bash przepis-bez-uruchomienia
# powód: wymaga lokalnego pliku skrótów HIBP, którego na serwerze nie ma
keepassxc-cli analyze -H skroty-hibp.txt klient.kdbx < glowne
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Działanie |
|---|---|---|
| „Hasła nie są zgodne” przy `db-create` lub `import` | hasło podane raz | dwa wiersze w pliku z hasłem (`glowne2`) |
| baza otwiera się w 0,05 s | domyślny KDF 1 mln rund | `-t 1000` przy tworzeniu i imporcie |
| pętla `add` trwa minutami | każde polecenie otwiera bazę od nowa | import XML zamiast pętli |
| duplikaty po `merge` | różne UUID wpisów | scalaj tylko bazy spokrewnione, najpierw `-d` |
| `analyze` kończy się błędem | brak pliku HIBP (`-H`) | użyj `db-info` |
| `--no-password` w `add` „nie działa” | to opcja zabezpieczenia bazy | wpis bez hasła to wpis bez `-p` i `-g` |
| `mv` „nie można odnaleźć grupy” | cel zawiera nazwę wpisu | trzeci argument to sama grupa |
| `cat` na pliku z hasłem jest blokowany | straż sekretów powłoki | czytaj przez `$(< plik)` lub `< plik` |
| `clip` nie działa | brak schowka na serwerze | wynik kieruj do pliku 0600 |

## 8. Weryfikacja wyniku

- `file klient.kdbx` pokazuje `Keepass password database 2.x KDBX`.
- `db-info` pokazuje liczbę wpisów, grup oraz KDF z liczbą rund.
- `ls -R` pokazuje strukturę grup zgodną z ustaleniami.
- Po migracji liczba wpisów równa się liczbie wierszy CSV, a losowe wpisy są zgodne polami.
- Po utworzeniu bazy KDF ma około 64 mln rund (czas otwarcia około 0,8 s).
- Przy przekazaniu klientowi: plik `.kdbx` jednym kanałem, hasło główne drugim.
- Opcjonalnie dodatkowe szyfrowanie pliku (`gpg --symmetric` albo `age`).

## 9. Licencja programu

KeePassXC jest udostępniany na licencji GNU General Public License w wersji 2 lub 3 (GPL-2.0-or-later i GPL-3.0-or-later).
Pakiet systemowy: `keepassxc-minimal` 2.7.10+dfsg1.

Co z tego wynika:

- licencja copyleft dotyczy rozpowszechniania zmodyfikowanych binarek programu;
- nie dotyczy zwykłego korzystania z gotowego programu ani baz danych, które tworzy;
- bazy są własnością użytkownika, a format KDBX jest otwarty;
- nie rozprowadzaj zmodyfikowanej binarki `keepassxc-cli` bez zachowania warunków GPL.

## 10. Procedury krok po kroku

### 10.1. Baza startowa dla klienta

1. Przygotuj pliki `glowne` i `glowne2` z uprawnieniami 0600.
2. Utwórz bazę: `keepassxc-cli db-create -p -q -t 1000 klient.kdbx < glowne2`.
3. Utwórz grupy poleceniem `mkdir`.
4. Dodaj wpisy z wygenerowanymi hasłami (`add -g …`).
5. Sprawdź strukturę (`ls -R`) i statystyki (`db-info`).
6. Przekaż bazę i hasło główne różnymi kanałami.

### 10.2. Migracja haseł z arkusza CSV

1. Oczyść CSV i potwierdź kodowanie UTF-8 oraz kolumny `grupa,tytul,login,haslo,url,notatki`.
2. Utwórz pliki z hasłem głównym.
3. Wykonaj import bez pliku pośredniego (opis w `references/migracja-audyt-i-scalanie.md`).
4. Porównaj liczbę wpisów z liczbą wierszy CSV.
5. Porównaj kilka wpisów polami, bez wyświetlania haseł.
6. Zadbaj o usunięcie CSV z hasłami (kosz opróżnia się po dobie).

### 10.3. Audyt jakości haseł

1. Uruchom `keepassxc-cli db-info -q baza.kdbx < glowne`.
2. Odczytaj powtarzalne, krótkie i słabe hasła oraz KDF.
3. Zestaw raport: liczby, lista wpisów do zmiany (tytuły, nie hasła), zalecenie KDF.
4. Sprawdzenie wycieków (`analyze`) tylko z plikiem HIBP dostarczonym przez właściciela.

### 10.4. Zestaw silnych haseł według polityki

1. Dla systemów: `generate -L 20 -l -U -n -s --every-group`.
2. Dla haseł dyktowanych: `--exclude-similar` albo diceware.
3. Dla hasła głównego bazy: diceware, co najmniej 6 słów.
4. Wyniki kieruj do pliku 0600, nie na ekran.

### 10.5. Sekret do innego polecenia

1. Odczytaj hasło w podstawieniu: `$(keepassxc-cli show -q -s -a Password baza.kdbx "Wpis" < glowne)`.
2. Użyj go wprost w poleceniu, na przykład w `curl -u`.
3. Nie zapisuj go w historii ani w pliku jawnym.

### 10.6. Scalanie dwóch baz

1. Upewnij się, że bazy są spokrewnione (kopia tej samej bazy).
2. Uruchom podgląd: `keepassxc-cli merge -s -d baza.kdbx kopia.kdbx < glowne`.
3. Dopiero po ocenie podglądu scal bez `-d`.
4. Bazy z różnych źródeł łącz ręcznie przez eksport XML, deduplikację i import.

### 10.7. Szukanie i odczyt wpisu

1. Wyszukaj wpis: `keepassxc-cli search baza.kdbx "fraza" < glowne`.
2. Pokaż go bez ujawniania hasła: `keepassxc-cli show baza.kdbx "Grupa/Wpis" < glowne`.
3. Gdy potrzebny jest sam login: `keepassxc-cli show -q -a UserName baza.kdbx "Grupa/Wpis" < glowne`.
4. Gdy potrzebne hasło, użyj go tylko w podstawieniu `$(…)` (procedura 10.5).
5. Kod TOTP, jeśli wpis go ma: `keepassxc-cli show -t baza.kdbx "Grupa/Wpis" < glowne`.

### 10.8. Porządkowanie bazy

1. Grupy zakładaj poleceniem `mkdir`, a usuwaj `rmdir`.
2. Wpis przenoś poleceniem `mv`, podając jako cel samą grupę.
3. Wpis usuwaj poleceniem `rm`; trafia do grupy „Kosz” bazy.
4. Trwałe usunięcie to drugi `rm` na `Kosz/<nazwa>`.
5. Po zmianach uruchom `ls -R` i `db-info`.

### 10.9. Eksport bazy

1. Uzyskaj wyraźne polecenie właściciela: eksport ujawnia hasła jawnym tekstem.
2. Przygotuj plik wyjściowy z prawami 0600 (`umask 077`).
3. Uruchom `keepassxc-cli export -f csv baza.kdbx < glowne > eksport.csv`.
4. Po użyciu usuń plik poleceniem `rm` i pamiętaj, że kosz opróżnia się po dobie.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| KDBX | format bazy haseł KeePass 2.x |
| KDF | funkcja wyprowadzania klucza z hasła głównego |
| hasło główne | hasło odblokowujące bazę |
| wpis, grupa | element bazy i jej katalog |
| diceware | hasło ze słów losowanych z listy |
| entropia | miara losowości hasła w bitach |
| HIBP | lista skrótów haseł ze znanych wycieków |
| UUID | identyfikator wpisu używany przy scalaniu |
| TOTP | jednorazowy kod czasowy zapisany we wpisie |

## 12. Najczęstsze pytania

**Czy można podać hasło główne jako argument?**
Nie. Argumenty widać w `ps`. Podawaj hasło z pliku 0600 przez przekierowanie.

**Dlaczego baza otwiera się tak szybko?**
Domyślny KDF to 1 mln rund (0,05 s). Przy tworzeniu użyj `-t 1000`.

**Czy CLI obsługuje Argon2?**
Nie przełącza na Argon2. Zmiana następuje w KeePassXC po stronie klienta.

**Czy `estimate` jest wiarygodne dla haseł polskich?**
Nie. Ocenia je za wysoko, bo polskie słowa są dla niego losowe.

**Jak masowo dodać wpisy?**
Importem XML. Pętla `add` otwiera bazę przy każdym poleceniu.

**Co robi `rm` na wpisie?**
Przenosi go do grupy „Kosz” bazy; drugi `rm` na `Kosz/<nazwa>` usuwa trwale.

**Czy mogę sprawdzić wycieki?**
Tylko poleceniem `analyze` z plikiem HIBP dostarczonym przez właściciela.

**Jak podać hasło wpisu, gdy dodaję go ręcznie?**
Przez `add -p`: pierwszy wiersz stdin odblokowuje bazę, drugi to hasło wpisu.

**Dlaczego `show` pokazuje `PROTECTED`?**
Hasło jest atrybutem chronionym. Ujawnia je dopiero `-s`.

**Co oznacza „Hasła nie są zgodne”?**
Polecenie pytało o hasło dwa razy, a podano je raz. Użyj pliku z dwoma wierszami.

**Czy mogę wpisać hasło główne w poleceniu?**
Nie. Argumenty są widoczne w `ps`.

**Czy format KDBX jest otwarty?**
Tak. Bazy tworzone przez program są własnością użytkownika.

**Jak sprawdzić, czy plik jest bazą KDBX?**
`file baza.kdbx` powinno pokazać `Keepass password database 2.x KDBX`.

## 13. Lista kontrolna przed oddaniem

- [ ] Hasło główne podawane z pliku 0600, nie w argumentach.
- [ ] Baza utworzona z `-t 1000`.
- [ ] Hasła nie trafiły na ekran ani do odpowiedzi.
- [ ] `file` i `db-info` potwierdzają poprawną bazę.
- [ ] Po migracji liczba wpisów zgadza się z CSV.
- [ ] Jawne pliki z hasłami zgłoszone do usunięcia.
- [ ] Baza i hasło główne przekazane różnymi kanałami.
- [ ] Pliki próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/sekrety-kdf-i-sila-hasel.md](references/sekrety-kdf-i-sila-hasel.md) | gdy tworzysz bazę dla klienta, dobierasz politykę haseł, czytasz wynik `estimate` albo ustalasz sposób przekazania hasła |
| [references/migracja-audyt-i-scalanie.md](references/migracja-audyt-i-scalanie.md) | gdy migrujesz hasła z CSV, robisz audyt bazy, scalasz bazy albo wstrzykujesz sekret do innego polecenia |
| [scripts/csv2xml.py](scripts/csv2xml.py) | gdy trzeba zamienić CSV z hasłami na XML KeePass 2 dla `import` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `keepassxc-cli` · danaco-id-0069 · plik `SKILL.md`
