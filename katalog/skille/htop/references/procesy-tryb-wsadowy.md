---
skill: htop
danaco-id: danaco-id-0281
program: htop
plik: references/procesy-tryb-wsadowy.md
temat: "Podgląd procesów bez htop: ps, drzewo procesów, stany, zombie, zapomniane procesy po próbach, filtrowanie po koncie"
---

# Podgląd procesów w trybie wsadowym

## Kiedy czytać ten plik

Czytaj go, gdy potrzebujesz tego, co daje `htop` (lista procesów, drzewo, sortowanie, filtr), ale w sesji bez terminala,
w skrypcie lub w zadaniu agenta. Oceny obciążenia serwera i progi decyzji opisuje `references/diagnoza-obciazenia.md`.

## Odpowiedniki widoków htop

| Widok w htop | Polecenie wsadowe |
|---|---|
| lista procesów posortowana po CPU | `ps -eo pid,user,pcpu,etime,comm --sort=-pcpu \| head` |
| lista posortowana po pamięci | `ps -eo pid,user,rss,comm --sort=-rss \| head` |
| drzewo procesów (`-t`) | `ps -o pid,ppid,stat,etime,cmd --forest -u "$USER"` |
| tylko procesy użytkownika (`-u`) | `ps -u NAZWA -o pid,pcpu,rss,etime,cmd` |
| migawka obciążenia | `top -b -n 1` |
| pasek obciążenia | `cat /proc/loadavg` |
| pamięć | `free -m` |

Skrypt `scripts/migawka-procesow.sh` zbiera obciążenie, procesy zużywające CPU i pamięć oraz dostępną pamięć w jednym
wywołaniu.

## Stany procesów

| Stan | Znaczenie |
|---|---|
| `R` | działa lub czeka na CPU |
| `S` | śpi, czeka na zdarzenie |
| `D` | czeka nieprzerywalnie (dysk, NFS, FUSE) |
| `Z` | zombie, zakończony i niezebrany przez rodzica |
| `T` | zatrzymany |

Proces w stanie `D` nie reaguje na sygnały; przyczyną jest zwykle zasób, na który czeka. Funkcję jądra, na której czeka,
pokazuje `ps -o pid,stat,wchan:30 -p PID`.

## Zombie

Zombie nie zajmuje pamięci i przeszkadza dopiero wtedy, gdy jest ich tysiące. Zabić trzeba rodzica. Lista:

```bash
ps -eo stat,pid,ppid,cmd | awk '$1 ~ /^Z/'
```

## Zapomniane procesy po próbach

Serwery testowe po zakończonych próbach znajdziesz po długim czasie życia:

```bash
ps -o pid,etime,cmd -u "$USER" | grep -E 'postgres|node|python -m http'
```

Długi `etime` wskazuje procesy zapomniane. Zatrzymuj tylko własne, po PID, poleceniem `kill`. Procesy innych kont i usług
serwera zgłoś w raporcie.

## Pomiary a średnie

`%CPU` w `ps` to średnia z całego życia procesu. Do pytania "co jest gorące teraz" użyj drugiej próbki `top`:

```bash
top -bn2 -d1 -o %CPU | awk '/^top -/{n++} n==2' | sed -n '7,17p'
```

Pierwszy pomiar `top` bywa przybliżony. Gdy chodzi o wyciek pamięci, sprawdź RSS jednego procesu kilka razy w odstępach.

## Konto i uprawnienia

W sesji konta (admin, agent) widzisz wszystkie procesy serwera, ale sygnały wysyłasz tylko do własnych. W piaskownicy
zadania agenta widać tylko procesy własnego zadania. Zmiana ustawień `htop` (plik `~/.config/htop/htoprc`) nie przetrwa na
koncie z zamkniętym katalogiem domowym, gdy katalog konfiguracji nie istnieje; to kolejny powód, by w pracy agenta używać
poleceń wsadowych.

## Zasady

1. Nie uruchamiaj `htop` w sesji bez terminala; zawiesza sesję lub kończy się błędem.
2. Do odczytu używaj `ps` i `top -b -n 1`.
3. Nie zatrzymuj procesów cudzych ani usług serwera.
4. Wynik zapisuj do pliku w `$TMPDIR` albo katalogu projektu, jeśli ma trafić do raportu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `htop` · danaco-id-0281 · plik `references/procesy-tryb-wsadowy.md`
