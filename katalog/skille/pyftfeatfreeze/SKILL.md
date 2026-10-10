---
name: pyftfeatfreeze
description: "Zamraża cechy OpenType kroju (zestawy stylistyczne ss01–ss20, przekreślone zero, cyfry nautyczne onum, tabelaryczne tnum, kapitaliki smcp) jako domyślne glify i zmienia nazwę rodziny (pyftfeatfreeze 1.32.2 z pakietu opentype-feature-freezer). Wtedy wariant działa w Wordzie, PowerPoincie, Canvie, CMS i każdym programie bez obsługi cech OpenType. Używaj zawsze, gdy pada: alternatywne a lub cyfry marki w PowerPoint, zestaw stylistyczny domyślnie, krój marki do programu biurowego, przekreślone zero na stałe, lista cech kroju — także gdy użytkownik nie wymienia pyftfeatfreeze. Podzbiór na stronę: pyftsubset; sprawdzenie wyniku: hb-shape."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0597
  program: pyftfeatfreeze
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.32.2"
---

# pyftfeatfreeze — cecha OpenType na stałe

Przeglądarki i programy graficzne włączają zestawy stylistyczne na żądanie, ale Word, PowerPoint,
Canva i większość CMS-ów tego nie potrafią. Marka, która używa np. jednopiętrowego „a” albo cyfr
nautycznych, wygląda tam inaczej niż w księdze znaku. `pyftfeatfreeze` przepina tablicę `cmap` tak,
by znak od razu wskazywał glif alternatywny, i nadaje plikowi nową nazwę rodziny, żeby nie kolidował
z oryginałem po instalacji.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pyftfeatfreeze` (środowisko `grafika/kroje-python`), `--version` → `1.32.2` |
| wejście | TTF, OTF, także kroje zmienne (osie zostają) |
| działa dla | podstawień 1:1 i alternatyw GSUB: `ssNN`, `zero`, `onum`, `lnum`, `tnum`, `smcp`, `c2sc`, `case`, `salt` |
| nie działa | ligatury (`liga`, `dlig`), kerning i pozycjonowanie (GPOS), cechy kontekstowe |

## Opcje

| Opcja | Działanie |
|---|---|
| `-f 'ss01,zero'` | cechy do zamrożenia |
| `-r` | raport: skrypty i lista cech kroju — **zawsze najpierw** |
| `-S -U Sufiks` | dopisuje sufiks do nazwy rodziny („IBM Plex Serif Biuro”) |
| `-R 'Stara/Nowa,…'` | zamienia napisy w tabeli `name` — nowa nazwa rodziny w całości |
| `-n` | wypisuje przepięte glify |
| `-s latn -l 'PLK '` | skrypt i język cech (`locl`) |
| `-i` | dopisuje informację o zmianie do wersji kroju |

## Przepisy

### 1. Lista cech i zamrożenie przekreślonego zera

```bash przepis
P=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/ibmplexserif/IBMPlexSerif-Regular.ttf
pyftfeatfreeze -r "$P" | grep '^-f'
pyftfeatfreeze -f zero -S -U Biuro "$P" Plex-Biuro-Regular.ttf
hb-shape --no-positions Plex-Biuro-Regular.ttf "0"
fonttools ttx -q -t name -o - Plex-Biuro-Regular.ttf | grep -m1 -A1 'nameID="4"' | tail -1
# oczekiwane: ss01,ss02,ss03,ss04,ss05,sups,zero
# oczekiwane: [zero.alt01=0]
# oczekiwane: IBM Plex Serif Biuro Regular
```

`hb-shape` po zamrożeniu musi pokazać glif alternatywny bez podawania `--features` — to dowód, że
program biurowy też go zobaczy.

### 2. Nieistniejąca cecha nie daje błędu

```bash przepis
P=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/ibmplexserif/IBMPlexSerif-Regular.ttf
pyftfeatfreeze -f smcp "$P" kapitaliki.ttf && echo "kod=$?"
hb-shape --no-positions kapitaliki.ttf "a"
# oczekiwane: kod=0
# oczekiwane: [a=0]
```

Plik powstaje, kod 0, a nic się nie zmieniło — IBM Plex Serif nie ma `smcp`. Dlatego zawsze `-r`
przed i `hb-shape` po.

### 3. Krój zmienny marki pod nową nazwą rodziny

```bash przepis
S=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
pyftfeatfreeze -f ss01 -S -U Marka -R 'Space Grotesk/Kanciasty' -n "$S" Kanciasty-Marka.ttf | tr ' ' '\n' | grep -c ss01
hb-shape --no-positions Kanciasty-Marka.ttf "ą"
echo "osi: $(fonttools ttx -q -t fvar -o - Kanciasty-Marka.ttf | grep -c AxisTag)"
fonttools ttx -q -t name -o - Kanciasty-Marka.ttf | grep -m1 -A1 'nameID="1"' | tail -1
# oczekiwane: [aogonek.ss01=0]
# oczekiwane: osi: 1
# oczekiwane: Kanciasty Marka
```

Przepięto 27 glifów z rodziny „a” (także `ą`), oś `wght` została. Do programów biurowych lepiej dać
statyczne grubości: najpierw `fonttools varLib.instancer … wght=400`, potem zamrożenie.

## Pułapki

- Bez `-S`/`-R` nowy plik ma nazwę oryginału i po instalacji zastępuje go w systemie klienta.
- Ligatury i kerning nie dają się zamrozić — program je pomija bez komunikatu.
- Część cech działa tylko w kontekście języka (`locl`); podaj `-s latn -l 'PLK '`, gdy chodzi o polski
  wariant „ó” w kroju, który go ma.
- Po zamrożeniu cech w podzbiorze WOFF2 cecha przestaje być potrzebna — `pyftsubset` z
  `--layout-features=-ss01` zmniejszy plik.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyftfeatfreeze` · danaco-id-0597 · plik `SKILL.md`
