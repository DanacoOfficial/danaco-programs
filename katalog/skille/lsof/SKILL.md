---
name: lsof
description: "Otwarte pliki, gniazda i porty procesów (lsof 4.99.4): kto trzyma plik albo katalog, który proces słucha na porcie, jakie pliki i połączenia ma proces, skasowane pliki nadal zajmujące miejsce (+L1). Używaj zawsze przy „port zajęty / address already in use”, „plik zajęty / device busy / text file busy”, „dysk pełny, a du nie widzi gdzie”, „co ten proces ma otwarte”. Bez roota widzi tylko procesy własnego konta, więc do cudzych usług potrzebny jest sudo albo ss -ltnp; zawsze -nP (bez DNS) i -w (bez ostrzeżeń o montowaniach Dockera)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; bez sudo tylko procesy własnego konta; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0300
  program: lsof
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "4.99.4"
---

# lsof — otwarte pliki, gniazda i porty

## Kiedy `lsof`, a kiedy inny program

| Pytanie | Program |
|---|---|
| który mój proces trzyma plik albo port | `lsof -nPw …` |
| kto (dowolne konto) słucha na porcie | `ss -ltnp` (z sudo pokazuje cudze procesy) albo `sudo lsof -nPw -i :PORT` |
| skasowane pliki trzymane otwarte | `sudo lsof -nPw +L1` |
| procesy i ich zużycie | `ps`, `top` |
| na bieżąco, jakie pliki otwierają procesy | `opensnoop.bt` (alias `bpftrace`) |

## Zasady

1. Zawsze `-n` (bez odwzorowania adresów na nazwy) i `-P` (numery portów zamiast nazw usług). Bez nich
   `lsof` czeka na DNS i potrafi trwać minutami.
2. Zawsze `-w`. Na danaco-nexus każde wywołanie bez niego wypisuje kilkadziesiąt ostrzeżeń
   „can't stat() overlay/nsfs file system” od kontenerów Dockera i montowań `/root`. Są nieszkodliwe.
3. Bez roota widać tylko procesy własnego konta. Pusty wynik nie znaczy, że nikt pliku nie trzyma.
4. Warunki łączy się przez `-a` (AND). Bez `-a` `lsof -p PID -i` zwraca sumę (OR).
5. `+D katalog` przechodzi drzewo rekurencyjnie i jest wolne; na dużych drzewach użyj `+d` (jeden
   poziom) albo podaj konkretny plik.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-p PID` | pliki procesu |
| `-u konto` | pliki procesów konta |
| `-i :PORT`, `-iTCP:PORT -sTCP:LISTEN` | gniazda na porcie, tylko nasłuchujące |
| `-i @adres` | połączenia z adresem |
| `-d 0-2`, `-d 7` | wybrane deskryptory |
| `+L1` | pliki skasowane, ale otwarte (licznik dowiązań 0) |
| `+D kat`, `+d kat` | pliki w drzewie / w katalogu |
| `-t` | same PID-y (do `kill`) |
| `-F pcn` | wyjście do parsowania (p PID, c polecenie, n nazwa) |
| `-a` | iloczyn warunków |

## Przepisy

### Przepis 1. Kto trzyma otwarty plik

```bash przepis
exec 7>trzymany.txt
lsof -nPw -a -p $$ -d 7
exec 7>&-
# oczekiwane: trzymany.txt
```

### Przepis 2. Który proces słucha na porcie

```bash przepis
python3 -m http.server 18765 --bind 127.0.0.1 >/dev/null 2>&1 & S=$!
for i in $(seq 50); do lsof -nPw -iTCP:18765 -sTCP:LISTEN >/dev/null && break; sleep 0.1; done
lsof -nPw -iTCP:18765 -sTCP:LISTEN
kill "$S"
# oczekiwane: (LISTEN)
# oczekiwane: python3
```

### Przepis 3. Same PID-y do zatrzymania procesu

```bash przepis
python3 -m http.server 18766 --bind 127.0.0.1 >/dev/null 2>&1 & S=$!
for i in $(seq 50); do lsof -nPw -t -iTCP:18766 -sTCP:LISTEN >/dev/null && break; sleep 0.1; done
[ "$(lsof -nPw -t -iTCP:18766 -sTCP:LISTEN)" = "$S" ] && echo pid-zgodny
kill "$S"
# oczekiwane: pid-zgodny
```

### Przepis 4. Skasowany plik nadal zajmuje miejsce

```bash przepis
python3 -c "import tempfile, subprocess, os
f = tempfile.TemporaryFile(dir='.')   # plik bez nazwy w katalogu, licznik dowiązań 0
f.write(b'0' * 5242880); f.flush()
subprocess.run(['lsof', '-nPw', '-a', '-p', str(os.getpid()), '+L1'])" | awk '/deleted/ {print "skasowany-otwarty", $7}'
# oczekiwane: skasowany-otwarty 5242880
```

Miejsce wraca dopiero po zamknięciu pliku przez proces (restart procesu albo jego zakończenie).
Na całym serwerze: `sudo lsof -nPw +L1`, odfiltrowując `/dev/zero`, `/dev/shm` i `memfd` (pamięć
współdzielona baz i przeglądarek, nie pliki na dysku).

### Przepis 5. Wyjście do parsowania w skrypcie

```bash przepis
exec 7>parsowany.txt
lsof -nPw -a -p $$ -d 7 -F n | sed -n 's/^n//p' | xargs basename
exec 7>&-
# oczekiwane: parsowany.txt
```

### Przepis 6. Wszystkie konta: kto trzyma port albo skasowane pliki

```bash przepis-bez-uruchomienia
# powód: wymaga sudo (procesy innych kont)
sudo lsof -nPw -iTCP:443 -sTCP:LISTEN
sudo lsof -nPw +L1 | awk 'NR>1 && $NF ~ /^\// && $0 !~ /\/dev\/(zero|shm)|memfd/' | sort -k7 -rn | head
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dziesiątki wierszy „WARNING: can't stat()” | montowania Dockera i `/root` | `-w` |
| wywołanie trwa minutami | odwzorowanie nazw DNS | `-nP` |
| pusty wynik dla zajętego portu | port trzyma proces innego konta | `ss -ltnp`, `sudo lsof` |
| za dużo wyników przy `-p` i `-i` | warunki łączone przez OR | `-a` |
| `df` 100%, `du` mniej | skasowane otwarte pliki | `+L1` (przepis 4) |

## Powiązane programy

`ss` (porty i połączenia), `ps` (procesy), `df` i `du` (miejsce), `fuser` (PID-y trzymające plik),
`opensnoop.bt` (otwieranie plików na żywo).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lsof` · danaco-id-0300 · plik `SKILL.md`
