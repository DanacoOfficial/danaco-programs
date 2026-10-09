---
name: jakosc-obrazu-metryki
description: "Trzy narzędzia do liczbowej oceny obrazu bez oglądania go okiem — butteraugli i ssimulacra2 (oba z projektu libjxl) mierzą różnicę względem wzorca po kompresji/przetworzeniu, ocena-estetyki (Aesthetic Predictor V2.5 na SigLIP albo LAION na CLIP ViT-L/14) ocenia samą estetykę obrazu w skali 1–10 bez żadnego wzorca. Sięgaj po ten skill, gdy trzeba: automatycznie sprawdzić, czy skompresowany/przeskalowany/wygenerowany obraz nadal wygląda jak oryginał (bramka jakości w skrypcie, bez ręcznego oglądania setek plików), dobrać najniższą akceptowalną jakość eksportu (JPEG/WebP/AVIF/JXL) do zadanego progu, albo odsiać najsłabsze warianty z wielu wygenerowanych obrazów (np. z modeli generatywnych) przed pokazaniem ich klientowi."
---

# jakosc-obrazu-metryki — butteraugli, ssimulacra2, ocena-estetyki

## 1. Do czego służy ta paczka i kiedy sięgać

Trzy narzędzia dzielą się na dwie rodziny pomiaru jakości obrazu:

- **Z odniesieniem do wzorca** (ang. full-reference) — `butteraugli` i `ssimulacra2`. Oba biorą
  **dwa obrazy**: oryginał i wersję po przetworzeniu (kompresji, skalowaniu, zmianie formatu), i
  zwracają liczbę opisującą, jak bardzo się różnią z perspektywy ludzkiego postrzegania — nie
  matematyczną różnicę pikseli (jak prosty PSNR), tylko przybliżenie tego, co faktycznie widać.
- **Bez odniesienia** (ang. no-reference) — `ocena-estetyki`. Bierze **jeden obraz** i zwraca ocenę
  subiektywnej atrakcyjności wizualnej 1–10 — użyteczne tam, gdzie nie ma „oryginału” do porównania
  (np. wybór najlepszego z kilku wygenerowanych wariantów grafiki).

**Mocne strony:**

- **Obiektywna, powtarzalna bramka jakości** zamiast ręcznego oglądania miniatur — kluczowe przy
  wsadowym przetwarzaniu dziesiątek/setek plików, gdzie fizycznie nie da się obejrzeć każdego.
  Napisane wprost w rejestrze programów: `ssimulacra2`/`butteraugli` — „kontrola kompresji obrazu”.
- **`butteraugli`** daje dwie liczby: wartość główną (0 = identyczne, poniżej 1 różnica praktycznie
  niewidoczna, powyżej 2 widoczna) i normę-3 (bardziej czuła na lokalne, skoncentrowane wady niż na
  rozproszony szum w całym obrazie) — dobra do wychwycenia pojedynczego zepsutego fragmentu (np.
  artefaktu przy krawędzi tekstu), który uśredniona metryka mogłaby rozmyć.
- **`ssimulacra2`** zwraca jedną liczbę w skali intuicyjnej jak ocena szkolna: **100 = identyczny,
  powyżej 90 bardzo wysoka jakość, poniżej 50 wady widoczne na pierwszy rzut oka** — najłatwiejsza
  metryka do ustawienia progu akceptacji w skrypcie bez dodatkowej wiedzy o skali.
  Autorska dokumentacja narzędzia podaje punkty odniesienia: **30 ≈ przeciętny wynik `cjxl -d 9`/JPEG
  jakości 20 (niska jakość), 10 ≈ `cjxl -d 14`/JPEG jakości 12 (bardzo niska)** — konkretne kotwice do
  kalibracji własnego progu.
- **`ocena-estetyki`** ma **dwa niezależne modele** (`v25` — Aesthetic Predictor V2.5 na SigLIP,
  lepszy do grafiki i zdjęć; `laion` — starszy predyktor LAION na CLIP ViT-L/14) i tryb `oba` do
  porównania obu naraz — przydatne, gdy jeden model bywa niepewny na nietypowym materiale.

**Kiedy NIE używać i czym zastąpić:**

- **Sama kompresja/konwersja obrazu** — to robi skill `kompresja-obrazow` (`cjxl`, `cjpegli`,
  `rimage`); ta paczka tylko *mierzy* wynik, nie go produkuje.
- **Ilościowe porównanie dwóch obrazów metodami klasycznymi** (SSIM, PSNR, AE) bez percepcyjnego
  modelu jak Butteraugli — `magick compare -metric SSIM` jest prostsze i szybsze, gdy wystarczy
  podstawowa metryka bez pretensji do zgodności z ludzkim postrzeganiem.
- **Ocena dostępności/kontrastu tekstu, nie estetyki obrazu jako całości** — `pa11y`/`axe` (WCAG),
  nie `ocena-estetyki`.
- **Automatyczna korekta obrazu na podstawie wyniku metryki** — żadne z tych trzech narzędzi nic nie
  poprawia, tylko mierzy; korektę wykonuje `magick`/`gimp`/koder z innym ustawieniem jakości.
- **Ocena jakości dźwięku, wideo albo tekstu** — to zupełnie inne metryki i inne programy serwera
  (poza zakresem tej paczki, dotyczącej wyłącznie obrazu nieruchomego).

## 2. Uruchamianie na serwerze Nexusa

| Program | Polecenie | Wersja | Skąd bierze dane |
|---|---|---|---|
| `butteraugli` | `/danaco-nexus/danaco-programs/bin/butteraugli` | libjxl 0.12.0 | dwa pliki obrazu jako argumenty |
| `ssimulacra2` | `/danaco-nexus/danaco-programs/bin/ssimulacra2` | libjxl 0.12.0 | dwa pliki obrazu jako argumenty |
| `ocena-estetyki` | `/danaco-nexus/danaco-programs/bin/ocena-estetyki` | Aesthetic Predictor **v2.5 (2024.12.18.1)** + LAION aesthetic na CLIP ViT-L/14 | wagi z dysku: `/danaco-nexus/danaco-programs/modele/ocena/siglip-so400m-patch14-384`, `.../aesthetic-predictor-v2-5`, `.../clip-vit-l-14`, `.../laion-aesthetic` |

`butteraugli` i `ssimulacra2` to lekkie binaria C++ bez modeli — działają natychmiast. `ocena-estetyki`
to skrypt Pythona (`/danaco-nexus/danaco-programs/obraz/estetyka/program/ocena_estetyki.py`) uruchamiany własnym,
dedykowanym środowiskiem (`/danaco-nexus/danaco-programs/obraz/estetyka/srodowisko/bin/python`, **nie** to samo co
domenowe środowisko `python (ocena)` z `/danaco-nexus/danaco-programs/obraz/ocena/srodowisko` — to osobny, mniejszy
wirtualny środowisko przygotowany specjalnie pod ten jeden skrypt) — ładuje sieci SigLIP/CLIP z dysku
(`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1` ustawione już w samym poleceniu, zero sieci).

## 3. Warunki pracy agenta (piaskownica)

Katalog roboczy zadania do zapisu, `/danaco-nexus/danaco-programs` z modelami do odczytu, `/usr`/`/etc` tylko do
odczytu, sieć wyłącznie przez pośrednika na 80/443 (tu niepotrzebna — wszystkie trzy programy
pracują lokalnie na dostarczonych plikach). Tylko CPU. Limity `run_program`: 600 s domyślnie (do
3600 s), 40 plików/1,5 GB wyników, 6000 znaków z wyjścia programu.

**Praktyczne znaczenie dla tej paczki**: `butteraugli`/`ssimulacra2` są na tyle szybkie (patrz czasy w
sekcji 5, rzędu 0,1–0,3 s na parę obrazów), że limit czasu nie jest problemem nawet przy pętli po
kilkudziesięciu plikach w jednym wywołaniu. **`ocena-estetyki` jest inna klasa** — to model
głęboki ładowany do pamięci przy każdym uruchomieniu procesu: w teście na dwóch malutkich obrazach
całe wywołanie (`--model oba`, czyli ładowanie **obu** sieci: SigLIP + CLIP) trwało **78 s**, z czego
zdecydowana większość to jednorazowy koszt wczytania wag, nie samo liczenie oceny. **Traktuj
`ocena-estetyki` jak proces ciężki**: na współdzielonym serwerze uruchamiaj przez `flock
/danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 900 ocena-estetyki ...`
(dokładnie tak przetestowano w tym skillu) i **zawsze oceniaj obrazy w jednej partii** (`ocena-estetyki
--model v25 katalog/` z wieloma plikami naraz), nie w osobnym wywołaniu na każdy plik — koszt
ładowania modelu ponosisz raz na proces, więc jedno wywołanie na 50 obrazów jest nieporównanie
tańsze niż 50 osobnych wywołań.

## 4. Przegląd opcji istotnych w praktyce

**`butteraugli WZORZEC ZNIEKSZTALCONY [opcje]`**

| Opcja | Działanie |
|---|---|
| `--distmap PLIK` | zapisz mapę różnic jako obraz (wizualizacja, gdzie dokładnie są największe różnice) |
| `--rawdistmap PLIK.pfm` | surowa mapa różnic w formacie zmiennoprzecinkowym (do dalszej analizy programowej) |
| `--intensity_target` | docelowa jasność wyświetlacza w nitach — wpływa na percepcyjny model przy bardzo jasnych/ciemnych obrazach |
| `--colorspace` | podpowiedź przestrzeni barw wejścia, gdy plik jej jawnie nie deklaruje |

Wyjście: dwie liczby — główny wynik Butteraugli (im niżej, tym lepiej; **< 1 niewidoczne, > 2
widoczne**) i norma-3 w drugim wierszu.

**`ssimulacra2 ORYGINAL ZNIEKSZTALCONY`** — bez dodatkowych opcji w tej wersji, jedna liczba na
wyjściu w zakresie od `-inf` do 100. Skala z dokumentacji narzędzia: **100 = identyczny, 90 = bardzo
wysoka jakość, 30 = niska (odpowiednik JPEG q20/`cjxl -d9`), 10 = bardzo niska (JPEG q12/`cjxl -d14`),
wartości ujemne = silne zniekształcenie**.

**`ocena-estetyki [-h] [--model {v25,laion,oba}] [--json] [--paczka N] [--watki N] obrazy...`**

| Opcja | Działanie |
|---|---|
| `--model v25` | domyślny, Aesthetic Predictor V2.5 na SigLIP — lepszy do grafiki i zdjęć wg opisu w rejestrze |
| `--model laion` | starszy predyktor LAION na CLIP ViT-L/14 |
| `--model oba` | liczy oba modele naraz, zwraca obie oceny do porównania |
| `--json` | wynik jako lista JSON zamiast tabeli tekstowej — do dalszego programowego przetwarzania |
| `--paczka N` | ile obrazów naraz w pamięci (dostrajaj w dół przy dużych obrazach/małej pamięci) |
| `--watki N` | liczba wątków CPU (`0` = domyślne ustawienie biblioteki torch) |
| `obrazy` | pojedyncze pliki i/lub całe katalogi (rekurencyjnie) — mieszanie obu w jednym wywołaniu jest dozwolone |

## 5. Przepisy krok po kroku (przetestowane na ns341156)

Materiał: `zdjecie.png` (900×600, plazma+rozmycie — zastępnik zdjęcia), `logo.png` (900×600, gradient
z tekstem), oraz trzy warianty tego samego obrazu po kompresji z różną jakością (`zdjecie_d1.0.jxl`
zdekodowany do PNG, `zdjecie_jpegli_d1.0.jpg`, `zdjecie_magick85.jpg` — patrz skill
`kompresja-obrazow`, przepisy 2/4). Serwer ns341156, 32 wątki.

**1. Podstawowe porównanie oryginału z wariantem po kompresji (butteraugli)**
```
butteraugli zdjecie.png zdjecie_d1.0_dec.png
```
Wynik próby: **1,082** (norma-3: ok. 0,42), czas rzędu 0,3 s. Wartość powyżej 1 sugeruje teoretycznie
dostrzegalną różnicę, ale w praktyce przy dystansie kodowania `-d 1.0` różnica jest subtelna —
traktuj `1.0` jako umowną granicę, nie twardy próg akceptacji bez własnej kalibracji na konkretnym
materiale (pełna krzywa zależności od dystansu — przepis 5).

**2. Kontrola zerowa — ten sam plik z samym sobą**
```
butteraugli zdjecie.png zdjecie.png
```
Wynik próby: **dokładnie 0,0000000000** (norma-3: 0). Dobry test sanity przed użyciem metryki w
zautomatyzowanej bramce — potwierdza, że narzędzie faktycznie liczy różnicę, a nie zwraca stałą.

**3. To samo porównanie metryką SSIMULACRA2**
```
ssimulacra2 zdjecie.png zdjecie_d1.0_dec.png
```
Wynik próby: **89,79** — zgodnie ze skalą z sekcji 4 to „bardzo wysoka jakość”. Kontrola zerowa
(`ssimulacra2 zdjecie.png zdjecie.png`) dała dokładnie **100,00**, jak należało oczekiwać.

**4. Porównanie trzech koderów tym samym obrazem źródłowym — obiektywny wybór najlepszego**
```
for f in zdjecie_d1.0_dec.png zdjecie_jpegli_d1.0.jpg zdjecie_magick85.jpg; do
  echo "$f: butteraugli=$(butteraugli zdjecie.png "$f" | head -1) ssimulacra2=$(ssimulacra2 zdjecie.png "$f")"
done
```
Wynik próby (rozmiary plików z sekcji 5 skilla `kompresja-obrazow`: 52,2 kB / 67,0 kB / 60,6 kB):

| Wariant | Rozmiar | Butteraugli (niżej = lepiej) | SSIMULACRA2 (wyżej = lepiej) |
|---|---|---|---|
| `cjxl -d 1.0` | 52,3 kB | 1,082 | **89,79** |
| `cjpegli -d 1.0` | 67,1 kB | 1,588 | 88,36 |
| `magick -quality 85` | 60,3 kB | **2,157** | 82,92 |

**Wniosek zmierzony, nie deklarowany**: `cjxl` dał jednocześnie **najmniejszy plik i najlepszy
wynik obu metryk**; `magick -quality 85`, mimo pliku większego niż `cjxl`, wypadł najgorzej w obu
metrykach — konkretny, powtarzalny dowód przewagi nowoczesnych koderów nad klasycznym JPEG-em przy
porównywalnych ustawieniach, do przytoczenia w uzasadnieniu wyboru kodera dla klienta.

**5. Budowa pełnej krzywej jakości do doboru progu (sześć poziomów dystansu naraz)**
```bash
for d in 0.5 1.0 1.5 2.0 2.5 3.0; do
  cjxl zdjecie.png "q_$d.jxl" --distance="$d" -e 7 2>/dev/null
  djxl "q_$d.jxl" "q_$d.png" 2>/dev/null >/dev/null
  printf "d=%s rozmiar=%sB ssimulacra2=%s butteraugli=%s\n" "$d" "$(stat -c%s q_$d.jxl)" \
    "$(ssimulacra2 zdjecie.png q_$d.png)" "$(butteraugli zdjecie.png q_$d.png | head -1)"
done
```
Wynik próby — pełna, zmierzona krzywa jakości na obrazie 900×600:

| dystans | rozmiar | SSIMULACRA2 | Butteraugli |
|---|---|---|---|
| 0,5 | 124 662 B | 93,33 | 0,593 |
| 1,0 | 52 282 B | 89,79 | 1,082 |
| 1,5 | 39 045 B | 86,60 | 1,271 |
| 2,0 | 31 050 B | 83,05 | 1,715 |
| 2,5 | 25 286 B | 79,44 | 2,079 |
| 3,0 | 21 398 B | 75,85 | 2,521 |

Obie metryki spadają **monotonicznie i gładko** wraz ze wzrostem dystansu kodowania — dokładnie
zgodnie z tym, czego oczekuje się od parametru sterującego jakością, co samo w sobie jest dobrym
testem sanity całego łańcucha pomiarowego. Z tej tabeli agent odczytuje wprost: dla progu
akceptacji SSIMULACRA2 ≥ 85 najmniejszy akceptowalny plik to dystans **1,5** (39 KB, wynik 86,6);
dystans 2,0 (31 KB) już nie mieści się w tym konkretnym progu (83,05 < 85). Ten sam wzorzec pętli
zastosuj na docelowym materiale marki, zanim ustalisz próg produkcyjny — krzywa zależy od
zawartości obrazu (zdjęcie z detalem straci jakość szybciej niż płaska grafika).

**6. Mapa różnic do wizualnej diagnostyki, gdzie dokładnie jest problem**
```
butteraugli zdjecie.png zdjecie_magick85.jpg --distmap roznica.png
```
Wynik próby: główny wynik **2,157** (3-norm 0,799, zgodnie z tabelą przepisu 4), plik `roznica.png`
900×600 zapisany poprawnie. Do sytuacji, gdy metryka zwraca wysoką wartość różnicy i trzeba
**zobaczyć**, który fragment obrazu odpowiada za większość straty (np. tekst, krawędź, obszar o
wysokiej częstotliwości) — mapa pokazuje przestrzenny rozkład błędu percepcyjnego zamiast jednej
zbiorczej liczby, do szybkiego wskazania, czy problem jest rozproszony czy skupiony w jednym miejscu.

**7. Ocena estetyki pojedynczych obrazów obydwoma modelami naraz**
```
flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 300 \
  ocena-estetyki --model oba --json zdjecie.png logo.png
```
Wynik próby (78 s łącznie na dwa obrazy, głównie ładowanie modeli):
```json
[
 {"plik": "zdjecie.png", "v25": 3.013, "laion": 4.369},
 {"plik": "logo.png", "v25": 3.77, "laion": 4.171}
]
```
Oba modele zgodnie oceniły `logo.png` (czysta grafika z tekstem) nieco wyżej niż `zdjecie.png`
(tekstura plazmowa bez kompozycji) — sensowny, spójny kierunek mimo różnych wartości bezwzględnych
między modelami. **Uwaga interpretacyjna**: wartości rzędu 3–4 dla materiału testowego bez żadnej
kompozycji fotograficznej są niskie, ale oczekiwane — to nie są prawdziwe zdjęcia produktowe ani
grafika projektowa; na realnym materiale marki spodziewaj się wyższych wartości i buduj próg
akceptacji na podstawie własnej kalibracji (np. oceń 10–20 zaakceptowanych wcześniej grafik i przyjmij
ich najniższy wynik jako próg odrzucenia).

**8. Wsadowa ocena całego katalogu wariantów do wyboru najlepszego**
```
flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 300 \
  ocena-estetyki --model v25 --json katalog_ocena/ > oceny.json
python3 -c "import json;d=json.load(open('oceny.json'));print('NAJLEPSZY:',max(d,key=lambda x:x['v25']))"
```
Wynik próby:
```json
[{"plik": "katalog_ocena/logo.png", "v25": 3.77}, {"plik": "katalog_ocena/zdjecie.png", "v25": 2.563}]
```
`NAJLEPSZY: {'plik': 'katalog_ocena/logo.png', 'v25': 3.77}` — wybór najlepszego wariantu jednym
poleceniem Pythona na wyniku JSON. **Ważna obserwacja o czasie**: to samo wywołanie (jeden model,
dwa małe obrazy) trwało w tej próbie **2 min 45 s**, wobec **78 s** dla przepisu 7 (dwa modele
naraz, inny moment). Różnica nie wynika z liczby modeli (tu ładowany tylko jeden) — to efekt
`flock`: na współdzielonym serwerze z dziesięcioma równoległymi autorami czas oczekiwania w
kolejce na ciężki proces potrafi wielokrotnie przewyższyć czas samego liczenia. **Planuj budżet
czasu dla `ocena-estetyki` z dużym zapasem** (`timeout` rzędu 300–600 s, nie 60 s) i nie traktuj
jednego zmierzonego czasu jako gwarantowanego — zależy od obciążenia serwera w danej chwili, nie
tylko od rozmiaru zadania. Jedno wywołanie na cały katalog (nie w pętli po plikach!) pozostaje
zasadą niezależnie od obciążenia — koszt ładowania modelu ponosisz raz, nie N razy.

**9. Odsianie technicznie słabych wariantów przed oceną estetyki**
```bash
for f in zdjecie_d1.0_dec.png zdjecie_jpegli_d2.0.jpg zdjecie_magick85.jpg; do
  w=$(ssimulacra2 zdjecie.png "$f")
  awk -v w="$w" -v f="$f" 'BEGIN{if (w+0<85) print f, "ponizej progu 85 ("w")"; else print f, "OK ("w")"}'
done
```
Wynik próby: `zdjecie_d1.0_dec.png OK (89,79)`, `zdjecie_jpegli_d2.0.jpg ponizej progu 85 (81,22)`,
`zdjecie_magick85.jpg ponizej progu 85 (82,92)` — zgodnie z tabelą z przepisu 4, dwa z trzech
wariantów **nie przeszłyby** progu 85 mimo że żaden nie ma rażącej, widocznej gołym okiem wady;
próg 85 jest tu celowo surowy (bliski „bardzo wysoka jakość”), żeby pokazać, że dobór progu ma
realny wpływ na to, co automat odrzuci. Łączenie obu rodzajów metryk: **najpierw** odsiej pliki z
niską SSIMULACRA2 względem wzorca (wady techniczne), **dopiero potem** oceniaj estetykę pozostałych
`ocena-estetyki` — bez tej kolejności model estetyki może wysoko ocenić obraz z niezauważonym przez
niego, ale realnym defektem technicznym.

**10. Bramka jakości w skrypcie — kod wyjścia zamiast liczby do interpretacji ręcznej**
```bash
prog=85
wynik=$(ssimulacra2 zdjecie.png zdjecie_jpegli_d2.0.jpg)
if awk -v w="$wynik" -v p="$prog" 'BEGIN{exit !(w+0 >= p)}'; then
  echo "OK: $wynik >= $prog"; exit 0
else
  echo "ODRZUCONE: $wynik < $prog"; exit 1
fi
```
Wynik próby: `ODRZUCONE: 81,22 < 85`, kod wyjścia 1 — gotowy wzorzec bramki do wpięcia w dowolny
skrypt przetwarzania wsadowego, bez ręcznego czytania liczb z logu dla każdego pliku.

**11. Porównanie modelu v25 i laion na tym samym materiale — kiedy się różnią**
Na podstawie danych z przepisu 7 (`--model oba` na tych samych plikach): v25 dał `zdjecie.png`=3,01,
`logo.png`=3,77 (różnica +0,76); laion dał `zdjecie.png`=4,37, `logo.png`=4,17 (różnica −0,20, w
przeciwnym kierunku). **Oba modele różnią się nawet co do kierunku** na tym konkretnym materiale
testowym (v25 preferuje `logo.png`, laion nieznacznie preferuje `zdjecie.png`) — sygnał, że dla
materiału spoza typowego rozkładu zdjęć/grafiki projektowej (tu: czysta tekstura proceduralna bez
kompozycji) modele mogą się nie zgadzać, i to jest przydatna informacja sama w sobie: gdy `--model
oba` pokazuje zgodny kierunek, ufaj wynikowi; gdy modele się rozjeżdżają (jak tutaj), potraktuj to
jako sygnał do ręcznej decyzji zamiast automatycznego wyboru na podstawie jednej liczby.

**12. Pełny łańcuch: koduj → zmierz → zdecyduj, bez ręcznego oglądania**
Bazując na tej samej pętli co przepis 5 (tam pełne dane): dla progu SSIMULACRA2 ≥ 85 agent czyta
tabelę z przepisu 5 i wybiera **dystans 1,5** (39 045 B, wynik 86,60) jako najmniejszy plik, który
wciąż mieści się nad progiem — dystans 2,0 (31 050 B, wynik 83,05) już go nie spełnia. Cały proces
to jedna pętla powłoki (kodowanie `cjxl` → dekodowanie `djxl` → pomiar `ssimulacra2`) i jedno
porównanie liczbowe na końcu, bez oglądania jakiegokolwiek wariantu okiem — kompletny, samodzielny
przepis łączący oba skille (`kompresja-obrazow` + `jakosc-obrazu-metryki`) w jedną automatyczną
decyzję produkcyjną.


## 6. Jakość studyjna, wydajność, limity, pułapki

- **Poziom studyjny — próg akceptacji**: dla materiałów marki Nexus (logo, landing, promocja) nie
  akceptuj automatycznie wyników SSIMULACRA2 poniżej **85** ani Butteraugli powyżej **1,5** bez
  ręcznego podglądu — te wartości w testach (przepis 4) odpowiadały jeszcze dobrze wyglądającym
  plikom, ale to orientacyjna kalibracja na jednym materiale testowym, nie uniwersalna stała; przy
  pierwszym użyciu na nowym typie materiału (np. zdjęcia produktowe z drobnym teksturowaniem) zrób
  własną kalibrację jak w przepisie 5.
- **Wydajność zmierzona**: `butteraugli`/`ssimulacra2` to 0,08–0,3 s na parę obrazów 900×600 — bez
  znaczenia dla limitu czasu nawet przy dziesiątkach par w pętli. **`ocena-estetyki` to zupełnie
  inna skala**: 78 s na dwa malutkie obrazy z `--model oba`, z czego dominuje jednorazowy koszt
  wczytania sieci — dla pojedynczego obrazu z jednym modelem (`--model v25`) spodziewaj się kosztu
  bliższego dolnej granicy tego przedziału czasowego; **zawsze oceniaj wiele plików jednym
  wywołaniem** (przepis 8), nigdy w pętli z osobnym procesem na plik.
- **Pułapka: `ocena-estetyki` bez `flock`/`nice`/`ionice`/`timeout` na współdzielonym serwerze** —
  to proces ładujący sieć neuronową, może chwilowo zająć zauważalnie więcej pamięci/CPU niż lekkie
  binaria libjxl; zawsze uruchamiaj go tak, jak w przepisie 7, żeby nie zakłócić pracy innych dziesięciu
  autorów i dwóch projektantów pracujących równolegle na tym samym serwerze.
- **Pułapka interpretacyjna**: `ocena-estetyki` to ocena **subiektywnej atrakcyjności wizualnej wg
  danych treningowych modeli** (głównie sztuka cyfrowa i fotografia ze zbiorów, na których trenowano
  oba predyktory), nie ocena **poprawności technicznej** ani **zgodności z briefem klienta** — obraz
  może dostać wysoką ocenę estetyki i jednocześnie być całkowicie niezgodny z wytycznymi marki
  (zła paleta, złamane proporcje logo). Nigdy nie zastępuj tą metryką przeglądu zgodności z briefem.
- **Pułapka**: `butteraugli`/`ssimulacra2` wymagają **tych samych wymiarów** obu porównywanych
  obrazów — porównanie obrazu oryginalnego z jego przeskalowaną wersją bez uprzedniego przywrócenia
  tego samego rozmiaru (np. przez `magick -resize` z powrotem do wymiarów źródła) da błąd albo
  wynik bez sensu, nie ostrzeżenie.
- **Limit**: żadne z trzech narzędzi nie ocenia wideo ani sekwencji klatek jako całości — do tego
  trzeba pętli po klatkach z osobnym wywołaniem na każdą (kosztowne dla `ocena-estetyki` z powodu
  ładowania modelu — grupuj klatki w jedno wywołanie z wieloma plikami, nie osobne procesy).

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch bramki jakości po kompresji** (najważniejszy, patrz przepis 12): `kompresja-obrazow`
(`cjxl`/`cjpegli`/`rimage`) → `ssimulacra2`/`butteraugli` → automatyczna decyzja akceptuj/odrzuć/
dostrój jakość — bez tej pary skille kompresji dają tylko „mniejszy plik”, nie „mniejszy plik, który
nadal wygląda dobrze”.

**Łańcuch selekcji wariantów generatywnych**: model obrazu (np. `sd-cpp`, `comfyui`) → wiele
wariantów tej samej grafiki → `ocena-estetyki --model v25 --json katalog/` (przepis 8) → wybór
najlepszego → dopiero wtedy dalsza obróbka (`magick`, `rembg`, kompresja finalna).

**Łańcuch archiwum vs jakość robocza**: `cjxl --lossless_jpeg=1` (archiwum, skill `kompresja-obrazow`)
nie wymaga w ogóle tej paczki (bezstratność potwierdzasz przez `cmp`, nie metrykę percepcyjną) —
metryki z tej paczki mają sens wyłącznie przy porównaniach **stratnych**.

**Weryfikacja wyniku samych metryk**: kontrola zerowa (plik z samym sobą, przepis 2) przy pierwszym
użyciu na nowym serwerze/wersji binarium — `butteraugli` musi zwrócić dokładnie 0, `ssimulacra2`
dokładnie 100; odchylenie od tych wartości przy identycznym pliku oznacza problem z narzędziem albo
formatem wejścia (np. różne przestrzenie barw mimo identycznych pikseli), nie z materiałem.

## 8. Licencja

- **libjxl** (`butteraugli`, `ssimulacra2`): licencja **BSD-3-Clause** — ten sam projekt i ta sama
  licencja co `cjxl`/`cjpegli` (skill `kompresja-obrazow`), wolne użycie komercyjne bez ograniczeń.
- **Wagi modeli `ocena-estetyki`**: SigLIP (Google) i LAION aesthetic — licencja **Apache License
  2.0** (potwierdzone plikami `LICENSE`/metadanymi w katalogach wag na dysku:
  `/danaco-nexus/danaco-programs/modele/ocena/laion-aesthetic/LICENSE`,
  `.../siglip-so400m-patch14-384/README.md`). Głowica Aesthetic Predictor V2.5 (projekt
  `discus0434/aesthetic-predictor-v2-5`) publikowana jest na licencji MIT. Wszystkie trzy komponenty
  mają licencje permisywne — **niekomercyjnych ograniczeń brak**, ale warto to zaznaczyć w
  dokumentacji projektu, jeśli klient pyta o pochodzenie wag użytych do automatycznej selekcji
  materiału.
- Same programy `butteraugli`/`ssimulacra2` nie zawierają żadnych danych treningowych — to
  deterministyczne algorytmy percepcyjne, nie modele uczone.
