---
skill: dmesg
danaco-id: danaco-id-1212
program: dmesg
plik: references/options-levels-and-formats.md
temat: "Opcje dmesg 2.41.3: poziomy i źródła, formaty czasu, JSON, odczyt z pliku (-F, -K), śledzenie, okno czasu i opcje zmieniające stan"
---

# Opcje, poziomy i formaty dmesg

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dobierasz filtr poziomu albo źródła, potrzebujesz stabilnego formatu czasu do
raportu, chcesz przetworzyć bufor w `jq`, czytasz bufor zapisany do pliku albo zastanawiasz się, czy
dana opcja zmienia stan systemu. Wszystko sprawdzono na `dmesg` z util-linux 2.41.3 (danaco-nexus,
09.10.2026), w tym zachowanie bez roota.

## 1. Poziomy

| Liczba | Nazwa | Przykład |
|---|---|---|
| 0 | `emerg` | panika jądra |
| 1 | `alert` | natychmiastowa interwencja |
| 2 | `crit` | błąd krytyczny sprzętu |
| 3 | `err` | `I/O error`, `Out of memory: Killed process` |
| 4 | `warn` | `[UFW BLOCK]`, `EXT4-fs warning`, `kauditd_printk_skb: N callbacks suppressed` |
| 5 | `notice` | `audit: ... apparmor="DENIED"` |
| 6 | `info` | wykrycie urządzeń, `Link is Up` |
| 7 | `debug` | szczegóły sterowników |

Zapis listy: `--level=err,warn` (dokładnie te poziomy), `--level=err+` (err i poważniejsze: err, crit,
alert, emerg), `--level=+err` (err i łagodniejsze: err, warn, notice, info, debug). Zapis `err-` jest
błędem: `dmesg: nieznany poziom 'err-'`.

## 2. Źródła (facility)

`-f kern,daemon` ogranicza źródła. Komunikaty jądra mają `kern`; programy piszące do `/dev/kmsg`
(np. systemd przy rozruchu) mają `user` albo `daemon`. Skróty: `-k` to `-f kern`, `-u` to wszystko
poza jądrem. Na danaco-nexus w buforze są `kern` i `daemon` (42 wiersze `daemon:warn`).

W formacie `-F` i `-r` liczba w nawiasie ostrym to `źródło*8+poziom`: `<3>` to `kern.err`, `<14>` to
`user.info` (1*8+6), `<30>` to `daemon.info` (3*8+6).

## 3. Formaty czasu

| Opcja | Przykład | Uwagi |
|---|---|---|
| (domyślnie) | `[141038.673214]` | sekundy od rozruchu |
| `-T`, `--time-format ctime` | `[pią  9 paź 17:03:38 2026]` | zależy od języka; „may be inaccurate” po uśpieniu |
| `--time-format iso` | `2026-10-09T17:03:58,428006+00:00` | do raportów; separator dziesiętny zależy od języka |
| `-d`, `--time-format delta` | `[   12.500000 <    2.500000>]` | odstęp od poprzedniego wiersza |
| `-e`, `--time-format reltime` | czas lokalny i odstęp | czytelne dla człowieka |
| `-t`, `--time-format notime` | bez czasu | porównania tekstu, `sort \| uniq -c` |
| `--time-format raw` | jak domyślnie | jawnie |

Przy `-F` czasy zegarowe (`-T`, `iso`) są liczone od rozruchu bieżącej maszyny, nie tej, z której
pochodzi plik: przykładowy wiersz `[1.000000]` dostał `2026-10-08T03:21:59`, czyli moment rozruchu
danaco-nexus. Dla obcych plików zostaw czas w sekundach.

## 4. Okno czasu

`--since` i `--until` przyjmują czas jak `journalctl` (`"2026-10-09 17:30"`, `"-30min"`), ale liczony
względem przeliczonego czasu zegarowego bufora. Na buforze z pliku (`-F`) okno względne zwykle nic nie
zwraca, bo czasy z pliku przeliczają się na moment rozruchu. Na żywym buforze działa:
`sudo dmesg --since "-30min" --time-format iso`.

## 5. JSON

`-J` zwraca obiekt `{"dmesg": [...]}`:

```text
{"pri": 3, "time": 12.500000, "msg": "ata1.00: failed command: READ FPDMA QUEUED"}
```

Z `-x` pola zmieniają się na nazwy: `{"fac":"kern","pri":"info","time":1.000000,"msg":"..."}`. Bez `-x`
pole `pri` to liczba łączona `źródło*8+poziom` (dla jądra równa poziomowi). Filtr błędów jądra w `jq`:

```bash
sudo dmesg -J | jq -r '.dmesg[] | select(.pri <= 3) | "\(.time) \(.msg)"'
sudo dmesg -J -x | jq -r '.dmesg[] | select(.fac == "kern" and (.pri == "err" or .pri == "crit")) | .msg'
```

## 6. Odczyt z pliku

| Opcja | Format pliku | Skąd taki plik |
|---|---|---|
| `-F plik` | `<pri>[czas] tekst`, jeden komunikat w wierszu | `sudo dmesg -r > plik`, zrzut od klienta |
| `-K plik` | format `/dev/kmsg`: `pri,seq,czas_us,-;tekst` | kopia `/dev/kmsg` |

Oba działają bez roota, bo nie dotykają jądra. Brak pliku: `dmesg: nie można otworzyć ...: Nie ma takiego
pliku ani katalogu` i kod 1. Plik zapisany zwykłym `sudo dmesg` (bez `-r`) nie ma prefiksu `<pri>` —
`-F` go wczyta, ale bez poziomów, więc `--level` nic nie znajdzie. Do archiwum zapisuj `-r`.

## 7. Śledzenie

`-w` wypisuje bufor i czeka na nowe komunikaty, `-W` czeka tylko na nowe. Oba działają do przerwania,
więc u agenta zawsze `sudo timeout 30 dmesg -W --time-format iso`. Kod wyjścia po `timeout` to 124 —
to nie błąd, tylko koniec czasu.

## 8. Opcje zmieniające stan

| Opcja | Skutek | Kto może |
|---|---|---|
| `-C`, `--clear` | czyści bufor | root, tylko na polecenie właściciela |
| `-c`, `--read-clear` | wypisuje i czyści | jak wyżej |
| `-n POZIOM` | poziom wypisywania na konsolę | jak wyżej |
| `-D`, `-E` | wyłącza, włącza wypisywanie na konsolę | jak wyżej |

Żadnej z nich asystent diagnostyki nie używa samodzielnie. Czyszczenie bufora usuwa dowody dla innych
osób diagnozujących ten sam serwer.

## 9. Kody wyjścia

| Sytuacja | Kod |
|---|---|
| odczyt udany, także pusty wynik filtra | 0 |
| brak uprawnień (`Operacja niedozwolona`) | 1 |
| brak pliku `-F` | 1 |
| nieznany poziom albo opcja | 1 |
| przerwanie `-w` przez `timeout` | 124 (od `timeout`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dmesg` · danaco-id-1212 · plik `references/options-levels-and-formats.md`
