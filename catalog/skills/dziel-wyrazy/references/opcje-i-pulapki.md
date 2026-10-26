---
skill: dziel-wyrazy
danaco-id: danaco-id-0396
program: dziel-wyrazy
plik: references/opcje-i-pulapki.md
temat: "Opcje dziel-wyrazy: --min, --widoczne, --jezyk; tryb produkcyjny i podglądowy, HTML, liczby, puste wejście, wyniki pomiarów i pułapki"
---

# Opcje i pułapki dziel-wyrazy

## Kiedy czytać ten plik

Czytaj go, gdy układasz wywołanie `dziel-wyrazy`, dobierasz próg `--min`, wynik zawiera nieoczekiwane podziały, program kończy się błędem po
zmianie opcji `--jezyk`, albo musisz sprawdzić, czy niewidoczne łączniki zostały wstawione. Wpływ na skład, adresy i marki opisuje
`references/sklad-i-poprawki.md`.

## Wywołanie i opcje

```
dziel-wyrazy plik.html|plik.txt|- [--jezyk pl] [--min 6] [--widoczne]
```

| Element | Znaczenie |
|---|---|
| plik lub `-` | tekst (`.txt`), HTML albo standardowe wejście |
| `--jezyk pl` | język wzorców dzielenia; na serwerze działa wyłącznie `pl` |
| `--min N` | minimalna długość wyrazu do podziału; domyślnie 6, próg jest włącznie |
| `--widoczne` | zwykły dywiz `-` zamiast niewidocznego U+00AD; tylko do podglądu |

Wynik trafia na standardowe wyjście. Przekierowanie wyniku do pliku wejściowego (`> strona.html`) skasuje go przed odczytem, więc wynik zapisuj
do osobnego pliku (`> strona-dz.html`).

## Tryb produkcyjny i podglądowy

Tryb produkcyjny wstawia niewidoczny miękki łącznik U+00AD, który przeglądarka lub silnik składu wykorzysta tylko tam, gdzie wyraz trzeba podzielić
na końcu wiersza. W UTF-8 to bajty `C2 AD`, widoczne w `cat -A` jako `M-BM--`. Tryb `--widoczne` wstawia zwykły dywiz do kontroli podziału
sylabowego. Nigdy nie zostawiaj tego trybu w tekście, który trafia na produkcję, bo dywiz będzie widoczny zawsze, nie tylko przy łamaniu wiersza.

## Pomiary

| Wejście | Opcje | Wynik |
|---|---|---|
| "Nieprzewidywalny rezultat eksperymentu zaskoczył wszystkich." | `--widoczne` | `Nie-prze-wi-dy-wal-ny re-zul-tat eks-pe-ry-men-tu za-sko-czył wszyst-kich.` |
| "Ala ma kota i psa." | `--widoczne` | bez zmian, bo żadne słowo nie osiąga progu 6 |
| zdanie z wyrazem "Konstantynopolitańczykowianeczka" | `--min 12 --widoczne` | dzielone tylko wyrazy od 12 znaków, krótsze (`przyjechała`, `konferencję`, `dotyczącą`) nietknięte |
| "Cena: 1234567,89 zl za sztuke - promocja!!!" | `--min 8 --widoczne` | `Cena: 1234567,89 zl za sztuke - pro-mo-cja!!!` |

Wnioski: podział jest sylabowy i poprawny językowo (na przykład `in-ży-nie-rii`), a nie mechaniczny co N znaków; liczby nie są dzielone;
interpunkcja na końcu wyrazu zostaje przy ostatniej sylabie; wyraz o długości dokładnie równej `--min` już się kwalifikuje do podziału.

## Dobór progu --min

Zbyt niski próg wstawia niepotrzebnie wiele łączników (niewielki narzut rozmiaru pliku, bez wpływu wizualnego przy poprawnym renderowaniu). Zbyt
wysoki nie rozwiąże problemu średnio długich wyrazów. Dobierz próg empirycznie do szerokości docelowej kolumny.

## HTML

Program parsuje strukturę HTML i dzieli wyłącznie węzły tekstowe. Pomija zawartość `script`, `style`, `pre`, `code` i `textarea` oraz atrybuty
znaczników (`href`, `title`). Pomiar: `<p lang="pl" title="...">Przedsiębiorstwo zrealizowało...</p>` dało `Przed-się-bior-stwo`, a `<script>`, `<code>` i
atrybut `title` zostały bez zmian.

Ostrzeżenie: atrybut `lang` jest ignorowany. Cały plik dzieli się regułami z opcji `--jezyk` (domyślnie `pl`), także fragmenty angielskie.

## Język

Na serwerze zainstalowany jest wyłącznie wzorzec polski (`pl.wasm`). Wywołanie z inną wartością `--jezyk` (na przykład `en`) kończy się
nieobsłużonym wyjątkiem Node.js `en.wasm not found` ze stosem wywołań, zamiast czytelnego komunikatu. Traktuj program jako jednojęzyczny.

## Puste wejście

Puste wejście kończy się kodem 0 i brakiem wyniku, więc program można bezpiecznie wpiąć w skrypt przetwarzający listę plików, z których część
bywa pusta.

## Weryfikacja wstawienia łączników

1. Podgląd podziału: `dziel-wyrazy plik --widoczne`.
2. Obecność bajtów `C2 AD`: `cat -A plik` lub `hexdump -C plik`.
3. Efekt wizualny: dopiero przeglądarka lub silnik składu przy wąskiej kolumnie pokaże, czy dzielenie poprawiło skład.

## Niewidoczne łączniki a wyszukiwanie

Niewidoczne U+00AD psują wyszukiwanie i porównywanie tekstu (`grep`, `diff`). Do dalszej obróbki trzymaj wersję bez dzielenia, a wersję z
dzieleniem przygotowuj jako ostatni krok przed publikacją.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dziel-wyrazy` · danaco-id-0396 · plik `references/opcje-i-pulapki.md`
