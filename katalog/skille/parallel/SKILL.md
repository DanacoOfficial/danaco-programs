---
name: parallel
description: "Uruchamia to samo polecenie równolegle na wielu plikach, wierszach albo argumentach z limitem zadań, zachowaniem kolejności, dziennikiem zadań, wznowieniem nieudanych i zatrzymaniem po pierwszym błędzie (GNU parallel 20240222, także sem i parsort). Używaj zawsze, gdy pętla for przetwarza dziesiątki lub setki plików po kolei, trzeba przekonwertować, skompresować albo przeanalizować cały katalog na kilku rdzeniach, ograniczyć liczbę równoczesnych zadań w skryptach albo powtórzyć tylko te zadania partii, które się nie udały."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0316
  program: parallel
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "20240222"
---

# parallel

GNU parallel rozdziela niezależne zadania na procesy: argumenty z `:::`, z pliku (`::::`, `-a`)
albo ze stdin (wiersz = zadanie). W odróżnieniu od `xargs -P` ma podstawienia w dowolnym miejscu
polecenia, kolejność wyjścia (`-k`), dziennik zadań (`--joblog`), wznowienie (`--resume-failed`)
i wyniki każdego zadania w osobnych plikach (`--results`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `parallel` → nakładka `/danaco-nexus/danaco-programs/bin/parallel` (pakiet Ubuntu w `narzedzia-systemowe/parallel-pv/program`) |
| wersja | GNU parallel 20240222 |
| stan | `PARALLEL_HOME` = `$DANACO_KONTO/parallel` (semafory `sem`, potwierdzenie cytowania) — ustawia nakładka |
| kod wyjścia | liczba nieudanych zadań (do 100); 0 wszystko udane |
| polecenia pakietu | `sem`, `parsort`, `parcat`, `niceload`, `parset`, `env_parallel*`, `sql` — opisuje je ten skill |

**Limit zadań na współdzielonym serwerze:** zawsze podawaj `-j`. Bez niego parallel startuje tyle
zadań, ile wątków ma maszyna (32), a obok pracują inne sesje. Lekkie zadania: `-j4`–`-j8`; programy
wielowątkowe (ffmpeg, modele): `-j1`–`-j2` i ograniczenie wątków wewnątrz programu, bo `-j8` × 8
wątków to 64 wątki na 32 rdzeniach. Partie dłuższe niż minuta: `nice -n 10`.

Kiedy co innego: prosta lista z `find -print0` bez potrzeby kolejności i dziennika — `xargs -0 -P4`;
zadania zależne od siebie — `make` albo `just`; postęp strumienia danych — `pv`; jedno długie
zadanie w tle — `tmux`; pomiar czasu polecenia — `hyperfine`.

## Podstawienia

| Zapis | Dla `a/b/zdjecie.png` |
|---|---|
| `{}` | `a/b/zdjecie.png` |
| `{.}` | `a/b/zdjecie` |
| `{/}` | `zdjecie.png` |
| `{//}` | `a/b` |
| `{/.}` | `zdjecie` |
| `{#}` | numer zadania |

`:::` po `:::` daje iloczyn list (`a 1, a 2, b 1, b 2`), `:::+` paruje pozycyjnie (`a 1, b 2`).

## Przepisy

### Podstawienia i próba na sucho

```bash przepis
# opcja-spoza-pomocy: --dry-run — man parallel (pełna lista opcji), sprawdzone uruchomieniem
parallel -j2 -k echo {} {.} {/} {//} {/.} ::: a/b/x.txt
parallel -j2 --dry-run 'convert {} {.}.webp' ::: foto1.png foto2.png
# oczekiwane: a/b/x.txt a/b/x x.txt a/b x
# oczekiwane: convert foto2.png foto2.webp
```

`--dry-run` wypisuje polecenia bez uruchamiania — rób to przy każdym nowym wzorcu, zanim puścisz
go na setki plików.

### Nazwy ze spacjami z find, kolejność i oznaczanie wyników

```bash przepis
mkdir -p f && touch "f/umowa nr 1.txt" f/aneks.txt
# opcja-spoza-pomocy: --tag — man parallel, sprawdzone uruchomieniem
find f -name '*.txt' -print0 | sort -z | parallel -0 -j2 -k 'echo [{/}]'
parallel -j2 -k --tag 'echo ma {}' ::: a b
# oczekiwane: [umowa nr 1.txt]
# oczekiwane: a	ma a
```

Nigdy `ls | parallel` przy nazwach od klienta: `-0` z `find -print0` przenosi każdą nazwę bez
rozbijania. Bez `-k` wyniki przychodzą w kolejności zakończenia, nie startu.

### Dziennik zadań i ponowienie tylko nieudanych

```bash przepis
# opcja-spoza-pomocy: --joblog — man parallel, sprawdzone uruchomieniem
# opcja-spoza-pomocy: --resume-failed — man parallel, sprawdzone uruchomieniem
parallel -j2 --joblog log.tsv 'exit $(( {} == 2 ? 5 : 0 ))' ::: 1 2 3 || echo "nieudanych: $?"
awk -F'\t' 'NR>1 && $7!=0 {print "blad:", $9}' log.tsv
parallel -j2 --joblog log.tsv --resume-failed 'echo ponowione {}' ::: 1 2 3
# oczekiwane: nieudanych: 1
# oczekiwane: blad: exit $(( 2 == 2 ? 5 : 0 ))
# oczekiwane: ponowione 2
```

W dzienniku kolumna 7 to kod wyjścia, 9 polecenie. `--resume-failed` dopasowuje zadania po numerze
kolejnym, więc lista wejściowa musi być ta sama co w pierwszym przebiegu.

### Zatrzymanie partii po pierwszym błędzie

```bash przepis
touch jest1 jest3
parallel -j1 --halt now,fail=1 'test -f {} && echo OK {}' ::: jest1 brak jest3 2>/dev/null || echo "kod=$?"
# oczekiwane: OK jest1
# oczekiwane: kod=1
```

Zadanie `jest3` nie wystartowało. `--halt soon,fail=1` pozwala dokończyć zadania już uruchomione.

### Wyniki każdego zadania osobno

```bash przepis
parallel -j2 --results wyniki 'echo z {}; echo ostrzezenie {} >&2' ::: a b
cat wyniki/1/b/stdout
find wyniki -name stderr -size +0 | wc -l
# oczekiwane: z b
# oczekiwane: 2
```

Struktura `wyniki/1/<argument>/{seq,stdout,stderr}` — po dużej partii `find … -name stderr -size +0`
wskazuje zadania, które coś zgłosiły.

### Semafor sem: limit równoczesnych zadań w pętli powłoki

```bash przepis
for i in 1 2 3; do sem --id "proba-$$" -j2 "sleep 0.2; echo zadanie $i"; done
sem --id "proba-$$" --wait
echo koniec
# oczekiwane: zadanie 3
# oczekiwane: koniec
```

`sem` to `parallel --semaphore`: każde wywołanie czeka, aż zwolni się miejsce, a `--wait` czeka na
wszystkie. Nadawaj własne `--id`, bo semafory są wspólne dla konta.

## Typowe zastosowania

```bash
find zdjecia -name '*.png' -print0 | nice -n 10 parallel -0 -j4 'cwebp -q 82 {} -o {.}.webp'
find skany -name '*.png' -print0 | parallel -0 -j2 'OMP_THREAD_LIMIT=2 tesseract {} {.} -l pol'
parallel -j4 --joblog pobrania.tsv 'curl -sfo {/} {}' :::: adresy.txt   # opcja-spoza-pomocy: --joblog — man parallel
printf 'z\nb\na\n' | parsort          # sortowanie dużych plików równolegle, wynik jak sort
```

## Pomiar skalowania (gzip 32 plików po 11 MB, 32 wątki)

| `-j` | czas | przyspieszenie |
|---|---|---|
| 1 | 15,2 s | 1× |
| 4 | 3,5 s | 4,3× |
| 8 | 2,0 s | 7,6× |
| 32 | 0,96 s | 15,8× |

Do 8 zadań przyrost jest prawie liniowy, powyżej 16 maleje (SMT, wspólny dysk, cudze procesy), a
koszt dla innych rośnie liniowo — stąd zalecane `-j4`–`-j8`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| partia stoi bez komunikatu | `--load` albo `--memfree` liczą cały serwer (load ~40) | stałe `-j` i `nice` |
| `cannot open /dev/tty` | `--bar` bez terminala | `--joblog` albo `--eta` w terminalu |
| nazwy rozbite na spacjach | `ls \|` albo brak `-0` | `find -print0 \| parallel -0` |
| wyniki pomieszane | kolejność zakończenia | `-k`, `--tag` |
| notka o cytowaniu w wyjściu | pierwsze uruchomienie na nowym koncie | `--will-cite` |
| `parset only works if it is a function` | `parset` i `env_parallel` to funkcje powłoki | `. /danaco-nexus/danaco-programs/narzedzia-systemowe/parallel-pv/program/usr/bin/env_parallel.bash` (nie nakładka z `bin/`, która robi `exec`) |
| liczby z przecinkiem w `printf` | polskie locale | `LC_NUMERIC=C printf …` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `parallel` · danaco-id-0316 · plik `SKILL.md`
