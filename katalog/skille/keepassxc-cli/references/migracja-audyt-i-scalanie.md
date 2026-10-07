---
skill: keepassxc-cli
danaco-id: danaco-id-0069
program: keepassxc-cli
plik: references/migracja-audyt-i-scalanie.md
temat: "Migracja haseł z CSV przez import XML, audyt bazy db-info i analyze, scalanie baz merge, sekret wstrzykiwany do innego polecenia"
---

# Migracja, audyt, scalanie i wstrzykiwanie sekretu

**Kiedy czytać ten plik.** Sięgnij po niego, gdy klient przekazał hasła w arkuszu CSV, gdy trzeba ocenić jakość haseł w istniejącej bazie, połączyć dwie bazy albo użyć jednego sekretu w innym poleceniu bez wypisywania go. Wyniki pochodzą z prób z 01.10.2026.

## Migracja z arkusza CSV: import XML w jednym kroku

Polecenie `keepassxc-cli import` przyjmuje wyłącznie XML KeePass 2. Konwerter `scripts/csv2xml.py` zamienia CSV na taki XML. Wymagane kolumny: `grupa,tytul,login,haslo,url,notatki`, plik w UTF-8.

Import bez pliku pośredniego, przez podstawienie procesu:

```
P="$SKILL_DIR/scripts/csv2xml.py"
keepassxc-cli import -p -q -t 1000 <(python3 "$P" dane.csv /dev/stdout) klient.kdbx < glowne2
keepassxc-cli db-info -q klient.kdbx < glowne
```

Wynik próby (5 wierszy, polskie znaki, cudzysłowy w notatkach):

- czas 2,05 s;
- `Liczba grup: 4` (korzeń i 3 grupy z CSV);
- `Liczba wpisów: 5`;
- `Powtarzalne hasła: 1`;
- `Liczba słabych haseł: 5`;
- `show -a UserName -a Notes` zwraca `właściciel` i `hasło z „cudzysłowem”` bez strat.

Kontrola po migracji:

1. Liczba wpisów równa się liczbie wierszy CSV.
2. Losowe 2–3 wpisy porównaj polami, bez wyświetlania haseł:
   `[ "$(keepassxc-cli show -q -s -a Password klient.kdbx "Grupa/Wpis" < glowne)" = "$(oczekiwane)" ] && echo zgodne`.
3. Plik CSV klienta usuń zgodnie z zasadami dla sekretów (kosz opróżnia się po dobie).

CSV przed konwersją oczyść narzędziami do danych (`mlr`, `qsv`, `duckdb`) i potwierdź polskie kodowanie.

## Audyt bazy klienta

```
keepassxc-cli db-info -q baza.kdbx < glowne
```

Raport zawiera:

| Pole | Znaczenie |
|---|---|
| liczba wpisów i grup | rozmiar bazy |
| `Powtarzalne hasła` | ile wpisów dzieli to samo hasło |
| `Maksymalne ponowne użycie hasła` | największa liczba wpisów z jednym hasłem |
| `Liczba krótkich haseł` | hasła poniżej progu długości |
| `Liczba słabych haseł` | hasła ocenione jako słabe |
| `Średnia długość hasła` | średnia z całej bazy |
| KDF z liczbą rund | siła wyprowadzenia klucza |

W próbie z migracji słabe były wszystkie 5 haseł, także `zazolcgeslajazn`, które `estimate` wyceniło na 67 bit. Powód: `db-info` używa ostrzejszego progu niż sama entropia.

Raport dla klienta składa się z trzech części:

1. liczby z `db-info`;
2. lista wpisów do zmiany (tytuły, nie hasła);
3. zalecenie KDF (`-t 1000`, patrz `references/sekrety-kdf-i-sila-hasel.md`).

### Polecenie `analyze`

`analyze` wymaga lokalnego pliku skrótów HIBP (`-H plik`). Bez niego kończy się błędem. Na tym serwerze takiego pliku nie ma, więc wycieki sprawdza się tylko na wyraźne polecenie i z plikiem dostarczonym przez właściciela.

## Scalanie baz tylko spokrewnionych

```
keepassxc-cli merge -s -d baza.kdbx kopia.kdbx < glowne
```

Opcje: `-s` oznacza to samo hasło w obu bazach, `-d` to podgląd bez zapisu.

Jak działa scalanie:

- wpisy są dopasowywane po UUID, a przy różnicach wygrywa nowsza wersja;
- kopia tej samej bazy ze zmienionym wpisem i jednym nowym dała `Synchronizacja z nowszego źródła Serwer WWW` oraz `Tworzenie brakującego Nowy wpis`;
- dwie bazy zaimportowane osobno z tego samego CSV mają różne UUID, więc dla każdego wpisu pojawia się `Tworzenie brakującego …`, czyli duplikaty.

Zasady:

1. Zawsze najpierw uruchom z `-d`.
2. Bazy z różnych źródeł łącz ręcznie: eksport XML, deduplikacja po tytule i loginie, import.
3. Nie używaj `merge` do baz niespokrewnionych.

## Sekret w innym poleceniu

```
curl -u "admin:$(keepassxc-cli show -q -s -a Password klient.kdbx 'Serwery/Serwer WWW' < glowne)" https://adres
```

Hasło trafia wprost do polecenia i nie pojawia się na ekranie.

Dodatkowe fakty:

- `show -t` wypisuje bieżący kod TOTP.
- `rm` wpisu przenosi go do grupy „Kosz” bazy.
- Drugi `rm` na `Kosz/<nazwa>` usuwa wpis trwale.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `keepassxc-cli` · danaco-id-0069 · plik `references/migracja-audyt-i-scalanie.md`
