---
name: ttfautohint
description: "Dodaje automatyczny hinting do kroju TrueType (ttfautohint 1.8.4): instrukcje fpgm, prep, cvt, które na Windows (GDI, ClearType) i ekranach 96 dpi wyrównują kreski liter do siatki pikseli, więc tekst 9–16 px jest ostry i równy; zakres stopni, wysokość x, zgodność z Windows, usuwanie hintów. Używaj zawsze, gdy pada: krój marki do instalacji na komputerach z Windows, font do Worda i PowerPointa, litery nierówne lub rozmyte w małym stopniu, krój bez hintingu, usuń hinting — także gdy użytkownik nie wymienia ttfautohint. WOFF2 na współczesne strony zwykle bez hintingu (pyftsubset), kroje CFF (OTF) nie są obsługiwane."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0619
  program: ttfautohint
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.8.4"
---

# ttfautohint — hinting TrueType dla małych stopni na Windows

Hinting to program w kroju, który przy małym stopniu przesuwa punkty konturu tak, by pionowe i poziome
kreski trafiały w całe piksele. macOS, iOS, Android i przeglądarki na ekranach HiDPI hinting ignorują
albo prawie nie używają; Windows z GDI/ClearType (Word, PowerPoint, starsze aplikacje) i ekrany 96 dpi
— tak. Krój zmienny lub świeżo skompilowany zwykle nie ma hintów i w Wordzie na Windows wygląda
nierówno: litery „pływają”, kreski mają różną grubość.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ttfautohint` (pakiet systemowy), `ttfautohint 1.8.4`; alias `ttfautohintGUI` (okno — nie używaj) |
| wejście | tylko kontury TrueType (`glyf`); CFF (OTF) → „CFF outlines are not supported”, kod 1 |
| czas | ułamek sekundy na styl |
| koszt | Space Grotesk 400: 88 324 → 116 044 B (+31%); dochodzą tabele `fpgm` (3596 B), `prep`, `cvt` |

## Kiedy hintować

| Sytuacja | Decyzja |
|---|---|
| krój marki instalowany na komputerach klienta z Windows, szablony DOCX i PPTX | **hintuj**, statyczne grubości |
| interfejs aplikacji desktopowej na Windows, tekst 9–14 px | **hintuj** |
| WOFF2 na współczesną stronę | zwykle nie — rośnie plik, korzyść znikoma; ewentualnie tylko krój tekstu podstawowego |
| PDF, druk, ekrany HiDPI, macOS | nie — hinty są ignorowane |
| krój ma już ręczne hinty projektanta (np. IBM Plex) | nie nadpisuj bez potrzeby — `ttfautohint` je zastąpi |

## Opcje

| Opcja | Działanie |
|---|---|
| `ttfautohint WE.ttf WY.ttf` | hinting z ustawieniami domyślnymi (zakres 8–50 PPEM) |
| `-l N`, `-r N` | zakres stopni (PPEM) z osobnymi zestawami hintów; `-r 30` zmniejsza plik |
| `-G N` | powyżej N PPEM hinting wyłączony całkowicie |
| `-x N` | podnosi wysokość x w małych stopniach (czytelność 9–14 px) |
| `-W` | zgodność z Windows (pionowe metryki `usWinAscent/Descent`) — dla krojów do biura |
| `-a qss` | tryb grubości kresek dla skali szarości, GDI ClearType i DirectWrite (`n` naturalny, `q` kwantyzowany, `s` mocny) |
| `-F "-H"` | dopisuje sufiks do nazwy rodziny |
| `-n` | bez dopisku ttfautohint w wersji kroju |
| `-d` | usuwa wszystkie hinty |
| `-i` | ignoruje flagę `fsType` zabraniającą zmian |

## Przepisy

### 1. Statyczna grubość kroju zmiennego z hintingiem

```bash przepis
S=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
fonttools varLib.instancer "$S" wght=400 -o Marka-Regular.ttf > /dev/null 2>&1
ttfautohint -W -x 14 Marka-Regular.ttf Marka-Regular-h.ttf
fonttools ttx -q -l Marka-Regular-h.ttf | grep -oE 'fpgm|prep|cvt ' | tr '\n' ' '; echo
echo "rozmiar: $(stat -c %s Marka-Regular.ttf) -> $(stat -c %s Marka-Regular-h.ttf) B"
# oczekiwane: cvt  fpgm prep
# oczekiwane: rozmiar: 88324 ->
```

Do biura hintuj statyczne grubości: krój zmienny zostaje zmienny, ale hinty liczone są tylko dla
instancji domyślnej, a pakiety biurowe i tak go nie obsługują dobrze.

### 2. Mniejszy plik: hinty tylko do 30 px i usuwanie hintów

```bash przepis
S=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
fonttools varLib.instancer "$S" wght=400 -o k.ttf > /dev/null 2>&1
ttfautohint k.ttf pelny.ttf
ttfautohint -r 30 -G 40 k.ttf maly.ttf
ttfautohint -d pelny.ttf bez.ttf
echo "pełny $(stat -c %s pelny.ttf) B, do 30 px $(stat -c %s maly.ttf) B"
echo "po -d: $(fonttools ttx -q -l bez.ttf | grep -cE 'fpgm|cvt ') tabel hintów"
# oczekiwane: pełny
# oczekiwane: po -d: 0 tabel hintów
```

### 3. Krój CFF nie przejdzie

```bash przepis
O=$(grep -m1 -P '\totf\t' /danaco-nexus/danaco-programs/zasoby/kroje/indeks.tsv | cut -f10)
ttfautohint "$O" wynik.ttf 2>&1 || echo "kod=$?"
# oczekiwane: CFF outlines are not supported
# oczekiwane: kod=1
```

OTF z konturami CFF hintuje się inaczej (hinty PostScript w samym CFF); do Windows wystarczy zwykle
krój w wersji TTF od producenta — Google Fonts i Fontsource dają TTF.

## Kontrola wyniku

- Tabele `fpgm`, `prep`, `cvt` obecne (`fonttools ttx -l`), kształty bez zmian (`diffenator2 diff …
  --no-words` — zmienione tylko tabele hintów i `head`).
- Podgląd `hb-view` **nie pokazuje** różnicy: cairo nie wykonuje instrukcji TrueType. Efekt ocenia się
  na Windows w Wordzie przy 9–12 pt albo w przeglądarce na ekranie 96 dpi.

## Pułapki

- Flaga `fsType` „no modification” zatrzymuje program — wtedy dodaj `-i`.
- Ręczne hinty projektanta zostają zastąpione automatycznymi — zwykle gorszymi; IBM Plex Serif po
  `ttfautohint` stał się mniejszy, bo tamte hinty były obszerniejsze.
- Hinty nie poprawią źle narysowanego kroju: nierówne grubości kresek w konturze zostaną nierówne.
- `ttfautohintGUI` otwiera okno — na serwerze tylko wersja wiersza poleceń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ttfautohint` · danaco-id-0619 · plik `SKILL.md`
