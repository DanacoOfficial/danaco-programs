---
skill: collink
danaco-id: danaco-id-0541
program: collink
plik: references/opcje-i-intencje.md
temat: "Opcje collink ArgyllCMS 3.3.0: jakość q, intencje i o, tryb Simple a Gamut Mapping G, weryfikacja V, flagi fk, wydajność i profile systemowe"
---

# Opcje, intencje renderowania i wydajność collink

## Kiedy czytać ten plik

Czytaj go, gdy budujesz profil device link z dwóch profili ICC, gdy wybierasz intencję renderowania i jakość tabeli, gdy rozważasz tryb mapowania gamutu `-G` albo gdy kończy się
błędem flaga `-fk`. Narzędzia pakietu (`cctiff`, `xicclu`, `icclu`, `iccgamut`) opisuje `references/narzedzia-pakietu.md`.

## Składnia

```
collink [opcje] zrodlowy.icc docelowy.icc wynik.icc
```

Wersja programu: ArgyllCMS 3.3.0 (`collink` bez argumentów wypisuje nagłówek `Link ICC profiles`). Program łączy dwa istniejące profile w jednokierunkowy profil device link,
który można stosować wielokrotnie i szybko. Nie tworzy profili z pomiarów.

## Opcje

| Opcja | Działanie |
|---|---|
| `-q {l,m,h,u}` | jakość tabeli LUT: niska, średnia, wysoka, ultra |
| `-i {p,r,s,a}` | intencja źródłowa: percepcyjna, względna kolorymetryczna, nasycenie, absolutna |
| `-o {p,r,s,a}` | intencja docelowa, analogicznie |
| `-s` | tryb Simple (domyślny, szybki) |
| `-G [gamut.gam]` | tryb Gamut Mapping, znacznie wolniejszy |
| `-V` | weryfikacja istniejącego profilu linku zamiast tworzenia nowego |
| `-f [i\|o]` | zachowanie krzywej linearyzacji urządzenia |
| `-fk`, `-fK`, `-F` | warianty zachowania kanału czarnego; tylko dla linków CMYK do CMYK |
| `-a plik.cal` | zastosowanie krzywych kalibracji |
| `-p profil.icc` | dołączenie profilu abstrakcyjnego do łańcucha |
| `-c`, `-d viewcond` | warunki oglądania źródła i celu dla CIECAM02 w trybie `-G` |
| `-v`, `-v0` | poziom komunikatów |

Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź pomoc programu.

## Intencje renderowania

| Intencja | Kod | Kiedy stosować |
|---|---|---|
| percepcyjna | `p` | zdjęcia z szerokim, płynnym zakresem barw; cały gamut źródła jest ściśnięty proporcjonalnie |
| względna kolorymetryczna | `r` | grafika z krytycznymi kolorami marki; kolory w gamucie wiernie, spoza gamutu obcięte |
| nasycenie | `s` | wykresy i grafika prezentacyjna, gdzie żywość jest ważniejsza niż wierność |
| absolutna kolorymetryczna | `a` | symulacja jednego podłoża na innym (proofing); zachowuje punkt bieli źródła |

Wybór intencji jest decyzją jakościową. Przepisy w skillu budują link w obu intencjach (percepcyjnej i względnej) w podobnym, bardzo krótkim czasie.

## Tryb Simple i tryb Gamut Mapping

| Tryb | Czas na małych profilach testowych | Uwagi |
|---|---|---|
| Simple (`-qm`) | około 0,05 s | domyślny; dobry punkt startowy |
| Gamut Mapping (`-G`) | 91 s | ponad 1800 razy wolniej; buduje odwrotne tablice przeszukiwania |

Tryb `-G` liczy pełne dwukierunkowe mapowanie gamutu z warunkami oglądania, więc na większych profilach może zbliżyć się do limitów czasu. Uruchamiaj go zawsze jako ciężki proces:

```bash
flock /danaco-nexus/danaco-cache/system/locks/ciezki-proces.lock nice -n 19 ionice -c3 timeout 900 collink -v0 -qm -ip -G zrodlo.icc cel.icc link-gamut.icc
```

Tryb Simple nie wymaga takiej ostrożności. Zacznij od Simple do szybkich iteracji, a po `-G` sięgaj dopiero, gdy Simple nie daje wystarczającej jakości mapowania.

## Jakość tabeli

Opcja `-q` wpływa na czas budowania linku, a nie na czas jego późniejszego stosowania. Wyższa jakość (`-qh`, `-qu`) daje gęstszą tabelę i dokładniejsze interpolacje kosztem
dłuższej budowy. `cctiff` stosujący gotowy link ma czas niezależny od poziomu `-q`.

## Weryfikacja linku

```bash
collink -V zrodlo.icc cel.icc link.icc
```

Wynik zawiera `Average error` i `peak error` oraz przykładowe porównanie wartości wejścia, wyjścia i odniesienia. Błąd średni poniżej 1% to dobry wynik dla większości zastosowań
poligraficznych; w pomiarze dla linku sRGB do PSO Uncoated wyniósł 0,29%, a szczyt 5,88%. Szczyt zweryfikuj wizualnie na krytycznym kolorze.

## Błąd flagi -fk

Przy łączeniu RGB z CMYK flaga `-fk` kończy się komunikatem `Error - Can't transfer black ink in & out unless the same colorspaces`. Flagi `-fk`, `-fK` i `-F` zakładają tę samą przestrzeń
z kanałem czarnym po obu stronach, więc stosuj je tylko do linków CMYK do CMYK, na przykład między dwoma profilami drukarskimi.

## Postęp w wyjściu

Pasek postępu od 0% do 100% trafia na wyjście nawet z `-v0`. W skryptach przekieruj wyjście do `/dev/null` i sprawdzaj plik wynikowy, a nie kod wyjścia samego komunikatu.

## Profile systemowe

Profile leżą w `/usr/share/color/icc/` (sRGB, profile drukarskie ISO, na przykład `PSO_Uncoated_ISO12647_bas.ICC`, `PSO_LWC_Improved_bas.ICC`, `ISOcoated_v2_300_bas.ICC`) oraz
w `/usr/share/color/argyll/ref/` (`sRGB.icm`). Katalog `/usr` jest tylko do odczytu; wyniki zapisuj w katalogu projektu lub `$TMPDIR`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `collink` · danaco-id-0541 · plik `references/opcje-i-intencje.md`
