---
name: narzedzia-plikow-uzupelniajace
description: "Dwa uzupełniające narzędzia plikowe na serwerze Danaco — `b3sum` (sumy kontrolne BLAKE3, wielowątkowo, wielokrotnie szybciej niż SHA-256 na dużych plikach, z `--check`, `--length`, `--raw`) oraz `unar`/`lsar` (silnik XADMaster: rozpakowanie i podgląd rzadkich/starych archiwów — LZH, ARJ, StuffIt, stare RAR, ZIP — z poprawnym kodowaniem nazw, także polskich). Sięgaj po ten skill przy „policz/zweryfikuj sumę kontrolną (integralność) plików\", „szybszy hash niż sha256sum\", „rozpakuj nietypowe/stare archiwum\", „podejrzyj zawartość archiwum bez rozpakowania\", „archiwum z krzaczącymi się polskimi nazwami\". Do popularnych archiwów (zip/tar/7z) wystarczą `7z`/`unzip`/`tar`."
---

# b3sum + unar/lsar — sumy kontrolne BLAKE3 i rozpakowywanie rzadkich archiwów

## 1. Do czego służą, kiedy sięgać, a kiedy nie

Dwa niezależne narzędzia zebrane w jednym skillu, bo oba to „uzupełniające" operacje plikowe:
- **`b3sum`** — liczy sumy kontrolne **BLAKE3**, wielowątkowo. Format wyjścia jak `sha256sum`
  (`<hash>  <nazwa>`), z weryfikacją wsadową `--check`, ale znacznie szybszy na dużych plikach i z
  dowolną długością skrótu (`--length`).
- **`unar`/`lsar`** — rozpakowanie (`unar`) i podgląd (`lsar`) archiwów silnikiem XADMaster, w tym
  formatów, których nie obsłużą typowe narzędzia: LZH, ARJ, StuffIt, stare warianty RAR — z poprawnym
  odczytem kodowania nazw (także polskich).

**Kiedy sięgać:**
- Integralność plików/eksportów (manifest sum, weryfikacja po transferze) — `b3sum`, zwłaszcza dla dużych plików.
- Rzadkie/stare archiwum albo archiwum z „krzaczącymi się" nazwami (złe kodowanie) — `unar`/`lsar`.

**Kiedy NIE używać i czym zastąpić:**
- **Zgodność z istniejącym łańcuchem SHA** (podpisy, znane sumy referencyjne) → `sha256sum`; BLAKE3 to
  inny algorytm, sum nie da się porównać między nimi.
- **Popularne archiwa** (zip, tar, 7z, gzip) → `7z`/`unzip`/`tar` są standardem i zwykle wystarczają;
  `unar` sięga tam, gdzie tamte zawodzą (egzotyczne formaty, złe kodowanie nazw).
- **Kryptograficzny podpis/uwierzytelnienie** → to zadanie podpisów (GPG/minisign), nie samej sumy
  kontrolnej; b3sum daje integralność, nie autentyczność.

**Po co to na tym serwerze.** Dwa realne zastosowania. Pierwsze: przy oddawaniu paczki materiałów
klientowi (PDF-y, grafiki, wideo) dołączasz manifest sum BLAKE3, żeby odbiorca mógł potwierdzić, że nic
nie uszkodziło się w transferze — b3sum liczy to na dużych plikach graficznych/wideo w ułamku czasu, jaki
zająłby SHA-256. Drugie: gdy dostajesz od klienta archiwum, którego `7z`/`unzip` nie chce otworzyć albo
otwiera z „krzaczkami" zamiast polskich nazw, `unar` (silnik XADMaster) rozpakowuje egzotyczne i stare
formaty z poprawnym kodowaniem. To narzędzia „ostatniej szansy" i kontroli jakości transferu — nie
codzienne (od tego są `tar`/`7z`/`sha256sum`), ale nieocenione, gdy standardowe zawodzą.

**Różnica BLAKE3 vs SHA-256, którą trzeba rozumieć.** Obie dają skrót o wyglądzie „ciągu hex", ale to
różne funkcje — suma BLAKE3 pliku jest zupełnie inna niż jego suma SHA-256 i nie ma sensu ich porównywać.
BLAKE3 wybieraj dla szybkości i integralności wewnętrznej (Twój manifest, Twoja weryfikacja); SHA-256
zostaje, gdy musisz dopasować się do cudzych, istniejących sum referencyjnych albo łańcucha podpisów.

## 2. Ścieżki na serwerze

```
b3sum --version    # b3sum 1.8.2
unar --version     # v1.10.8   (silnik XADMaster)
lsar --version     # v1.10.8
```

Wszystkie to **pakiety systemowe** w `/usr/bin` (`b3sum`, `unar`, `lsar`), poza drzewem
`/danaco-nexus/danaco-programs`; migracja katalogów ich nie dotyczy. `unar` i `lsar` dzielą silnik XADMaster (stąd ta
sama wersja). Rejestr: `/danaco-nexus/danaco-programs/katalog/rejestr/devops.json`, dział `devops`; próby `b3sum
--version`, `unar --version`. Praca headless, CPU (`b3sum` wielowątkowo, `unar` jednowątkowo).

## 3. Pliki tymczasowe i cache

- Żadne z narzędzi **nie ma cache** — `b3sum` czyta plik i wypisuje sumę, `unar` rozpakowuje do katalogu.
- `b3sum` bez przekierowania pisze na standardowe wyjście; manifest sum kieruj do pliku (`> sumy.b3`).
- `unar` bez `-o` tworzy podkatalog o nazwie archiwum **w bieżącym katalogu** — uruchamiaj z `$TMPDIR`
  albo podawaj `-o "$TMPDIR/…"`, żeby nie zaśmiecać projektu wypakowaną zawartością.
- **Duże pliki testowe do pomiaru b3sum usuwaj od razu** — nie zostawiaj setek MB na współdzielonym dysku.
- Próby, archiwa i wypakowane pliki trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nie w projekcie ani `~`.
- `b3sum` czyta plik strumieniowo, więc nie trzyma go w całości w pamięci — poradzi sobie z plikiem
  większym niż RAM. `unar` rozpakowuje na dysk, więc licz się z miejscem na wypakowaną zawartość (archiwa
  bywają wielokrotnie większe po dekompresji) — sprawdź `df -h "$TMPDIR"` przed rozpakowaniem dużego archiwum.
- Manifest sum (`.b3`) to zwykły plik tekstowy — wersjonuj go razem z danymi albo dołączaj do paczki; nie
  jest to plik tymczasowy, tylko trwały zapis stanu integralności.

## 4. Przegląd opcji

**b3sum:**
| Opcja | Działanie |
|---|---|
| `b3sum plik…` | suma każdego pliku (format `<hash>  <nazwa>`, jak `sha256sum`) |
| `-c, --check plik.b3` | weryfikacja wsadowa (kod wyjścia 1 przy niezgodności) |
| `-l, --length N` | długość skrótu w bajtach (BLAKE3 daje dowolną długość) |
| `--no-names` | sam hash, bez nazwy pliku |
| `--raw` | surowe 32 bajty binarne (do użycia programowego) |
| `--num-threads N` | ograniczenie wątków (domyślnie auto; też `RAYON_NUM_THREADS`) |
| `--keyed` / `--derive-key` | tryb z kluczem / wyprowadzanie klucza (KDF) |

`b3sum` bez argumentów pliku czyta ze standardowego wejścia — `cat plik | b3sum` albo `polecenie | b3sum`
liczy sumę strumienia, przydatne w potoku (np. suma wyniku innego narzędzia bez pliku pośredniego).

**unar/lsar:**
| Opcja | Działanie |
|---|---|
| `lsar archiwum` | lista zawartości bez rozpakowania |
| `lsar -j archiwum` | lista w JSON (rozmiary, daty, metoda kompresji) |
| `unar -o KAT archiwum` | rozpakuj do katalogu (bez `-o` → podkatalog w CWD) |
| `unar -f archiwum` | nadpisz istniejące pliki bez pytania (`-f`) |
| `unar -p HASŁO` | archiwum chronione hasłem |
| `unar -e KODOWANIE` | jawne kodowanie nazw (gdy autodetekcja zawiedzie) |
| `unar -d` | zawsze twórz katalog nadrzędny na wynik |

## 5. Przepisy krok po kroku (b3sum sprawdzone 29.09.2026; część liczb z prób 28.09.2026)

### Przepis 1. Suma pojedynczego pliku (b3sum)
```bash
b3sum plik.txt
```
Sprawdzono: `54ff62074c1e1003…  plik.txt` — 64 znaki szesnastkowe (32 bajty), format wizualnie identyczny z
`sha256sum`, ale to **inny algorytm** — nie porównuj sumy BLAKE3 z sumą SHA-256 tego samego pliku.
Nadaje się do wstawienia w miejsce `sha256sum` w skrypcie integralności.

### Przepis 2. Manifest sum i weryfikacja wsadowa (`--check`)
```bash
b3sum *.pdf > manifest.b3
b3sum --check manifest.b3
```
Sprawdzono: `plik.txt: OK`, kod wyjścia **0**. Wzorzec identyczny z `sha256sum -c` — do weryfikacji
integralności całego eksportu/katalogu po transferze albo po czasie. Zapisz manifest przy danych, weryfikuj przed użyciem. Format linii manifestu (`<hash>  <ścieżka>`) jest identyczny z `sha256sum`, więc istniejące
skrypty weryfikacji podmienisz jeden do jednego (`sha256sum -c` → `b3sum --check`). Ścieżki w manifeście są
względne wobec katalogu uruchomienia `--check`, więc weryfikuj z tego samego miejsca, w którym budowałeś manifest.

### Przepis 3. Wykrycie zmiany pliku (test negatywny)
```bash
echo "zmiana" >> plik.txt
b3sum --check manifest.b3; echo "exit=$?"
```
Sprawdzono: `plik.txt: FAILED`, `WARNING: 1 computed checksum did NOT match`, **kod wyjścia 1** — poprawnie
wykrywa modyfikację. Kod wyjścia jest dobrą bramką automatyzacji: 0 = wszystko zgodne, niezero = coś się zmieniło.

### Przepis 4. Suma wielu plików naraz
```bash
b3sum a.txt b.txt c.txt
```
Jedna linia sumy per plik — wygodne do zbudowania manifestu całego katalogu (`b3sum * > manifest.b3`).
Kolejność w manifeście odpowiada kolejności argumentów; `--check` weryfikuje niezależnie od kolejności.

### Przepis 5. Skrócona i surowa suma (`--length`, `--raw`, `--no-names`)
```bash
b3sum --length 16 plik.txt      # 32 znaki hex (16 bajtów) — krótszy identyfikator
b3sum --no-names plik.txt       # sam hash, do zmiennej powłoki
b3sum --raw plik.txt > hash.bin # 32 bajty binarne, do użycia programowego
```
Sprawdzono: `--length 16` daje `54ff62074c1e1003f56ac2815226e6ad` (32 znaki). BLAKE3 obsługuje **dowolną
długość wyjścia** (nie tylko 32 bajty jak SHA-256) — do krótkich identyfikatorów treści (deduplikacja,
klucz cache) wystarczy 8–16 bajtów, oszczędzając miejsce.

### Przepis 6. Ograniczenie wątków (współdzielona maszyna)
```bash
b3sum --num-threads 4 duzy.bin
```
`b3sum` domyślnie używa wszystkich rdzeni (dzieli plik na fragmenty liczone równolegle). Na maszynie
dzielonej z ciężkim procesem (sd-cpp, blender) ogranicz wątki (`--num-threads` albo `RAYON_NUM_THREADS`),
żeby nie zabierać całego CPU.

### Przepis 7. Wydajność względem SHA-256
```bash
b3sum duzy.bin; sha256sum duzy.bin
```
Sprawdzono: na pliku 5 MB b3sum liczy w ~0,01 s. Na 300 MB (z wcześniejszych prób): **b3sum ~0,034 s vs
sha256sum ~0,202 s — ok. 6× szybciej**. Przewaga BLAKE3 **rośnie z rozmiarem pliku** (więcej fragmentów do
zrównoleglenia na 16 rdzeniach). Dla dużych eksportów/archiwów klienta (setki MB–GB) różnica jest odczuwalna. Dla małego pliku różnica jest nieistotna (oba liczą w milisekundach), więc przewagę BLAKE3
zobaczysz dopiero przy weryfikacji dużej paczki — tam 6× to różnica między sekundami a ułamkiem sekundy na
plik, mnożona przez liczbę plików.

### Przepis 8. Suma katalogu rekurencyjnie
```bash
find dane -type f -print0 | xargs -0 b3sum > manifest.b3
b3sum --check manifest.b3
```
`b3sum` nie ma własnej rekursji — połącz z `find` + `xargs -0` (bezpieczne dla nazw ze spacjami). Manifest
całego drzewa do weryfikacji integralności eksportu po przeniesieniu na inny nośnik/serwer.

### Przepis 9. Podgląd zawartości archiwum bez rozpakowania (`lsar`)
```bash
lsar archiwum.zip
```
Sprawdzono: `lsar` wypisuje listę plików (w tym z polskimi znakami `ą ć ę ł ń ó ś ź ż` poprawnie, bez
ręcznej konfiguracji kodowania). Szybki podgląd, co jest w archiwum, zanim je rozpakujesz. **Gotcha:** lsar
(GNUstep) może wypisać na stderr ostrzeżenie `Contents of file …/Languages/Polish does not contain a
dictionary` — jest **nieszkodliwe** (brak tłumaczenia komunikatów), lista i tak jest poprawna.

### Przepis 10. Lista w JSON do przetwarzania (`lsar -j`)
```bash
lsar -j archiwum.zip | jq '.lsarContents[] | {name: .XADFileName, size: .XADFileSize}'
```
`-j` daje strukturalny JSON (nazwy, rozmiary, daty, metoda kompresji per plik) — do skryptowego audytu
zawartości archiwum (np. sprawdź, czy są oczekiwane pliki, zanim rozpakujesz) w połączeniu z `jq`.

### Przepis 11. Rozpakowanie z zachowaniem nazw (`unar`)
```bash
unar -o "$TMPDIR/wynik" archiwum.zip
```
Sprawdzono: `Successfully extracted to "…/wynik/archiwum"`, pliki z polskimi nazwami i spacjami odtworzone
poprawnie (autodetekcja kodowania). `unar` domyślnie tworzy podkatalog o nazwie archiwum wewnątrz `-o` —
uważaj na zagnieżdżenie (`wynik/archiwum/…`). Jeśli chcesz zawartość wprost w `-o` bez podkatalogu, sprawdź `-D`/`-s` (kontrola tworzenia
katalogu nadrzędnego) w `unar --help`. Sprawdzenie struktury po rozpakowaniu (`find wynik -maxdepth 2`)
oszczędza późniejszego zdziwienia, że pliki są „o poziom głębiej" niż oczekiwano.

### Przepis 12. Jawne kodowanie nazw (`-e`)
```bash
unar -e UTF-8 -o wynik archiwum.zip     # albo -e CP852 dla starych archiwów DOS
```
Gdy autodetekcja zawiedzie (rzadkie stare archiwa DOS bez metadanych kodowania — nazwy jako „krzaczki"),
wskaż kodowanie jawnie: `UTF-8`, `CP852` (DOS Latin-2), `ISO-8859-2`. To główny powód sięgania po `unar`
zamiast `unzip` — kontrola nad kodowaniem nazw.

### Przepis 13. Archiwum chronione hasłem (`-p`)
```bash
unar -p "haslo" -o wynik archiwum.zip
```
`-p` podaje hasło do zaszyfrowanego archiwum. Uważaj, by hasło nie trafiło do historii powłoki/logów przy
automatyzacji — rozważ przekazanie przez plik/zmienną zamiast wprost w wierszu poleceń.

### Przepis 14. Rzadkie i stare formaty (LZH, ARJ, StuffIt, stary RAR)
```bash
lsar stary.lzh; unar -o wynik stary.arj
```
Główna wartość `unar`: rozpakowuje formaty, których `unzip`/`7z`/`tar` nie znają albo obsługują słabo —
LZH (japońskie/stare DOS), ARJ, StuffIt (stare Mac), starsze warianty RAR. Gdy `7z` odmawia archiwum,
`unar` jest kolejną próbą, zanim uznasz plik za nieczytelny. XADMaster (silnik unar) zna kilkadziesiąt formatów, w tym takie, których dziś prawie nikt nie
tworzy, ale które trafiają się w starych zasobach klienta (archiwa sprzed lat, pliki z systemów Mac/DOS).
`lsar` najpierw powie, czy plik w ogóle jest rozpoznawalnym archiwum (przepis 17).

### Przepis 15. Nadpisywanie i wsad archiwów (`-f`)
```bash
for a in archiwa/*.zip; do unar -f -o "$TMPDIR/rozpak/$(basename "$a" .zip)" "$a"; done
```
`-f` nadpisuje istniejące pliki bez interaktywnego pytania — konieczne w pętli/automatyzacji, bo bez tego
`unar` czeka na odpowiedź przy kolizji nazw. Rozpakowanie wielu archiwów do osobnych katalogów.

### Przepis 16. Weryfikacja integralności po rozpakowaniu (b3sum + unar)
```bash
unar -o "$TMPDIR/rozpak" paczka.zip
( cd "$TMPDIR/rozpak/paczka" && find . -type f -print0 | xargs -0 b3sum ) > "$TMPDIR/rozpak.b3"
```
Połączenie obu narzędzi: rozpakuj archiwum, a potem policz sumy BLAKE3 zawartości do manifestu — do
potwierdzenia, że rozpakowane pliki są kompletne i niezmienione, oraz do późniejszej weryfikacji.

### Przepis 17. Sprawdzenie, czy plik to obsługiwane archiwum
```bash
lsar plik 2>/dev/null && echo "rozpoznane archiwum" || echo "nierozpoznane/uszkodzone"
```
`lsar` zwraca niezerowy kod dla plików, których nie rozpoznaje jako archiwum — tania bramka „czy warto
próbować rozpakować", zanim uruchomisz `unar`. Przydatne przy przetwarzaniu plików z niepewnego źródła.

### Przepis 18. Manifest eksportu do wysyłki klientowi
```bash
b3sum eksport/*.pdf eksport/*.png > eksport/MANIFEST.b3
# u odbiorcy: b3sum --check MANIFEST.b3
```
Standardowa praktyka przy oddawaniu paczki materiałów: dołącz manifest sum BLAKE3, by odbiorca mógł
zweryfikować, że nic się nie uszkodziło w transferze. BLAKE3 jest szybki nawet dla dużych plików graficznych/wideo.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `sha256sum`/`md5sum` | b3sum to szybsza alternatywa; wybór zależy od wymaganej zgodności z istniejącymi sumami |
| `7z`/`unzip`/`tar` | do popularnych archiwów; `unar` gdy tamte zawodzą (egzotyka, kodowanie) |
| `jq` | obróbka `lsar -j` (audyt zawartości archiwum) |
| `find`/`xargs` | rekurencyjne sumy (`b3sum` nie ma własnej rekursji) i wsad archiwów |
| `git-lfs`/`rsync` | weryfikacja integralności dużych plików przed/po transferze |
| `exiftool`/przetwarzanie | pliki wypakowane `unar` trafiają do dalszej obróbki |

`bramka` nie dotyczy tych narzędzi (to operacje plikowe, nie kod).

Typowy scenariusz łączony: klient przysyła stare archiwum → `lsar` sprawdza, czy to rozpoznawalny format
i co zawiera (JSON do audytu) → `unar -e` rozpakowuje z właściwym kodowaniem → `b3sum` liczy manifest
wypakowanej zawartości → pliki idą do dalszej obróbki (`exiftool`, `magick`, konwersje). Przy oddaniu
wyniku klientowi dokładasz manifest `b3sum`, zamykając pętlę integralności od odbioru do wysyłki.

## 7. Wydajność

- **b3sum jest wielowątkowy** i szybszy od SHA-256 tym bardziej, im większy plik: ~6× na 300 MB
  (zmierzone), rosnąco z rozmiarem (16 rdzeni serwera liczy fragmenty równolegle). Dla małych plików
  różnica jest niewielka — przewaga ujawnia się na dużych.
- Na współdzielonej maszynie ogranicz wątki (`--num-threads`/`RAYON_NUM_THREADS`), by b3sum nie zajął całego CPU.
- **unar jest jednowątkowy** — rozpakowanie dużego archiwum to koszt sekwencyjny; przy wielu archiwach
  równoległość uzyskasz pętlą powłoki z `&`/`xargs -P`, nie samym `unar`.
- `lsar` (sama lista) jest tani — używaj go do podglądu/bramki przed kosztownym rozpakowaniem.
- Przy manifeście dużego katalogu koszt to suma odczytów wszystkich plików z dysku — na wolnym nośniku
  (sieciowy udział) dominuje I/O, nie CPU; trzymaj dane na szybkim dysku (`$TMPDIR`) przy masowej weryfikacji.
- Do zrównoleglenia wielu archiwów użyj `xargs -P N` z `unar` (każde archiwo w osobnym procesie), bo sam
  `unar` jest jednowątkowy — to jedyny sposób na wykorzystanie wielu rdzeni przy wsadzie archiwów.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| suma b3sum ≠ oczekiwana SHA-256 | to inny algorytm (BLAKE3) | nie porównuj między algorytmami; użyj tego samego narzędzia po obu stronach |
| `--check` zwraca 1 | plik się zmienił albo manifest nieaktualny | to zamierzone; sprawdź, który plik `FAILED` |
| `lsar: … Languages/Polish does not contain a dictionary` | GNUstep bez tłumaczenia komunikatów | **nieszkodliwe**; lista/rozpakowanie działa (przepis 9) |
| nazwy plików „krzaczą się" po rozpakowaniu | zła autodetekcja kodowania | `unar -e UTF-8`/`CP852`/`ISO-8859-2` (przepis 12) |
| `unar` czeka na odpowiedź w skrypcie | kolizja nazw bez `-f` | dodaj `-f` (nadpisz) w automatyzacji (przepis 15) |
| wypakowana zawartość w projekcie | brak `-o`, `unar` rozpakował do CWD | `unar -o "$TMPDIR/…"`; uruchamiaj z `$TMPDIR` |
| `7z`/`unzip` odmawia archiwum | egzotyczny/stary format | spróbuj `unar` (LZH/ARJ/StuffIt/stary RAR) |
| b3sum zabiera cały CPU | domyślnie wszystkie rdzenie | `--num-threads N` / `RAYON_NUM_THREADS` |
| `--check` mówi „No such file" | manifest budowany w innym katalogu | weryfikuj z tego samego katalogu (ścieżki względne) |
| brak miejsca przy rozpakowaniu | zawartość wielokrotnie większa niż archiwum | `df -h "$TMPDIR"` przed; rozpakuj do nośnika z zapasem |
| wsad archiwów wolny | `unar` jednowątkowy | `xargs -P N` (równolegle, proces per archiwo) |

## 9. Checklista

- [ ] b3sum: manifest zapisany przy danych (`> manifest.b3`), weryfikacja `--check` po transferze.
- [ ] BLAKE3 ≠ SHA-256 — po obu stronach to samo narzędzie; do zgodności z podpisami użyj `sha256sum`.
- [ ] Rekurencja b3sum przez `find … -print0 | xargs -0` (bezpieczne dla spacji).
- [ ] unar: `-o "$TMPDIR/…"` (nie zaśmiecaj projektu); `-f` w automatyzacji (bez pytań).
- [ ] Złe nazwy → `unar -e KODOWANIE`; podgląd `lsar` przed rozpakowaniem.
- [ ] Duże pliki testowe b3sum usuwane od razu; wątki ograniczone na współdzielonej maszynie.
- [ ] Ostrzeżenie GNUstep o Polish dictionary zignorowane (nieszkodliwe).
- [ ] Przed rozpakowaniem dużego archiwum sprawdź miejsce (`df -h "$TMPDIR"`) — zawartość bywa >> archiwum.
- [ ] `--check` uruchamiaj z tego samego katalogu, w którym budowałeś manifest (ścieżki względne).
- [ ] Archiwa, wypakowane pliki i manifesty w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **b3sum podstawy (10 min).** Przepisy 1–3: suma, manifest, `--check`, test negatywny, kody wyjścia.
2. **b3sum zaawansowane.** Przepisy 5–8: `--length`/`--raw`, wątki, rekursja z `find`, wydajność vs SHA-256.
3. **lsar (podgląd).** Przepisy 9–10, 17: lista, JSON, bramka „czy to archiwum".
4. **unar (rozpakowanie).** Przepisy 11–13: `-o`, kodowanie `-e`, hasło `-p`, nazwy z polskimi znakami.
5. **Formaty i wsad.** Przepisy 14–15: rzadkie formaty (LZH/ARJ/StuffIt), `-f`, pętla po archiwach.
6. **Integracja.** Przepisy 16, 18, sekcja 6: b3sum + unar (integralność po rozpakowaniu), manifest eksportu,
   `jq` na `lsar -j`, `find`/`xargs`, kiedy `7z`/`sha256sum` zamiast tych narzędzi.

## 11. Licencja

`b3sum` (implementacja referencyjna BLAKE3) — do wyboru **CC0-1.0** albo **Apache-2.0**: bez ograniczeń
użycia komercyjnego. `unar`/`lsar` (XADMaster) — **LGPL-2.1**: swobodne użycie, w tym komercyjne. Sumy kontrolne i wypakowane pliki są wynikiem operacji na Twoich danych — narzędzia nie nakładają ograniczeń na treść. BLAKE3 jako algorytm jest w domenie publicznej, więc format sumy i manifestu możesz swobodnie stosować w dowolnym procesie.
