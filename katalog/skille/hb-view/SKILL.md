---
name: hb-view
description: "Renderuje napis wybranym plikiem kroju do PNG, SVG albo PDF silnikiem HarfBuzz 12.3 (kerning, ligatury, cechy OpenType ss01 i cv11, osie kroju zmiennego, kolor i tło) oraz składa planszę porównania kilku krojów obok siebie, także z wycinkiem logo klienta jako wzorem. Pierwszy wybór przy doborze kroju do logotypu i identyfikacji: porównanie kandydatów z kroje-szukaj, rozpoznanie kroju z obrazu, próbka dla klienta, kontrola polskich znaków — zamiast zgadywania kroju albo wpisywania tekstu w SVG ręcznie w kodzie. Używaj zawsze, gdy trzeba zobaczyć napis marki w konkretnym kroju, nawet gdy użytkownik nie wymienia hb-view. Napis do logo w krzywych jedną ścieżką: fonttools."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0569
  program: hb-view
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "HarfBuzz 12.3.2"
---

# hb-view — napis w kroju do obrazu, porównanie krojów

`hb-view` kształtuje tekst HarfBuzzem (tym samym silnikiem co Chrome, Firefox i LibreOffice) i rysuje
wynik przez cairo do PNG, SVG, PDF, PS albo EPS. To, co pokazuje, jest dokładnie tym, co zobaczy klient
w przeglądarce: kerning, ligatury, warianty stylistyczne, polskie znaki.

## Miejsce w ścieżce logo

Krok 4 (logotyp słowny), etap wyboru kroju. Wejście: lista plików kandydatów z
`kroje-szukaj --pl --pliki`, a przy rozpoznawaniu kroju — wycinek PNG napisu z logo klienta
(opis liter modelem wizyjnym `llama-mtmd-cli` z Qwen3-VL albo `rozpoznaj-kroj` → kandydaci z
`kroje-szukaj` → plansza `scripts/porownaj-kroje.sh` z `WZOR=wycinek.png`). Wyjście: wybrany plik kroju,
osie i cechy, które idą do `fonttools` (`napis-na-krzywe.py`) po napis w krzywych. Wpisanie tekstu w SVG
ręcznie w kodzie albo dobór kroju „na oko z pamięci” nie zastępuje tego porównania.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| ten sam napis w 2–8 krojach na jednej planszy, wybór kroju marki | **hb-view** + `scripts/porownaj-kroje.sh` |
| który krój jest na logo klienta (porównanie ze wzorem) | **hb-view** + `WZOR=` |
| kandydaci liczbami: polskie znaki, szerokość, x/H, kerning AV/To/Ty/LT | **hb-view** + `scripts/porownaj-kroje-liczby.py` |
| próbka kroju dla klienta PNG/PDF, sprawdzenie `ss01`, `cv11`, grubości | **hb-view** |
| napis do logo w krzywych jedną ścieżką, z trackingiem | `fonttools` (`napis-na-krzywe.py`) |
| lista glifów i przesunięć (diagnoza) | `hb-shape` |
| przycięcie kroju do znaków | `hb-subset`, `fonttools subset` |
| szukanie kroju z polskimi znakami | `kroje-szukaj` |
| akapit z łamaniem wierszy | `weasyprint`, `typst` — hb-view rysuje jeden wiersz |

## Opcje

`hb-view [OPCJE] PLIK_KROJU [TEKST]` — `--help` pokazuje tylko grupy, pełna lista: `hb-view --help-all`.

| Opcja | Znaczenie |
|---|---|
| `-o plik`, `-O png\|svg\|pdf\|ps\|eps\|ansi` | plik wyjścia i format (bez `-O` z rozszerzenia) |
| `--font-size=N` | wielkość em w px (domyślnie 256) |
| `--variations=wght=700,wdth=90` | osie kroju zmiennego |
| `--features=ss01,cv11,-liga,+smcp` | cechy OpenType |
| `--background=RRGGBB[AA]`, `--foreground=RRGGBB` | tło (`00000000` = przezroczyste, w SVG bez prostokąta tła) i kolor |
| `--margin=N` | margines (domyślnie 16) |
| `--text-file=plik`, `-u U+0104,U+0105` | tekst z pliku albo z kodów |
| `--font-bold=0.05`, `--font-slant=0.2` | syntetyczne pogrubienie i pochylenie — do logo nie, wybierz prawdziwą grubość |

Tracking (światło między literami) nie istnieje w hb-view — ustawiasz go w `fonttools`
(`--tracking`). Na planszy porównuj kroje z odstępami projektanta.

## Przepisy

Kroje z biblioteki serwera: Space Grotesk (`wght` 300–700), Inter (`opsz`, `wght`),
Kohinoor Zerone One (Fontshare, niepełne polskie znaki).

### 1. Plansza porównania kandydatów

```bash przepis
G=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl
magick -size 300x80 xc:white -fill black -draw "rectangle 20,20 280,60" wzor.png
OSIE=wght=700 WZOR=wzor.png "$SKILL_DIR/scripts/porownaj-kroje.sh" plansza.png "Zażółć Nexus" \
  "$G/spacegrotesk/SpaceGrotesk[wght].ttf" "$G/inter/Inter[opsz,wght].ttf"
# oczekiwane: plansza.png: 2 krojów
```

Każdy kandydat dostaje ten sam napis, rozmiar, grubość i kolor, a nad nim nazwę pliku. `WZOR` stawia na
górze wycinek napisu z logo klienta — porównuj kształt „a”, „g”, „R”, zakończenia kresek i proporcje,
nie samą grubość. Planszę obejrzyj (Read na PNG) przed decyzją; liczby z przepisu 4 tylko odsiewają.

### 2. Warianty stylistyczne zmieniają znak

```bash przepis
# opcja-spoza-pomocy: --font-size — hb-view --help-all
# opcja-spoza-pomocy: --features — hb-view --help-all
I=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/inter/'Inter[opsz,wght].ttf'
hb-view --font-size=120 -o a.png "$I" "Raga"
hb-view --font-size=120 --features=cv11 -o a-cv11.png "$I" "Raga"
roznica=$(magick compare -metric AE a.png a-cv11.png null: 2>&1 | cut -d' ' -f1 || true)
echo "różnych pikseli: $roznica"; hb-shape --no-positions --features=cv11 "$I" "a"
# oczekiwane: [a.1=0]
```

Inter `cv11` daje jednopiętrowe „a”, Space Grotesk `ss01` inne „a”, `ss03` inne „y” (`hb-shape` pokazuje
nazwy `a.ss01`, `y.ss03`). Wariant stylistyczny często odróżnia logotyp od tego samego kroju w treści —
sprawdź listę cech kroju, zanim zaczniesz rysować własne litery.

### 3. Napis jako SVG z konturami glifów

```bash przepis
# opcja-spoza-pomocy: --background — hb-view --help-all
# opcja-spoza-pomocy: --margin — hb-view --help-all
# opcja-spoza-pomocy: --font-size — hb-view --help-all
# opcja-spoza-pomocy: --variations — hb-view --help-all
S=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
hb-view -O svg --background=00000000 --margin=0 --font-size=100 --variations=wght=700 -o napis.svg "$S" "Nexus"
echo "use=$(grep -c '<use' napis.svg) rect=$(grep -c '<rect' napis.svg) text=$(grep -c '<text' napis.svg)"
# oczekiwane: use=5 rect=0 text=0
```

SVG z cairo trzyma kontury glifów w `<defs>` i stawia je `<use>` z kerningiem HarfBuzz. To wystarcza do
podglądu i szkicu; plik dla klienta rób skryptem `fonttools` (jedna ścieżka, bez `<use>`, z trackingiem),
bo część programów (stare wycinarki, niektóre CMS) nie obsługuje `<use>`. Bez przezroczystego tła SVG
dostaje biały prostokąt pod napisem.

### 4. Kandydaci liczbami

```bash przepis
Z=/danaco-nexus/danaco-programs/zasoby
"$SKILL_DIR/scripts/porownaj-kroje-liczby.py" "$Z/web/kroje/google/ofl/spacegrotesk/SpaceGrotesk[wght].ttf" \
  "$Z/kroje/fontshare/kohinoor-zerone/KohinoorZerone-One.otf" | tee liczby.tsv
# oczekiwane: SpaceGrotesk[wght].ttf	18	0	0	0
# oczekiwane: KohinoorZerone-One.otf	6	12	0	0
```

Kolumny: polskie litery w `cmap` (wymagane 18), składane z kotwic, akcent bez pozycji, brak; szerokość
tekstu w em; x/H; kerning par AV, To, Ty, LT w ‰ em. Kohinoor ma 6 z 18 liter — obraz wygląda dobrze,
bo HarfBuzz składa „Ć” z „C” i akcentu, ale PDF z generatora albo Word pokaże braki. Do logo i materiałów
klienta tylko 18/18. Kerning par krytycznych równy 0 oznacza dziury w wersalikach.

### 5. Próbka na tle marki

```bash przepis
# opcja-spoza-pomocy: --font-size — hb-view --help-all
# opcja-spoza-pomocy: --background — hb-view --help-all
# opcja-spoza-pomocy: --foreground — hb-view --help-all
S=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
hb-view --font-size=64 --background=0B0D14 --foreground=E8E6F0 -o ciemne.png "$S" "Zażółć gęślą jaźń"
magick ciemne.png -format '%[hex:p{0,0}] %wx%h\n' info:
# oczekiwane: 0B0D14
```

Krój wybieraj w docelowym rozmiarze i kolorze: jasny tekst na ciemnym tle optycznie pogrubia litery,
cienkie kroje (Light, Hairline) w małym stopniu znikają. Kontrast pary kolorów sprawdź `apca-kontrast`.

### 6. Format wyjścia spoza listy

```bash przepis
S=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
hb-view -O webp -o x.webp "$S" Nexus 2>&1 || true
# oczekiwane: Unknown output format
```

WebP, JPG i AVIF rób z PNG (`magick`, `vips`).

## Pułapki

- Obraz nie dowodzi pokrycia znaków: HarfBuzz składa brakujące „Ć” z bazy i akcentu. Licz przepisem 4
  albo `hb-shape` (szukaj `.notdef` i par `C|acutecomb`).
- Krój zmienny bez `--variations` rysuje instancję domyślną (Space Grotesk: Light 300).
- Ścieżki z nawiasami (`Inter[opsz,wght].ttf`) cytuj, inaczej powłoka potraktuje je jak wzorzec.
- Bez `-o` hb-view pisze na terminal: PNG jako dane binarne, `ansi` jako bloki znaków.
- Domyślny rozmiar 256 px daje duże pliki — do planszy 72–120 px, do kontroli detalu 256.
- `--font-bold` i `--font-slant` to deformacja geometrii, nie krój — projektant tego nie zaakceptuje.

## Pliki paczki

- `scripts/porownaj-kroje.sh` — plansza PNG: napis w każdym kandydacie z podpisem, opcjonalny wzór na
  górze (przepis 1); sięgnij przy każdym wyborze lub rozpoznawaniu kroju.
- `scripts/porownaj-kroje-liczby.py` — tabela TSV: polskie znaki, szerokość w em, x/H, kerning par
  krytycznych (przepis 4); sięgnij, gdy kandydatów jest więcej niż 4 albo trzeba uzasadnić odrzucenie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hb-view` · danaco-id-0569 · plik `SKILL.md`
