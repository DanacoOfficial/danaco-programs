---
name: collink
description: collink (ArgyllCMS) — łączenie dwóch profili ICC w jeden profil typu device link (np. RGB→CMYK), z pełną kontrolą intencji renderowania i mapowania gamutu; wraz z towarzyszącymi narzędziami pakietu ArgyllCMS — cctiff (konwersja obrazów TIFF przez profile), xicclu/icclu (przeliczenie pojedynczych kolorów), iccgamut (analiza gamutu profilu). Sięgaj po ten skill, gdy pada „przelicz kolory RGB na CMYK profilem drukarni", „zbuduj device link do powtarzalnej konwersji kolorów", „sprawdź, jak dany kolor wygląda po konwersji do przestrzeni drukarskiej", „skonwertuj cały obraz TIFF przez profil ICC" — czyli precyzyjne, kolorymetrycznie poprawne zarządzanie barwą na potrzeby druku, w odróżnieniu od prostej, matematycznej konwersji `magick -colorspace CMYK` bez uwzględnienia profilu docelowej maszyny drukarskiej.
license: ArgyllCMS — licencja AGPL wersji 3 (silnik CMS), z częścią narzędzi pomocniczych na licencji GPL — potwierdzone bezpośrednio w nagłówku `collink --help`. Użycie wewnętrzne (nie jako usługa sieciowa) nie napotyka praktycznych ograniczeń nawet przy AGPL.
---

# collink (ArgyllCMS) — zarządzanie barwą i profile device link

## 1. Do czego służy i kiedy sięgać

`collink` to narzędzie **ArgyllCMS** (Graeme W. Gill) łączące **dwa profile ICC** (źródłowy i docelowy) w
jeden **profil device link** — gotowy, jednokierunkowy przelicznik kolorów, który można potem stosować
wielokrotnie i szybko (np. przez `cctiff`) bez ponownego liczenia całej transformacji za każdym razem.
To profesjonalne narzędzie zarządzania barwą używane w przemyśle poligraficznym do budowania **precyzyjnych,
powtarzalnych** ścieżek konwersji RGB→CMYK dla konkretnej kombinacji: monitor/aparat źródłowy → konkretna
maszyna drukarska z jej profilem ICC, z pełną kontrolą intencji renderowania (percepcyjna, kolorymetryczna,
nasycenie) i zaawansowanego mapowania gamutu.

**Pakiet obejmuje też towarzyszące narzędzia** (ten sam pakiet ArgyllCMS, ta sama sesja instalacyjna):
- **`cctiff`** — zastosuj profile (albo gotowy device link) bezpośrednio do pliku **TIFF**.
- **`xicclu`/`icclu`** — przelicz **pojedynczy kolor** przez profil (odpowiednio: interaktywnie/przez
  potok, albo z pliku wejściowego) — narzędzie diagnostyczne do zrozumienia, jak profil traktuje
  konkretną wartość.
- **`iccgamut`** — analiza gamutu (zakresu odwzorowywalnych kolorów) profilu.

**Mocne strony:**
- Pełna kontrola **intencji renderowania** osobno dla źródła i celu (percepcyjna, względna/absolutna
  kolorymetryczna, nasycenie) — czego prosta konwersja matematyczna nie oferuje.
- **Zaawansowane mapowanie gamutu** (tryb `-G`) z uwzględnieniem warunków oglądania (CIECAM02) — precyzja
  niedostępna w narzędziach ogólnego przeznaczenia.
- Profil device link raz zbudowany stosuje się **błyskawicznie** do dowolnej liczby obrazów przez `cctiff`
  (potwierdzone: pojedyncze przeliczenie TIFF w 8–27 ms).
- `xicclu`/`icclu` jako narzędzie diagnostyczne — zobacz dokładnie, jaką wartość Lab/XYZ/CMYK da dany
  kolor wejściowy dla konkretnego profilu, zanim zaufasz mu na całym obrazie.

**Kiedy NIE używać i czym zastąpić:**
- **Szybka, orientacyjna konwersja RGB→CMYK** bez profilu konkretnej drukarni → `magick -colorspace CMYK`
  wystarczy (prosta konwersja matematyczna, bez zarządzania barwą) — `collink` ma sens, gdy **masz**
  konkretny profil ICC docelowej maszyny i zależy na wiernym odwzorowaniu.
- **Konwersja kolorów w LittleCMS** (inna biblioteka CMS) → `transicc` (skill osobny) — podobna funkcja,
  inny silnik; oba obecne na serwerze, `collink`/ArgyllCMS ma bogatsze opcje mapowania gamutu i jest
  standardem w profilowaniu urządzeń (skanery, drukarki) metodą pomiarową, `transicc`/LittleCMS jest
  lżejszy i szybszy do prostych konwersji.
- **Konwersja formatów obrazu bez zarządzania kolorem** → `magick`/`vips`, nie ArgyllCMS.
- **Tworzenie profilu ICC od zera z pomiarów kolorymetru** → inne narzędzia ArgyllCMS (`colprof`,
  `chartread` — poza zakresem tego skilla, jeśli obecne na serwerze, sprawdź rejestr osobno) — `collink`
  **łączy już istniejące** profile, nie tworzy nowych z pomiarów.

## 2. Uruchamianie na serwerze Nexusa

```
collink 2>&1 | head -2
# Link ICC profiles, Version 3.3.0
```

`/usr/bin/collink` (i towarzyszące `/usr/bin/{cctiff,xicclu,icclu,iccgamut}`) — pakiet systemowy ArgyllCMS,
poza `/danaco/programy`. Profile ICC systemowe gotowe do użycia w `/usr/share/color/icc/` (sRGB w kilku
wariantach, profile drukarskie CMYK zgodne z normami ISO — `PSO_Uncoated_ISO12647_bas.ICC`,
`PSO_LWC_Improved_bas.ICC` — oraz profile Adobe/Apple/DCI-P3 kompatybilne). Program nie łączy się z
siecią, praca w pełni bezokienna. **Tryb Simple (`-qm`, domyślny sposób pracy) jest bardzo szybki**
(potwierdzone: 0,05 s) — **tryb Gamut Mapping (`-G`) jest drastycznie cięższy obliczeniowo** (potwierdzone:
**91 sekund** na tym samym, małym zestawie profili testowych) — patrz krytyczne ostrzeżenie wydajnościowe
w sekcji 4, przepis 3. **Zawsze uruchamiaj `collink` z trybem `-G` przez `flock
/danaco/cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 900 collink -G ...`** —
kwalifikuje się jako ciężki proces w rozumieniu zasad serwera, tryb Simple (`-qm`) nie wymaga tej ostrożności.

**Warunki pracy agenta:** katalog roboczy zadania to jedyne miejsce zapisu; `/usr/share/color/icc/` (jak
cała `/usr`) tylko do odczytu — czytaj profile stamtąd, zapisuj wynikowe device linki do katalogu zadania;
limity `run_program` (600 s domyślnie, do 3600 s dla zadeklarowanych ciężkich procesów) — tryb `-G` na
większym/bardziej złożonym profilu może zbliżyć się do limitu czasu, testuj najpierw na małym przykładzie.

## 3. Przegląd opcji istotnych w praktyce

**`collink [opcje] źródłowy.icc docelowy.icc wynik.icc`:**

| Opcja | Działanie |
|---|---|
| `-q {l,m,h,u}` | jakość (low/medium/high/ultra) — steruje rozdzielczością tabeli LUT wynikowego linku |
| `-i {p,r,s,a}` | intencja źródłowa: percepcyjna, względna kolorymetryczna, nasycenie, absolutna |
| `-o {p,r,s,a}` | intencja docelowa (analogicznie) |
| `-s` | tryb Simple (domyślny, szybki) |
| `-G [gamut.gam]` | tryb Gamut Mapping (zaawansowany, **znacznie wolniejszy**, patrz sekcja 2) |
| `-V` | zweryfikuj istniejący profil linku zamiast tworzyć nowy |
| `-f [i\|o]` | wymuś zachowanie krzywej linearyzacji urządzenia (nie mapuj jej) |
| `-fk`/`-fK`/`-F` | warianty specjalne: neutralne kolory tylko przez kanał K (patrz pułapka, sekcja 4) |
| `-a file.cal` | zastosuj krzywe kalibracji do wyniku |
| `-p profil.icc` | dołącz profil abstrakcyjny do łańcucha (dodatkowa korekcja pośrednia) |
| `-c`/`-d viewcond` | warunki oglądania źródła/celu dla CIECAM02 (tryb `-G`) |

**`xicclu`/`icclu [opcje] profil.icc`** (kolory podawane przez stdin, jeden wiersz = jeden kolor):

| Opcja | Działanie |
|---|---|
| `-f {f,b,g}` | kierunek: forward (urządzenie→PCS), backward (PCS→urządzenie), gamut check |
| `-i {p,r,s,a}` | intencja renderowania do użycia |
| `-p {l,x,y}` | przestrzeń PCS: Lab, XYZ, xyY |

**`cctiff profil1.icc [profil2.icc ...] wejście.tiff wyjście.tiff`** — łańcuch profili (albo jeden gotowy
device link) zastosowany bezpośrednio do obrazu TIFF.

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Próby w `~/tmp/skille-proby/collink-test/`, profile systemowe: `sRGB-v2-magic.icc` (źródło),
`PSO_Uncoated_ISO12647_bas.ICC` (cel — standard ISO 12647 dla papieru niepowlekanego), obraz testowy TIFF
200×150 (gradient) z `magick`.

**1. Prosty device link RGB→CMYK, intencja percepcyjna (tryb Simple)**
```
collink -v -qm -ip -op sRGB-v2-magic.icc PSO_Uncoated_ISO12647_bas.ICC rgb2cmyk.icc
```
Wynik próby: **0,05 s**, profil wynikowy 43 688 B, log potwierdza wykryte limity `Output total ink limit
assumed is 300%`, `Output black ink limit assumed is 98%` (parametry odczytane automatycznie z profilu
docelowego) i pasek postępu wypełniania tabeli LUT. Tryb Simple z jakością `-qm` (medium) to dobry punkt
startowy dla większości zastosowań.

**2. Ten sam link z intencją kolorymetryczną względną**
```
collink -v -qm -ir -or sRGB-v2-magic.icc PSO_Uncoated_ISO12647_bas.ICC rgb2cmyk_rel.icc
```
Wynik próby: **0,047 s**, 43 692 B — intencja `Relative Colorimetric` zamiast `Perceptual`: dokładniejsze
odwzorowanie kolorów **mieszczących się** w gamucie drukarki (bez „ściskania" całego zakresu jak przy
percepcyjnej), kosztem obcięcia (clipping) kolorów spoza gamutu zamiast ich płynnego mapowania — wybór
zależy od charakteru materiału (percepcyjna lepsza dla zdjęć z szerokim zakresem barw, kolorymetryczna dla
grafiki z kilkoma krytycznymi kolorami marki, które muszą być odwzorowane dokładnie, jeśli mieszczą się w
gamucie).

**3. ⚠️ KRYTYCZNE ostrzeżenie wydajnościowe potwierdzone testem: tryb Gamut Mapping**
```
collink -v -qm -ip -G sRGB-v2-magic.icc PSO_Uncoated_ISO12647_bas.ICC rgb2cmyk_gamut.icc
```
Wynik próby: **91 SEKUND** (1m31s) na dokładnie tych samych, małych profilach, które w trybie Simple
(przepis 1) zajęły 0,05 s — **spowolnienie ok. 1800×**. Log ujawnia przyczynę: budowanie odwrotnych tablic
przeszukiwania (`nnrev`) z alokacją `Rev cache RAM = 53751 Mbytes` (limit, nie rzeczywiste zużycie, ale
wskaźnik skali obliczeń) — tryb `-G` liczy pełne, dwukierunkowe mapowanie gamutu z uwzględnieniem
warunków oglądania, fundamentalnie droższe obliczeniowo niż tryb Simple. **Zawsze uruchamiaj tryb `-G`
przez pełny wzorzec ciężkiego procesu** (`flock .../ciezki-proces.lock nice -n 19 ionice -c3 timeout 900
collink -G ...`) i nigdy nie zakładaj, że będzie równie szybki jak Simple — dla większych/bardziej złożonych
profili może to być jedyny ciężki proces, jaki agent powinien uruchomić naraz na współdzielonym serwerze.

**4. Błąd potwierdzony testem: niekompatybilna kombinacja flag `-fk`**
```
collink -v -qm -ip -op -fk sRGB-v2-magic.icc PSO_Uncoated_ISO12647_bas.ICC rgb2cmyk_fk.icc
```
Wynik próby: `collink: Error - Can't transfer black ink in & out unless the same colorspaces` — flaga
`-fk` (zachowaj czarny kanał bezpośrednio) zakłada, że **wejście i wyjście mają tę samą przestrzeń
kolorów z kanałem czarnym** (np. CMYK→CMYK) — nie ma sensu przy konwersji RGB→CMYK (RGB nie ma własnego
kanału K do „przeniesienia"). Używaj `-fk`/`-fK`/`-F` tylko przy linkach CMYK→CMYK (np. przemapowanie
między dwoma profilami drukarskimi), nie przy konwersji z przestrzeni bez kanału czarnego.

**5. Weryfikacja dokładności istniejącego device linku**
```
collink -V sRGB-v2-magic.icc PSO_Uncoated_ISO12647_bas.ICC rgb2cmyk.icc
```
Wynik próby: **0,009 s** uruchomienia + przebieg testowy, `Average error = 0.293423%, peak error =
5.884918%` z przykładowym porównaniem `Input`/`Output`/`Ref` (wynik linku vs przeliczenie niezależne) —
dobra metryka jakości linku przed zaufaniem mu na dużej partii materiałów: błąd średni poniżej 1% to
solidny wynik dla większości zastosowań poligraficznych, szczyt błędu warto zweryfikować wizualnie na
konkretnym, krytycznym kolorze, jeśli jest bliski górnej granicy tolerancji projektu.

**6. Konwersja obrazu TIFF bezpośrednio przez dwa profile (bez budowania osobnego linku)**
```
cctiff sRGB-v2-magic.icc PSO_Uncoated_ISO12647_bas.ICC zrodlo.tiff wynik_cmyk.tiff
```
Wynik próby: **0,027 s**, `identify` potwierdza `8-bit CMYK` w pliku wynikowym (wejście było RGB) —
dobre rozwiązanie dla **jednorazowej** konwersji, gdy nie potrzeba zachować linku do wielokrotnego użycia.

**7. Konwersja przez wcześniej zbudowany device link (szybsze przy wielu plikach)**
```
cctiff rgb2cmyk.icc zrodlo.tiff wynik_devicelink.tiff
```
Wynik próby: **0,008 s** — ponad **3× szybciej** niż przepis 6 (link ma już wszystkie obliczenia
„zapieczone" w jednej tabeli LUT, `cctiff` tylko ją odczytuje i stosuje) — przy konwersji **wielu** obrazów
tym samym przeliczeniem zawsze buduj device link raz (przepis 1), potem stosuj go w pętli przez `cctiff`,
zamiast podawać oba profile źródłowe za każdym razem.

**8. Analiza gamutu profilu drukarskiego**
```
iccgamut -v PSO_Uncoated_ISO12647_bas.ICC
```
Wynik próby: **0,13 s**, podsumowanie profilu (data utworzenia, platforma, atrybuty `Reflective, Glossy,
Positive, Color`, iluminant) oraz punkty biały/czarny gamutu w Lab (`Colorspace white/black` i `Gamut
white/black` — tu identyczne, co wskazuje na prosty profil bez dodatkowej kompresji gamutu). Podstawowa
diagnostyka „jak szeroki jest gamut tego profilu" bez konieczności otwierania go w specjalizowanym
oprogramowaniu graficznym do zarządzania kolorem.

**9. Przeliczenie pojedynczego koloru RGB na XYZ (profil źródłowy)**
```
echo "255 0 0" | xicclu -ff -ir sRGB-v2-magic.icc
```
Wynik próby: `255.000000 0.000000 0.000000 [RGB] -> MatrixFwd -> 0.436035 0.222443 0.013901 [XYZ]
(clip)` — czerwień czysta RGB przeliczona na XYZ przez macierz profilu (sRGB to profil macierzowy, nie
LUT) — adnotacja `(clip)` przy tak nasyconym kolorze podstawowym jest normalna (leży dokładnie na granicy
przestrzeni).

**10. Przeliczenie koloru przez profil drukarski (uwaga na liczbę kanałów)**
```
echo "26 43 109" | xicclu -ff -ip PSO_Uncoated_ISO12647_bas.ICC
```
Wynik próby: `26.000000 43.000000 109.000000 0.000000 [CMYK] -> Lut -> 14.326696 -0.109375 1.207031
[Lab]`. **Pułapka potwierdzona testem:** profil drukarski ma **4** kanały (CMYK), a podano tylko **3**
liczby — `xicclu` **po cichu dopełnił brakujący czwarty kanał zerem** (`0.000000` widoczne w echu danych
wejściowych) zamiast zgłosić błąd niedopasowanej liczby kanałów. Zawsze podawaj dokładnie tyle wartości,
ile kanałów ma przestrzeń kolorów profilu (sprawdź `-v`/nagłówek profilu), inaczej wynik dotyczy **innych**
danych, niż zamierzono, bez ostrzeżenia.

**11. Sprawdzenie przynależności koloru do gamutu — wymaga dodatkowych flag**
```
echo "0 255 0" | xicclu -ff -ir -g sRGB-v2-magic.icc
```
Wynik próby: błąd `xicclu: Error - Must use -fb or -fif for grey axis plot` — sam `-g` nie wystarcza do
sprawdzenia przynależności do gamutu; wymaga trybu `-fb` (backward) albo `-fif` (gamut check w trybie
specjalnym) — funkcja obecna w narzędziu, ale wymaga innej kombinacji flag niż intuicyjnie prosty
przełącznik; sprawdź `xicclu --help` dla pełnej składni trybu sprawdzania gamutu, jeśli to konkretne
zadanie jest potrzebne.

**12. Przeliczenie wielu kolorów naraz z pliku (icclu)**
```
printf "255 255 0\n0 0 255\n" > kolory.txt
icclu -ff -ir sRGB-v2-magic.icc < kolory.txt
```
Wynik próby: dwa wiersze wyniku (żółty i niebieski przeliczone na XYZ) — `icclu` i `xicclu` akceptują
wiele kolorów, jeden na wiersz, w jednym wywołaniu, gotowe do przetworzenia całej palety marki naraz
zamiast pojedynczych wywołań w pętli.

## 4a. Dobór intencji renderowania — przewodnik praktyczny

| Intencja | Kod `-i`/`-o` | Kiedy stosować |
|---|---|---|
| Percepcyjna (Perceptual) | `p` | zdjęcia, materiały z szerokim, płynnym zakresem barw — cały gamut źródła „ściśnięty" proporcjonalnie do gamutu celu, zachowując relacje między kolorami |
| Względna kolorymetryczna (Relative Colorimetric) | `r` | grafika z konkretnymi, krytycznymi kolorami (np. kolor marki) — kolory w gamucie odwzorowane dokładnie, spoza gamutu obcięte (clipping) |
| Nasycenie (Saturation) | `s` | wykresy, grafika prezentacyjna, gdzie żywość koloru ważniejsza niż dokładność — maksymalizuje nasycenie kosztem wierności |
| Absolutna kolorymetryczna (Absolute Colorimetric) | `a` | symulacja jednego podłoża/urządzenia na innym (proofing) — zachowuje punkt bieli źródła zamiast dopasować do bieli celu |

Testowane w przepisach 1–2 (percepcyjna i względna kolorymetryczna) — obie zakończone sukcesem w
podobnym, bardzo krótkim czasie (tryb Simple); wybór między nimi to decyzja **jakościowa**, nie
wydajnościowa, w odróżnieniu od wyboru Simple vs Gamut Mapping (przepis 3), gdzie różnica jest przede
wszystkim wydajnościowa.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **Przepaść wydajnościowa Simple vs Gamut Mapping** (przepis 3) — 0,05 s vs 91 s na tych samych danych;
  zawsze zaczynaj od trybu Simple (`-qm`/domyślny) do szybkich iteracji, sięgaj po `-G` świadomie i z
  pełnym opakowaniem ciężkiego procesu, dopiero gdy Simple nie daje wystarczającej jakości mapowania.
- **`xicclu` po cichu dopełnia brakujące kanały zerem** (przepis 10) — zawsze licz kanały profilu przed
  podaniem wartości, inaczej wynik dotyczy przypadkowych, niezamierzonych danych.
- **`-fk` i podobne flagi wymagają zgodnych przestrzeni kolorów** (przepis 4) — tylko dla linków
  CMYK→CMYK (przemapowanie między drukarniami), nie RGB→CMYK.
- **Device link raz zbudowany jest wielokrotnego użytku** (przepisy 6–7) — buduj go raz, stosuj przez
  `cctiff` do każdego kolejnego obrazu tej samej kombinacji urządzeń, nie odtwarzaj przy każdym pliku.
- **Weryfikacja jakości linku przed produkcją** (przepis 5) — `-V` z metrykami błędu średniego/szczytowego
  to tania, szybka kontrola przed zaufaniem linkowi na dużej partii materiałów drukowanych.
- **Wydajność:** wszystkie operacje poza trybem `-G` — poniżej 0,15 s na małych profilach/obrazach
  testowych; dla dużych obrazów produkcyjnych (setki MB, wysokorozdzielczościowe skany) `cctiff` skaluje
  się z rozmiarem pliku, ale sam mechanizm LUT jest szybki niezależnie od rozmiaru wejścia — koszt
  dominujący to odczyt/zapis samego pliku obrazu, nie obliczenia kolorymetryczne.
- **Jakość LUT (`-q`) wpływa na czas budowania linku, nie na czas jego późniejszego stosowania** — wyższa
  jakość (`-qh`/`-qu`) daje gęstszą tabelę przeliczeń (dokładniejsze interpolacje pośrednich wartości)
  kosztem dłuższego czasu budowy samego device linku (przepisy 1–2 używały `-qm`, jakości średniej,
  rozsądnego kompromisu na start); `cctiff` stosujący już gotowy link (przepis 7) ma czas działania
  niezależny od poziomu `-q` użytego przy jego budowie.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Pełny potok przygotowania materiału do druku offsetowego:** projekt w RGB (`magick`/`gimp`/`inkscape`)
  → `collink` (device link RGB→CMYK z profilem konkretnej drukarni, tryb Simple do szybkiej iteracji,
  `-G` do finalnej wersji jeśli potrzebna maksymalna precyzja) → `cctiff` (zastosowanie do finalnych
  obrazów) → `pdfcpu`/`gs` (złożenie do PDF-a z osadzonym profilem ICC) → `verapdf`/`pdfcpu info` (kontrola
  finalna przed wysyłką).
- **Porównanie z alternatywnym silnikiem CMS:** ten sam problem przeliczony przez `transicc` (LittleCMS,
  skill osobny) — dwa niezależne silniki CMS na serwerze pozwalają skrzyżować wyniki przy szczególnie
  krytycznych materiałach (np. duży nakład, gdzie błąd koloru jest kosztowny do naprawienia po fakcie).
- **Weryfikacja wyniku wizualnie:** `vips`/`magick identify -verbose` na pliku wynikowym CMYK (potwierdź
  przestrzeń kolorów i profil osadzony), soft-proof w `darktable`/`gimp` z tym samym profilem docelowym
  przed wysłaniem do drukarni, `iccgamut` (przepis 8) na obu profilach (źródłowym i docelowym) do
  zrozumienia, jak duża część gamutu źródła **nie mieści się** w gamucie drukarni (im większa różnica, tym
  ważniejszy świadomy wybór intencji renderowania, przepis 1–2).
- **Kontrola numeryczna konkretnych kolorów krytycznych** (np. kolor marki klienta): `xicclu`/`icclu`
  (przepisy 9–12) na dokładnej wartości RGB koloru marki, porównanie wyniku CMYK z tym, co faktycznie
  wychodzi z drukarni — rozbieżność ponad tolerancję sygnalizuje potrzebę korekty profilu albo ręcznej
  korekty tego konkretnego koloru w materiale przed drukiem.

## 7. Licencja

ArgyllCMS: **AGPL wersji 3** dla głównego silnika CMS (potwierdzone `collink --help`: „licensed under the
AGPL Version 3"), z częścią narzędzi pomocniczych na **GPL**. AGPL wymaga udostępnienia kodu źródłowego
także przy udostępnianiu jako usługi sieciowej — użycie **wewnętrzne** na serwerze Nexusa (przygotowanie
własnych materiałów, nie oferowanie `collink` jako usługi stronom trzecim) nie napotyka praktycznych
ograniczeń. Profile ICC systemowe użyte w przepisach (sRGB, PSO_* zgodne z ISO 12647) mają własne,
niezależne licencje dystrybucyjne (zwykle swobodne dla użycia, sprawdź konkretny plik przy redystrybucji
samego profilu jako osobnego produktu) — nie ograniczają wyników konwersji (obrazów/dokumentów) wykonanej
przy ich użyciu. Device linki wygenerowane przez `collink` na podstawie tych profili są zwykłymi plikami
technicznymi bez własnej, dodatkowej licencji — swobodnie użyteczne w dowolnym projekcie komercyjnym
agencji.
