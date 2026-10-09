---
name: id
description: "id (uutils coreutils 0.10): pokazuje UID, GID i grupy użytkownika (opcje u, g, nG dla nazw grup), czyli jako kto działa skrypt i czy konto ma dostęp przez grupę, na przykład admin, docker, programy-zapis albo www-data. OBOWIĄZKOWO użyj, gdy trzeba ustalić, jako kto działa proces lub skrypt, sprawdzić, czy konto należy do grupy, odczytać grupy innego użytkownika (id nazwa) albo zdiagnozować brak dostępu przez grupę. Bez nazwy id pokazuje grupy bieżącego procesu, a z nazwą grupy z bazy kont; grupa dodana po zalogowaniu nie jest widoczna w bieżącej sesji. Prawa do pliku sprawdza stat albo ls -l."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program id (uutils coreutils): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0283
  program: id
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10"
---

# id

Skill opisuje polecenie `id` (uutils coreutils 0.10, `/danaco-nexus/danaco-programs/bin/id`). Polecenie wypisuje tożsamość konta:
numer i nazwę użytkownika, grupę główną oraz grupy dodatkowe.

## Do czego służy

`id` odpowiada na pytania "kim jestem" i "kim jest to konto". Najważniejsze zastosowania:

- ustalenie, jako kto działa skrypt (`id -un`, `id -u`),
- sprawdzenie, czy konto należy do grupy, która daje dostęp (na przykład `admin`, `docker`, `programy-zapis`, `www-data`),
- odczyt grup innego użytkownika (`id nazwa`),
- diagnoza "brak dostępu" przez grupę: porównanie grup procesu i grup z bazy kont,
- zapis tożsamości w raporcie z konfiguracji serwera.

Pomiar z 01.10.2026: `id -un; id -nG` zwrócił dla konta `admin` grupy `admin docker programy-zapis ekran kvm`, a dla konta
`agent` grupy `agent programy-zapis`.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| jako kto działa skrypt | `id -un`, `id -u` | |
| czy konto należy do grupy | `id -nG nazwa` | z nazwą: dane z bazy kont |
| czy bieżąca sesja ma grupę | `id -nG` | bez nazwy: grupy procesu |
| grupy innego użytkownika | `id nazwa` | |
| prawa do konkretnego pliku | `stat`, `ls -l` | `id` nie mówi o plikach |
| nazwa maszyny | `hostname` | |
| wersja jądra | `uname -r` | |
| kto trzyma plik lub port | `lsof`, `ss` | |

Zasada rozstrzygania: `id` mówi, kim jest konto i do jakich grup należy. O tym, co wolno z konkretnym plikiem, mówią
prawa pliku, a o tym, czy konto może użyć `sudo`, polityka serwera.

### Czego id nie robi

- Nie sprawdza praw do pliku ani katalogu.
- Nie mówi, czy konto ma `sudo`.
- Nie zmienia kont ani grup.
- Nie pokazuje grup dodanych po zalogowaniu, gdy wywołane bez nazwy.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `id` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/id` |
| Wersja | uutils coreutils 0.10 |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `id -u` |

Polecenie nie zapisuje niczego na dysku i nie wymaga sieci.

## Zasady uruchamiania

1. **Bez nazwy to grupy procesu, z nazwą to grupy z bazy.** Wybierz wariant zgodnie z pytaniem.
2. **Nowa grupa wymaga nowej sesji.** Grupa dodana po zalogowaniu nie działa w bieżącej sesji.
3. **Opcje `-u`, `-g`, `-G` dla skryptów.** Sam numer lub lista numerów łatwiej porównać niż pełny tekst; `-n` daje nazwy.
4. **Sprawdzaj kod wyjścia.** Nieistniejące konto kończy się błędem.
5. **Dostęp do Dockera sprawdzaj na właściwym koncie.** `agent` nie należy do `admin` i `docker`.
6. **Nie mieszaj z prawami plików.** Do plików użyj `stat` i `ls -l`.
7. **Raportuj tożsamość.** W raporcie podaj konto, z którego wykonano polecenia.

## Opcje

| Opcja | Wynik |
|---|---|
| (brak) | `uid=<numer>(<nazwa>) gid=<numer>(<nazwa>) groups=<lista>` |
| `-u` | sam numer UID |
| `-g` | sam numer GID grupy głównej |
| `-G` | numery wszystkich grup |
| `-n` | nazwy zamiast numerów (z `-u`, `-g`, `-G`) |
| `-un` | nazwa użytkownika |
| `-nG` | nazwy wszystkich grup |
| `NAZWA` | dane wskazanego konta |

Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź je w pomocy polecenia. Szczegóły odczytu: 
`references/uid-gid-i-grupy.md`.

## Przepisy

Przepisy uruchamiane nie zależą od konkretnego konta uruchamiającego; odwołują się do konta `root`, które istnieje na
każdym serwerze, albo porównują wyniki między sobą.

### Przepis 1: UID jest liczbą

```bash przepis
test "$(id -u)" -ge 0 && echo liczba
# oczekiwane: liczba
```

### Przepis 2: nazwa użytkownika zgodna z whoami

```bash przepis
if [ "$(id -un)" = "$(whoami)" ]; then echo zgodne; fi
# oczekiwane: zgodne
```

### Przepis 3: pełne dane konta root

```bash przepis
id root
# oczekiwane: uid=0(root)
```

### Przepis 4: nazwy grup konta root

```bash przepis
id -nG root
# oczekiwane: root
```

### Przepis 5: UID i GID konta root

```bash przepis
echo "uid=$(id -u root) gid=$(id -g root)"
# oczekiwane: uid=0 gid=0
```

### Przepis 6: grupa główna jest na liście grup

```bash przepis
id -G | tr ' ' '\n' | grep -qx "$(id -g)" && echo grupa-glowna-na-liscie
# oczekiwane: grupa-glowna-na-liscie
```

### Przepis 7: konto nieistniejące

Nieistniejące konto kończy się komunikatem o braku użytkownika i niezerowym kodem wyjścia.

```bash przepis
id konto-ktorego-nie-ma-xyz 2>&1 | grep -o 'no such user' | sort -u
# oczekiwane: no such user
```

### Przepis 8: kod wyjścia dla nieistniejącego konta

```bash przepis
id konto-ktorego-nie-ma-xyz > /dev/null 2>&1
if [ "$?" -ne 0 ]; then echo kod-niezerowy; fi
# oczekiwane: kod-niezerowy
```

### Przepis 9: UID w nazwie i numerze jest spójny

```bash przepis
nazwa=$(id -un)
numer=$(id -u "$nazwa")
if [ "$numer" = "$(id -u)" ]; then echo spojne; fi
# oczekiwane: spojne
```

### Przepis 10: grupy kont serwera

```bash przepis-bez-uruchomienia
# powód: wynik zależy od kont istniejących na serwerze i ich grup, które mogą się zmieniać
id -nG admin
id -nG agent
```

### Przepis 11: dostęp do Dockera przez grupę

```bash przepis-bez-uruchomienia
# powód: wynik zależy od konta uruchamiającego i od aktualnego członkostwa w grupie docker
id -nG "$(id -un)" | tr ' ' '\n' | grep -qx docker && echo konto-w-grupie-docker
```

## Scenariusze zleceń

### A. Jako kto działa skrypt

1. Wywołaj `id -un` i `id -u` na początku skryptu.
2. Zapisz wynik w dzienniku lub raporcie.
3. Porównaj z kontem oczekiwanym i zakończ błędem, jeśli się różnią.

### B. Czy konto ma dostęp przez grupę

1. Wywołaj `id -nG NAZWA` dla badanego konta.
2. Sprawdź, czy nazwa grupy występuje na liście.
3. Jeśli grupa została dodana niedawno, poproś o nową sesję i sprawdź `id -nG` bez nazwy.

### C. Brak dostępu mimo członkostwa w grupie

1. Porównaj `id -nG` (grupy procesu) z `id -nG NAZWA` (grupy z bazy).
2. Jeśli grupa jest tylko w bazie, sesja jest starsza niż zmiana; rozpocznij nową.
3. Jeśli grupa jest w obu, sprawdź prawa zasobu poleceniem `stat` lub `ls -l`.

### D. Raport z konfiguracji serwera

1. Zapisz `id`, `hostname` i `uname -r`.
2. Dodaj konto, z którego wykonano polecenia.
3. Nie wklejaj niepotrzebnych szczegółów kont innych użytkowników.

### E. Który z kont ma dostęp do zasobu

1. Odczytaj grupę zasobu poleceniem `ls -l`.
2. Wywołaj `id -nG` dla każdego badanego konta.
3. Zestaw wynik w tabeli: konto, grupa zasobu, dostęp przez grupę.

## Gotowe polecenia dla typowych pytań

| Pytanie | Polecenie | Wynik |
|---|---|---|
| nazwa bieżącego użytkownika | `id -un` | napis |
| numer bieżącego użytkownika | `id -u` | liczba |
| numer grupy głównej | `id -g` | liczba |
| nazwa grupy głównej | `id -gn` | napis |
| nazwy wszystkich grup sesji | `id -nG` | lista rozdzielona spacjami |
| numery wszystkich grup sesji | `id -G` | lista liczb |
| pełne dane innego konta | `id NAZWA` | trzy części |
| nazwy grup innego konta | `id -nG NAZWA` | lista |
| czy konto jest rootem | `[ "$(id -u)" -eq 0 ]` | kod wyjścia 0 dla roota |
| czy sesja ma grupę | `id -nG \| tr ' ' '\n' \| grep -qx GRUPA` | kod wyjścia 0, gdy ma |

Przykłady są szablonami; nazwy kont i grup zastąp własnymi. Opcji `-gn` nie dopisuj z pamięci do skryptów produkcyjnych
bez sprawdzenia w pomocy polecenia na serwerze.

## Różnice między kontem a sesją

Konto to zapis w bazie kont, a sesja to uruchomiony proces z ustalonym zestawem grup. Dlatego te same pytania mogą
dawać różne odpowiedzi:

| Aspekt | Sesja (`id` bez nazwy) | Konto (`id NAZWA`) |
|---|---|---|
| źródło danych | jądro, stan z chwili logowania | baza kont, stan bieżący |
| widoczność nowej grupy | nie | tak |
| zastosowanie | co wolno temu procesowi teraz | co wolno kontu po ponownym zalogowaniu |
| przydatność w skrypcie | decyzje o bieżącym dostępie | planowanie i audyt |

W diagnozie dostępu zawsze podaj, które z dwóch pytań zadajesz, bo mylenie ich jest najczęstszą przyczyną błędnych
wniosków.

## Procedura diagnozy braku dostępu przez grupę

Gdy konto zgłasza odmowę dostępu do zasobu, który powinien być dostępny przez grupę, wykonaj kolejno:

1. Ustal konto, na którym pracuje proces: `id -un` i `id -u`.
2. Odczytaj grupy bieżącej sesji: `id -nG`.
3. Odczytaj grupy konta z bazy: `id -nG NAZWA`.
4. Porównaj oba wyniki. Grupa tylko w bazie oznacza sesję starszą niż zmiana członkostwa.
5. Odczytaj grupę i prawa zasobu: `ls -l ZASOB` lub `stat ZASOB`.
6. Sprawdź, czy prawa grupy zasobu obejmują potrzebną operację (odczyt, zapis, wykonanie).
7. Dla katalogów sprawdź także prawo wykonania (przechodzenia) na całej ścieżce.
8. Jeśli wszystkie elementy są poprawne, rozpocznij nową sesję i powtórz operację.
9. Jeśli problem trwa, opisz w raporcie konto, grupy, prawa zasobu i komunikat błędu.

Procedura nie zmienia kont ani praw. Zmiana członkostwa w grupie albo praw zasobu to osobna decyzja właściciela
serwera.

## Konta systemowe serwera

Zasady serwera opisują cztery rodzaje kont, o których `id` pozwala powiedzieć tylko tyle, jakie mają grupy:

| Konto | Charakter | Uwagi |
|---|---|---|
| `root` | administrator systemu | UID 0; pracuj nim tylko tam, gdzie to konieczne |
| `admin` | konto właściciela serwera z `sudo` | należy do `docker`, `programy-zapis` i innych |
| `agent` | konto agentów z ograniczonym `sudo` | bez `rm` przez `sudo`, nie wchodzi do domu admina |
| `danaco-nexus` | konto usług Nexusa | bez `sudo` i SSH |

Uprawnienia kont wynikają z polityki serwera, a nie z samej listy grup. `id` pokazuje grupy, ale nie pokazuje reguł
`sudo`, dlatego nie wyciągaj z jego wyniku wniosków o możliwości wykonania operacji administracyjnych.

## Ilustracja: wymaganie grupy w skrypcie

Poniższy blok jest ilustracją i nie jest uruchamiany przez test paczki. Pokazuje skrypt, który kończy się błędem,
gdy konto nie ma wymaganej grupy:

```bash
wymagana=docker
if ! id -nG | tr ' ' '\n' | grep -qx "$wymagana"; then
  echo "Konto $(id -un) nie należy do grupy $wymagana" >&2
  exit 1
fi
```

Nazwę grupy w zmiennej `wymagana` ustaw zgodnie z zadaniem. Test sprawdza grupy bieżącego procesu, więc po zmianie
członkostwa wymaga nowej sesji.

## Dane wrażliwe

Tożsamość konta i jego grupy opisują uprawnienia, więc traktuj je ostrożnie w dokumentach przekazywanych dalej:

- w raportach dla klientów podawaj tylko te grupy, które są potrzebne do uzasadnienia wniosku,
- nie publikuj pełnych list grup kont administracyjnych poza zespołem odpowiedzialnym za serwer,
- numery UID i GID nie są tajne, ale w połączeniu z nazwami kont ułatwiają rozpoznanie struktury systemu.

## Kolejność działań w skrócie

1. Ustal, czy pytanie dotyczy bieżącej sesji (`id` bez nazwy) czy konta (`id NAZWA`).
2. Wybierz opcję wyniku (`-un`, `-u`, `-nG`) zgodną z potrzebą.
3. Sprawdź kod wyjścia i obecność oczekiwanej grupy.
4. W razie rozbieżności porównaj grupy sesji i bazy kont.
5. Dla dostępu do pliku odczytaj prawa pliku osobno.
6. Zapisz konto, hosta i wynik w raporcie.

## Przykłady odczytu wyniku

| Wynik | Odczyt |
|---|---|
| `uid=0(root) gid=0(root) groups=0(root)` | konto administracyjne, jedna grupa |
| `uid=1001(admin) gid=1001(admin) groups=1001(admin),...` | konto robocze z wieloma grupami |
| `id: 'xyz': no such user` | konto nie istnieje |

Liczby UID i GID w przykładach są poglądowe; rzeczywiste wartości odczytaj poleceniem na serwerze.

## Najczęstsze pułapki

1. **Grupy dodane po zalogowaniu.** Bez nazwy `id` ich nie pokazuje; nowa sesja je ujawnia.
2. **`agent` to nie `admin`.** Dostęp do Dockera sprawdzaj `id -nG agent`.
3. **Pytanie o plik.** `id` nie mówi o prawach pliku; użyj `stat`.
4. **Pytanie o `sudo`.** `id` tego nie rozstrzyga.
5. **Nieistniejące konto.** Błąd i niezerowy kod; sprawdzaj kod wyjścia.
6. **Zakładanie konta z góry.** Odczytaj je poleceniem, zanim użyjesz w ścieżkach.
7. **Mylenie nazw i numerów.** Numery UID i GID są jednoznaczne, nazwy mogą się różnić między maszynami.
8. **Wynik w raporcie bez kontekstu.** Dodaj konto i hosta.
9. **Funkcje powłoki.** W sesji Claude niektóre polecenia są funkcjami; `id` jest plikiem.
10. **Zbyt szerokie ujawnianie grup.** Podawaj grupy tylko tam, gdzie są potrzebne.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak grupy na liście, a konto ją ma | sesja starsza niż zmiana | nowa sesja, `id -nG` |
| grupa jest, a dostępu nie ma | prawa zasobu | `stat`, `ls -l` |
| `no such user` | błędna nazwa konta | sprawdź pisownię i bazę kont |
| inny wynik na innym koncie | inne konta mają inne grupy | sprawdź `id -nG` dla właściwego konta |
| skrypt działa z innego konta niż oczekiwano | uruchomienie przez inne konto lub `sudo` | sprawdź `id -un` na początku skryptu |
| numer UID niezgodny między serwerami | osobne bazy kont | porównuj nazwy i numery w obrębie jednego serwera |

## Weryfikacja wyniku

1. Kod wyjścia `id` równy 0 dla istniejącego konta.
2. Nazwa konta zgodna z oczekiwaniem (`id -un`).
3. Wymagana grupa występuje na liście (`id -nG NAZWA`).
4. Dla sesji: grupa występuje także w `id -nG` bez nazwy.
5. W raporcie zapisano konto, hosta i czas odczytu.

## Łączenie z innymi programami

1. `whoami` potwierdza nazwę użytkownika.
2. `stat` i `ls -l` pokazują prawa i grupy plików.
3. `hostname` i `uname` opisują maszynę.
4. `getent group NAZWA` pokazuje członków grupy z bazy.
5. `lsof` i `ss` pokazują, kto trzyma plik lub port.
6. `command -v` i `type -a` pokazują, co zostanie uruchomione pod nazwą.

## Listy kontrolne

### Przed użyciem w skrypcie

- [ ] Wiadomo, czy interesują cię grupy procesu, czy grupy z bazy kont.
- [ ] Wybrano opcję (`-u`, `-g`, `-nG`) zgodną z potrzebą.
- [ ] Skrypt sprawdza kod wyjścia.
- [ ] Wynik porównywany jest po nazwach lub po numerach spójnie.

### Po odczycie

- [ ] Konto i grupy zapisane w raporcie, jeśli są istotne.
- [ ] Nowa grupa potwierdzona także w nowej sesji.
- [ ] Prawa zasobu sprawdzone osobno, jeśli chodzi o dostęp do pliku.

## Wzór raportu

| Pole | Treść |
|---|---|
| Host | wynik `hostname` |
| Konto | wynik `id -un` i `id -u` |
| Grupy | wynik `id -nG` |
| Pytanie | co sprawdzano (dostęp, tożsamość) |
| Wniosek | czy konto ma dostęp przez grupę |
| Uwagi | sesja a baza kont, osobne sprawdzenie praw plików |

## Rozstrzyganie niejasności w zleceniu

- „Kim jestem”: `id` bez nazwy na koncie, na którym pracujesz.
- „Czy konto X ma dostęp”: `id -nG X` oraz sprawdzenie praw zasobu.
- „Dlaczego nie mam uprawnień”: porównanie grup procesu i bazy, potem prawa pliku.
- „Czy mogę użyć sudo”: to polityka serwera, nie `id`.
- „Dodaj mnie do grupy”: zmiana kont wymaga zatwierdzenia właściciela serwera i nie należy do tego skilla.

## Dobre praktyki w raportach i skryptach

1. Zapisuj w raporcie konto i hosta razem z wynikiem, żeby wynik był możliwy do odtworzenia.
2. Porównuj grupy po nazwach, a nie po numerach, gdy porównanie dotyczy różnych serwerów.
3. W skryptach wykonuj `id` raz i zapamiętaj wynik w zmiennej, zamiast wywoływać go wielokrotnie.
4. Nie zakładaj kolejności grup na liście; sprawdzaj obecność, nie pozycję.
5. Nie używaj wyniku `id` do podejmowania decyzji o dostępie do pliku bez sprawdzenia praw pliku.

## Najczęstsze pytania

**Dlaczego id nie pokazuje nowej grupy?**
Bez nazwy pokazuje grupy bieżącego procesu, ustalone przy logowaniu. Rozpocznij nową sesję.

**Czy id pokazuje prawa do pliku?**
Nie. Użyj `stat` albo `ls -l`.

**Czy admin i agent mają te same grupy?**
Nie. `agent` należy do `agent` i `programy-zapis`, a `admin` ma między innymi `docker`.

**Czy numer UID jest taki sam na wszystkich serwerach?**
Nie zakładaj tego; każdy serwer ma własną bazę kont.

**Jak sprawdzić członków grupy?**
`getent group NAZWA`; `id` pokazuje grupy konta, a nie członków grupy.

## Słownik pojęć

- **UID:** numer użytkownika.
- **GID:** numer grupy.
- **Grupa główna:** grupa przypisana kontu domyślnie.
- **Grupy dodatkowe:** pozostałe grupy konta.
- **Baza kont:** zapis kont i grup systemu.
- **Sesja:** zalogowanie z ustalonym zestawem grup.

## Granice zastosowania

`id` odpowiada wyłącznie na pytanie o tożsamość konta i jego grupy. Nie ocenia, czy konto powinno mieć dostęp do
zasobu, ani nie zmienia żadnych ustawień. Zlecenia dotyczące zmiany kont, grup lub uprawnień wymagają osobnej decyzji
właściciela serwera; w raporcie opisz stan i zaproponuj zmianę, ale nie wykonuj jej w ramach odczytu tożsamości.

## Pliki paczki

- `references/uid-gid-i-grupy.md`: sięgnij po nią, gdy odczytujesz UID, GID i grupy, porównujesz grupy procesu z bazą
  kont, sprawdzasz grupy kont serwera albo diagnozujesz brak dostępu przez grupę.
- `references/kto-gdzie-co.md`: sięgnij po nią, gdy potrzebujesz zestawu `id`, `hostname`, `uname`, `command -v` i
  `type -a`, albo polecenie zachowuje się inaczej w sesji Claude niż w skrypcie.

## Licencja programu

Polecenie `id` pochodzi z uutils coreutils (licencja MIT). Pokrewne polecenia GNU coreutils i util-linux mają licencje
GPL. Użycie komercyjne jest dozwolone bez ograniczeń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `id` · danaco-id-0283 · plik `SKILL.md`
