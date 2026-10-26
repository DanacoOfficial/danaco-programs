---
skill: fontc
danaco-id: danaco-id-0556
program: fontc
plik: references/publikacja-i-bledy-zrodel.md
temat: "Pełny proces od źródła .glyphs do WOFF2 na stronę, kryteria jakości, błędy źródeł (Oswald, MutatorSans)"
---

# Od źródła do kroju na stronę i błędy źródeł

Kiedy czytać ten plik: gdy kompilujesz prawdziwą rodzinę od projektanta i oddajesz ją do publikacji
(kontrola, poprawki, instancje, hinting, WOFF2), albo gdy fontc kończy się błędem lub paniką na
złożonym designspace.

## Proces publikacji (pomiar 02.10.2026, Oswald.glyphs)

Źródło: `Oswald.glyphs` z repozytorium googlefonts/OswaldFont (1,2 MB, oś `wght` 200–700, 883 glify).

```bash
fontc Oswald.glyphs -o Oswald-VF.ttf -b bld --flatten-components --decompose-transformed-components > fontc.log
gftools fix-font Oswald-VF.ttf -o Oswald-VF-fix.ttf
fontspector -J 4 Oswald-VF-fix.ttf > qa.txt; tail -1 qa.txt
hb-shape Oswald-VF-fix.ttf "AVATAR"; hb-shape Oswald-VF-fix.ttf "AVATAR" --features=-kern
U="U+0000-00FF,U+0104-0107,U+0118-0119,U+0141-0144,U+015A-015B,U+0179-017C,U+2013-2014,U+2018-201E,U+20AC"
pyftsubset Oswald-VF-fix.ttf --unicodes="$U" --layout-features='*' --flavor=woff2 --output-file=Oswald-VF-pl.woff2
```

Kompilacja: 0,11 s, 56 MB RAM, 165 844 B. Kontrola `fontspector` (profil universal):

| Etap | FAIL | Co zgłoszono |
|---|---|---|
| fontc bez flag | 8 | `missing-ps-name` ×6, `found-nested-components`, `transformed-components` |
| z `--flatten-components --decompose-transformed-components` | 6 | tylko `missing-ps-name` |
| + `gftools fix-font` | 0 | 6 WARN do przeglądu (`fsselection_wws`, `contour_count` i inne) |

Rozmiary WOFF2:

| Plik | Rozmiar |
|---|---|
| zmienny, pełny zestaw | 68 536 B |
| zmienny, łacina + PL | 26 016 B (wszystkie wagi) |
| statyczny Bold, łacina + PL | 11 340 B |
| statyczny Bold z `ttfautohint` | 17 844 B (+57%) |

Decyzja: strona używa trzech lub więcej wag — jeden plik zmienny; jednej lub dwóch — instancje
statyczne (`gftools gen-static` ustawia też nazwy). Hinting tylko dla odbiorców z Windows i małym
stopniem pisma.

Ostrzeżenia `Invalid kern side: @MMK_R_c, no group Side2("c")` (Oswald: około 370) to klasy kerningu
bez członków w źródle — zgłoś projektantowi, nie blokują budowy.

## Kryteria jakości

| Kryterium | Jak sprawdzić | Próg |
|---|---|---|
| zgodność | `fontspector -J 4 plik.ttf` | FAIL = 0, każdy WARN przejrzany |
| pokrycie języka | `hb-shape` na zestawie znaków | brak `.notdef` (gid 0) |
| kerning | `hb-shape` z i bez `--features=-kern` | różne przesunięcia dla AV, To, Ty |
| interpolacja | `hb-view --variations=wght=MIN/MAX` i pośrednie | brak wykręconych konturów |
| metryki pionowe | `ttx -t OS/2 -t hhea` | akcenty wersalików (Ż, Ó) mieszczą się |
| rozmiar | `ls -l` WOFF2 | strona: poniżej 30–40 KB na krój tekstu |

## Błędy źródeł

- Różne `features.fea` we wzorcach designspace — `ERROR fontc: feature files are non-identical`, kod 1.
  Ujednolić pliki we wszystkich wzorcach.
- Panika (kod 101) na `MutatorSans.designspace` z danych testowych Fontry
  (`/danaco-nexus/danaco-programs/graphics/fontra/program/test-py/data/mutatorsans/`): `called Option::unwrap()
  on a None value` w `ufo2fontir`. Źródło łączy reguły podmian, oś dyskretną `ital`, nieliniowe
  mapowanie osi i wzorce rzadkie. Zbuduj każdy UFO osobno, potem upraszczaj designspace (warstwy
  pomocnicze, reguły), aż znajdziesz nieobsługiwaną konstrukcję; dla takiego źródła użyj
  `gftools builder` (fontmake w środowisku gftools).
- `unknown custom parameter` w `.glyphs` (np. `Remove Glyphs`) — fontc ignoruje nieznane parametry;
  sprawdź, czy wpływały na wynik, i odtwórz efekt innym narzędziem (`pyftsubset`).
- Brak nazw PostScript instancji (`missing-ps-name`) i tabel `gasp`/`prep` — `gftools fix-font`.

## Pętla podglądu przy pracy nad źródłem

```bash
watchexec -w Oswald.glyphs -- 'fontc Oswald.glyphs -o podglad.ttf -b bld > /dev/null &&
  hb-view podglad.ttf "Hamburgefonstiv Zażółć" --variations=wght=700 -O png -o podglad.png'
```

Próbka kontrolna: „Hamburgefonstiv” (proporcje), „AVATAR To Ty” (kerning), polskie znaki z ogonkami
i kreską.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontc` · danaco-id-0556 · plik `references/publikacja-i-bledy-zrodel.md`
