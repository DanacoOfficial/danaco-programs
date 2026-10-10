---
name: transicc
description: "Przelicza pojedyncze kolory i całe palety (plik CGATS) między profilami ICC programem transicc z LittleCMS 2.17: RGB, CMYK, Lab, XYZ, skala szarości, z wyborem intencji i kompensacją czarnego punktu; profile drukowe ECI i basICColor (ISO Coated v2, PSO Uncoated, gazeta) leżą w /usr/share/color/icc. Skrypt paczki ocenia paletę marki przed drukiem: CMYK, suma farb (TAC), ΔE2000 po konwersji w obie strony i werdykt ok, proof albo poza gamutem. Używaj zawsze, gdy pada: kolor marki na CMYK, wartości CMYK do księgi znaku, czy ten kolor się wydrukuje, Lab koloru, profil drukarni, Pantone czy CMYK — także gdy użytkownik nie wymienia transicc. Całe pliki: jpgicc (JPEG), tificc (TIFF)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0618
  program: transicc
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "LittleCMS 2.17 (transicc 5.1)"
---

# transicc — kolor marki między profilami ICC

`transicc` liczy, jaką wartość ma kolor po przejściu z jednej przestrzeni barw do drugiej według profili
ICC. Nie zapisuje obrazów — daje liczby: CMYK do księgi znaku, Lab do kontroli, ΔE do decyzji, czy kolor
w ogóle da się wydrukować. Liczby CMYK bez nazwy profilu nic nie znaczą: ten sam kolor ma inne wartości
na kredzie, papierze offsetowym i gazecie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `transicc` (pakiet systemowy), `LittleCMS ColorSpace conversion calculator - 5.1 [LittleCMS 2.17]` |
| profile wbudowane | `*sRGB`, `*Lab`, `*Lab2`, `*Lab4`, `*XYZ`, `*Gray22`, `*Gray30`, `*null` |
| profile w plikach | `/usr/share/color/icc` (101 plików): tabela niżej, także `sRGB.icc`, `DisplayP3-v4.icc`, `compatibleWithAdobeRGB1998.icc` |
| kody wyjścia | 0 sukces; 1 brak pliku profilu (`File '…' not found`) |

| Profil | Podłoże | Limit farby (TAC) | L\* najciemniejszej czerni |
|---|---|---|---|
| `ISOcoated_v2_bas.ICC` (FOGRA39) | kreda, offset — domyślny w Europie | 330% | 12,4 |
| `ISOcoated_v2_300_bas.ICC` | kreda, krótsze schnięcie | 300% | |
| `PSO_Coated_NPscreen_ISO12647_bas.ICC` | kreda, raster FM | 330% | |
| `PSO_Uncoated_ISO12647_bas.ICC` (FOGRA47) | papier niepowlekany, firmowy | 300% | ok. 30 |
| `ISOuncoatedyellowish_bas.ICC` | niepowlekany żółtawy, ekologiczny | 300% | |
| `PSO_LWC_Improved_bas.ICC`, `SC_paper_bas.ICC` | rotacja: czasopisma, gazetki | ≤ 300% | |
| `ISOnewspaper_v4_26_bas.ICC` | gazeta | 240% | 43,2 |

Profil od drukarni ma zawsze pierwszeństwo przed tą tabelą.

## Składnia

`echo "R G B" | transicc -n -i<profil> -o<profil> -t<intencja> [-b] 2>/dev/null` — opcje **sklejone
z wartością** bez spacji, profile wbudowane z gwiazdką w apostrofach (`-i'*sRGB'`).

| Opcja | Działanie |
|---|---|
| `-n` | same liczby; baner wersji idzie na stderr także wtedy — w skryptach `2>/dev/null` |
| `-t0` / `-t1` / `-t2` / `-t3` | percepcyjna (**domyślna**) / kolorymetryczna względna / nasycenie / absolutna |
| `-b` | kompensacja czarnego punktu — przy konwersji do CMYK prawie zawsze |
| `-l<link.icc>` | gotowy profil device link zamiast pary `-i`/`-o` (buduje go `collink`) |
| `-ew`, `-ex` | wynik jako 16 bitów albo szesnastkowo |
| `PLIK_WE PLIK_WY` | wsad: lista kolorów w formacie CGATS (przepis 3) |

Wejście RGB 0–255, wynik CMYK w procentach 0–100, Lab jako L\* a\* b\*. Dla koloru marki podawaj `-t1`
jawnie — bez `-t` liczy się percepcyjnie i wartości mogą odbiegać od oczekiwanych.

## Jak ocenić wynik

1. **ΔE2000 po konwersji w obie strony** (sRGB → CMYK profilu → Lab) wobec Lab oryginału: ≤ 2 dobrze,
   2–5 widoczna różnica — proof dla klienta, > 5 kolor poza gamutem — kolor dodatkowy (Pantone, HKS)
   albo zatwierdzony zamiennik CMYK zapisany w księdze znaku.
2. **Suma farb (TAC)** w limicie profilu — przekroczenie to odbijanie i zacieki.
3. **Czerń**: kolor ciemniejszy niż czerń profilu zawsze da duże ΔE — to fizyka papieru, nie błąd.

Nasycone fiolety i „elektryczne” błękity RGB nie mieszczą się w CMYK żadną intencją (Iris `#4B3BFF`:
ΔE 12,1 na kredzie, 15,8 na offsetowym). Wartości CMYK marki podawaj osobno dla papieru powlekanego
i niepowlekanego, jak w Pantone C i U.

## Przepisy

### 1. Kolor marki na CMYK kredy i z powrotem na Lab

```bash przepis
P=/usr/share/color/icc/ISOcoated_v2_bas.ICC
echo "75 59 255" | transicc -n -i'*sRGB' -o"$P" -t1 -b 2>/dev/null | tee cmyk.txt
transicc -n -i"$P" -o'*Lab' -t1 < cmyk.txt 2>/dev/null
echo "75 59 255" | transicc -n -i'*sRGB' -o'*Lab' -t1 2>/dev/null
# oczekiwane: 89.6284 73.8048 0.0000 0.0000
```

Drugi i trzeci wiersz to Lab po wydruku i Lab oryginału — różnica w b\* pokazuje utratę nasycenia.

### 2. Paleta marki przed oddaniem do drukarni

```bash przepis
"$SKILL_DIR/scripts/paleta-druk.sh" /usr/share/color/icc/ISOcoated_v2_bas.ICC '#4B3BFF' '#00A651' '#0B0B0F'
# oczekiwane: #4B3BFF	90	74	0	0	163	12.1	poza gamutem - kolor dodatkowy/Pantone
# oczekiwane: #00A651	79	2	86	0	167	1.2	ok
# oczekiwane: #0B0B0F	84	76	61	87	308	6.9	czern - najciemniej, jak sie da
```

Skrypt liczy CMYK z `-t1 -b`, TAC, ΔE2000 (przez `python-kolor`) i werdykt; L\* czerni profilu wypisuje
na stderr. `TAC_MAX=300` zmienia limit farby, `INTENCJA=0` intencję. Tabelę z nazwą profilu i intencją
zapisz w dokumentacji marki.

### 3. Wsad z pliku CGATS

```bash przepis
cp "$SKILL_DIR/assets/paleta-rgb.cgats" paleta.txt
transicc -i'*sRGB' -o/usr/share/color/icc/ISOcoated_v2_bas.ICC -t1 -b paleta.txt wynik.txt 2>/dev/null
grep -E '^ (Iris|Zielen)' wynik.txt
# oczekiwane: Iris	89.63	73.8	0	0
# oczekiwane: Zielen	79.17	2.194	85.78	0
```

Szablon `assets/paleta-rgb.cgats` skopiuj i zastąp wiersze danych swoimi kolorami. `NUMBER_OF_FIELDS` musi równać się liczbie kolumn z `SAMPLE_ID`, a `NUMBER_OF_SETS` liczbie wierszy —
inaczej cały plik jest odrzucany (`Wrong NUMBER_OF_FIELDS`). Nazwy kolumn: `RGB_R RGB_G RGB_B`,
`CMYK_C CMYK_M CMYK_Y CMYK_K`, `LAB_L LAB_A LAB_B`. Wynik rozdziela kolumny tabulatorem, `SAMPLE_ID`
zostaje.

### 4. Kompensacja czarnego punktu w ciemnym kolorze i błędny profil

```bash przepis
P=/usr/share/color/icc/ISOcoated_v2_bas.ICC
echo "11 11 18" | transicc -n -i'*sRGB' -o"$P" -t1 2>/dev/null
echo "11 11 18" | transicc -n -i'*sRGB' -o"$P" -t1 -b 2>/dev/null
echo "255 0 0" | transicc -n -i nie-ma.icc -o'*sRGB' 2>&1 || echo "kod=$?"
# oczekiwane: 87.9438 82.8611 61.6449 90.7378
# oczekiwane: 84.7074 76.8917 58.8785 85.7542
# oczekiwane: kod=1
```

Bez `-b` ciemne kolory marki zlewają się w jedną czerń (K 91 i TAC 323%); z `-b` różnice cieni zostają.
Komunikat o braku profilu idzie razem z banerem — w skryptach sprawdzaj kod wyjścia.

## Pułapki

- Brak `-n` uruchamia tryb pytań interaktywnych — w skrypcie zawsze `-n` i dane przez potok.
- `-s` (tryb ograniczony) z wyjściem `*Lab` daje wartości przycięte do 0–1 — nie używaj go z Lab.
- Czysta czerń tekstu ma być K=100 bez CMY: ustawiasz ją w programie składu, nie konwersją z RGB
  (RGB 0 0 0 zawsze daje czerń wielofarbową 85/78/72/95).
- Metadane profilu (klasa, przestrzeń, wersja) czyta `exiftool -ProfileDescription -ProfileClass PLIK`.
- Pliki JPEG i TIFF konwertują `jpgicc` i `tificc`, PDF — `gs` z `-sColorConversionStrategy=CMYK`.

## Pliki paczki

- `assets/paleta-rgb.cgats` — szablon wsadu CGATS z trzema kolorami RGB (przepis 3); kopiuj, gdy paleta
  ma kilkadziesiąt kolorów albo wynik ma trafić do arkusza.
- `scripts/paleta-druk.sh` — ocena palety hex na wybranym profilu: CMYK, TAC, ΔE2000, werdykt
  (przepis 2); sięgnij przy każdym przygotowaniu kolorów marki do druku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `transicc` · danaco-id-0618 · plik `SKILL.md`
