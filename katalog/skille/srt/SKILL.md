---
name: srt
description: "Obrabia gotowe napisy SubRip (.srt) poleceniami biblioteki srt 3.5.3 przez rozdzielacz srt: przesunięcie czasu o stałą wartość albo liniowa korekta dryfu, usuwanie duplikatów, filtrowanie linii wzorcem Pythona, łączenie plików w napisy dwujęzyczne, naprawa źle sformatowanego pliku, dowolne przekształcenie treści funkcją lambda; skrypty paczki sprawdzają normy czytelności (42 znaki, 2 linie, 17 znaków/s) i naprawiają czasy plansz. Używaj zawsze, gdy trzeba przesunąć albo zsynchronizować napisy, oczyścić napisy z transkrypcji, zrobić napisy dwujęzyczne, usunąć tagi albo sprawdzić napisy przed oddaniem. Napisy z nagrania tworzą parakeet i whisperx, wypalanie w obraz ffmpeg, ścieżkę w MP4 MP4Box, w MKV mkvmerge."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1172
  program: srt
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "3.5.3"
---

# srt — obróbka napisów SubRip

`srt` (`/danaco-nexus/danaco-programs/bin/srt`) to rozdzielacz pakietu Pythona `srt` 3.5.3 ze
środowiska `wideo/manim/srodowisko`: `srt deduplicate …` uruchamia `srt-deduplicate`. Wszystkie osiem
poleceń `srt-*` jest też w `bin/` jako polecenia pakietu. Operacje są czysto tekstowe i natychmiastowe.

## Polecenia

| Polecenie | Działanie |
|---|---|
| `srt fixed-timeshift --seconds N` | przesuwa wszystkie plansze o N s (ujemne usuwa plansze, które spadłyby przed 0) |
| `srt linear-timeshift --f1 --f2 --t1 --t2` | liniowa korekta dryfu z dwóch punktów |
| `srt deduplicate [-t MS]` | usuwa powtórzone plansze w oknie czasu (domyślnie 5000 ms) |
| `srt lines-matching -f 'lambda line: …' [-v] [-s]` | zostawia linie (z `-s` całe plansze) spełniające warunek; `-v` odwraca |
| `srt mux -i a.srt -i b.srt [-t]` | łączy pliki; `-t` ustawia pierwszy plik u góry kadru (`{\an8}`) |
| `srt normalise [--ignore-parsing-errors]` | przepisuje plik do poprawnego SRT i numeruje od 1 |
| `srt process -f 'lambda sub: …' [-m modul]` | przekształca treść każdej planszy |
| `srt play` | wypisuje plansze w czasie rzeczywistym (czeka — nie używaj w skryptach) |

Wspólne opcje: `-i` wejście (domyślnie stdin), `-o` wyjście (domyślnie stdout), `-p` zmiana w miejscu,
`-e` kodowanie (domyślnie utf8), `--no-strict` dopuszcza puste linie. Polecenia składają się w potok:
`srt normalise -i brzydki.srt | srt deduplicate -o czysty.srt`.

## Normy dobrych napisów

| Cecha | Norma |
|---|---|
| długość linii | ≤ 42 znaki (pion 9:16: ≤ 32) |
| liczba linii | ≤ 2 |
| prędkość czytania | ≤ 15–17 znaków/s (dzieci ≤ 12) |
| czas planszy | 1–7 s |
| przerwa między planszami | ≥ 80 ms (2 klatki przy 25 kl./s) |
| łamanie | po interpunkcji, bez jednoliterowych wyrazów (a, i, w, z) na końcu linii |

Napisy z `whisperx --max_line_width 42` dały 18 uwag (linie 44–51 znaków, przerwy 20–61 ms); te same
słowa przez `srt_ze_slow.py` ze skilla `whisperx` — 1 uwagę.

## Przepisy

### Przepis 1. Przesunięcie o stałą wartość

```bash przepis
printf '1\n00:00:01,000 --> 00:00:02,500\nWitaj w Danaco.\n\n2\n00:00:03,000 --> 00:00:04,000\nDrugie zdanie.\n' > we.srt
srt fixed-timeshift -i we.srt -o plus5.srt --seconds 5
srt fixed-timeshift -i we.srt -o minus2.srt --seconds -2 2>/dev/null
sed -n 2p plus5.srt
grep -c -- '-->' minus2.srt
# oczekiwane: 00:00:06,000 --> 00:00:07,500
# oczekiwane: 1
```

Ujemne przesunięcie **usuwa** plansze, które zaczęłyby się przed zerem (`Skipped subtitle at index 1`),
zamiast przyciąć je do 0 — tu z dwóch plansz została jedna.

### Przepis 2. Liniowa korekta dryfu

```bash przepis
printf '1\n00:00:10,000 --> 00:00:11,000\nPoczątek.\n\n2\n00:01:40,000 --> 00:01:41,000\nKoniec.\n' > we.srt
srt linear-timeshift -i we.srt -o wy.srt --f1 00:00:10,000 --t1 00:00:10,500 --f2 00:01:40,000 --t2 00:01:42,000
grep -- '-->' wy.srt
# oczekiwane: 00:00:10,500 -->
# oczekiwane: 00:01:42,000 -->
```

Gdy napisy zgadzają się na początku i rozjeżdżają pod koniec (inna liczba klatek na sekundę źródła),
podaj dwa punkty: czas w pliku (`--f1`, `--f2`) i czas właściwy (`--t1`, `--t2`). Gdy punktów nie znasz,
synchronizuj do dźwięku (`ffsubsync` w `python-wideo`).

### Przepis 3. Duplikaty, filtr i usunięcie tagów

```bash przepis
printf '1\n00:00:01,000 --> 00:00:02,000\n<i>Witaj w Danaco.</i>\n\n2\n00:00:04,000 --> 00:00:05,000\nPowtórzenie.\n\n3\n00:00:04,200 --> 00:00:05,000\nPowtórzenie.\n' > we.srt
srt deduplicate -i we.srt -t 1000 2>/dev/null | grep -c -- '-->'
srt process -i we.srt -m re -f 'lambda sub: re.sub("<[^<]+?>", "", sub)' | sed -n 3p
srt lines-matching -i we.srt -f 'lambda line: "Danaco" in line' | grep -c -- '-->'
# oczekiwane: 2
# oczekiwane: Witaj w Danaco.
# oczekiwane: 1
```

`-t` to okno w milisekundach: domyślne 5000 ms scali też różne plansze o tej samej treści, dlatego przy
napisach z rozpoznawania mowy podawaj okno 500–1000 ms. `lines-matching` bez `-s` sprawdza każdą linię
osobno i z planszy dwuliniowej zostawia tylko pasującą linię.

### Przepis 4. Napisy dwujęzyczne

```bash przepis
printf '1\n00:00:01,000 --> 00:00:02,000\nDzień dobry.\n' > pl.srt
printf '1\n00:00:01,000 --> 00:00:02,000\nGood morning.\n' > en.srt
srt mux -i pl.srt -i en.srt -t -o dwa.srt
cat dwa.srt
# oczekiwane: {\an8}Dzień dobry.
# oczekiwane: Good morning.
```

Wynik ma plansze obu języków przeplecione w czasie. `-t` dodaje pierwszemu plikowi znacznik SSA
`{\an8}` (napis u góry kadru), więc odtwarzacz pokazuje oba języki naraz: jeden u góry, drugi na dole.
Odtwarzacze bez obsługi znaczników SSA pokażą `{\an8}` jako tekst — sprawdź docelowy odtwarzacz.

### Przepis 5. Kontrola norm i naprawa czasów

```bash przepis
printf '1\n00:00:01,000 --> 00:00:01,400\nKrótka plansza.\n\n2\n00:00:01,420 --> 00:00:03,000\nTa linia jest zdecydowanie dłuższa niż czterdzieści dwa znaki i\n' > we.srt
python3 "$SKILL_DIR/scripts/kontrola_srt.py" we.srt || echo "kod=$?"
/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/python "$SKILL_DIR/scripts/napraw_czasy.py" we.srt wy.srt
sed -n 2p wy.srt
# oczekiwane: kod=1
# oczekiwane: 00:00:01,000 --> 00:00:01,340
```

`kontrola_srt.py` (czysty Python) wypisuje uwagi i kończy się kodem 1; opcje `--znaki 32`, `--cps 15`,
`--linie`, `--min-s`, `--max-s`, `--przerwa`. `napraw_czasy.py` wydłuża plansze do 1 s i zostawia
80 ms przerwy bez nakładania — gdy następna plansza zaczyna się wcześniej, pierwszeństwo ma przerwa.
Za długich linii nie poprawia: tekst trzeba podzielić od nowa.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| mniej plansz po przesunięciu | ujemne `--seconds` usuwa plansze sprzed 0 | przesuń mniej albo popraw ręcznie |
| zniknęły różne plansze | domyślne okno deduplikacji 5 s | `-t 500` |
| skrypt wisi | `srt play` czeka w czasie rzeczywistym | nie używaj w automatyzacji |
| `Unknown command` z rozdzielacza | katalog `srt-*` poza PATH | wołaj `srt-<operacja>` z `bin/` |
| plik VTT albo ASS | biblioteka czyta tylko SRT | `ffmpeg -i we.vtt we.srt` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/kontrola_srt.py` | gdy napisy trzeba sprawdzić względem norm przed oddaniem (przepis 5) |
| `scripts/napraw_czasy.py` | gdy plansze są za krótkie albo nachodzą na siebie (przepis 5) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `srt` · danaco-id-1172 · plik `SKILL.md`
