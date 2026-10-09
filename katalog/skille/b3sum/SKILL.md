---
name: b3sum
description: "b3sum 1.8.2 liczy i sprawdza sumy kontrolne BLAKE3 dużych plików, wielowątkowo i znacznie szybciej niż SHA-256 (około 6 razy na pliku 300 MB), w formacie wyjścia zgodnym z sha256sum, z weryfikacją wsadową przez --check, dowolną długością skrótu (--length), trybem kluczowanym (--keyed) i wyprowadzaniem kluczy (--derive-key). Sięgaj po ten skill, gdy zlecenie brzmi: policz lub zweryfikuj sumę kontrolną plików, sprawdź integralność dużych plików po transferze lub kopii, przygotuj manifest sum do paczki dla klienta, zbuduj szybki skrót treści do deduplikacji. Gdy dostawca podaje sumę SHA-256 albo potrzebna jest zgodność z innymi systemami, użyj sha256sum."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program b3sum: CC0-1.0 lub Apache-2.0 (do wyboru)"
compatibility: "danaco-nexus: uruchamianie po nazwie b3sum; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0249
  program: b3sum
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.8.2"
---

# b3sum — sumy kontrolne BLAKE3

## 1. Do czego służy i kiedy go użyć

`b3sum` 1.8.2 liczy sumy kontrolne BLAKE3. Format wyjścia jest taki sam jak w `sha256sum` (`<skrót>  <nazwa>`), więc
podmienia się go w skryptach jeden do jednego, ale algorytm jest inny i znacznie szybszy na dużych plikach, bo program
dzieli plik na fragmenty liczone równolegle na wielu rdzeniach. Ma weryfikację wsadową `--check` oraz funkcje, których
SHA-256 nie oferuje: dowolną długość skrótu, tryb kluczowany i wyprowadzanie kluczy.

Użyj `b3sum`, gdy:

- trzeba sprawdzić integralność dużych plików (obrazy dysków, eksporty, wideo, archiwa);
- potrzebna jest szybka suma kontrolna kopii po transferze lub po czasie;
- do paczki materiałów dla klienta dołączasz manifest sum, żeby odbiorca mógł potwierdzić, że nic się nie uszkodziło;
- potrzebny jest krótki identyfikator treści (deduplikacja, klucz pamięci podręcznej);
- zadanie wymaga tokenu uwierzytelniającego dane wspólnym sekretem (`--keyed`).

Sama suma daje integralność, a nie autentyczność. Do podpisu wobec odbiorcy bez wspólnego sekretu służą GPG albo
minisign.

## 2. Kiedy innego programu

| Sytuacja | Program |
|---|---|
| dostawca podaje sumę SHA-256 albo potrzebna zgodność z innymi systemami | `sha256sum` |
| zgodność ze starymi systemami i sumami MD5 | `md5sum` |
| małe pliki, gdzie różnica szybkości nie ma znaczenia | `sha256sum`, jeśli liczy się zgodność |
| transfer i synchronizacja plików | `rsync` (z weryfikacją sum po stronie programu) |
| podpis cyfrowy, autentyczność wobec odbiorcy | GPG, minisign |
| rozpakowanie rzadkich i starych archiwów przed liczeniem sum | `unar` |

Sumy BLAKE3 nie są porównywalne z SHA-256 publikowanym przez dostawców. Do weryfikacji pobrań użyj `sha256sum`.

## 3. Różnica BLAKE3 i SHA-256, którą trzeba rozumieć

Obie funkcje dają skrót wyglądający jak ciąg szesnastkowy, ale są różne: suma BLAKE3 pliku jest zupełnie inna niż jego
suma SHA-256 i nie ma sensu ich porównywać. BLAKE3 wybieraj dla szybkości i integralności wewnętrznej (własny manifest,
własna weryfikacja). SHA-256 zostaje, gdy musisz dopasować się do cudzych, istniejących sum referencyjnych albo
łańcucha podpisów. Ten sam program po obu stronach: manifest zbudowany `b3sum` weryfikuj `b3sum`.

## 4. Instalacja, ścieżki i warunki pracy

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/b3sum` |
| wersja | 1.8.2 |
| test działania | `b3sum --version >/dev/null 2>&1` |
| pamięć podręczna | brak: program czyta plik strumieniowo |
| praca | bez okna, bez sieci, CPU wielowątkowo |

Program czyta plik strumieniowo, więc nie trzyma go w całości w pamięci i poradzi sobie z plikiem większym niż RAM.
Bez przekierowania pisze sumę na standardowe wyjście. Manifest zapisuj do pliku (`> sumy.b3`) i trzymaj go przy danych;
to trwały zapis stanu integralności, a nie plik tymczasowy. Pliki testowe do pomiaru wydajności usuwaj od razu, żeby
nie zostawiać setek megabajtów na współdzielonym dysku.

## 5. Opcje

| Opcja | Działanie |
|---|---|
| `b3sum plik…` | suma każdego pliku (format `<skrót>  <nazwa>`) |
| `-c`, `--check plik.b3` | weryfikacja wsadowa; kod wyjścia 1 przy niezgodności |
| `-l`, `--length N` | długość skrótu w bajtach (BLAKE3 daje dowolną długość) |
| `--no-names` | sam skrót, bez nazwy pliku |
| `--raw` | surowe bajty binarne zamiast tekstu szesnastkowego |
| `--num-threads N` | maksymalna liczba wątków (też zmienna `RAYON_NUM_THREADS`) |
| `--keyed` | tryb kluczowany: 32-bajtowy klucz ze standardowego wejścia |
| `--derive-key KONTEKST` | wyprowadzanie klucza z materiału na standardowym wejściu |

Bez argumentów plikowych `b3sum` czyta standardowe wejście, więc `polecenie | b3sum` liczy sumę strumienia bez pliku
pośredniego. Tryby kryptograficzne opisuje `references/tryby-blake3.md`.

## 6. Manifest sum i weryfikacja

Manifest to zwykły plik tekstowy w formacie `<skrót>  <ścieżka>`, identycznym jak w `sha256sum`, więc istniejące skrypty
podmienisz jeden do jednego (`sha256sum -c` na `b3sum --check`). Zasady:

1. Ścieżki w manifeście są względne wobec katalogu, w którym go zbudowano. `--check` uruchamiaj z tego samego miejsca.
2. `b3sum` nie ma własnej rekursji. Drzewo katalogów liczysz przez `find … -print0 | xargs -0 b3sum`, co jest
   bezpieczne dla nazw ze spacjami. Robi to `scripts/manifest-katalogu.sh`.
3. Kolejność w manifeście odpowiada kolejności argumentów; `--check` weryfikuje niezależnie od kolejności.
4. Kod wyjścia `--check` jest bramką automatyzacji: 0 wszystko zgodne, 1 coś się zmieniło lub plik nie istnieje.
5. Manifest dołączaj do paczki dla klienta: odbiorca wykona `b3sum --check MANIFEST.b3`.

Skrypt `scripts/manifest-katalogu.sh`:

```bash
bash $SKILL_DIR/scripts/manifest-katalogu.sh zbuduj eksport
bash $SKILL_DIR/scripts/manifest-katalogu.sh sprawdz eksport
```

## 7. Wydajność

| Plik | `b3sum` | `sha256sum` |
|---|---|---|
| 5 MB | około 0,01 s | porównywalnie |
| 16 MB | 0,008 s | 0,016 s |
| 300 MB | około 0,034 s | około 0,202 s (około 6 razy wolniej) |

Przewaga rośnie z rozmiarem pliku, bo jest więcej fragmentów do zrównoleglenia na 16 rdzeniach serwera. Dla małego
pliku różnica jest nieistotna. Przy dużej paczce różnica to sekundy wobec ułamka sekundy na plik, mnożona przez liczbę
plików. Przy manifeście dużego katalogu dominuje odczyt z dysku, a nie procesor; na wolnym nośniku sieciowym trzymaj
dane na szybkim dysku (`$TMPDIR`).

Na współdzielonej maszynie z ciężkim procesem (renderowanie, generowanie obrazów) ogranicz wątki:
`b3sum --num-threads 4 duzy.bin` albo `RAYON_NUM_THREADS=4`, żeby nie zabrać całego procesora.

## 8. Przepisy

Wszystkie przepisy uruchamiane tworzą dane wejściowe same i opierają się na właściwościach, które nie zależą od
konkretnych wartości skrótów (długość, zgodność prefiksu, determinizm, kody wyjścia).

**Przepis 1. Wersja programu**

```bash przepis
b3sum --version
# oczekiwane: b3sum 1.8.2
```

**Przepis 2. Format sumy: 64 znaki szesnastkowe i nazwa pliku**

```bash przepis
printf 'dane\n' > plik.txt
b3sum plik.txt | awk '{ print length($1), $2 }'
# oczekiwane: 64 plik.txt
```

Domyślny skrót ma 32 bajty, czyli 64 znaki szesnastkowe. Format wizualnie przypomina `sha256sum`, ale to inny algorytm.

**Przepis 3. Skrót jest deterministyczny**

```bash przepis
printf 'dane\n' > plik.txt
pierwszy=$(b3sum plik.txt | cut -d' ' -f1)
drugi=$(b3sum plik.txt | cut -d' ' -f1)
[ "$pierwszy" = "$drugi" ] && echo zgodne
# oczekiwane: zgodne
```

**Przepis 4. Manifest i weryfikacja wsadowa**

```bash przepis
printf 'a\n' > a.txt; printf 'b\n' > b.txt
b3sum a.txt b.txt > manifest.b3
b3sum --check manifest.b3; echo kod=$?
# oczekiwane: a.txt: OK
# oczekiwane: b.txt: OK
# oczekiwane: kod=0
```

**Przepis 5. Wykrycie zmiany pliku**

```bash przepis
printf 'a\n' > a.txt
b3sum a.txt > manifest.b3
echo zmiana >> a.txt
b3sum --check manifest.b3; echo kod=$?
# oczekiwane: a.txt: FAILED
# oczekiwane: kod=1
```

Kod wyjścia 1 jest dobrą bramką: 0 oznacza, że wszystko zgodne, a wartość niezerowa, że coś się zmieniło.

**Przepis 6. Suma wielu plików jednym poleceniem**

```bash przepis
printf 'a\n' > a.txt; printf 'b\n' > b.txt; printf 'c\n' > c.txt
b3sum a.txt b.txt c.txt | wc -l
# oczekiwane: 3
```

**Przepis 7. Skrócony skrót jest początkiem pełnego**

```bash przepis
printf 'dane\n' > plik.txt
pelny=$(b3sum plik.txt | cut -d' ' -f1)
krotki=$(b3sum --length 16 plik.txt | cut -d' ' -f1)
echo "${#krotki}"
[ "$krotki" = "${pelny:0:32}" ] && echo prefiks-zgodny
# oczekiwane: 32
# oczekiwane: prefiks-zgodny
```

BLAKE3 ma rozszerzalne wyjście: 16 bajtów to początek skrótu 32-bajtowego. Do krótkich identyfikatorów treści wystarcza
8–16 bajtów.

**Przepis 8. Dłuższy skrót**

```bash przepis
echo "test" | b3sum --length 64 | awk '{ print length($1) }'
# oczekiwane: 128
```

**Przepis 9. Sam skrót do zmiennej**

```bash przepis
printf 'dane\n' > plik.txt
b3sum --no-names plik.txt | awk '{ print NF, length($1) }'
# oczekiwane: 1 64
```

**Przepis 10. Surowe bajty**

```bash przepis
printf 'dane\n' > plik.txt
b3sum --raw plik.txt | wc -c
# oczekiwane: 32
```

**Przepis 11. Liczba wątków nie zmienia wyniku**

```bash przepis
head -c 1048576 /dev/zero > duzy.bin
jeden=$(b3sum --num-threads 1 duzy.bin | cut -d' ' -f1)
wiele=$(b3sum duzy.bin | cut -d' ' -f1)
[ "$jeden" = "$wiele" ] && echo ten-sam-skrot
# oczekiwane: ten-sam-skrot
```

Na maszynie współdzielonej ogranicz wątki, a wynik pozostanie identyczny.

**Przepis 12. Strumień ze standardowego wejścia**

```bash przepis
printf 'dane\n' > plik.txt
z_pliku=$(b3sum plik.txt | cut -d' ' -f1)
ze_strumienia=$(cat plik.txt | b3sum | cut -d' ' -f1)
[ "$z_pliku" = "$ze_strumienia" ] && echo zgodne
# oczekiwane: zgodne
```

Suma strumienia pozwala policzyć wynik innego polecenia bez pliku pośredniego.

**Przepis 13. Manifest całego katalogu skryptem paczki**

```bash przepis
mkdir -p eksport/pod
printf 'a\n' > eksport/a.txt; printf 'b\n' > eksport/pod/b.txt
bash $SKILL_DIR/scripts/manifest-katalogu.sh zbuduj eksport
bash $SKILL_DIR/scripts/manifest-katalogu.sh sprawdz eksport; echo kod=$?
# oczekiwane: zapisano MANIFEST.b3: 2 plikow
# oczekiwane: ./pod/b.txt: OK
# oczekiwane: kod=0
```

Skrypt liczy sumy w kolejności bajtowej i pomija sam manifest. Ścieżki są względne, więc weryfikacja odbywa się z
wnętrza katalogu.

**Przepis 14. Zmiana w drzewie jest wykrywana**

```bash przepis
mkdir -p eksport
printf 'a\n' > eksport/a.txt
bash $SKILL_DIR/scripts/manifest-katalogu.sh zbuduj eksport
echo zmiana >> eksport/a.txt
bash $SKILL_DIR/scripts/manifest-katalogu.sh sprawdz eksport; echo kod=$?
# oczekiwane: ./a.txt: FAILED
# oczekiwane: kod=1
```

**Przepis 15. Pułapka: manifest sprawdzany z innego katalogu**

```bash przepis
mkdir -p eksport
printf 'a\n' > eksport/a.txt
(cd eksport && b3sum a.txt > ../manifest.b3)
b3sum --check manifest.b3 2>&1; echo kod=$?
# oczekiwane: No such file or directory
# oczekiwane: kod=1
```

Ścieżki w manifeście są względne wobec katalogu, w którym go zbudowano. Zweryfikuj z tego samego miejsca.

**Przepis 16. Brak pliku to inny komunikat niż niezgodność**

```bash przepis
b3sum nieistniejacy-plik.xyz 2>&1; echo kod=$?
# oczekiwane: nieistniejacy-plik.xyz: No such file or directory
# oczekiwane: kod=1
```

Oba błędy dają kod 1, więc w skrypcie rozróżniaj je po tekście komunikatu.

**Przepis 17. Wyprowadzanie kluczy: kontekst decyduje o wyniku**

```bash przepis
a1=$(printf '%s' 'material' | b3sum --derive-key 'kontekst-a' --raw | od -An -tx1 | tr -d ' \n')
a2=$(printf '%s' 'material' | b3sum --derive-key 'kontekst-a' --raw | od -An -tx1 | tr -d ' \n')
b=$(printf '%s' 'material' | b3sum --derive-key 'kontekst-b' --raw | od -An -tx1 | tr -d ' \n')
[ "$a1" = "$a2" ] && echo ten-sam-kontekst-ten-sam-klucz
[ "$a1" != "$b" ] && echo inny-kontekst-inny-klucz
# oczekiwane: ten-sam-kontekst-ten-sam-klucz
# oczekiwane: inny-kontekst-inny-klucz
```

**Przepis 18. Tryb kluczowany zmienia skrót**

```bash przepis
printf 'dane\n' > plik.txt
zwykly=$(b3sum plik.txt | cut -d' ' -f1)
kluczowany=$(printf '%032d' 0 | b3sum --keyed plik.txt | cut -d' ' -f1)
[ "$zwykly" != "$kluczowany" ] && echo klucz-zmienia-skrot
# oczekiwane: klucz-zmienia-skrot
```

Klucz ma dokładnie 32 bajty i jest czytany ze standardowego wejścia. W praktyce czytaj go z pliku z prawami 0600.

**Przepis 19. BLAKE3 i SHA-256 to różne skróty**

```bash przepis
printf 'dane\n' > plik.txt
[ "$(b3sum plik.txt | cut -d' ' -f1)" != "$(sha256sum plik.txt | cut -d' ' -f1)" ] && echo rozne-algorytmy
# oczekiwane: rozne-algorytmy
```

**Przepis 20. Nazwa pliku ze spacją w manifeście drzewa**

```bash przepis
mkdir eksport
printf 'a\n' > 'eksport/raport roczny.txt'
bash $SKILL_DIR/scripts/manifest-katalogu.sh zbuduj eksport
bash $SKILL_DIR/scripts/manifest-katalogu.sh sprawdz eksport
# oczekiwane: ./raport roczny.txt: OK
```

Separator zerowy (`-print0` i `xargs -0`) chroni nazwy ze spacjami przed rozbiciem na dwa argumenty.

**Przepis 21. Pusty katalog daje pusty manifest**

```bash przepis
mkdir pusty
bash $SKILL_DIR/scripts/manifest-katalogu.sh zbuduj pusty
# oczekiwane: zapisano MANIFEST.b3: 0 plikow
```

**Przepis 22. Pomiar wydajności na dużym pliku**

```bash przepis-bez-uruchomienia
# powód: tworzy plik 300 MB; wynik czasu zależy od obciążenia serwera i nie jest deterministyczny
head -c 314572800 /dev/zero > duzy.bin
time b3sum duzy.bin
time sha256sum duzy.bin
rm duzy.bin
```

Zmierzono około 0,034 s dla `b3sum` wobec około 0,202 s dla `sha256sum`.

### 8.1. Scenariusze zleceń

| Zlecenie | Polecenie |
|---|---|
| „policz sumę pliku” | `b3sum plik` |
| „sprawdź, czy kopia jest identyczna” | `b3sum oryginal kopia`, porównaj skróty |
| „zrób manifest paczki dla klienta” | `bash $SKILL_DIR/scripts/manifest-katalogu.sh zbuduj katalog` |
| „zweryfikuj eksport po transferze” | `bash $SKILL_DIR/scripts/manifest-katalogu.sh sprawdz katalog` |
| „krótki identyfikator treści” | `b3sum --length 8 plik` |
| „suma wyniku polecenia bez pliku” | `polecenie \| b3sum` |
| „token uwierzytelniający dla API klienta” | `printf … \| b3sum --keyed plik` (klucz 32 bajty) |
| „klucze podrzędne z jednego sekretu” | `b3sum --derive-key KONTEKST --raw` |

### 8.2. Procedura: paczka materiałów dla klienta

1. Zbierz gotowe pliki w jednym katalogu (`eksport`), bez plików roboczych.
2. Zbuduj manifest: `bash $SKILL_DIR/scripts/manifest-katalogu.sh zbuduj eksport`.
3. Sprawdź go od razu: `bash $SKILL_DIR/scripts/manifest-katalogu.sh sprawdz eksport` powinno dać kod 0.
4. Dołącz `MANIFEST.b3` do paczki i napisz klientowi, że weryfikuje się go poleceniem `b3sum --check MANIFEST.b3` z
   katalogu paczki.
5. Jeśli klient ma tylko `sha256sum`, zbuduj osobny manifest SHA-256; nie mieszaj algorytmów w jednym pliku.
6. Zapisz w raporcie: liczbę plików, datę manifestu i polecenie weryfikacji.

### 8.3. Czego nie robić

- Nie porównuj skrótu BLAKE3 ze skrótem SHA-256 tego samego pliku.
- Nie traktuj samej sumy jako podpisu: nie chroni przed celową podmianą pliku i manifestu naraz.
- Nie weryfikuj manifestu z innego katalogu niż ten, w którym go zbudowano.
- Nie wpisuj klucza `--keyed` w wiersz poleceń, bo trafi do listy procesów.
- Nie zostawiaj dużych plików testowych do pomiarów na współdzielonym dysku.
- Nie uruchamiaj `b3sum` na wszystkich rdzeniach, gdy serwer wykonuje ciężki render.

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| suma `b3sum` różni się od SHA-256 dostawcy | to inny algorytm | do pobrań użyj `sha256sum` |
| `--check` zwraca 1 | plik się zmienił albo manifest nieaktualny | sprawdź, który plik ma `FAILED` |
| `--check` mówi „No such file or directory” | manifest sprawdzany z innego katalogu | wejdź do katalogu, w którym go zbudowano |
| lista do `--check` pochodzi z innego programu | format innego programu | lista musi pochodzić z `b3sum` |
| `b3sum` zabiera cały procesor | domyślnie wszystkie rdzenie | `--num-threads N` lub `RAYON_NUM_THREADS` |
| rekurencja nie działa | `b3sum` jej nie ma | `find … -print0 \| xargs -0 b3sum` lub skrypt paczki |
| nazwy ze spacjami psują manifest | brak separatora zerowego | `-print0` i `xargs -0` |
| `--keyed` kończy się błędem | klucz nie ma 32 bajtów | podaj dokładnie 32 bajty na standardowym wejściu |
| klucz widoczny w historii powłoki | klucz w wierszu poleceń | czytaj z pliku o prawach 0600 |

## 10. Weryfikacja wyniku

1. Kod wyjścia `--check`: 0 zgodne, 1 niezgodność lub brak pliku. Rozróżniaj po tekście komunikatu.
2. Liczba wierszy manifestu odpowiada liczbie plików (`wc -l`).
3. Weryfikuj z tego samego katalogu, w którym zbudowano manifest.
4. Ten sam program po obu stronach: `b3sum` do `b3sum`.
5. Manifest zapisany przy danych i dołączony do paczki dla klienta.
6. Dla dużych paczek zmierz czas na reprezentatywnym pliku, zamiast zakładać przewagę nad SHA-256.

## 11. Pytania, które padają najczęściej

**Czy `b3sum` zastąpi `sha256sum` w moich skryptach?**
Tak, jeśli obie strony używają `b3sum`. Format wyjścia jest zgodny, więc zmiana jest jednowierszowa. Jeśli ktoś podaje
sumę SHA-256, zostań przy `sha256sum`.

**Czy sumy kontrolne chronią przed fałszerstwem?**
Zwykła suma chroni przed uszkodzeniem. Przed celową podmianą pliku wraz z sumą chroni dopiero podpis cyfrowy albo
skrót kluczowany z tajnym kluczem.

**Jak sprawdzić integralność po skopiowaniu katalogu?**
Zbuduj manifest przy źródle, skopiuj katalog razem z manifestem i uruchom `sprawdz` przy kopii.

**Czy wynik zależy od liczby wątków?**
Nie. Liczba wątków zmienia tylko czas.

**Jak policzyć sumę wyniku innego polecenia?**
Przez potok: `polecenie | b3sum`.

## 12. Łączenie z innymi programami

- `sha256sum`, `md5sum`: alternatywy, gdy potrzebna zgodność z istniejącymi sumami.
- `find`, `xargs`: rekurencyjne manifesty i wsad plików.
- `rsync`: transfer; sumę kontrolną po stronie źródła i celu policz `b3sum`.
- `unar`: rozpakowanie rzadkich archiwów przed liczeniem sum zawartości.
- `jq`, `awk`: obróbka wyników w raportach.

## 13. Licencja programu

`b3sum` (implementacja referencyjna BLAKE3): do wyboru CC0-1.0 albo Apache-2.0, bez ograniczeń użycia komercyjnego.
BLAKE3 jako algorytm jest w domenie publicznej, więc format sumy i manifestu możesz swobodnie stosować w dowolnym
procesie. Sumy kontrolne są wynikiem operacji na Twoich danych i nie podlegają ograniczeniom licencji programu.

## 14. Pliki paczki

- `references/tryby-blake3.md` — sięgnij, gdy zwykła suma nie wystarcza: skrót o zmiennej długości, tryb kluczowany, wyprowadzanie kluczy albo rozróżnienie błędów `b3sum` w skrypcie.
- `scripts/manifest-katalogu.sh` — buduje i weryfikuje manifest sum całego drzewa katalogów; użyj go zamiast ręcznego `find` i `xargs`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `b3sum` · danaco-id-0249 · plik `SKILL.md`
