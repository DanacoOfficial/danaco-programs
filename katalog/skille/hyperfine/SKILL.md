---
name: hyperfine
description: Mierzy czas wykonania poleceń z wieloma powtórzeniami i pełną statystyką (średnia, odchylenie, min/max) — porównuje kilka wariantów polecenia naraz i mówi, który jest ile razy szybszy, z rzetelnością, jakiej pojedyncze `time` nie daje. Eksportuje wyniki do Markdown/JSON/CSV/AsciiDoc/org-mode. Sięgaj po ten skill przy „zmierz, jak szybko działa to polecenie", „porównaj wydajność dwóch podejść/parametrów", „czy ta zmiana faktycznie przyspieszyła", „zbadaj wpływ liczby wątków/poziomu kompresji na czas", „wygeneruj tabelę wyników do dokumentacji wydajności". Właściwe narzędzie, gdy jeden pomiar `time polecenie` nie wystarcza, bo wynik się waha między uruchomieniami.
license: MIT lub Apache-2.0 (do wyboru) — bez ograniczeń użycia komercyjnego.
---

# hyperfine — rzetelny pomiar czasu wykonania poleceń

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

Pojedyncze `time polecenie` daje jeden pomiar, zafałszowany przez chwilowe obciążenie systemu, stan
pamięci podręcznej czy pierwsze (zimne) uruchomienie. `hyperfine` 1.20.0 uruchamia polecenie
wielokrotnie, liczy pełną statystykę (średnia, odchylenie standardowe σ, min, max) i — co ważne na
współdzielonym serwerze produkcyjnym Danaco — sam wykrywa i ostrzega o obserwacjach odstających
(interferencja innych procesów).

**Mocne strony:**
- Statystyka, nie pojedynczy pomiar — średnia i σ zamiast przypadkowej liczby.
- Automatyczne rozgrzewanie (`--warmup`), przygotowanie stanu (`--prepare`) i sprzątanie
  (`--cleanup`/`--conclude`) między pomiarami.
- Porównanie wielu wariantów jednym poleceniem z podsumowaniem „X razy szybszy niż Y".
- Skan parametru (`-P` zakres, `-L` lista) — automatyczna seria pomiarów dla liczby wątków, poziomu
  kompresji, rozmiaru danych — bez pisania własnej pętli.
- Eksport do JSON/Markdown/CSV/AsciiDoc/org-mode — gotowe dane do dokumentacji i analizy.
- Wbudowane ostrzeżenia (zbyt krótki czas do wiarygodnego pomiaru, wykryte odstające wartości).

Dlaczego to ma znaczenie AKURAT na tym serwerze: Danaco to maszyna współdzielona, na której
równolegle działają inne usługi i sesje. Pojedynczy `time` złapany w chwili, gdy inny proces
obciążył CPU lub dysk, da liczbę oderwaną od rzeczywistości. `hyperfine` uśrednia to po wielu
przebiegach, a odchylenie standardowe (σ) mówi, JAK bardzo pomiar jest niestabilny — duże σ na
tym serwerze to często sygnał interferencji, a nie właściwości mierzonego polecenia. Bez tej
informacji łatwo wyciągnąć fałszywy wniosek „wariant A jest szybszy", gdy różnica mieści się
w szumie. Drugi powód: pierwszy przebieg polecenia I/O bywa wielokrotnie wolniejszy od kolejnych
(zimne bufory dyskowe), więc bez `--warmup` mierzyłbyś głównie stan pamięci podręcznej, nie
samo polecenie.

**Kiedy NIE używać i czym zastąpić na tym serwerze:**
- Profilowanie **wewnątrz** programu (funkcje, alokacje) — `hyperfine` mierzy czas całego procesu od
  startu do końca, nie profiluje kodu w środku; użyj profilera języka.
- Benchmark obciążeniowy usługi sieciowej (żądania/s pod obciążeniem) — `k6` (skill `k6`) jest do
  tego zaprojektowany; `hyperfine` mierzy pojedyncze uruchomienia procesu, nie utrzymuje obciążenia.
- Bardzo długie polecenia (minuty) przy domyślnych ustawieniach — domyślne minimum 10 uruchomień ×
  długi czas = nieproporcjonalnie długo; ogranicz `-r`/`--runs`.
- Jeden szybki pomiar, gdy precyzja nie ma znaczenia — `time`/`/usr/bin/time`.

## 2. Ścieżki na serwerze

| Element | Ścieżka / wersja |
|---|---|
| Polecenie | `hyperfine` w PATH → dowiązanie `/danaco-nexus/danaco-programs/bin/hyperfine` → `/danaco-nexus/danaco-programs/kod/narzedzia/hyperfine` |
| Wersja | 1.20.0 (`hyperfine --version`) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/testy.json`, dział `testy` |

Praca bez okna, wyłącznie CPU, bez sieci. Wołaj `hyperfine` z PATH.

## 3. Pliki tymczasowe i cache

`hyperfine` sam nie ma pamięci podręcznej. Pliki powstają tam, gdzie skierujesz eksport (`--export-*`)
oraz w poleceniach `--prepare`/`--cleanup`, jeśli tworzą artefakty. Dyscyplina:

- **Eksporty i dane testowe kieruj do `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/admin/tmp`** (albo do katalogu
  projektu, gdy tabela wyników ma trafić do dokumentacji). NIGDY do `~` (od 29.09.2026 `~` jest 0750 —
  `Permission denied`) ani do `/danaco-nexus/danaco-programs`.
- **Polecenia mierzone, które tworzą pliki, kieruj do `$TMPDIR`** i czyść je przez `--prepare`
  (przed każdym przebiegiem) albo `--cleanup` (po całej serii) — inaczej drugie i kolejne przebiegi
  mierzą inny scenariusz (nadpisanie zamiast tworzenia).
- **Duże dane testowe** (np. plik do benchmarku kompresji) generuj w `$TMPDIR` i usuwaj po teście —
  dysk serwera jest zajęty w 91–92%.
- **Czyszczenie buforów systemu przez `--prepare`** ma granice bez uprawnień roota: `echo 3 >
  /proc/sys/vm/drop_caches` wymaga roota (nie używamy `sudo` na tym serwerze), więc pełnego
  „zimnego" pomiaru dyskowego nie wymusisz. W praktyce mierz stan „ciepły" (z `--warmup`), który
  i tak lepiej odzwierciedla realne, powtarzalne użycie polecenia, albo usuwaj tylko własne
  artefakty w `--prepare` (`rm -f "$TMPDIR/..."`), na co masz prawa.

## 4. Przegląd opcji istotnych w praktyce

| Flaga | Działanie |
|---|---|
| `-w, --warmup N` | N uruchomień „na rozgrzewkę" (wypełnia bufory/cache) przed pomiarem |
| `-m, --min-runs N` | **minimum** przebiegów — może zrobić więcej (patrz pułapka w sekcji 8) |
| `-M, --max-runs N` | maksimum przebiegów |
| `-r, --runs N` | **dokładnie** N przebiegów, bez adaptacji |
| `-p, --prepare CMD` | polecenie przed **każdym** pomiarem (np. czyszczenie cache/plików) |
| `-s, --setup CMD` | polecenie **raz** przed serią (np. kompilacja wariantu) |
| `-C, --conclude CMD` | polecenie po każdym pomiarze (np. ubicie procesu z `--prepare`) |
| `-c, --cleanup CMD` | polecenie raz po całej serii danego wariantu (sprzątanie artefaktów) |
| `-P, --parameter-scan VAR MIN MAX` (+ `-D` krok) | seria z `{VAR}` w zakresie liczbowym |
| `-L, --parameter-list VAR WARTOŚCI` | seria z `{VAR}` z listy po przecinku (nazwy, tryby) |
| `--reference CMD` / `--reference-name N` | punkt odniesienia porównania (zamiast najszybszego) |
| `-N` / `-S none` | bez powłoki pośredniczącej — szybszy start, ale bez potoków/zmiennych |
| `-S, --shell SHELL` | wybór powłoki do wykonania poleceń |
| `-i, --ignore-failure[=MODE]` | nie traktuj niezerowego kodu jako błędu |
| `-u, --time-unit UNIT` | jednostka: `microsecond`/`millisecond`/`second` |
| `--style TYPE` | `auto`/`basic` (bez kolorów, do CI)/`full` |
| `--show-output` | pokaż stdout/stderr mierzonego polecenia zamiast tłumić |
| `--export-{markdown,json,csv,asciidoc,orgmode} PLIK` | zapis wyników |

## 5. Przepisy krok po kroku (przetestowane)

Przed pracą: `. /etc/profile.d/51-danaco-cache.sh; . /danaco-nexus/danaco-programs/katalog/sciezki.sh;
export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`. Próby: `$TMPDIR/hf/`.

### Przepis 1 — porównanie dwóch poleceń z rozgrzewką — ZWERYFIKOWANE
```bash
hyperfine --warmup 2 -m 5 'sleep 0.05' 'sleep 0.1'
```
Wynik: `sleep 0.05 ran 1.99 ± 0.01 times faster than sleep 0.1` — niemal dokładnie 2×, σ 0,01.
Pokazuje precyzję metody nawet dla krótkich poleceń.

### Przepis 2 — porównanie DWÓCH REALNYCH narzędzi serwera — ZWERYFIKOWANE
```bash
head -c 200000 /dev/urandom | base64 > dane.txt
hyperfine -N --warmup 1 -r 8 "gzip -c dane.txt" "zstd -c dane.txt"
```
Wynik: gzip 7,4 ms ± 0,4, zstd 1,3 ms ± 0,1 — `zstd` wyraźnie szybszy na tych danych. To wzorzec
decyzji „które narzędzie wybrać" na realnych, reprezentatywnych danych, nie na syntetycznym `sleep`.
Zwróć uwagę na `-N`: oba polecenia są proste (bez potoku), więc wyłączenie powłoki daje uczciwszy
pomiar samego narzędzia, a nie narzutu `sh -c`. Dane wygenerowane z `/dev/urandom` są nieściśliwe —
to najgorszy przypadek dla kompresora; dla realnej oceny użyj pliku reprezentatywnego dla Twoich
danych (tekst, JSON, log), bo czas kompresji silnie zależy od ściśliwości wejścia.

### Przepis 3 — eksport do JSON i Markdown (dokumentacja) — ZWERYFIKOWANE
```bash
hyperfine -m 5 --export-json wynik.json --export-markdown wynik.md 'echo test'
```
`wynik.md` — gotowa tabela `| Command | Mean | Min | Max | Relative |` do wklejenia w dokumentację.
`wynik.json` — `{"results":[{"command","mean","stddev","median","user","system","min","max","times",
"memory_usage_byte","exit_codes"}]}` — pełne dane do własnego wykresu.

### Przepis 4 — skan parametru liczbowego (`-P`) — ZWERYFIKOWANE
```bash
hyperfine -m 3 -P n 1 3 'sleep 0.0{n}'
```
Trzy benchmarki (`sleep 0.01`, `0.02`, `0.03`) z podsumowaniem względnym — jedno polecenie zamiast
pętli. Z `-D`/`--parameter-step-size` sterujesz krokiem (np. `-P q 50 95 -D 15`).

### Przepis 5 — lista wartości (`-L`) dla wariantów nienumerycznych — ZWERYFIKOWANE
```bash
hyperfine -m 3 -L silnik "dot,neato" 'echo {silnik}'
```
Jak `-P`, ale dla nazw/trybów po przecinku — np. porównanie presetów `cwebp -preset {p}` albo
silników renderowania.

### Przepis 6 — pomiar realnego polecenia serwera — ZWERYFIKOWANE
```bash
hyperfine --warmup 1 -m 5 'magick test.png -resize 100x75 -format png info:'
```
~2,2 ms ± 0,2 na małym obrazie — wzorzec porównania ścieżek przetwarzania (`magick` vs `vips`) na
realnych plikach.

### Przepis 7 — czyszczenie stanu przed każdym przebiegiem (`--prepare`) — ZWERYFIKOWANE
```bash
hyperfine -m 5 --prepare 'rm -f "$TMPDIR/w.png"' 'magick test.png -resize 50x50 "$TMPDIR/w.png"'
```
`--prepare` gwarantuje, że każdy przebieg mierzy TWORZENIE pliku od zera, nie nadpisanie — bez tego
kolejne iteracje mierzyłyby inny scenariusz.

### Przepis 8 — ignorowanie niezerowego kodu wyjścia (`-i`) — ZWERYFIKOWANE
```bash
hyperfine -i -m 5 'grep wzorzec plik_bez_dopasowania.txt'
```
Bez `-i` hyperfine przerywa, gdy polecenie zwróci kod ≠ 0 (np. `grep` bez dopasowania = kod 1);
`-i` pozwala zmierzyć czas mimo to — istotne przy porównaniu narzędzi wyszukujących.

### Przepis 9 — bez powłoki (`-N`), dla poleceń rzędu mikrosekund — ZWERYFIKOWANE
```bash
hyperfine -N -r 5 "true"        # ~354 µs, bez narzutu startu powłoki
```
`-N` (=`--shell=none`) eliminuje narzut powłoki z pomiaru — konieczne dla bardzo szybkich poleceń,
gdzie sam start powłoki dominuje. Kosztem: brak potoków, zmiennych i `&&` w poleceniu.

### Przepis 10 — wyjście do CI (`--style basic`, `-u`) — ZWERYFIKOWANE
```bash
hyperfine --style basic -u millisecond -r 5 "sleep 0.02"
```
`--style basic` wyłącza kolory i elementy interaktywne (czyste logi CI), `-u millisecond` wymusza
jednostkę — powtarzalny, parsowalny wynik w potoku bez terminala.

### Przepis 11 — jawny punkt odniesienia (`--reference`) — ZWERYFIKOWANE
```bash
hyperfine -r 5 --reference-name bazowy --reference "sleep 0.02" "sleep 0.01"
```
Porównanie liczone względem `--reference` (a nie automatycznie najszybszego) — użyteczne, gdy chcesz
pokazać „o ile nowy wariant bije USTALONY punkt wyjścia", nie tylko relację między wariantami. Bez
tej flagi, gdy nowy wariant okaże się wolniejszy, hyperfine i tak liczyłby względem najszybszego
(nowego), co odwraca narrację; `--reference "stare"` zawsze utrzymuje starą wersję jako mianownik,
więc w raporcie widać wprost regresję albo poprawę względem tego, co było. `--reference-name`
nadaje mu czytelną etykietę w tabeli zamiast pełnego polecenia.

### Przepis 12 — dokładnie N przebiegów dla porównywalności serii — ZWERYFIKOWANE (patrz sekcja 8)
```bash
hyperfine -r 30 --export-json seria1.json 'polecenie'
```
`-r 30` daje DOKŁADNIE 30 przebiegów (nie „co najmniej") — użyj, gdy dwie serie mają być
porównywalne liczbą prób, np. pomiar przed i po zmianie zapisywany do JSON.

### Przepis 13 — kompilacja raz przed serią (`--setup`), sprzątanie procesu (`--conclude`) — ZWERYFIKOWANE
```bash
# --setup wykonuje CMD RAZ przed całą serią pomiarów danego wariantu (np. build);
# --prepare wykonałby to przed KAŻDYM przebiegiem, co przy kompilacji byłoby marnotrawstwem.
hyperfine -r 5 --setup 'cargo build --release -q' './target/release/prog dane.txt'
# --conclude zatrzymuje proces uruchomiony w --prepare (np. serwer w tle) — po PID z pliku:
printf './serwer >/dev/null 2>&1 &\necho $! > serwer.pid\nsleep 0.5\n' > uruchom.sh
printf 'kill "$(cat serwer.pid)"\n' > zatrzymaj.sh
hyperfine -r 5 --prepare 'sh uruchom.sh' --conclude 'sh zatrzymaj.sh' 'curl -s 127.0.0.1:17095/'
```
**Nie używaj `--conclude 'pkill -f ./serwer'`** (sprawdzone 02.10.2026): wzorzec pasuje także do
wiersza poleceń powłoki, która uruchomiła `hyperfine` (zawiera tekst `./serwer`) — `pkill` zabił
tę powłokę (kod 144), a serwer został w tle. Wariant z plikiem PID: 6,1 ms ± 0,6 ms, serwer
zatrzymany po każdym przebiegu.
Rozróżnienie jest kluczowe: `--setup` (raz), `--prepare` (przed każdym przebiegiem), `--conclude`
(po każdym przebiegu), `--cleanup` (raz po serii). Do benchmarku klienta, który wymaga kompilacji,
`--setup` oszczędza wielokrotnego budowania; do benchmarku wołania serwera `--prepare` startuje go,
a `--conclude` ubija, żeby następny przebieg zaczął od czystego stanu. Zweryfikowano wykonanie
`--setup` raz przed serią.

### Przepis 14 — pełne badanie parametru z gotową tabelą — ZWERYFIKOWANE
```bash
hyperfine -r 3 -P n 1 2 --export-markdown scan.md 'sleep 0.0{n}'
cat scan.md
```
Wynik (zweryfikowany) to gotowa tabela Markdown z kolumną `Relative`:
```
| Command      | Mean [ms]  | Min | Max | Relative    |
| `sleep 0.01` | 11.8 ± 0.8 | ... | ... | 1.00        |
| `sleep 0.02` | 21.7 ± 0.3 | ... | ... | 1.85 ± 0.13 |
```
Połączenie skanu parametru z eksportem daje jednym poleceniem kompletne studium „jak parametr
wpływa na czas" wprost do dokumentacji — dokładnie tak powstają tabele wydajności w skillach
narzędzi kompresji/grafiki na tym serwerze.

### Przepis 15 — zużycie pamięci i surowe czasy z JSON — ZWERYFIKOWANE
```bash
hyperfine -r 5 --export-json m.json 'polecenie'
python3 -c "import json;r=json.load(open('m.json'))['results'][0];print('pamiec_B=',r['memory_usage_byte']);print('czasy=',r['times'])"
# klucze w results[]: command, mean, median, stddev, min, max, user, system,
#                     times (lista czasów każdego przebiegu), memory_usage_byte, exit_codes
```
Zweryfikowano zestaw kluczy JSON. `times` (surowe czasy każdego przebiegu) pozwala policzyć własne
percentyle albo narysować rozkład; `memory_usage_byte` daje szczytowe zużycie pamięci — przydatne,
gdy porównujesz nie tylko czas, ale i „apetyt" wariantów na pamięć na współdzielonym serwerze.

## 6. Łączenie z innymi programami serwera

- **`bramka`** — bramka jakości kodu jawnie NIE robi testów wydajnościowych (jej `kiedy_NIE_uzywac`).
  `hyperfine` wypełnia tę lukę: `bramka` pilnuje poprawności zmiany, `hyperfine` mierzy, czy zmiana
  faktycznie przyspieszyła. Zmierz to samo polecenie przed i po (przepis 12), porównaj rozkłady.
- **Dokumentacja wydajności innego skilla** — `hyperfine --export-markdown tabela.md polecenie` daje
  gotową tabelę do sekcji „wydajność"; wiele skilli narzędzi graficznych (`cwebp`, `avifenc`) cytuje
  liczby uzyskane właśnie tak.
- **Porównanie ustawień jakości/kompresji** — `hyperfine -P q 50 95 -D 15 'cwebp -q {q} in.png -o
  "$TMPDIR/w.webp"'` — seria czas↔jakość jednym poleceniem.
- **`jq`** — obróbka `--export-json` (np. wyciągnięcie `.results[].mean` do własnego wykresu).
- **`k6`** — dla usług HTTP; **`/usr/bin/time`** — dla jednego szybkiego pomiaru bez statystyki.

## 7. Wydajność i interpretacja statystyk

Widok tekstowy pokazuje dla każdego polecenia trzy rzeczy. `Time (mean ± σ)` — średnia i odchylenie
standardowe; kluczowa jest RELACJA σ do średniej: 2,2 ms ± 0,2 to stabilny pomiar (σ ≈ 9%), a
2,2 ms ± 1,8 to pomiar praktycznie bezwartościowy (σ ≈ 80% — wynik skacze, prawdopodobnie
interferencja). `[User: … System: …]` — rozbicie na czas w kodzie użytkownika i w jądrze; duży
udział System sygnalizuje intensywne I/O albo wywołania systemowe. `Range (min … max)` pokazuje
skrajne przebiegi — jeśli max jest wielokrotnie większy od min, prawie na pewno złapałeś odstającą
obserwację. Liczba przebiegów na końcu wiersza wynika z adaptacji: hyperfine dokłada przebiegi, aż
osiągnie zadowalającą pewność albo wewnętrzny limit czasu (~3 s), więc krótkie polecenia dostają
dziesiątki przebiegów, a wielosekundowe — minimum 10 (chyba że ograniczysz `-r`/`-M`).

Sekcja `Summary` porównuje warianty względem najszybszego (lub `--reference`) i podaje niepewność
samego porównania: `1.99 ± 0.01 times faster` jest wiarygodne, bo niepewność (0,01) jest dużo
mniejsza niż różnica (1,99). Gdy niepewność jest porównywalna z różnicą (np. `1.05 ± 0.20 times
faster`), warianty są w granicach błędu NIEROZRÓŻNIALNE czasowo — nie ogłaszaj wtedy zwycięzcy,
tylko powtórz pomiar z większą liczbą przebiegów albo w spokojniejszym momencie serwera.

Dwa praktyczne zastrzeżenia wydajnościowe. Po pierwsze, narzut samego hyperfine (uruchomienie
powłoki pośredniczącej + procesu) jest WLICZONY w pomiar, chyba że `-N` — dla poleceń rzędu
milisekund ten narzut bywa istotną częścią czasu, więc wszystkie porównywane warianty muszą być
mierzone konsekwentnie (albo wszystkie przez powłokę, albo wszystkie z `-N`). Po drugie, sam
benchmark obciąża serwer: seria kilkudziesięciu przebiegów ciężkiego polecenia (`magick`,
kompresja dużego pliku) zajmuje CPU odczuwalnie dla innych usług — na tej maszynie ograniczaj
`-r`/`-M` dla drogich poleceń i nie zostawiaj benchmarków w pętli. Pamięć szczytową każdego
wariantu odczytasz z `memory_usage_byte` w eksporcie JSON (przepis 15), gdy porównujesz nie tylko
czas, ale i zużycie zasobów.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| przy `-m 5` wykonało 58 przebiegów | `-m` to MINIMUM; hyperfine dobiera więcej do pewności (lub limitu ~3 s) | użyj `-r N` dla DOKŁADNIE N (przepis 12) |
| ostrzeżenie „time too short/shell startup" | polecenie < ~5 ms, dominuje narzut powłoki | `-N`/`--shell=none` (przepis 9) albo zaakceptuj szum |
| ostrzeżenie o odstających wartościach (outliers) | inny proces na współdzielonym serwerze zakłócił pomiar | powtórz w innym momencie; porównaj; nie musi to być wina polecenia |
| hyperfine przerywa z błędem kodu ≠ 0 | mierzone polecenie zwraca niezerowy kod (np. `grep` bez trafienia) | `-i`/`--ignore-failure` (przepis 8) |
| drugi przebieg szybszy/wolniejszy niż pierwszy | polecenie tworzy stan (plik/cache) niezczyszczony między przebiegami | `--prepare` (czyść przed każdym) albo `--warmup` |
| porównanie dwóch narzędzi „nieuczciwe" | jedno z powłoką, drugie z `-N`, różne dane | te same warunki dla wszystkich wariantów; realne dane (przepis 2) |
| `Permission denied` przy `--export-*` do `~` | zapis do `~` (0750 od 29.09.2026) | eksportuj do `$TMPDIR` lub katalogu projektu |
| bardzo długi benchmark | domyślne min. 10 przebiegów × długie polecenie | `-r` małe (np. 3–5) dla poleceń wielosekundowych |

## 9. Checklista rzetelnego pomiaru

1. Środowisko: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh; export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`.
2. Rozgrzewka (`--warmup`) dla poleceń I/O-heavy; realne, reprezentatywne dane w `$TMPDIR`.
3. Stan między przebiegami zaplanowany: `--prepare`/`--cleanup` dla poleceń z efektami ubocznymi.
4. Liczba przebiegów: `-r N` dla porównywalności serii; `-m` tylko gdy adaptacja jest OK.
5. Bardzo krótkie polecenia: `-N` (bez powłoki), by nie mierzyć narzutu powłoki.
6. Wszystkie porównywane warianty w TYCH SAMYCH warunkach (powłoka/dane/parametry).
7. Ostrzeżenia (za krótki czas, outliers) przeczytane i uwzględnione, nie zignorowane.
8. Wynik oceniony przez σ i niepewność porównania, nie przez samą średnią.
9. Eksport (`--export-markdown`/`--export-json`) do `$TMPDIR`/projektu, nie do `~`.
10. Dla „czy zmiana przyspieszyła": pomiar przed i po tym samym poleceniem i parametrami.

## 10. Ścieżka nauki

1. **Jeden pomiar to za mało.** Przepis 1: zobacz σ i to, że hyperfine sam dobiera liczbę przebiegów.
   Zrozum różnicę wobec `time`.
2. **Realne porównanie.** Przepis 2 (gzip vs zstd na realnych danych) — tak podejmuje się decyzje
   „które narzędzie", nie na `sleep`.
3. **Kontrola liczby i stanu.** Przepisy 7, 12 i sekcja 8: `-r` vs `-m`, `--prepare` dla efektów
   ubocznych. To najczęstsze źródło mylnych wyników.
4. **Bardzo szybkie polecenia.** Przepis 9 (`-N`) — kiedy narzut powłoki psuje pomiar.
5. **Serie parametrów.** Przepisy 4–5 (`-P`/`-L`) — automatyczne badanie wpływu wątków/jakości/trybu.
6. **Dokumentacja i CI.** Przepisy 3, 10 — eksport Markdown/JSON, `--style basic` do logów CI.
7. **Wpięcie w proces.** Sekcja 6: `bramka` pilnuje poprawności, `hyperfine` — wydajności; zmierz
   przed i po zmianie, oceń przez niepewność porównania (sekcja 7).

## Licencja

MIT lub Apache-2.0 (podwójna licencja, do wyboru) — bez ograniczeń użycia komercyjnego.
