---
skill: yr
danaco-id: danaco-id-1308
program: yr
plik: references/skladnia-i-moduly.md
temat: "Reguły YARA w YARA-X: ciągi i modyfikatory, warunki, moduły formatów, ostrzeżenia, różnice względem klasycznej YARA, organizacja zestawu reguł"
---

# Składnia reguł YARA i moduły w yr

## Kiedy czytać ten plik

Czytaj, gdy piszesz albo poprawiasz regułę YARA, dobierasz modyfikatory ciągów, używasz modułu formatu (`elf`, `pe`,
`dotnet`) lub przenosisz reguły z klasycznej YARA do `yr`.

## Szkielet reguły

```
import "elf"

rule nazwa_reguly : tag1 tag2 {
  meta:
    opis = "co wykrywa"
    autor = "Danaco"
  strings:
    $tekst = "napis" ascii wide nocase
    $bajty = { 7F 45 4C 46 ?? [2-4] ( 01 | 02 ) }
    $regex = /token[a-z_]{0,8}/ nocase
  condition:
    $tekst and ($bajty at 0 or $regex) and filesize < 5MB
}
```

Nazwa reguły: litery, cyfry, podkreślnik, bez cyfry na początku. Tagi po dwukropku służą do filtrowania
(`yr scan -t tag`). Pole `meta` nie wpływa na dopasowanie.

## Ciągi i modyfikatory

| Zapis | Znaczenie |
|---|---|
| `"tekst"` | ciąg znaków; domyślnie `ascii` |
| `ascii`, `wide` | kodowanie jednobajtowe, UTF-16 (co drugi bajt zero); oba razem szukają obu |
| `nocase` | ignoruje wielkość liter |
| `fullword` | dopasowanie tylko jako całe słowo |
| `private` | ciąg nie pojawia się w wyniku `-s` |
| `xor`, `xor(0x01-0xff)` | ciąg zakodowany kluczem XOR (jednobajtowym) |
| `base64`, `base64wide` | ciąg zakodowany w Base64 w trzech wyrównaniach |
| `{ 4D 5A ?? ?? }` | bajty szesnastkowe, `??` to dowolny bajt, `~` zaprzeczenie bajtu |
| `[2-4]` | skok o 2 do 4 dowolnych bajtów wewnątrz ciągu szesnastkowego |
| `( 01 \| 02 )` | alternatywa fragmentów bajtów |
| `/wyr/ nocase` | wyrażenie regularne (ścisła składnia; `\{` dla klamry) |

## Warunki

| Zapis | Znaczenie |
|---|---|
| `$a`, `#a`, `@a[1]`, `!a[1]` | dopasowano; liczba dopasowań; offset pierwszego dopasowania; długość pierwszego |
| `$a at 0`, `$a in (0..1024)` | dopasowanie w miejscu lub zakresie pliku |
| `any of them`, `2 of ($a*)`, `all of ($x, $y)` | zbiory ciągów |
| `for any i in (1..#a) : (@a[i] < 100)` | pętla po dopasowaniach |
| `filesize`, `entrypoint` | rozmiar pliku (`10KB`, `5MB` jako przyrostki), punkt wejścia |
| `uint8(o)`, `uint16(o)`, `uint32(o)`, `int32be(o)` | odczyt liczby z przesunięcia |
| `and`, `or`, `not`, `==`, `<`, `matches`, `contains`, `icontains` | operatory logiczne, porównania i tekstowe |

Ciąg zadeklarowany, a nieużyty w warunku, to błąd (`error[E022]: unused pattern`); odwrotny przypadek — użyty, a
niezadeklarowany — to `error[E025]`.

## Moduły formatów i narzędzi

Moduły wczytuje się `import "nazwa"`. W `yr` dostępne są: `elf`, `pe`, `dotnet`, `macho`, `lnk`, `crx`, `dex`, `math`,
`hash`, `string`, `time`, `console`.

| Moduł | Przykład |
|---|---|
| `elf` | `elf.type == elf.ET_DYN`, `elf.machine == elf.EM_X86_64`, `elf.sections.len() > 5` (pole `number_of_sections` jest przestarzałe) |
| `pe` | `pe.is_dll()`, `pe.imports("kernel32.dll", "VirtualAlloc")` (wartość logiczna, bez porównania z 0), `pe.sections[i].name` |
| `dotnet` | `dotnet.is_dotnet`, `dotnet.assembly.name`, lista klas i zasobów |
| `math` | `math.entropy(0, filesize) > 7.5` (entropia wskazuje na pakowanie lub szyfrowanie) |
| `hash` | `hash.md5(0, filesize) == "…"`, `hash.sha256(offset, długość)` |
| `string` | funkcje tekstowe na wartościach z innych modułów |
| `console` | `console.log("…")` wypisuje wartości podczas dopasowania reguły (diagnostyka reguły) |

`yr dump -m MODUŁ plik` pokazuje wszystkie pola, które moduł widzi w pliku, np. `yr dump -m elf program`; to najszybszy
sposób dobrania pola do warunku. Moduły `olecf` i `vba` działają tylko w `yr dump`.

## Ostrzeżenia i jakość reguły

`yr check` i `yr scan` zgłaszają ostrzeżenia (`warning[…]`): `slow_pattern` (zbyt krótki lub ogólny ciąg, który
spowalnia skan), `slow_rules`, `redundant_modifier` (modyfikator bez skutku), `deprecated_field` (przestarzałe pole
modułu, z podpowiedzią zamiennika), `bool_int_comparison` (porównanie wartości logicznej z liczbą). `yr fix warnings
plik.yar` poprawia część z nich samoczynnie, modyfikując plik źródłowy. Dobra reguła:

1. ma co najmniej jeden ciąg dłuższy niż 4 bajty zamiast samych krótkich;
2. łączy kilka niezależnych cech przez `and` (ciąg i rozmiar, ciąg i nagłówek), żeby nie dawać fałszywych trafień;
3. ma `meta` z opisem i źródłem;
4. została przetestowana na próbce trafiającej i na zbiorze plików, które nie powinny trafić (`yr scan -n`).

## Różnice względem klasycznej YARA

- Polecenie to `yr`, a nie `yara`; podpolecenia `scan`, `compile` zastępują `yara` i `yarac`.
- Składnia wyrażeń regularnych jest ścisła: niezamknięte klamry i niezacytowane znaki specjalne są błędem
  (`--relaxed-re-syntax` w `scan` przywraca tolerancję).
- Pliki skompilowane (`yr compile`) nie są zgodne z plikami klasycznej YARA.
- Moduły starej YARA zależne od zewnętrznych bibliotek, np. `magic`, nie istnieją w tej instalacji.
- `yr fmt` formatuje źródło; `yr fmt --check` zwraca kod 1 dla niesformatowanych plików (użyteczne w kontroli CI).

## Organizacja zestawu reguł

Trzymaj reguły w katalogu projektu, po jednym pliku `.yar` na rodzinę (`sekrety.yar`, `pliki-wykonywalne.yar`).
`yr scan katalog-z-regulami cel` wczyta wszystkie pliki `.yar` i `.yara`. Dla dużych zestawów skompiluj raz
(`yr compile katalog -o zestaw.yarc`) i skanuj z `-C`. Do przestrzeni nazw służy zapis `nazwa:plik.yar`
(`yr scan sekrety:reguly.yar cel`), co rozdziela reguły o tych samych nazwach z różnych plików.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `yr` · danaco-id-1308 · plik `references/skladnia-i-moduly.md`
