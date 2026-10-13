---
name: danaco-zapis-kontrola
description: "danaco-zapis-kontrola: kontrola zasady właściciela, że katalog programów /danaco-nexus/danaco-programs jest tylko do odczytu (poza katalog/ i bin/). Uruchamia próby zapisujące programów z katalog/proby-zapisu.tsv (pole proba_zapisu rejestru) w trybach piaskownica Nexusa, konto danaco-nexus i konto agent, wykrywa zmiany w drzewie programów, błędy EACCES i EROFS w wyjściu prób, złe prawa, ACL i pliki należące do kont, i pisze raport katalog/kontrola-zapisu.md. Wymaga roota; codziennie uruchamia ją timer o 04:30 UTC. Sięgaj po ten skill przy zleceniach: czy program pisze do katalogu instalacji, kontrola po instalacji programu albo zmianie nakładki w bin/, program zgłasza Permission denied albo Read-only file system, co znaczy raport kontroli zapisu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: /usr/local/sbin/danaco-programs-write-check przez sudo, raport do odczytu bez roota; pozostałe serwery: nie dotyczy"
metadata:
  danaco-id: danaco-id-1223
  program: danaco-zapis-kontrola
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "skrypt serwera 2026-10"
---

# danaco-zapis-kontrola — programy tylko do odczytu

Zasada właściciela z 02.10.2026: `/danaco-nexus/danaco-programs` to „szafka z narzędziami”, jak `/usr`.
Przy pracy nic się w niej nie zmienia; dane robocze idą do pamięci konta, `$TMPDIR` albo katalogu
projektu, a program piszący we własnym katalogu dostaje przekierowanie zmienną albo warstwę zapisu
(`bin/.warstwa-zapisu.sh`). Wyjątki: `katalog/` (rejestr) i `bin/` (nakładki).
`danaco-zapis-kontrola` sprawdza tę zasadę maszynowo.

## 1. Co sprawdza (twarde warunki, każde naruszenie to kod 1)

1. Zero zmian w drzewie programów po każdej próbie (`find -newer` znacznika, bez `katalog/`) — liczy się
   też zmiana zrobiona w tym czasie przez kogokolwiek (np. instalacja jako root).
2. Brak błędu zapisu w wyjściu próby (`EACCES`, `EROFS`, `PermissionError`, `not writable` i podobne).
3. Prawa poza `katalog/` i `bin/`: właściciel `root:root`, bez zapisu grupy i innych, bez setgid/sticky,
   bez rozszerzonych ACL.
4. Brak plików kont `agent` i `danaco-nexus` w programach.
5. Nakładka w `bin/` z katalogiem konta na sztywno tylko przez pomocnika `.zapis-konta.sh`.

## 2. Tryby prób

| Tryb | Jak uruchamia próbę |
|---|---|
| `piaskownica` | konto `danaco-nexus` w `bwrap` jak `run_program` Nexusa: programy i pamięć podręczna tylko do odczytu |
| `nexus` | konto `danaco-nexus` ze środowiskiem kont, we własnej przestrzeni PID |
| `agent` | konto `agent` jw. |

## 3. Opcje

| Opcja | Znaczenie |
|---|---|
| `--tylko WZORZEC` | tylko próby, których nazwa pasuje do wzorca (np. `ffmpeg`) |
| `--tryby "…"` | wybrane tryby (domyślnie `piaskownica nexus agent`) |
| `--lista PLIK.tsv` | inna lista prób (`nazwa<TAB>dział<TAB>polecenie`) |
| `--raport PLIK` | raport do innego pliku (domyślnie `katalog/kontrola-zapisu.md`) |

Katalog przebiegu: `/danaco-nexus/danaco-cache/system/write-audit/<data-godzina>/` (`wyniki.tsv`,
`zmiany-w-programach.txt`, `statyczne.txt`), czyszczony po dniu.

## 4. Szybki start

```bash
head -12 /danaco-nexus/danaco-programs/katalog/kontrola-zapisu.md
sudo danaco-zapis-kontrola --tylko ffmpeg --tryby agent --raport "$TMPDIR/zapis-ffmpeg.md"
```

Pierwsze: wynik ostatniego przebiegu (bez roota). Drugie: kontrola jednego programu na koncie agent po
instalacji albo zmianie nakładki, z raportem w katalogu tymczasowym.

## 5. Przepisy

### Przepis 1: ostatni raport

```bash przepis
head -1 /danaco-nexus/danaco-programs/katalog/kontrola-zapisu.md
grep -E 'Zmiany w programach po próbach' /danaco-nexus/danaco-programs/katalog/kontrola-zapisu.md
# oczekiwane: # Kontrola zapisu programów
# oczekiwane: wymagane 0
```

### Przepis 2: bez roota program odmawia

```bash przepis
# opcja-spoza-pomocy: --tylko — nagłówek skryptu /usr/local/sbin/danaco-programs-write-check (program nie ma pomocy)
danaco-zapis-kontrola --tylko ffmpeg 2>&1 || echo "kod=$?"
# oczekiwane: Uruchamiaj jako root
# oczekiwane: kod=2
```

### Przepis 3: nieznana opcja

```bash przepis
# opcja-spoza-pomocy: --pomoc — celowo nieistniejąca opcja, sprawdza odrzucenie
danaco-zapis-kontrola --pomoc 2>&1 || echo "kod=$?"
# oczekiwane: Nieznany argument: --pomoc
# oczekiwane: kod=2
```

### Przepis 4: lista prób i składnia skryptu

```bash przepis
grep -vc '^#' /danaco-nexus/danaco-programs/katalog/proby-zapisu.tsv
bash -n /usr/local/sbin/danaco-programs-write-check && echo "składnia poprawna"
# oczekiwane: składnia poprawna
```

### Przepis 5: kontrola jednego programu z roota

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo), przełącza konta i uruchamia bwrap
sudo danaco-zapis-kontrola --tylko ffmpeg --tryby agent --raport "$TMPDIR/zapis-ffmpeg.md"
```

## 6. Pułapki

1. Pełny przebieg trwa długo i buduje projekty prób (kilka GB w katalogu przebiegu) — zawężaj `--tylko`
   i uruchamiaj poza godzinami pracy usług.
2. Instalacja programu w trakcie przebiegu zostanie policzona jako naruszenie warunku 1; nie instaluj
   nic w `/danaco-nexus/danaco-programs` między 04:30 a końcem przebiegu timera.
3. Bez `--raport` nadpisuje wspólny raport `katalog/kontrola-zapisu.md`; do własnych prób podawaj plik
   w `$TMPDIR`.
4. Program nie ma `--help`: każda nieznana opcja kończy się kodem 2.
5. Raport z 09.10.2026: 0 zmian i 0 błędów zapisu, ale 400 naruszeń praw, ACL i plików kont — to
   pozycje do decyzji właściciela, nie skutek prób.
6. Listę prób generuje `zbuduj_indeks.py` z pola `proba_zapisu` rejestru — nie edytuj jej ręcznie.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Zainstalowałem program, czy jest w porządku?” | `proba_zapisu` we wpisie, przebudowa indeksu, `sudo danaco-zapis-kontrola --tylko NAZWA` |
| „Program zgłasza Read-only file system” | sprawdź, gdzie pisze (`strace -f -e trace=file`), przestaw zmienną albo warstwę zapisu, powtórz kontrolę |
| „Co znaczy alarm zadania danaco-zapis-kontrola?” | `journalctl -u danaco-zapis-kontrola`, raport, katalog przebiegu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-zapis-kontrola` · danaco-id-1223 · plik `SKILL.md`
