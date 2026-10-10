---
name: psicc
description: "psicc (LittleCMS 2.17) generuje z profili ICC zasoby koloru PostScript: CSA (Color Space Array, opis przestrzeni wejściowej RGB lub CMYK, na przykład /CIEBasedDEFG dla ISO Coated v2) i CRD (Color Rendering Dictionary, słownik renderowania na urządzeniu wyjściowym) z intencją, kompensacją czarnego punktu i wyborem precyzji. Paczka daje skrypt csa-crd.sh, który generuje zasób i sprawdza go interpretatorem gs. Używaj, gdy przepływ druku PostScript (RIP, starszy workflow, gs) wymaga zasobów ICC w PostScripcie. Obrazy do CMYK przelicza tificc, pojedyncze kolory transicc, zwykły PDF dla drukarni robi gs lub scribus z PDF/X."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0595
  program: psicc
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "LittleCMS 2.17"
---

# psicc

PostScript opisuje kolor dwoma zasobami: CSA mówi interpreterowi, jak rozumieć kolory dokumentu, CRD jak odtworzyć je na konkretnym urządzeniu. `psicc` wyprowadza oba z profili ICC. To narzędzie
niszowe: do zwykłych PDF-ów dla drukarni wystarczy PDF/X, a przeliczanie obrazów i kolorów robią inne programy.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `psicc` → `/danaco-nexus/danaco-programs/bin/psicc` (`Little CMS ICC PostScript generator v2.1 [LittleCMS 2.17]`) |
| profile | `/usr/share/color/icc` (`sRGB.icc`, `ISOcoated_v2_bas.ICC`, `PSO_Uncoated_ISO12647_bas.ICC`, `ISOnewspaper_v4_26_bas.ICC`) |
| baner | na stderr, więc wynik na stdout jest czystym PostScriptem |
| kod wyjścia | zawsze 0, także przy braku profilu; sprawdzaj plik wynikowy |
| składnia | opcje sklejone z wartością: `-i<profil>`, `-o<profil>`, `-t1` |

Kiedy co innego: obraz TIFF do CMYK drukarni — `tificc`; JPEG — `jpgicc`; pojedyncze kolory i palety — `transicc`; zwykły PDF do druku — `gs` albo `scribus` z PDF/X.

## Przepisy

### CSA z profilu CMYK

```bash przepis
psicc -i/usr/share/color/icc/ISOcoated_v2_bas.ICC csa.ps 2> /dev/null
head -c 20 csa.ps | head -1
grep -c "CIEBasedDEFG" csa.ps
test "$(stat -c %s csa.ps)" -gt 400000 && echo "tablica CMYK 17x17x17x17"
# oczekiwane: [ /CIEBasedDEFG
# oczekiwane: 1
# oczekiwane: tablica CMYK 17x17x17x17
```

CSA opisuje źródło koloru: `/CIEBasedDEFG` dla profilu CMYK, `/CIEBasedABC` dla RGB. Bez `-o` powstaje wyłącznie CSA.

### CRD dla drukarki

```bash przepis
psicc -o/usr/share/color/icc/ISOcoated_v2_bas.ICC -t1 -b crd.ps 2> /dev/null
grep -m1 "ColorRenderingType" crd.ps
grep -m1 "BlackPoint" crd.ps
psicc -o/usr/share/color/icc/ISOcoated_v2_bas.ICC -t1 -b -u 2> /dev/null | grep -c "BeginResource" || true
# oczekiwane: /ColorRenderingType 1
# oczekiwane: /BlackPoint [0.013557 0.014060 0.011598]
# oczekiwane: 0
```

CRD wymaga profilu wyjściowego `-o`; kompensacja czarnego punktu `-b` dotyczy tylko CRD. Z `-u` zasób nie ma nazwy (`%%BeginResource`).

### CSA i CRD w jednym pliku z kontrolą interpretatora

```bash przepis
P=/usr/share/color/icc
$SKILL_DIR/scripts/csa-crd.sh oba.ps -i $P/sRGB.icc -o $P/ISOcoated_v2_bas.ICC
# oczekiwane: OK oba.ps
# oczekiwane: CSA CRD
# oczekiwane: gs wczytał plik bez błędu
```

Skrypt generuje zasób z `-t1` (zmień trzecim argumentem) i wczytuje go przez `gs -dNODISPLAY`; brak komunikatów oznacza poprawny PostScript.

### Brak profilu nie zatrzymuje programu

```bash przepis
psicc -inie-ma.icc x.ps 2>&1 | grep -o "File 'nie-ma.icc' not found"
test -s x.ps || echo "plik nie powstał"
echo "kod programu to zawsze 0"
# oczekiwane: File 'nie-ma.icc' not found
# oczekiwane: plik nie powstał
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tylko CSA, brak CRD | brak `-o` | `-o<profil drukarki>` |
| `-t` i `-b` bez efektu na CSA | dotyczą CRD | podaj `-o` |
| opcja ze spacją nie działa | opcje sklejone z wartością | `-i/ścieżka/profil.icc` |
| kod 0, brak pliku | brak profilu | `test -s plik` po wywołaniu |
| baner psuje wynik w potoku | baner idzie na stderr | `2>/dev/null` przy zapisie na stdout |

CSA, CRD, opcje i weryfikacja: `references/csa-crd-postscript.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/csa-crd.sh` | generowanie CSA, CRD albo obu z kontrolą profili i wczytaniem przez `gs` |
| `references/csa-crd-postscript.md` | czym są CSA i CRD, opcje, rozmiary wyników, weryfikacja i użycie w przepływie PostScript |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `psicc` · danaco-id-0595 · plik `SKILL.md`
