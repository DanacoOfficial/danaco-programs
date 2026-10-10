---
name: linkicc
description: "linkicc (LittleCMS 2.16, wersja przenośna) buduje profil ICC typu device link z łańcucha profili, na przykład sRGB do ISO Coated v2: stała konwersja kolorów dla drukarni zapisana w jednym pliku, z intencją renderowania (-t), kompensacją czarnego punktu (-b), limitem sumy tuszu (-k) i wyborem precyzji (-c, -8). Paczka daje skrypt zbuduj-link.sh, który wywołuje program i sprawdza link względem konwersji wprost przez transicc. Używaj, gdy drukarnia lub proces wymaga stałego linku RGB do CMYK, gdy trzeba ograniczyć TAC w gotowym profilu albo połączyć kilka profili w jeden. Pojedyncze kolory liczy transicc, pliki jpgicc i tificc, zaawansowane linki z mapowaniem gamutu collink."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0579
  program: linkicc
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "LittleCMS 2.16"
---

# linkicc

Profil device link zapisuje gotową transformację z przestrzeni wejściowej do wyjściowej, bez pośredniego Lab: raz zbudowany daje tę samą konwersję w `transicc -l`, `tificc` i innych programach. Przydaje się,
gdy drukarnia oczekuje stałej konwersji RGB do CMYK z limitem farby albo gdy łańcuch kilku profili ma działać jak jeden.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `linkicc` → nakładka `/danaco-nexus/danaco-programs/bin/linkicc` (LittleCMS 2.16, statyczna, `device link generator v3.2`) |
| systemowy | `/usr/bin/linkicc` (2.17) nie tworzy żadnej transformacji; nie używaj |
| profile | `/usr/share/color/icc` (`sRGB.icc`, `ISOcoated_v2_bas.ICC`, `ISOcoated_v2_300_bas.ICC`, `PSO_Uncoated_ISO12647_bas.ICC`, gazetowy `ISOnewspaper_v4_26_bas.ICC`) |
| składnia | opcje sklejone z wartością: `-o<plik>`, `-t1`, `-k300`; profile jako argumenty pozycyjne |
| kod wyjścia | zawsze 0, także przy braku profilu; sprawdzaj `test -s plik` |

Kiedy co innego: pojedyncze kolory i palety — `transicc`; konwersja pliku JPEG, TIFF — `jpgicc`, `tificc`; PDF — `gs`; zaawansowane mapowanie gamutu — `collink`.

## Przepisy

### Link sRGB do kredy i sprawdzenie względem konwersji wprost

```bash przepis
P=/usr/share/color/icc
$SKILL_DIR/scripts/zbuduj-link.sh link.icc $P/sRGB.icc $P/ISOcoated_v2_300_bas.ICC
echo "128 64 32" | transicc -n -llink.icc 2>/dev/null
# oczekiwane: OK link.icc
# oczekiwane: link zgodny z konwersją wprost
# oczekiwane: 31.7586 72.4514 85.8701 39.9466
```

Skrypt buduje link (`-t1 -b`), przelicza cztery kolory testowe przez link i wprost (`transicc -i … -o …`) i kończy się kodem 1, gdy różnica przekracza punkt procentowy. Dla linku
sRGB do ISO Coated v2 300 największa różnica to około 0,09 punktu.

### Limit sumy tuszu

```bash przepis
P=/usr/share/color/icc
LIMIT_TUSZU=300 $SKILL_DIR/scripts/zbuduj-link.sh limit.icc $P/sRGB.icc $P/ISOcoated_v2_bas.ICC > /dev/null
echo "0 0 0" | transicc -n -llimit.icc 2>/dev/null | awk '{printf "TAC %.0f%%\n", $1+$2+$3+$4}'
zbuduj() { linkicc -t1 -b -o"$1" $P/sRGB.icc $P/ISOcoated_v2_bas.ICC > /dev/null 2>&1; }
zbuduj bez.icc
echo "0 0 0" | transicc -n -lbez.icc 2>/dev/null | awk '{printf "bez limitu %.0f%%\n", $1+$2+$3+$4}'
# oczekiwane: TAC 300%
# oczekiwane: bez limitu 323%
```

Czerń RGB 0 0 0 bez limitu ma sumę farb 323%, z `-k300` równo 300%. Ustaw limit wg drukarni (kreda 300–330%, niepowlekany 300%, gazeta 240%).

### Rozmiar a precyzja

```bash przepis
P=/usr/share/color/icc
for c in 0 1 2; do linkicc -t1 -b -c$c -oc$c.icc $P/sRGB.icc $P/ISOcoated_v2_bas.ICC > /dev/null 2>&1; done
linkicc -t1 -b -8 -o8bit.icc $P/sRGB.icc $P/ISOcoated_v2_bas.ICC > /dev/null 2>&1
a=$(stat -c %s c0.icc); b=$(stat -c %s c1.icc); c=$(stat -c %s c2.icc)
[ "$a" -lt "$b" ] && [ "$b" -lt "$c" ] && echo "c0 < c1 < c2"
test -s 8bit.icc && echo "link 8-bitowy jest"
# oczekiwane: c0 < c1 < c2
# oczekiwane: link 8-bitowy jest
```

`-c0` to około 40 KB, `-c1` (domyślne) 288 KB, `-c2` 942 KB, `-8` 145 KB. Dla kolorów marki wystarcza `-c1`.

### Brak profilu nie zatrzymuje programu

```bash przepis
linkicc -onie.icc brak1.icc brak2.icc 2>&1 | grep -o "File 'brak1.icc' not found"
test -s nie.icc || echo "link nie powstał"
# oczekiwane: File 'brak1.icc' not found
# oczekiwane: link nie powstał
```

`linkicc` kończy się kodem 0 mimo błędu, więc w skryptach zawsze sprawdzaj istnienie i rozmiar pliku wynikowego.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| link nie powstał, kod 0 | brak pliku profilu albo niezgodny ciąg przestrzeni | `test -s`; kolejność: wejściowy, potem wyjściowy |
| nic się nie dzieje na systemowym linkicc | `/usr/bin/linkicc` 2.17 nie tworzy transformacji | nakładka z `bin/` (2.16) |
| opcja ze spacją (`-o plik`) nie działa | opcje muszą być sklejone z wartością | `-oplik.icc` |
| suma farb powyżej limitu drukarni | brak `-k` | `-k300` (CMYK) |
| plik za duży do przesłania | `-c2` | `-c1` albo `-8` |
| `transicc -l` nic nie wypisuje | zła kolejność profili albo link CMYK do RGB | wejście linku musi być RGB; buduj od profilu wejściowego |

Intencje, limit tuszu, precyzja, łańcuch trzech profili: `references/intencje-i-precyzja.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/zbuduj-link.sh` | każde budowanie linku: kontrola profili, wywołanie, sprawdzenie względem `transicc`; zmienne `INTENCJA`, `LIMIT_TUSZU`, `PRECYZJA` |
| `references/intencje-i-precyzja.md` | opcje `linkicc`, intencje 0–3 i 10–15, limit tuszu, rozmiary wg precyzji, łańcuch profili |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `linkicc` · danaco-id-0579 · plik `SKILL.md`
