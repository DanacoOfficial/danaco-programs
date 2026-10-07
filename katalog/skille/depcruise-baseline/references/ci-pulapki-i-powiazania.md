---
skill: depcruise-baseline
danaco-id: danaco-id-0685
program: depcruise-baseline
plik: references/ci-pulapki-i-powiazania.md
temat: "depcruise-baseline: bramka CI zgłaszająca tylko nowe naruszenia, typowe błędy, kiedy linia bazowa jest zbędna, powiązania z depcruise, depcruise-fmt, knip i lefthook"
---

# Bramka CI, pułapki i powiązania depcruise-baseline

**Kiedy czytać ten plik.** Sięgnij po niego, gdy budujesz bramkę CI, która ma zgłaszać tylko nowe naruszenia, diagnozujesz błąd po zapisie linii bazowej albo sprawdzasz, które programy współpracują z `depcruise-baseline`. Fakty z rejestru (zweryfikowano 2026-10-01) i pomiary z 02.10.2026.

## Bramka „bez nowych naruszeń”

1. Zapisz reguły w pliku `.dependency-cruiser.js` (lub `.cjs`).
2. Zapisz linię bazową i dołącz ją do repozytorium.
3. W CI uruchamiaj `depcruise src --ignore-known` w korzeniu projektu.
4. Kod wyjścia 0 oznacza brak nowych naruszeń; kod większy od 0 zatrzymuje proces.
5. Raport HTML lub graf przygotuj z zapisanego wyniku JSON poleceniem `depcruise-fmt`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| znane naruszenia nadal zgłaszane | brak `--ignore-known` | dodaj `--ignore-known` do `depcruise` |
| plik linii bazowej w złym katalogu | polecenie uruchomione poza korzeniem projektu | uruchom w korzeniu i przenieś plik |
| `known-violations … should be valid json` | pusty plik zapisany aliasem | zapisz linię bazową z `--output-type baseline` |
| polecenie nie znajduje reguł | brak pliku konfiguracji | `--config .dependency-cruiser.js` |
| linia bazowa nie obejmuje nowych reguł | reguły dodano po jej zapisie | zapisz linię bazową ponownie |
| przestarzały alias w skryptach | wycofywany wariant | `depcruise --baseline` lub `--output-type baseline` |

## Kiedy linia bazowa jest zbędna

- Projekt nie ma naruszeń reguł: zwykła kontrola `depcruise src` wystarcza.
- Wystarczy jednorazowy raport: użyj `depcruise` z formatem `err` albo `depcruise-fmt`.
- Reguły są nowe i mają poziom `warn`: ostrzeżenia nie zmieniają kodu wyjścia.

## Powiązane programy

| Program | Zastosowanie |
|---|---|
| `depcruise` | analiza i kontrola reguł, także z `--ignore-known` |
| `depcruise-fmt` | raport lub graf z zapisanego wyniku JSON |
| `knip` | nieużywane pliki, eksporty i zależności |
| `madge` | szybkie rozpoznanie cykli bez reguł |
| `lefthook` | uruchamianie kontroli przed commitem |

## Linia bazowa w pracy zespołowej

- Opisz w dokumentacji projektu, czym jest plik linii bazowej i jak go regenerować.
- Wpisy do pliku powinien zatwierdzać właściciel architektury, a nie autor zmiany.
- W recenzji zmian sprawdzaj, czy plik się skraca; dodanie wpisów jest pogorszeniem.
- W monorepo trzymaj osobną linię bazową w każdym pakiecie z własnym plikiem reguł.

## Miejsce zapisu

Plik linii bazowej jest częścią projektu i leży w jego korzeniu. Wyniki pośrednie (JSON, raporty) zapisuj w katalogu projektu lub w `$TMPDIR`, nie w katalogu domowym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise-baseline` · danaco-id-0685 · plik `references/ci-pulapki-i-powiazania.md`
