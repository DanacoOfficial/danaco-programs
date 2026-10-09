---
name: hostname
description: "hostname 3.25 pokazuje nazwę maszyny (na serwerze danaco-nexus), opcja -f pełną nazwę domenową, -s krótką, -I wszystkie adresy IP (IPv4 i IPv6); tylko odczyt, zmiana nazwy należy do operatora. Sięgaj po ten skill przy zleceniach: na którym serwerze działa skrypt, adresy IP maszyny, nazwa hosta do logu albo raportu, sprawdź, czy polecenie wykonuje się na właściwej maszynie. Szczegóły interfejsów i tras sieciowych to ip, nazwy DNS z zewnątrz to dig, nasłuchujące porty to ss, konto i grupy to id."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program hostname: GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0280
  program: hostname
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.25"
---

# hostname

Skill programu `hostname`: nazwa maszyny i jej adresy IP. Ten plik jest rdzeniem i mapą paczki; szczegóły
tematyczne leżą w plikach `references/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `hostname`

`hostname` 3.25 wypisuje nazwę maszyny, na której działa. Na serwerze jest to `danaco-nexus`. Z opcją `-f`
podaje pełną nazwę domenową, z `-s` krótką, a z `-I` wszystkie adresy IP maszyny (IPv4 i IPv6).

Co robi `hostname`:

- podaje nazwę maszyny do logu, raportu albo kontroli miejsca uruchomienia,
- podaje pełną nazwę domenową (`-f`),
- podaje wszystkie adresy IP (`-I`).

Czego `hostname` nie robi w tym skillu:

- nie zmienia nazwy maszyny: zmiana należy do operatora,
- nie pokazuje szczegółów interfejsów i tras (to `ip`),
- nie rozwiązuje nazw DNS spoza maszyny (to `dig`),
- nie pokazuje nasłuchujących portów (to `ss`).

## 2. Kiedy użyć `hostname`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| na którym serwerze działa skrypt | `hostname` |
| adresy IP maszyny | `hostname -I` |
| nazwa hosta do logu albo raportu | `hostname` |
| szczegóły interfejsów i tras | `ip` |
| nazwa DNS z zewnątrz | `dig` |
| nasłuchujące porty | `ss -ltnp` |
| konto i grupy | `id` |
| wersja jądra | `uname -r` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `hostname` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/hostname` |
| wersja | 3.25 |
| nazwa maszyny | `danaco-nexus` |
| dziedzina w rejestrze | devops |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `hostname` |
| powiązane programy | `id`, `dig`, `ss` |

Gdzie działa:

- na `danaco-nexus` polecenie `hostname` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

## 4. Składnia

```bash
hostname [opcja]
hostname -I
```

### Opcje

| Wywołanie | Wynik |
|---|---|
| `hostname` | nazwa maszyny |
| `hostname -f` | pełna nazwa domenowa |
| `hostname -s` | krótka nazwa |
| `hostname -I` | wszystkie adresy IP |
| `hostname --version` | wersja programu |

Opcje, adresy i mostki Dockera: `references/opcje-i-adresy.md`. Kontekst pracy (serwer, konto, polecenia):
`references/serwery-i-kontekst-pracy.md`.

## 5. Zasady działania

1. Używaj `hostname` wyłącznie do odczytu. Nie podawaj argumentu `NAZWA`: próbuje zmienić nazwę systemu, bez
   uprawnień kończy się błędem, a zmiana należy do operatora.
2. `hostname -I` wypisuje też adresy mostków Dockera (zakres 172.17 i 172.18). Pierwszy adres z listy jest
   publiczny. Do skryptów wymagających stałego adresu użyj `ip -4 addr`.
3. W logach zapisuj nazwę maszyny (`hostname`), nie adresy IP: adresy mogą się zmienić.
4. Programy katalogu Danaco działają wyłącznie na `danaco-nexus`: `hostname` pozwala to sprawdzić.
5. Komunikaty `hostname` nie zależą od `LANG`; wynik jest nazwą, nie tekstem do tłumaczenia.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu.

### Przepis 1: wersja programu

```bash przepis
hostname --version
# oczekiwane: 3.25
```

### Przepis 2: nazwa maszyny

```bash przepis
hostname
# oczekiwane: danaco-nexus
```

### Przepis 3: nazwa krótka bez domeny

```bash przepis
hostname -s | grep -qv '\.' && echo nazwa-krotka
# oczekiwane: nazwa-krotka
```

### Przepis 4: pełna nazwa zawiera nazwę maszyny

```bash przepis
hostname -f | grep -q danaco-nexus && echo fqdn-zawiera-nazwe
# oczekiwane: fqdn-zawiera-nazwe
```

### Przepis 5: pierwszy adres to IPv4

```bash przepis
hostname -I | awk '{print $1}' | grep -Eq '^[0-9]+(\.[0-9]+){3}$' && echo pierwszy-adres-ipv4
# oczekiwane: pierwszy-adres-ipv4
```

### Przepis 6: co najmniej jeden adres

```bash przepis
echo adresy=$(hostname -I | wc -w | awk '{print ($1 >= 1) ? "tak" : "nie"}')
# oczekiwane: adresy=tak
```

### Przepis 7: nazwa hosta w logu

```bash przepis
echo "$(hostname) $(date -u -Iseconds) start zadania" > log.txt
grep -q '^danaco-nexus 20' log.txt && echo wpis-logu-poprawny
# oczekiwane: wpis-logu-poprawny
```

### Przepis 8: zmiana nazwy maszyny

```bash przepis-bez-uruchomienia
# powód: zmiana nazwy systemu wymaga uprawnień administratora i należy do operatora
hostname inna-nazwa
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `hostname -I` zwraca adresy 172.17 i 172.18 | mostki Dockera | pierwszy adres jest publiczny |
| błąd po `hostname nazwa` | próba zmiany nazwy | nie podawaj argumentu |
| `hostname -f` zwraca samą nazwę | brak domeny w konfiguracji | `hostname` albo `-s` |
| skrypt zapisuje adresy zamiast nazwy | zła zmienna w logu | `$(hostname)` |
| program katalogu nie działa na innej maszynie | programy tylko na `danaco-nexus` | `ssh danaco-nexus` albo serwer MCP |
| stały adres w skrypcie z `-I` | lista zmienia kolejność | `ip -4 addr` |

## 8. Weryfikacja wyniku

1. `hostname` zwraca `danaco-nexus` na serwerze, na którym działają programy katalogu.
2. `hostname -I` zwraca co najmniej jeden adres, a pierwszy to adres IPv4.
3. W logu nazwa maszyny występuje przed czasem w UTC.
4. Żaden skrypt nie wywołuje `hostname` z argumentem nazwy.

## 9. Scenariusze zleceń

### Scenariusz A: na którym serwerze działa skrypt

1. `hostname`.
2. Dla pewności `id; uname -r`.
3. Jeśli nazwa różni się od oczekiwanej, nie uruchamiaj poleceń katalogu Danaco na tej maszynie.

### Scenariusz B: adresy IP maszyny do raportu

1. `hostname -I`.
2. Zapisz pierwszy adres jako publiczny i wymień adresy sieci prywatnej.
3. Pomiń adresy mostków Dockera lub opisz je jako wewnętrzne.

### Scenariusz C: nazwa hosta w logu

1. W skrypcie: `echo "$(hostname) $(date -u -Iseconds) komunikat"`.
2. Czas zapisuj w UTC.

### Scenariusz D: kontekst początku pracy

1. `id; hostname; uname -r`.
2. `command -v polecenie; type -a polecenie` dla poleceń krytycznych.

## 10. Lista kontrolna

- [ ] odczyt, bez argumentu `NAZWA`,
- [ ] nazwa maszyny w logach zamiast adresów,
- [ ] pierwszy adres z `-I` potraktowany jako publiczny,
- [ ] adresy Dockera opisane jako wewnętrzne,
- [ ] stały adres do skryptu z `ip -4 addr`.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| nazwa maszyny | nazwa hosta, tu `danaco-nexus` |
| FQDN | pełna nazwa domenowa (`hostname -f`) |
| IPv4, IPv6 | wersje adresów IP |
| mostek Dockera | wewnętrzna sieć kontenerów, adresy 172.17 i 172.18 |
| sieć prywatna | zakres adresów wewnętrznych |
| `ssh` | połączenie z innym serwerem |

## 12. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| nazwa maszyny | `hostname` |
| krótka nazwa | `hostname -s` |
| pełna nazwa | `hostname -f` |
| wszystkie adresy | `hostname -I` |
| pierwszy adres | `hostname -I \| awk '{print $1}'` |
| wersja | `hostname --version` |
| interfejsy | `ip -4 addr` |
| konto | `id` |

## 13. Wzorce wywołań

Wpis do logu z czasem w UTC:

```bash
echo "$(hostname) $(date -u -Iseconds) start zadania" >> zadanie.log
```

Nagłówek raportu:

```bash
echo "Maszyna: $(hostname), jądro: $(uname -r)"
```

Pierwszy adres:

```bash
hostname -I | awk '{print $1}'
```

Kontrola miejsca uruchomienia przed poleceniem katalogu:

```bash
test "$(hostname)" = danaco-nexus && echo właściwa-maszyna
```

Nazwy plików i komunikaty zastąp wartościami ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **Inna nazwa niż oczekiwana.** Sprawdź, na którym serwerze jesteś (`ssh`, serwer MCP).
2. **Błąd po podaniu argumentu.** `hostname` nie służy do zmiany nazwy; usuń argument.
3. **Dziwne adresy na liście.** Mostki Dockera; pierwszy adres jest publiczny.
4. **Skrypt potrzebuje stałego adresu.** Użyj `ip -4 addr`.
5. **Brak domeny w `-f`.** Użyj `hostname -s` albo `hostname`.

## 15. Szablon notatki o miejscu uruchomienia

1. Nazwa maszyny (`hostname`).
2. Konto (`id`).
3. Wersja jądra (`uname -r`).
4. Adres publiczny (pierwszy z `hostname -I`), jeśli raport tego wymaga.
5. Czas w UTC.

Zasady notatki: nie zapisuj w niej danych poufnych.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| potrzebna nazwa do logu | `hostname` |
| potrzebny adres do skryptu | `ip -4 addr` |
| ktoś prosi o zmianę nazwy | operator, nie skrypt |
| polecenie katalogu nie działa | sprawdź, czy to `danaco-nexus` |
| raport o adresach | pierwszy adres jako publiczny, reszta opisana |

## 17. Czego nie robić

- Nie podawaj argumentu nazwy do `hostname`.
- Nie zapisuj w logach samych adresów IP zamiast nazwy.
- Nie traktuj adresów 172.17 i 172.18 jako adresów usług.
- Nie uruchamiaj poleceń katalogu Danaco na innej maszynie niż `danaco-nexus`.
- Nie ujawniaj adresów maszyny osobom spoza zespołu bez potrzeby.

## 18. Pomiary

Sprawdzone 01.10.2026:

| Polecenie | Wynik |
|---|---|
| `hostname` | `danaco-nexus` |
| `hostname -I` | kilka adresów: publiczny pierwszy, sieć prywatna, mostki Dockera |

## 19. Łączenie z innymi programami

- `id`: konto i grupy.
- `uname`: wersja jądra.
- `ip`: interfejsy i trasy.
- `dig`: nazwy DNS z zewnątrz.
- `ss`: nasłuchujące porty.
- `date`: czas w logu.
- `ssh`: przejście na inny serwer.

## 20. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Na którym serwerze to działa” | `hostname` |
| „Podaj adresy IP maszyny” | `hostname -I`, opis adresów |
| „Dopisz nazwę hosta do logu” | `$(hostname)` w poleceniu zapisu |
| „Czy jestem na nexusie” | `test "$(hostname)" = danaco-nexus` |
| „Zmień nazwę maszyny” | odmowa: zmiana należy do operatora |

Po każdym zleceniu zapisz w raporcie: polecenie, wynik i uwagi o adresach.

## 21. Kolejność pracy od początku

1. `hostname`.
2. `id` i `uname -r`, jeśli potrzebny kontekst.
3. `hostname -I`, jeśli potrzebne adresy.
4. Zapis wyniku w logu lub raporcie.

## 21a. Co oznaczają adresy z `hostname -I`

| Zakres adresu | Znaczenie | Jak traktować |
|---|---|---|
| pierwszy adres listy | adres publiczny maszyny | adres do raportu o maszynie |
| `10.x.x.x` | sieć prywatna | komunikacja wewnętrzna |
| `172.17.x.x`, `172.18.x.x` | mostki Dockera | wewnętrzne, pomijaj w raporcie |
| adresy IPv6 | adresy w wersji 6 | wypisywane po adresach IPv4 |

Pomiar z 01.10.2026: `hostname -I` zwrócił adres publiczny, adres sieci prywatnej, adresy mostków Dockera i
dalsze adresy.

## 21b. Nazwa hosta w różnych miejscach

| Miejsce | Zalecenie |
|---|---|
| log zadania | `$(hostname)` przed czasem w UTC |
| nagłówek raportu | nazwa maszyny i wersja jądra |
| nazwa pliku wyniku | nie umieszczaj nazwy maszyny, jeśli plik trafia do klienta |
| komunikat błędu dla użytkownika | nie podawaj nazwy ani adresów maszyny |
| dokumentacja klienta | nie podawaj adresów IP serwerów |

Nazwa maszyny i adresy to informacje o infrastrukturze. Udostępniaj je tylko w dokumentach wewnętrznych.

## 21c. Różne maszyny, różne zadania

| Maszyna | Zastosowanie |
|---|---|
| `danaco-nexus` | programy katalogu Danaco, serwer MCP `danaco-programy` |
| `danaco-server`, `danaco-system`, `danaco-web`, `danaco-data` | inne serwery właściciela, dostęp przez `ssh <nazwa>` |

Przed uruchomieniem polecenia katalogu Danaco sprawdź `hostname`. Jeśli wynik jest inny niż `danaco-nexus`,
użyj serwera MCP `danaco-programy` (narzędzie `uruchom`) albo przejdź na `danaco-nexus` przez `ssh`.

## 21d. Wzorzec początku skryptu

```bash
test "$(hostname)" = danaco-nexus || { echo "uruchom na danaco-nexus" >&2; exit 1; }
echo "$(hostname) $(date -u -Iseconds) start"
```

Pierwszy wiersz przerywa skrypt na niewłaściwej maszynie, drugi zapisuje początek w logu z czasem w UTC.

## 21e. Pytania do zleceniodawcy

1. Czy chodzi o nazwę maszyny, czy o jej adresy?
2. Do czego posłużą dane: log, raport wewnętrzny, dokumentacja klienta?
3. Czy zlecenie wymaga zmiany nazwy? (Odmowa: zmiana należy do operatora.)
4. Czy skrypt będzie uruchamiany na jednej maszynie, czy na kilku?

Odpowiedzi decydują o tym, czy użyć `hostname`, `hostname -I`, czy `ip -4 addr`.

## 21f. Typowe skutki pomyłek

| Pomyłka | Skutek |
|---|---|
| zapis adresów IP zamiast nazwy w logach | logi trudne do powiązania z maszyną po zmianie adresów |
| wywołanie `hostname nazwa` | próba zmiany nazwy systemu |
| uznanie adresu mostka Dockera za adres usługi | błędny adres w konfiguracji |
| uruchomienie polecenia katalogu na innej maszynie | brak programu |
| ujawnienie adresów w dokumentacji klienta | niepotrzebne ujawnienie infrastruktury |

## 21g. Sprawdzenia dodatkowe przy pracy na serwerze

| Sprawdzenie | Polecenie |
|---|---|
| konto i grupy | `id` |
| wersja jądra | `uname -r` |
| pochodzenie polecenia | `command -v polecenie`, `type -a polecenie` |
| nasłuchujące porty | `ss -ltnp` |
| czas systemowy | `date -u` |
| wolna pamięć | `free -h` |

Zestaw na początku pracy: `id; hostname; uname -r`. Wynik zapisz w notatce z zadania.

## 21h. Granice odpowiedzialności

- `hostname` daje informację o maszynie, nie o jej stanie zdrowia: stan ocenia się osobnymi poleceniami.
- Zmiana nazwy maszyny, adresów i konfiguracji sieci należy do operatora.
- Dane o maszynie traktuj jako informację o infrastrukturze i udostępniaj tylko w dokumentach wewnętrznych.
- W piaskownicy agenta `hostname` zwraca nazwę maszyny, mimo że procesy i pliki są ograniczone do zadania.

## 21i. Przykłady wpisów w raporcie

| Rodzaj raportu | Wpis |
|---|---|
| raport wewnętrzny | `Maszyna: danaco-nexus, adres publiczny: pierwszy z hostname -I` |
| log zadania | `danaco-nexus 2026-10-01T12:00:00+00:00 start zadania` |
| notatka z diagnozy | `id; hostname; uname -r` i wynik |
| dokumentacja klienta | bez nazwy maszyny i adresów |

Zapisuj tylko to, co potwierdziło polecenie w tej sesji.

## 21j. Procedura awaryjna

1. Polecenie `hostname` nie zwraca nazwy: sprawdź, czy ścieżka `/danaco-nexus/danaco-programs/bin/hostname` istnieje.
2. Nazwa inna niż `danaco-nexus`: przerwij pracę z poleceniami katalogu i przejdź na właściwą maszynę.
3. `hostname -I` pusty: maszyna bez skonfigurowanych adresów lub ograniczona piaskownica; użyj `ip -4 addr`.
4. Błąd po poleceniu z argumentem: usuń argument, zmiana nazwy należy do operatora.
5. Wątpliwość co do konta: `id`.
6. Wątpliwość co do polecenia: `type -a polecenie`.

## 21k. Krótka ściągawka

| Potrzeba | Odpowiedź |
|---|---|
| gdzie jestem | `hostname` |
| kim jestem | `id` |
| jakie mam adresy | `hostname -I` |
| który adres publiczny | pierwszy z `hostname -I` |
| czy to nexus | `test "$(hostname)" = danaco-nexus` |
| czy mogę zmienić nazwę | nie, operator |

## 22. Licencja programu

`hostname`: GPL-2.0-or-later, bez ograniczeń użycia komercyjnego.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/opcje-i-adresy.md` | gdy dobierasz opcję, interpretujesz listę adresów albo ktoś prosi o zmianę nazwy |
| `references/serwery-i-kontekst-pracy.md` | gdy ustalasz serwer, konto i pochodzenie polecenia albo piszesz nagłówek logu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hostname` · danaco-id-0280 · plik `SKILL.md`
