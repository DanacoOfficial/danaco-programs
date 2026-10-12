---
name: yr
description: "Skanuje pliki i katalogi regułami YARA (YARA-X 1.21.0, polecenie yr): dopasowanie tekstów, bajtów, wyrażeń regularnych i cech formatów ELF, PE, .NET, Mach-O, wynik tekstem lub JSON z offsetami, kompilacja reguł do pliku, sprawdzanie i formatowanie źródeł reguł. Używaj zawsze, gdy pada: reguła YARA, skan plików pod kątem wzorca, wykrywanie malware lub sekretów po sygnaturach, polowanie na pliki z danym ciągiem albo nagłówkiem, sprawdź czy reguła się kompiluje, także gdy użytkownik nie wymienia YARA. Możliwości nieznanego programu bada capa, a makra Office olevba."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/yr), offline, bez okna i bez roota; pozostałe serwery: serwer MCP danaco-programs, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1308
  program: yr
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.21.0"
---

# yr — skanowanie plików regułami YARA (YARA-X)

`yr` to klient YARA-X, następcy klasycznej YARA napisanego w Rust. Reguła YARA ma trzy części: `strings` (teksty, bajty
w zapisie szesnastkowym, wyrażenia regularne), `condition` (warunek logiczny nad dopasowaniami, rozmiarem pliku i
modułami formatów) i opcjonalne `meta`. `yr scan` dopasowuje reguły do plików i wypisuje nazwy trafionych reguł.
Skan jest szybki, wielowątkowy i nie uruchamia skanowanych plików.

| Element | Wartość (sprawdzone 12.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/yr` → `bezpieczenstwo/yara-x/program/yr` |
| wersja | `YARA-X 1.21.0` (klasycznego polecenia `yara` w katalogu nie ma) |
| podpolecenia | `scan`, `check`, `compile`, `dump`, `fmt`, `fix`, `deps`, `completion` |
| moduły w regułach | `elf`, `pe`, `dotnet`, `macho`, `lnk`, `crx`, `dex`, `math`, `hash`, `string`, `time`, `console` |
| moduły tylko w `yr dump` | `olecf`, `vba` (do podglądu, nie do reguł) |

## Kiedy yr, a kiedy inny program

| Pytanie | Wybór |
|---|---|
| czy plik zawiera ciąg, sekwencję bajtów albo cechę nagłówka zapisane w regule | `yr` |
| co plik wykonywalny potrafi (zapis plików, sieć, procesy) | `capa` |
| makra i obiekty w dokumentach Office | `olevba` |
| sekrety w repozytorium i historii gita | `gitleaks` |
| zwykłe wyszukiwanie tekstu w plikach | `rg`, `grep` |
| podatności w pakietach | `trivy`, `osv-scanner` |

## Najczęstsze polecenia

```bash
yr scan reguly.yar katalog
yr scan -r -s -m reguly/ katalog
yr scan -o json reguly.yar plik
yr check reguly.yar
yr compile reguly.yar -o reguly.yarc
yr scan -C reguly.yarc katalog
```

- `yr scan REGUŁY CEL` — `REGUŁY` to plik `.yar` albo katalog (przeszukiwany rekurencyjnie), `CEL` plik albo katalog.
- `-r` (z `=GŁĘBOKOŚĆ` po znaku równości) skanuje podkatalogi celu; `-s` pokazuje dopasowane ciągi z offsetami,
  `-m` pola `meta`, `-g` tagi, `-c` tylko liczbę dopasowań na plik, `-n` odwraca wynik (pliki bez dopasowań).
- `-o json` albo `-o ndjson` zapisuje wynik maszynowo; `-t TAG` ogranicza do reguł z tagiem; `-p LICZBA` wątki,
  `-a SEKUNDY` limit czasu na plik, `-z ROZMIAR` pomija pliki większe niż podany.
- `yr check` sprawdza składnię i typy; `yr compile` zapisuje reguły do pliku binarnego (`scan -C` czyta go
  szybciej przy wielu skanach); `yr fmt` formatuje źródło; `yr dump -m MODUŁ plik` pokazuje, co moduł widzi w pliku.

Składnia reguł, modyfikatory ciągów, moduły i różnice względem klasycznej YARA: `references/skladnia-i-moduly.md`.

## Przepisy

### Skan pliku regułą z tekstem

```bash przepis
printf 'zawiera tajny_token tutaj\n' > p1.txt
cat > r.yar <<'E'
rule demo_tekst : przyklad {
  meta:
    opis = "wykrywa napis"
  strings:
    $a = "TAJNY_TOKEN" ascii nocase
    $h = { 4D 5A ?? ?? }
  condition:
    $a or $h
}
E
yr scan r.yar p1.txt
# oczekiwane: demo_tekst p1.txt
```

`nocase` ignoruje wielkość liter, a zapis `{ 4D 5A ?? ?? }` to bajty „MZ” i dwa dowolne bajty (nagłówek PE).

### Ciągi, meta i tagi w wyniku

```bash przepis
printf 'zawiera tajny_token tutaj\n' > p1.txt
printf 'rule demo_tekst : przyklad {\n  meta:\n    opis = "wykrywa napis"\n  strings:\n    $a = "TAJNY_TOKEN" ascii nocase\n  condition:\n    $a\n}\n' > r.yar
yr scan -s -m -g r.yar p1.txt
# oczekiwane: demo_tekst [przyklad] [opis="wykrywa napis"] p1.txt
# oczekiwane: $a: tajny_token
```

Wiersz pod trafieniem ma postać `przesunięcie:długość:identyfikator: dopasowany tekst`.

### Skan rekurencyjny i liczba dopasowań

```bash przepis
mkdir -p d/sub
printf 'TAJNY_TOKEN w podkatalogu\n' > d/sub/a.txt
printf 'nic\n' > d/b.txt
printf 'rule demo_tekst {\n  strings:\n    $a = "TAJNY_TOKEN" ascii nocase\n  condition:\n    $a\n}\n' > r.yar
yr scan -r -c r.yar d
yr scan -r -n r.yar d
# oczekiwane: d/sub/a.txt: 1
# oczekiwane: demo_tekst d/b.txt
```

`-c` pokazuje liczbę trafionych reguł dla pliku; `-n` wypisuje reguły, które pliku **nie** trafiły.

### JSON z offsetem dopasowania

```bash przepis
printf 'zawiera tajny_token tutaj\n' > p1.txt
printf 'rule demo_tekst {\n  strings:\n    $a = "TAJNY_TOKEN" ascii nocase\n  condition:\n    $a\n}\n' > r.yar
yr scan -o json -s r.yar p1.txt | python3 -c "
import json, sys
for trafienie in json.load(sys.stdin)['matches']:
    for ciag in trafienie['strings']:
        print(trafienie['rule'], ciag['identifier'], ciag['offset'], ciag['match'])"
# oczekiwane: demo_tekst $a 8 tajny_token
```

### Błąd w regule i kompilacja do pliku

```bash przepis
printf 'rule zly { condition: $x }\n' > zly.yar
(yr check zly.yar 2>&1 || true) | grep -E 'E025|FAIL'
printf 'rule ok {\n  strings:\n    $a = "abc"\n  condition:\n    $a\n}\n' > ok.yar
yr compile ok.yar -o ok.yarc
printf 'xxabcxx\n' > cel.txt
yr scan -C ok.yarc cel.txt
# oczekiwane: E025
# oczekiwane: [ FAIL ] zly.yar
# oczekiwane: ok cel.txt
```

Kod E025 oznacza użycie ciągu niezadeklarowanego w sekcji `strings`; komunikat wskazuje plik, wiersz i kolumnę.
Wszystkie kody błędów mają postać `error[Exxx]`.

### Cechy formatu ELF przez moduł

```bash przepis
printf 'int main(void){return 0;}\n' > t.c
cc -o probka t.c
printf 'import "elf"\nrule elf_dyn {\n  condition:\n    elf.type == elf.ET_DYN and filesize < 100KB\n}\n' > elf.yar
yr scan elf.yar probka
yr dump -m elf probka > elf.txt
head -3 elf.txt
# oczekiwane: elf_dyn probka
# oczekiwane: type: ET_DYN
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skan celu-katalogu pomija podkatalogi | bez `-r` skanowane są tylko pliki katalogu | `-r` (bez limitu głębokości) albo `-r=3` |
| `error[E010]: unknown module` | moduł niedostępny w regułach (`olecf`, `vba`, `magic`) | `yr dump -m olecf` do podglądu albo inna cecha |
| ostrzeżenie `slow_pattern` | zbyt krótki lub ogólny ciąg | dodaj kotwicę tekstową; wyciszenie `--disable-warnings=slow_pattern` tylko świadomie |
| `error[E014]: invalid regular expression` przy `/a{/` | YARA-X ma ścisłą składnię wyrażeń regularnych | zacytuj klamrę (`\{`) albo skanuj z `yr scan --relaxed-re-syntax` |
| skan trwa bardzo długo | duże pliki albo katalogi z kopiami | `-z ROZMIAR`, `-a SEKUNDY`, `-p 4` |
| reguły z pliku `.yarc` nie działają bez flagi | brak `-C` | `yr scan -C reguly.yarc cel` |
| stare reguły w kodowaniu innym niż UTF-8 | kodowanie źródła | `yr fix encoding plik.yar` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/skladnia-i-moduly.md](references/skladnia-i-moduly.md) | gdy piszesz regułę (ciągi, warunki, moduły) albo przenosisz regułę z klasycznej YARA |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `yr` · danaco-id-1308 · plik `SKILL.md`
