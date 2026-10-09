---
name: hb-view
description: "HarfBuzz — narzędzia do sprawdzania, jak dany krój pisma faktycznie kształtuje tekst (glify, kerning, ligatury, warianty), renderowania podglądu tekstu do PNG/SVG/PDF wybranym fontem oraz przycinania kroju do potrzebnego zestawu znaków (subsetting). Polecenia `hb-view` (podgląd graficzny), `hb-shape` (surowe dane kształtowania: glify, pozycje, kerning) i `hb-subset` (okrojenie fontu) na serwerze Danaco, HarfBuzz 12.3.2. Użyj, gdy trzeba: sprawdzić czy krój ma pełne pokrycie polskich znaków (ogonki, kreski) przed użyciem w projekcie, porównać renderowanie tekstu kilkoma kandydatami na krój marki, wygenerować podgląd nagłówka/logotypu z tekstu w danym foncie bez otwierania edytora graficznego, zdiagnozować problem z kerningiem/ligaturami, albo zmniejszyć plik fontu na stronę WWW do faktycznie używanych znaków. Nie do samej konwersji formatu fontu (od tego `fonttools`/`ttx`), nie do edycji kształtów liter (od tego `fontforge`) — hb-view/hb-shape tylko POKAZUJĄ i SPRAWDZAJĄ jak font się zachowuje w silniku kształtowania tekstu, tego samego, którego używają przeglądarki i systemy operacyjne."
---

# hb-view / hb-shape / hb-subset (HarfBuzz) — kształtowanie i podgląd tekstu

## 1. Do czego służy i mocne strony

HarfBuzz to silnik **kształtowania tekstu** (text shaping) używany w praktyce wszędzie: w przeglądarkach
(Chrome, Firefox), w systemach operacyjnych, w LibreOffice, w wielu bibliotekach renderowania PDF. „Kształtowanie"
oznacza zamianę ciągu znaków Unicode na konkretne glify z konkretnego fontu, z uwzględnieniem kerningu (odstępów
między parami liter), ligatur (np. „fi" jako jeden znak), pozycjonowania znaków diakrytycznych i cech
OpenType (small caps, ułamki, warianty stylistyczne). To właśnie ten silnik decyduje, czy polskie „ą", „ę",
„ł" wyglądają poprawnie i czy odstępy między literami są naturalne — testowanie fontu przez HarfBuzz daje
dokładnie taki wynik, jaki zobaczy użytkownik w przeglądarce, nie przybliżenie.

**Trzy narzędzia w tej rodzinie:**

- **`hb-view`** — renderuje podany tekst danym fontem do obrazu (PNG, SVG, PDF, PS, EPS) albo bezpośrednio
  do terminala (ANSI-art z bloków Unicode) — szybki wizualny podgląd bez otwierania edytora graficznego.
- **`hb-shape`** — zwraca surowe dane kształtowania (lista glifów, ich pozycje X/Y, przesunięcia) jako tekst
  albo JSON — do automatycznej analizy (np. wykrycie brakujących glifów `.notdef`, porównanie szerokości
  tekstu w różnych fontach do układu strony, weryfikacja że dana cecha OpenType działa).
- **`hb-subset`** — tworzy okrojoną wersję fontu zawierającą tylko wskazane znaki/glify — drastycznie
  zmniejsza rozmiar pliku fontu na stronie WWW.

### Kiedy NIE używać i czym zastąpić

- **Edycja kształtów liter, tworzenie nowego kroju, dodawanie brakujących znaków do fontu** — `fontforge`
  (edytor krojów ze skryptowaniem Python).
- **Konwersja formatu fontu (OTF↔TTF), inspekcja tabel binarnych, edycja metadanych** — `fonttools`/`ttx`.
- **Test renderowania w konkretnej przeglądarce/silniku innym niż HarfBuzz** (np. sprawdzenie jak wygląda
  w Safari na macOS, które może używać nieco innego silnika) — hb-view pokazuje wynik silnika HarfBuzz,
  praktycznie identyczny z Chrome/Firefox/Linux, ale nie jest 1:1 gwarancją dla każdej platformy.
- **Masowe okrojenie WSZYSTKICH fontów strony pod automatyczny pipeline budowania** — `pyftsubset`
  (z pakietu fonttools) ma wygodniejsze opcje zorientowane na web (np. `--unicodes=U+0000-00FF`,
  automatyczne wykrywanie znaków z pliku HTML) — `hb-subset` jest niżej poziomowy, ale szybszy i bywa
  używany jako silnik pod spodem przez inne narzędzia.
- **Generowanie długich akapitów tekstu z łamaniem wierszy, justowaniem, stronicowaniem** — to zadanie
  dla pełnego silnika składu (`weasyprint`, `scribus`, `typst`), nie dla hb-view, który renderuje tekst
  jako pojedynczą linię/akapit bez łamania.

## 2. Uruchamianie na serwerze Nexusa

- Polecenia: `hb-view`, `hb-shape`, `hb-subset` w `/danaco-nexus/danaco-programs/bin` (PATH).
- Wersja: **12.3.2** (`hb-view --version`).
- Brak modeli AI — jedyne ścieżki, które mają znaczenie, to pliki **fontów**, które trzeba wskazać jako
  pierwszy argument. Biblioteka krojów marki Nexus leży pod `/danaco-nexus/danaco-programs/zasoby/kroje/` (298 plików
  TTF plus zestawy OTF, m.in.
  Fontshare: Satoshi, Clash, General Sans, Velvetyne, Collletttivo — pełna lista w
  `/danaco-nexus/danaco-programs/zasoby/kroje/manifest.json`).
- Praca bez okna, w pełni offline, CPU — operacje testowe (rozdz. 4) zajmowały pojedyncze milisekundy do
  ułamków sekundy nawet dla subsettingu. Nie wymaga `nice`/`ionice`/`timeout`.
- Obsługuje zarówno **OTF, jak i TTF**, w tym **fonty zmienne (variable fonts)** z osiami (np. `wght`,
  `opsz`) — potwierdzone w teście z Inter (plik z nawiasami kwadratowymi w nazwie, trzeba cytować ścieżkę
  w powłoce).

## 3. Przegląd opcji istotnych w praktyce

### `hb-view [OPCJE] PLIK_FONTU [TEKST]`

| Opcja | Znaczenie |
|---|---|
| `--output-file=plik` | zapisz do pliku zamiast stdout |
| `--output-format=png\|svg\|pdf\|ps\|eps\|ansi\|script` | format wyjścia (`ansi` = podgląd bezpośrednio w terminalu blokami Unicode) |
| `--font-size=N` | rozmiar fontu w px (domyślnie 256 — spory, dobry do szczegółowej kontroli glifów) |
| `--variations="oś=wartość,..."` | ustawienie osi fontu zmiennego, np. `wght=700` |
| `--features="lista"` | włączanie/wyłączanie cech OpenType (patrz przepis 4) |
| `--text="..."` / `--text-file=plik` | tekst wejściowy (alternatywa dla argumentu pozycyjnego) |
| `-u`, `--unicodes=lista` | tekst wejściowy jako punkty kodowe Unicode (hex) zamiast znaków |

### `hb-shape [OPCJE] PLIK_FONTU [TEKST]`

Te same opcje `--variations`/`--features`/`--font-size` co `hb-view`, plus `--output-format=text|json` do
wyboru formatu wyniku (JSON wygodniejszy do parsowania programowego).

### `hb-subset PLIK_FONTU [OPCJE]`

| Opcja | Znaczenie |
|---|---|
| `--unicodes=lista` | zakres/lista punktów kodowych do zachowania (np. `U+0041-005A,U+0104,U+0105`) |
| `--text=string` | zachowaj tylko znaki występujące w podanym tekście (prościej niż liczenie kodów ręcznie) |
| `--output-file=plik` | plik wynikowy |
| `--glyphs=lista` | zachowaj konkretne glify po ID zamiast po Unicode (rzadziej potrzebne) |
| `--layout-features=lista` | które tabele OpenType (GSUB/GPOS) zachować (domyślnie zachowuje bezpieczny zestaw) |

## 4. Przepisy krok po kroku

Przepisy 2–7 i 9–12 pochodzą z prób 28.09.2026 na kroju Satoshi (Fontshare, OTF) i Inter (zmienny, TTF, osie
`opsz`/`wght`) z `/danaco-nexus/danaco-programs/zasoby/kroje/`; przepisy 1, 8 i 13 sprawdzono ponownie 01.10.2026.

### Przepis 1 — kontrola pokrycia polskich znaków: najpierw `hb-shape`, potem obraz

```bash
hb-shape KohinoorZerone-One.otf "Ćó"      # [C=0+523|acutecomb=0@-508,162+0|o=1+508|acutecomb=1@-567,0+0]
hb-shape Styro-Regular.otf "Śą"           # [S=0+210|acutecomb=0+0|.notdef=1+906]
hb-shape Satoshi-Regular.otf "Ćó"         # [Cacute=0+…|oacute=1+…]  ← gotowe glify, tak ma być
hb-view --font-size 64 -o podglad.png Satoshi-Regular.otf "Zażółć gęślą jaźń ĄĆĘŁŃÓŚŹŻ"
```
**Sam obraz z `hb-view` nie dowodzi pokrycia.** Gdy krój nie ma litery „Ć”, HarfBuzz rozkłada ją na
`C + U+0301` i składa z bazy i akcentu `acutecomb` — w podglądzie wszystko wygląda dobrze (sprawdzone
01.10.2026 na Kohinoor Zerone: brak 12 liter, obraz poprawny). Czytaj wynik `hb-shape`:
- `Cacute`, `oacute` — krój ma gotowe litery: OK wszędzie (PDF, Word, stare systemy);
- `C|acutecomb@-508,162` — litera składana z kotwic: dobrze w przeglądarkach, źle w programach bez
  składania (generatory PDF, Office) — traktuj jako brak;
- `acutecomb=0+0` (przesunięcie zerowe) — akcent bez pozycjonowania, stoi obok litery: brak;
- `.notdef` — brak bez wyjścia.
Liczbowo dla wielu krojów naraz — przepis 13.

### Przepis 2 — wykrycie brakującego glifu (znak spoza pokrycia fontu)

```bash
hb-shape Satoshi-Regular.otf -u "U+1F600"     # emoji uśmiechu
```

**Wynik próby**: `[.notdef=0+500]` — glif `.notdef` (zwykle pusty prostokąt albo „x" w kółku) sygnalizuje
brak pokrycia. **Wzorzec do automatycznej kontroli**: uruchom `hb-shape` na całym planowanym tekście i
sprawdź `grep ".notdef"` w wyniku — jeśli obecne, font nie pokrywa jakiegoś użytego znaku i trzeba dobrać
inny krój albo dograć brakujący glif w `fontforge`.

### Przepis 3 — porównanie kerningu włączonego i wyłączonego (diagnoza „zbyt luźnego" tekstu)

```bash
hb-shape Satoshi-Regular.otf --features="-kern" "AVATAR"
hb-shape Satoshi-Regular.otf --features="+kern" "AVATAR"
```

**Wynik próby**: bez kerningu pozycje `A` między literami miały jednolitą szerokość awansu (645 jednostek
każda); z kerningiem szerokości zmieniły się (554, 580 itd.) — widoczna korekta odstępów między konkretnymi
parami liter (np. „AV" ciaśniej niż „AR"). Przydatne przy diagnozowaniu, czy problem z „rozjeżdżającym się"
tekstem w interfejsie to font bez tabeli kerningu, czy błąd w CSS/renderowaniu po stronie klienta.

### Przepis 4 — podgląd SVG do wstawienia bezpośrednio na stronę/w dokumencie

```bash
hb-view --output-file logotyp_probka.svg --output-format svg --font-size 48 \
  Satoshi-Bold.otf "Danaco Nexus"
```

**Wynik próby**: SVG 6,5 KB z konturami liter jako ścieżki wektorowe — gotowe do wstawienia jako wektor
(np. szybki szkic logotypu tekstowego przed przekazaniem do `inkscape`/`fontforge` do dalszej obróbki
kształtu).

### Przepis 5 — podgląd bezpośrednio w terminalu (bez zapisu pliku)

```bash
hb-view --output-format ansi --font-size 24 Satoshi-Regular.otf "Test ANSI"
```

**Wynik próby**: tekst wyrenderowany blokami Unicode bezpośrednio w konsoli — najszybszy sposób sprawdzenia
„czy w ogóle coś się renderuje" bez generowania i otwierania pliku, użyteczne przy iteracyjnym debugowaniu
w sesji agenta.

### Przepis 6 — test wagi fontu zmiennego (variable font) pod konkretny kontekst UI

```bash
hb-view --output-file naglowek_bold.png --variations="wght=700" --font-size 64 \
  "Inter[opsz,wght].ttf" "Bold Variable"
```

**Wynik próby**: 444×110 px, 4,3 KB — potwierdzone poprawne wygenerowanie wariantu wagi 700 (Bold) z
jednego pliku fontu zmiennego, bez potrzeby osobnego pliku „Inter-Bold.ttf". Przydatne przy szybkim
sprawdzeniu, jak wygląda konkretna waga przed zakodowaniem jej w CSS (`font-variation-settings`).

### Przepis 7 — podgląd PDF do dokumentu (np. próbka typograficzna do księgi znaku)

```bash
hb-view --output-file probka.pdf --output-format pdf --font-size 40 \
  Satoshi-Regular.otf "Dokument PDF test"
```

**Wynik próby**: poprawny `PDF document, version 1.7` — do wstawienia bezpośrednio w dokumentację marki
(księga znaku, przewodnik typograficzny) bez pośredniego kroku przez PNG/rasteryzację.

### Przepis 8 — dane JSON do automatycznej analizy szerokości tekstu (np. dopasowanie do kontenera UI)

```bash
hb-shape --output-format=json Satoshi-Regular.otf "Nexus"
```

**Wynik próby**: `[{"g":"N","cl":0,...,"ax":713,...},{"g":"e",...,"ax":511,...},...]` — suma wartości `ax`
(advance X) daje szerokość tekstu. **Jednostka zależy od `--font-size`**: bez niej to jednostki kroju
(`unitsPerEm` — Satoshi 1000, Inter **2048**: „AV” = `1273+1413`), z `--font-size=16` — piksele zaokrąglone do
całości (`10+11`, sprawdzone 01.10.2026). Szerokość w px = suma `ax` × rozmiar / `unitsPerEm`; zaokrąglanie
przy małych rozmiarach kumuluje błąd, więc licz w jednostkach kroju i skaluj na końcu — użyteczne, gdy agent musi programowo sprawdzić, czy dany nagłówek zmieści się w wyznaczonej
szerokości bez faktycznego renderowania obrazu.

### Przepis 9 — subsetting fontu do zestawu znaków (łacina + polskie znaki) pod stronę WWW

```bash
hb-subset Satoshi-Regular.otf \
  --unicodes="U+0020-007E,U+0104,U+0106,U+0118,U+0141,U+0143,U+00D3,U+015A,U+0179,U+017B,U+0105,U+0107,U+0119,U+0142,U+0144,U+00F3,U+015B,U+017A,U+017C" \
  --output-file=satoshi-pl-subset.otf
```

**Wynik próby**: 0,002 s, oryginał **49 560 B → subset 9 964 B** (redukcja ok. 80%). Lista `U+0020-007E`
pokrywa podstawową łacinę + ASCII, dalsze kody to polskie znaki diakrytyczne (ĄĆĘŁŃÓŚŹŻąćęłńóśźż) nieobjęte
podstawowym zakresem — bez nich strona z polskim tekstem miałaby brakujące znaki po agresywnym subsettingu.

### Przepis 10 — subsetting po faktycznym tekście strony (prościej niż liczenie kodów ręcznie)

```bash
hb-subset Satoshi-Bold.otf --text="$(cat naglowki_strony.txt)" --output-file=naglowki-subset.otf
```

Zamiast wyliczać zakresy Unicode ręcznie, `--text` bierze plik z faktyczną treścią strony i zachowuje
dokładnie te znaki, które się w nim pojawiają — najbezpieczniejszy sposób subsettingu pod konkretną stronę
(zero ryzyka pominięcia rzadkiego znaku, który jednak występuje w treści).

### Przepis 11 — porównanie kilku kandydatów na krój marki tym samym tekstem próbnym

```bash
for f in Satoshi-Bold.otf ClashDisplay-Bold.otf GeneralSans-Bold.otf; do
  hb-view --output-file "probka_${f%.otf}.png" --font-size 72 "$f" "Nexus Przestrzeń"
done
```

Wzorzec do szybkiego, obiektywnego porównania kilku krojów kandydujących do marki tym samym tekstem
próbnym i rozmiarem — agent generuje serię obrazów do wizualnego porównania obok siebie.

### Przepis 12 — sprawdzenie ligatury (np. czy krój łączy „fi"/„fl" w jeden znak)

```bash
hb-shape Satoshi-Regular.otf "difficult flow"
```

W wyniku sekwencji glifów widać, czy `f`+`i` zostało zamienione na jeden glif ligatury (mniej glifów w
wyniku niż znaków w tekście wejściowym) czy renderowane osobno — część krojów ma ligatury domyślnie
włączone przez cechę OpenType `liga`, część wymaga jawnego `--features="+liga"`.

### Przepis 13 — porównanie kandydatów na krój liczbami (gotowy skrypt)

```bash
S=/danaco-nexus/danaco-programs/katalog/skille/hb-view/references/porownaj_kroje.py
K=/danaco-nexus/danaco-programs/zasoby/kroje
$S $K/fontshare/satoshi/Satoshi-Regular.otf "$K/Inter[opsz,wght].ttf" $K/IBMPlexSerif-Regular.ttf \
   $K/fontshare/kohinoor-zerone/KohinoorZerone-One.otf $K/fontshare/styro/Styro-Regular.otf
$S "$K/Inter[opsz,wght].ttf" --wariant wght=700 --tekst "Oferta"     # inna grubość i tekst
```
Wynik 01.10.2026 (0,15 s dla 6 krojów; kerning w ‰ em, ujemny = ciaśniej):

| Krój | PL w cmap | składane | akcent źle | brak | szer. em | x/H | AV | To | Ty | LT |
|---|---|---|---|---|---|---|---|---|---|---|
| Satoshi Regular | 18 | 0 | 0 | 0 | 17,86 | 0,68 | −91 | −74 | −34 | −72 |
| Inter (zmienny) | 18 | 0 | 0 | 0 | 19,48 | 0,75 | −68 | −78 | −62 | −96 |
| IBM Plex Serif | 18 | 0 | 0 | 0 | 19,19 | 0,74 | −50 | −45 | **+5** | −70 |
| Kohinoor Zerone One | 6 | 12 | 0 | 0 | 16,51 | 0,77 | −80 | −50 | −20 | −90 |
| Styro Regular | 2 | 0 | **10** | **6** | — | 0,79 | **0** | −4 | **0** | −101 |

## 4b. Jak ocenić krój liczbami (kryteria)

- **Pokrycie**: do materiałów klienta tylko krój z 18/18 polskich liter w `cmap`. „Składane” akceptuj
  wyłącznie na stronie WWW, i to po obejrzeniu. „Akcent źle” albo „brak” — krój odpada albo idzie do
  `fontforge` (przepis 8 tamtego skilla), jeśli licencja pozwala.
- **x/H** (wysokość małych liter do wersalików, z `OS/2`): 0,70–0,76 — duża czytelność w małych
  stopniach (interfejs, tekst ciągły; Inter 0,75); 0,65–0,70 — elegancja, lepiej w nagłówkach i druku
  (Satoshi 0,68). Do tekstu poniżej 14 px wybieraj wyższy x/H.
- **Szerokość tekstu w em** (ten sam tekst): ekonomia składu. Różnica Satoshi 17,86 vs Inter 19,48 to
  ok. 9% — tyle więcej znaków zmieści się w przycisku lub nagłówku. Przy zamianie kroju w gotowym
  layoucie porównaj tę liczbę, zanim tekst zacznie się łamać.
- **Kerning par krytycznych** (AV, To, Ty, LT): dobrze skernowany krój ma wszystkie cztery ujemne, rzędu
  −30…−130 ‰ em. Zero = brak kerningu tej pary (Styro: AV i Ty) — w nagłówkach wersalikami widać dziury;
  dodatnia wartość (Plex Serif „Ty” +5) to świadoma decyzja projektanta albo brak — obejrzyj.
- **Ostateczna ocena jest wzrokowa** — liczby odsiewają kandydatów, ale wybór między dwoma dobrymi krojami
  rób na próbce w docelowym rozmiarze i kolorze (`hb-view` z `--font-size` równym rozmiarowi z projektu,
  ciemne tło: `--background=#0B0D14 --foreground=#E8E6F0`, sprawdzone 01.10.2026).

## 5. Jakość studyjna, wydajność, limity i pułapki

- **`hb-view` renderuje TYLKO jedną linię/akapit bez łamania wierszy** — do pełnego składu wielowierszowego
  tekstu (np. akapitu w dokumencie) użyj `weasyprint`/`scribus`, nie hb-view.
- **Domyślny rozmiar fontu to 256 px** — spory kadr; przy krótkich podpisach/etykietach warto zmniejszyć
  (`--font-size=48` czy mniej), inaczej obraz wynikowy będzie niepotrzebnie duży.
- **Ścieżki plików fontów z nawiasami kwadratowymi** (typowe dla nazw plików fontów zmiennych, np.
  `Inter[opsz,wght].ttf`) **trzeba cytować w powłoce** (`"nazwa[x,y].ttf"`), inaczej bash zinterpretuje
  nawiasy jako wzorzec glob.
- **`.notdef` w wyniku `hb-shape` = brak pokrycia znaku** — zawsze warto przelecieć wynik przez
  `grep notdef` przy automatycznej kontroli tekstu wielojęzycznego/ze znakami specjalnymi przed
  zatwierdzeniem kroju do produkcji.
- **Podgląd maskuje brak liter** — HarfBuzz składa „Ć” z „C” i akcentu (przepis 1); pokrycie sprawdzaj
  `hb-shape`/przepisem 13, nie samym obrazem.
- **Subsetting jest nieodwracalny** — zawsze zachowaj oryginalny plik fontu (nie nadpisuj `--output-file`
  na oryginale); subset służy do wdrożenia na stronie WWW, nie do dalszej edycji.
- **`hb-subset` zachowuje domyślnie bezpieczny zestaw tabel layoutu** — przy bardzo agresywnym subsettingu
  (rzadkie przypadki) niektóre zaawansowane cechy OpenType (np. warianty stylistyczne `ss01`) mogą zniknąć
  razem z nieużywanymi glifami, do których się odwołują — zweryfikuj subset tym samym `hb-shape`/`hb-view`
  na tekście testowym z użyciem tej cechy przed wdrożeniem.
- **Wydajność**: wszystkie operacje testowe to pojedyncze milisekundy — HarfBuzz jest jednym z najszybszych
  komponentów w całym potoku typograficznym, nie stanowi wąskiego gardła nawet przy dużej liczbie wywołań
  w pętli (np. test wielu kandydatów na krój, przepis 11).

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuchy:**

1. **Dobór kroju marki**: `danaco-zasoby szukaj`/`danaco-ikona` (znajdź kandydatów) → `hb-view` (podgląd
   każdego z polskim tekstem próbnym, przepis 1/11) → `fontforge` (jeśli trzeba poprawić pojedynczy glif)
   → `hb-subset`/`pyftsubset` (finalne okrojenie pod wdrożenie web).
2. **Przygotowanie fontu pod stronę WWW**: `hb-subset --text=<treść strony>` (przepis 10) →
   `fonttools`/`ttx` (konwersja do WOFF2 jeśli trzeba) → wdrożenie w CSS `@font-face`.
3. **Diagnostyka problemu z tekstem w interfejsie klienta**: `hb-shape --output-format=json` (dokładne
   pozycje i szerokości, przepis 8) → porównanie z tym, co faktycznie renderuje przeglądarka klienta →
   izolacja, czy problem leży w foncie, czy w kodzie CSS/JS.
4. **Księga znaku / przewodnik typograficzny**: `hb-view --output-format=pdf/svg` (próbki typograficzne,
   przepis 7) → złożenie w dokument przez `scribus`/`weasyprint`.

**Weryfikacja wyniku:**

- **Obecność `.notdef`** w wyniku `hb-shape` na pełnym planowanym tekście — brak `.notdef` = pełne pokrycie
  znaków.
- **Rozmiar pliku po subsettingu** — `ls -la` przed/po, oczekiwana redukcja rzędu 60–90% dla typowych
  fontów z pełnym zestawem Unicode ograniczonych do łaciny + polskich znaków.
- **Kontrola wizualna** — `identify plik.png` (wymiary sensowne, nie 0×0) i faktyczne obejrzenie
  wygenerowanego obrazu przez agenta, szczególnie po subsettingu (upewnij się, że polskie znaki wciąż się
  renderują z subsetu, nie tylko z oryginału — przepis 9/10 z faktycznym testem po okrojeniu).
- **Zgodność sumy szerokości** (`ax` z `hb-shape --output-format=json`) z oczekiwaną szerokością elementu
  UI — automatyczna kontrola bez renderowania obrazu.

## 7. Licencja

HarfBuzz jest wydawany na licencji **MIT** (bardzo permisywna, pełne użycie komercyjne bez ograniczeń) przez
konsorcjum deweloperów (Google, Red Hat, Mozilla i inni współtwórcy). Same kroje testowane w tym skillu
(Satoshi, Inter) mają własne licencje — Satoshi (Fontshare) na licencji darmowej do użytku komercyjnego z
własnymi warunkami Fontshare, Inter na licencji SIL Open Font License — obie pozwalają na użycie komercyjne,
ale warto sprawdzić aktualne warunki konkretnego kroju w `/danaco-nexus/danaco-programs/zasoby/kroje/manifest.json` przed
finalnym wdrożeniem w materiale klienckim.

**Uwaga do przepisów 9–10 (`hb-subset`)**: licencja Fontshare FFL (`kroje/fontshare/*/FFL.txt` — Satoshi,
Clash, General Sans, Kohinoor…) w sekcji 02 **zabrania subsettingu i konwersji formatu** bez zgody ITF
(sprawdzone 01.10.2026). Przepisy 9–10 na Satoshi to próba techniczna; produkcyjnie subsetuj tylko kroje
OFL (Inter, IBM Plex, `fontsource/`), a dla Fontshare używaj oficjalnych plików WOFF2. Podgląd i pomiary
(`hb-view`, `hb-shape`) są dozwolone dla każdego kroju.
