---
name: rsync
description: "rsync 3.4.1: synchronizuje katalogi lokalnie i przez SSH, przesyłając tylko różnice; opcja a zachowuje prawa i czasy, delete usuwa w celu to, czego nie ma w źródle, n to próba na sucho, link-dest buduje kopie przyrostowe z twardych dowiązań. OBOWIĄZKOWO użyj do synchronizacji katalogu z serwerem, przyrostowej kopii zapasowej katalogu, wdrożenia zbudowanej strony i podglądu zmian przed synchronizacją. Zawsze zacznij od próby na sucho, pamiętaj o ukośniku na końcu źródła i nie używaj delete na pustym źródle. W piaskownicy agenta Nexusa SSH na porcie 22 jest zablokowane, więc tam rsync działa tylko lokalnie; chmury obsługuje rclone."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rsync: GPL-3.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0337
  program: rsync
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.4.1"
---

# rsync

Skill opisuje polecenie `rsync` w wersji 3.4.1 (protokół 32, `/usr/bin/rsync`), które synchronizuje zawartość katalogów
lokalnie albo przez SSH, przesyłając tylko różnice.

## Do czego służy

`rsync` porównuje źródło z celem i kopiuje wyłącznie to, co się zmieniło. Przy transferze zdalnym algorytm rolling checksum
przesyła tylko zmienione bloki plików. Program zachowuje uprawnienia, właściciela, czasy i dowiązania (`-a`) oraz opcjonalnie
usuwa w celu nadmiarowe pliki (`--delete`).

Najważniejsze cechy (zweryfikowane):

- **`-a`** (archiwum) to `-rlptgoD`: jedno polecenie zamiast siedmiu opcji `cp`, z zachowaniem metadanych.
- **Idempotencja:** powtórne uruchomienie na niezmienionych danych niczego nie kopiuje (0 plików na drugim przebiegu).
- **`--delete`** czyni cel lustrem źródła.
- **`--link-dest`** buduje migawki przyrostowe: niezmienione pliki to twarde dowiązania (ten sam inode).
- **`--dry-run` (`-n`)** pokazuje, co operacja zrobi, bez wykonania.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| zsynchronizuj katalog z serwerem przez SSH | `rsync` | z sesji konta; w piaskownicy port 22 zablokowany |
| przyrostowa kopia katalogu | `rsync --link-dest` | migawki na jednym systemie plików |
| wdrożenie zbudowanej strony | `rsync -a --delete` | po próbie na sucho |
| podgląd zmian przed synchronizacją | `rsync -n -i` | zawsze przed `--delete` |
| kopiowanie drzewa z metadanymi | `rsync -a` | lepiej niż `cp -r` |
| synchronizacja z chmurą (S3, Drive, OneDrive) | `rclone` | `rsync` tego nie robi |
| pakowanie w jeden plik | `tar` | `rsync` nie tworzy archiwów |
| kopie z deduplikacją, szyfrowaniem i retencją | `restic`, `borg` | `--link-dest` tego nie daje |
| prosta jednorazowa kopia pliku | `cp` | |
| transport i tunele | `ssh` | skill `ssh` |

Zasada rozstrzygania: jeśli trzeba zsynchronizować dwa drzewa katalogów (lokalnie albo przez SSH), użyj `rsync`. Jeśli cel to
chmura lub archiwum, wybierz inne narzędzie.

### Czego rsync nie robi

- Nie synchronizuje z chmurą ani nie tworzy archiwów.
- Nie deduplikuje na poziomie bloków między różnymi plikami ani nie szyfruje kopii.
- Nie przywraca usuniętych plików bez opcji `-b` z `--backup-dir`.
- Nie przejdzie przez zablokowany port 22 w piaskownicy agenta.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `rsync` |
| Ścieżka | `/usr/bin/rsync` (w PATH, bez nakładki) |
| Wersja | 3.4.1, protokół 32 |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `rsync -an /etc/hostname "$TMPDIR/"` |
| Alternatywy | `rclone`, `tar`, `cp`, `restic`, `borg` |

Praca bez okna, CPU i wejście-wyjście. Cel i próby umieszczaj w `$TMPDIR` albo w katalogu projektu, nigdy w katalogu domowym
konta (prawa 0750) ani w `/danaco-nexus/danaco-programs`.

## Zasady uruchamiania

1. **Ukośnik na końcu źródła ma znaczenie.** `src/` kopiuje zawartość, `src` kopiuje sam katalog do środka celu.
2. **`--delete` tylko po `--dry-run`.** Opcja usuwa z pominięciem kosza i jest nieodwracalna.
3. **Źródło nie może być puste przy `--delete`.** Pusty `src/` oraz `--delete` daje pusty cel.
4. **`-a` dla metadanych.** Nie używaj `cp -r` tam, gdzie liczą się prawa i czasy.
5. **Wykluczenia jawnie.** `--exclude` dla `node_modules`, `.git`, logów i cache.
6. **Migawki na jednym systemie plików.** Twarde dowiązania nie przekraczają granicy systemu plików.
7. **Duże transfery z `-P` i limitem pasma.** Na współdzielonym serwerze dodaj `--bwlimit`.
8. **Zdalnie tylko z sesji konta.** W piaskownicy `run_program` port 22 jest zablokowany.
9. **Kopia przed lustrem.** Dla ważnych celów dodaj `-b --backup-dir`.
10. **Weryfikacja po transferze.** `rsync -aic --dry-run` ma dać pustą listę.

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-a` | archiwum: rekurencja i zachowanie metadanych |
| `-n`, `--dry-run` | próba na sucho |
| `-i` | lista zmian w kodach |
| `--delete` | cel jako lustro źródła |
| `--exclude=WZORZEC` | pomijanie plików |
| `--link-dest=KAT` | twarde dowiązania do niezmienionych plików |
| `-b --backup-dir=KAT` | kopie nadpisywanych i usuwanych plików |
| `-c` | porównanie sumą kontrolną |
| `-P` | postęp i wznawianie |
| `-z` | kompresja (przy sieci) |
| `--bwlimit=N` | limit pasma |
| `--stats` | podsumowanie transferu |

Pełny opis opcji, filtrów i kodów zmian: `references/opcje-i-filtry.md`.

## Wywołanie wzorcowe

```bash
rsync -az --delete dist/ wdrozenie@serwer.example.pl:/srv/www/strona/
```

Przed pierwszym użyciem na ważnym celu zawsze dodaj `--dry-run -i` i przeczytaj listę.

## Przepisy

Przepisy uruchamiane działają lokalnie w katalogu bieżącym i same tworzą dane. Nie używają SSH.

### Przepis 1: wersja programu

```bash przepis
rsync --version | grep -o '3.4.1' | sort -u
# oczekiwane: 3.4.1
```

### Przepis 2: synchronizacja katalogu z zachowaniem struktury

```bash przepis
mkdir -p src/sub
echo A > src/a.txt
echo B > src/sub/b.txt
rsync -a src/ dst/
(cd dst && find . -type f | sort)
# oczekiwane: ./a.txt
# oczekiwane: ./sub/b.txt
```

### Przepis 3: ukośnik na źródle zmienia wynik

Bez ukośnika powstaje katalog `dst/src`.

```bash przepis
mkdir -p src dst
echo A > src/a.txt
rsync -a src dst/
test -f dst/src/a.txt && echo zagniezdzony
# oczekiwane: zagniezdzony
```

### Przepis 4: próba na sucho niczego nie kopiuje

```bash przepis
mkdir -p src dst
echo A > src/a.txt
rsync -an src/ dst/
test -e dst/a.txt || echo nic-nie-skopiowano
# oczekiwane: nic-nie-skopiowano
```

### Przepis 5: idempotencja

Drugi przebieg nie przesyła żadnego pliku.

```bash przepis
mkdir -p src
echo A > src/a.txt
rsync -a src/ dst/
rsync -a --stats src/ dst/ | grep -o 'files transferred: 0'
# oczekiwane: files transferred: 0
```

### Przepis 6: opcja delete usuwa nadmiarowy plik

```bash przepis
mkdir -p src dst
echo A > src/a.txt
echo X > dst/nadmiarowy.txt
rsync -a --delete src/ dst/
test -e dst/nadmiarowy.txt || echo usuniety
# oczekiwane: usuniety
```

### Przepis 7: wykluczanie katalogu

```bash przepis
mkdir -p src/node_modules dst
echo A > src/a.txt
echo M > src/node_modules/m.txt
rsync -a --exclude=node_modules src/ dst/
test -e dst/node_modules || echo wykluczony
# oczekiwane: wykluczony
```

### Przepis 8: migawka przyrostowa współdzieli pliki

```bash przepis
mkdir -p src
echo A > src/a.txt
rsync -a src/ migawki/2026-09-29/
rsync -a --link-dest="$PWD/migawki/2026-09-29" src/ migawki/2026-09-30/
if [ "$(stat -c %i migawki/2026-09-29/a.txt)" = "$(stat -c %i migawki/2026-09-30/a.txt)" ]; then echo ten-sam-inode; fi
# oczekiwane: ten-sam-inode
```

### Przepis 9: kopia nadpisanego pliku

```bash przepis
mkdir -p src
echo STARY > src/a.txt
rsync -a src/ dst/
echo NOWY > src/a.txt
touch -d '2030-01-01' src/a.txt
rsync -a -b --backup-dir="$PWD/kopie" src/ dst/
cat kopie/a.txt
# oczekiwane: STARY
```

### Przepis 10: porównanie sumą kontrolną wykrywa zmianę treści

Treść pliku zmienia się przy zachowanym rozmiarze i czasie, więc zwykła synchronizacja jej nie widzi, a opcja `-c` tak.

```bash przepis
mkdir -p src
printf aaa > src/a.txt
rsync -a src/ dst/
printf bbb > src/a.txt
touch -r dst/a.txt src/a.txt
rsync -a src/ dst/
cat dst/a.txt; echo
rsync -ac src/ dst/
cat dst/a.txt; echo
# oczekiwane: aaa
# oczekiwane: bbb
```

### Przepis 11: weryfikacja zgodności kopii

```bash przepis
mkdir -p src
echo A > src/a.txt
rsync -a src/ dst/
rsync -aic --dry-run src/ dst/ | wc -l
# oczekiwane: 0
```

### Przepis 12: wdrożenie lokalne skryptem z paczki

```bash przepis
mkdir -p dist
echo strona > dist/index.html
sh "$SKILL_DIR/scripts/wdrozenie-lokalne.sh" dist cel
# oczekiwane: wdrozenie-ok
```

### Przepis 13: migawka dzienna skryptem z paczki

```bash przepis
mkdir -p dane
echo A > dane/a.txt
sh "$SKILL_DIR/scripts/migawka-dzienna.sh" dane kopie 2026-09-29
sh "$SKILL_DIR/scripts/migawka-dzienna.sh" dane kopie 2026-09-30
# oczekiwane: migawka-utworzona 2026-09-30
```

### Przepis 14: synchronizacja z serwerem przez SSH

```bash przepis-bez-uruchomienia
# powód: wymaga SSH do innego serwera (alias w ~/.ssh/config) i otwartego portu 22, zablokowanego w piaskownicy agenta
rsync -a --stats src/ danaco-web:/tmp/proba/
```

### Przepis 15: wdrożenie na serwer z próbą na sucho

```bash przepis-bez-uruchomienia
# powód: wymaga SSH do serwera wdrożeniowego i katalogu docelowego klienta
rsync -a --delete --dry-run -i dist/ wdrozenie@serwer.example.pl:/srv/www/strona/
```

## Scenariusze zleceń

### A. Wdróż zbudowaną stronę do katalogu serwowanego

1. Sprawdź, że `dist/` nie jest puste.
2. Wykonaj `--dry-run -i` i przeczytaj, co zniknie przez `--delete`.
3. Wdróż z kopią nadpisanych plików (`-b --backup-dir`), uwzględniając wykluczenia (na przykład `.well-known`).
4. Zweryfikuj `rsync -aic --delete --dry-run` (pusta lista).
5. Lokalnie użyj `scripts/wdrozenie-lokalne.sh`.

### B. Cykliczna kopia katalogu z historią

1. Wybierz katalog migawek na tym samym systemie plików co źródło.
2. Uruchamiaj `scripts/migawka-dzienna.sh ZRODLO KATALOG` raz dziennie (automatyzacja wymaga zatwierdzenia).
3. Stare migawki usuwaj poleceniem `rm` (do kosza); zwalnia ono tylko miejsce unikalne dla nich.

### C. Zsynchronizuj dwa katalogi lokalnie

1. Ustal kierunek: źródło i cel; potwierdź ukośnik na źródle.
2. Wykonaj `rsync -an -i` i sprawdź listę.
3. Wykonaj `rsync -a`; dla lustra dodaj `--delete`.

### D. Duża synchronizacja

1. Oszacuj próbą `rsync -a --dry-run --stats`.
2. Dodaj `-P` i `--bwlimit`.
3. Sprawdź wolne miejsce na dysku celu.

### E. Zdalny transfer z piaskownicy agenta

1. Port 22 jest zablokowany; `rsync` działa tylko lokalnie.
2. Zaproponuj `rclone` po HTTPS albo tunel (skill `ssh`).
3. Opisz ograniczenie w raporcie.

## Najczęstsze pułapki

1. **Brak ukośnika na źródle.** Powstaje `dst/src/...` zamiast `dst/...`.
2. **`--delete` bez `--dry-run`.** Nieodwracalne usunięcie zawartości celu.
3. **Puste źródło z `--delete`.** Cel zostaje wyczyszczony.
4. **Migawki na różnych systemach plików.** Brak oszczędności miejsca.
5. **Wykluczone pliki w celu.** `--exclude` ich nie usuwa; potrzebne `--delete-excluded`.
6. **Port 22 w piaskownicy.** Transfer zdalny kończy się odmową lub przekroczeniem czasu.
7. **Brak `rsync` na celu.** `rsync: command not found` po stronie zdalnej.
8. **Zmiana treści bez zmiany czasu i rozmiaru.** Wykryje ją tylko `-c`.
9. **Cel w katalogu domowym.** `Permission denied`; użyj `$TMPDIR` lub katalogu projektu.
10. **Kompresja lokalnie.** `-z` obciąża CPU bez zysku.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| powstał `dst/src/...` | brak ukośnika na źródle | `rsync -a src/ dst/` |
| `--delete` skasował za dużo | złe lub puste źródło albo ukośnik | zawsze `--dry-run`, `-b --backup-dir` |
| połączenie SSH odrzucone lub przekroczenie czasu | port 22 zablokowany w piaskownicy; błędny alias | `rclone`, tunel; z sesji sprawdź `ssh -G` |
| wykluczone pliki nadal w celu | `--exclude` nie usuwa | `--delete-excluded` (ostrożnie) |
| `--link-dest` nie oszczędza miejsca | migawki na różnych systemach plików | jeden system plików |
| zmieniony plik nie jest kopiowany | ten sam czas i rozmiar | `-c` |
| brak widocznego postępu | brak `-P` | dodaj `-P` |
| transfer zajmuje całe łącze | brak limitu | `--bwlimit=N` |
| `Permission denied` | cel w katalogu domowym | `$TMPDIR` lub katalog projektu |

## Weryfikacja wyniku

1. `rsync -aic --dry-run src/ cel/` daje pustą listę (kopia zgodna); litera `c` w kodzie oznacza różną treść.
2. `--stats` potwierdza liczbę i rozmiar przesłanych plików.
3. Po wdrożeniu lustra drugi przebieg przesyła 0 plików.
4. Dla migawek: ten sam inode niezmienionego pliku w kolejnych migawkach.
5. W raporcie: źródło, cel, opcje, liczba plików i wynik weryfikacji.

## Łączenie z innymi programami

1. `rclone` synchronizuje z chmurą po HTTPS.
2. `ssh` dostarcza transport i tunele.
3. `tar` pakuje drzewa do jednego pliku.
4. `restic` i `borg` robią kopie z deduplikacją, szyfrowaniem i retencją.
5. `find` przygotowuje listę dla `--files-from`.
6. `cron` lub zatwierdzona automatyzacja uruchamia cykliczne migawki.
7. `diff -r` porównuje drzewa po synchronizacji.

## Listy kontrolne

### Przed synchronizacją

- [ ] Kierunek i ukośnik na źródle potwierdzone.
- [ ] `--dry-run -i` wykonane, lista przeczytana.
- [ ] Źródło niepuste, jeśli używasz `--delete`.
- [ ] Wykluczenia ustalone.
- [ ] Cel poza katalogiem domowym i `/danaco-nexus/danaco-programs`.
- [ ] Kopia nadpisanych plików, gdy cel jest ważny.

### Po synchronizacji

- [ ] Weryfikacja `rsync -aic --dry-run` (pusta lista).
- [ ] Drugi przebieg przesyła 0 plików.
- [ ] Raport zawiera opcje i wynik weryfikacji.
- [ ] Pliki tymczasowe i kopie robocze uprzątnięte lub opisane.

## Wzór raportu

| Pole | Treść |
|---|---|
| Źródło i cel | ścieżki z uwzględnieniem ukośnika |
| Opcje | pełne wywołanie |
| Podgląd | wynik `--dry-run -i` (liczba zmian i usunięć) |
| Wynik | liczba plików i bajtów (`--stats`) |
| Weryfikacja | wynik `rsync -aic --dry-run` |
| Kopia | katalog z nadpisanymi plikami, jeśli powstał |
| Ograniczenia | zablokowane SSH, wykluczenia |

## Rozstrzyganie niejasności w zleceniu

- „Skopiuj katalog”: ustal, czy chodzi o zawartość czy o sam katalog (ukośnik).
- „Zrób lustro”: `--delete` po próbie na sucho i z kopią.
- „Zrób kopię zapasową”: ustal retencję; dla prostej historii `--link-dest`, dla retencji i szyfrowania `restic` lub `borg`.
- „Wyślij na serwer”: ustal, skąd uruchamiasz polecenie; w piaskownicy SSH nie działa.
- „Zsynchronizuj z chmurą”: `rclone`.

## Najczęstsze pytania

**Czym różni się rsync od cp -r?**
Zachowuje metadane, kopiuje tylko różnice i jest idempotentny.

**Czy rsync zadziała w piaskownicy agenta?**
Lokalnie tak, przez SSH nie (port 22 zablokowany).

**Czy `--delete` jest bezpieczne?**
Tylko po próbie na sucho i przy niepustym źródle; najlepiej z `-b --backup-dir`.

**Czy migawki zajmują dużo miejsca?**
Niezmienione pliki są twardymi dowiązaniami, więc N migawek zajmuje tyle co jedna plus zmiany.

**Jak sprawdzić, czy kopie są identyczne?**
`rsync -aic --dry-run src/ cel/` albo `diff -r`.

**Czy mogę przerwać synchronizację?**
Tak. Przy opcji `-P` częściowo przesłane pliki zostają i kolejne uruchomienie je dokończy; bez niej rsync i tak dokończy
niekompletny plik przy następnym przebiegu.

**Czy rsync zmienia pliki w źródle?**
Nie. Źródło jest tylko czytane; zmiany dotyczą celu (i katalogu kopii przy `--backup-dir`).

## Słownik pojęć

- **Lustro:** cel odpowiadający dokładnie źródłu po użyciu `--delete`.
- **Próba na sucho:** wykonanie bez zmian, pokazujące plan działań.
- **Migawka:** kopia katalogu w danej chwili.
- **Twarde dowiązanie:** drugi wpis wskazujący ten sam inode; nie zajmuje dodatkowego miejsca.
- **Inode:** identyfikator pliku w systemie plików.
- **Delta:** przesyłanie tylko zmienionych bloków pliku.

## Granice zastosowania

`rsync` wykonuje synchronizację zgodnie z poleceniem i nie ocenia, czy kierunek, cel lub lustro są właściwe. Odpowiedzialność za
kierunek i za to, że cel można nadpisać lub opróżnić, leży po stronie wykonawcy. Jeżeli zlecenie wymaga zsynchronizowania danych
produkcyjnych klienta, a nie ma pewności co do celu, zgłoś zamawiającemu potrzebę potwierdzenia i wykonaj najpierw próbę na sucho.

## Pliki paczki

- `references/opcje-i-filtry.md`: sięgnij po nią, gdy układasz wywołanie, wątpisz w ukośnik na źródle, filtrujesz pliki,
  porównujesz sumą kontrolną albo czytasz kody zmian opcji `-i`.
- `references/lustro-migawki-wdrozenie.md`: sięgnij po nią, gdy używasz `--delete`, budujesz migawki `--link-dest`,
  wdrażasz stronę albo potrzebujesz możliwości cofnięcia zmian.
- `references/zdalne-i-wydajnosc.md`: sięgnij po nią, gdy transfer idzie przez SSH, jest wolny, trzeba oszacować czas
  dużej synchronizacji albo wybrać narzędzie do chmury, archiwum i kopii z retencją.
- `scripts/wdrozenie-lokalne.sh`: uruchom go, żeby bezpiecznie wdrożyć katalog lokalnie (źródło niepuste, plan, kopia,
  weryfikacja).
- `scripts/migawka-dzienna.sh`: uruchom go, żeby utworzyć migawkę katalogu z `--link-dest` do najnowszej wcześniejszej.

## Licencja programu

`rsync` jest wydawany na licencji GNU GPL w wersji 3 lub nowszej. Wywoływanie go jako zewnętrznego procesu na serwerze nie
nakłada ograniczeń na synchronizowane dane, które pozostają w całości własnością zleceniodawcy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rsync` · danaco-id-0337 · plik `SKILL.md`
