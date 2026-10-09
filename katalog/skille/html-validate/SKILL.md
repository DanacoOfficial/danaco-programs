---
name: html-validate
description: "html-validate 11.16.1: szybka walidacja HTML offline konfigurowalnymi regułami poprawności, dostępności (WCAG), zagnieżdżeń i stylu, dla plików i katalogów, wynik tekstowy, codeframe, JSON i checkstyle do CI, --fix dla części błędów, wejście ze standardowego wejścia (--stdin). Sięgaj po html-validate przy „zwaliduj HTML przed wdrożeniem”, „reguły dostępności i stylu znaczników w CI”, „sprawdź wiele plików HTML offline”, „img bez alt”. Bez .htmlvalidate.json działa preset html-validate:recommended; do nadpisywania reguł używaj pliku z extends, nie pojedynczej flagi --rule; --fix nadpisuje pliki; katalog sprawdza tylko pliki .html. Zgodność ze specyfikacją WHATWG sprawdzi vnu, martwe odnośniki lychee lub linkinator, dostępność w przeglądarce pa11y."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program html-validate: MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-web, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1084
  program: html-validate
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "11.16.1"
---

# html-validate — walidacja HTML offline

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Opcje i wzorce wywołań
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

`html-validate` waliduje pliki HTML offline, regułami konfigurowalnymi pod kątem:

- poprawności składni;
- dostępności (reguły WCAG, np. wymagany atrybut `alt`);
- zagnieżdżeń elementów;
- stylu znaczników.

Wynik jest czytelny dla człowieka albo maszynowy (JSON, checkstyle) do wpięcia w CI.
Program sprawdza statyczne źródło HTML, bez renderowania w przeglądarce.

Należy do rodziny kontroli jakości stron przed publikacją.
Drugi program rodziny to `apca-kontrast`.

### Kiedy użyć `html-validate`

- walidacja HTML wygenerowanej strony przed wdrożeniem;
- reguły dostępności i stylu znaczników w CI;
- szybka kontrola wielu plików HTML offline;
- sprawdzenie HTML wygenerowanego w potoku (`--stdin`);
- naprawa mechanicznych błędów stylu (`--fix`).

### Kiedy nie używać

- Zgodność ze specyfikacją WHATWG jak na validator.w3.org: `vnu`.
- Martwe odnośniki: `lychee` lub `linkinator`.
- Audyt dostępności wyrenderowanej strony w przeglądarce: `pa11y`.
- Strona budowana dynamicznie przez JavaScript: program widzi tylko statyczne źródło.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| zgodność ze specyfikacją WHATWG | `vnu` | uzupełnia html-validate |
| martwe odnośniki | `lychee`, `linkinator` | po walidacji HTML |
| audyt dostępności w przeglądarce | `pa11y` | wyrenderowana strona |
| styl CSS | `stylelint` | osobny język |
| kontrast kolorów | `apca-kontrast` | druga kontrola rodziny |
| pełny audyt strony | `lighthouse` | wydajność, SEO, dostępność |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/html-validate` |
| Wersja | 11.16.1 |
| Opis w rejestrze | `danaco-id-1084`, dział `web` |
| Rodzina | kontrola jakości stron web |
| Pliki próbne paczki | `/danaco-nexus/danaco-programs/katalog/skille/html-validate/assets/` |

### Gdzie działa

- Program działa na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-web`.
- Czyta pliki z podanych ścieżek; zapisuje tylko przy `--fix`.
- Konfigurację znajduje w pliku `.htmlvalidate.json` w katalogu projektu.

## 4. Opcje i wzorce wywołań

```
html-validate [OPCJE] PLIK|KATALOG [PLIK|KATALOG …]
cat strona.html | html-validate --stdin
```

| Opcja | Znaczenie |
|---|---|
| `--formatter NAZWA` | format wyniku: tekst, `codeframe`, `json`, `checkstyle` |
| `--print-config` | wypisuje efektywną konfigurację dla pliku |
| `--fix` | poprawia część błędów, nadpisując pliki |
| `--stdin` | czyta HTML ze standardowego wejścia |
| `--version` | wersja programu |

Konfiguracja i reguły: `references/konfiguracja-i-reguly.md`.
Formaty wyjścia, `--fix` i CI: `references/formaty-fix-i-integracja-ci.md`.

### Wzorce wywołań

Pojedynczy plik:

```
html-validate strona.html
```

Katalog stron z fragmentem kodu przy zgłoszeniach:

```
html-validate --formatter codeframe dist/
```

Wynik JSON do CI:

```
html-validate --formatter=json strona.html
```

Podgląd konfiguracji:

```
html-validate --print-config strona.html
```

Wejście z potoku:

```
cat strona.html | html-validate --stdin
```

### Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | brak zgłoszeń |
| 1 | zgłoszono błędy |

## 5. Zasady pracy

- **Wynik 0 bez wyjścia to sukces.** Poprawny plik przechodzi cicho.
- **Konfiguracja w pliku.** Reguły nadpisuj w `.htmlvalidate.json` z `extends`, nie flagą `--rule`.
- **Preset `recommended` nie wychwytuje wszystkiego.** Duplikaty `<h1>` i atrybuty zdarzeń wymagają świadomego włączenia reguł.
- **`--fix` na kopii lub w repozytorium z commitem.** Nadpisuje pliki i naprawia tylko część reguł.
- **Katalog to pliki `.html`.** Szablony wymagają wtyczek i konfiguracji `transform`.
- **Zgodność ze specyfikacją osobno.** Do tego służy `vnu`.
- **Kontrolę wpinaj wcześnie.** Walidacja jest tańsza niż audyt w przeglądarce.
- **Wynik maszynowy do CI.** `--formatter=json` i kod wyjścia.

### Jak działa program

1. Program wczytuje konfigurację (plik `.htmlvalidate.json` lub preset domyślny).
2. Parsuje podane pliki HTML.
3. Stosuje aktywne reguły do każdego pliku.
4. Wypisuje zgłoszenia w wybranym formacie.
5. Kończy się kodem 0 albo 1.

### Przykładowe zgłoszenia

| Reguła | Zgłoszenie |
|---|---|
| `wcag/h37` | `<img>` bez atrybutu `alt` |
| `element-required-attributes` | `<html>` bez atrybutu `lang` |
| `attr-quotes` | atrybut z wartością bez cudzysłowów |
| `heading-level` | wiele nagłówków `<h1>` (po włączeniu reguły) |

## 6. Przepisy

Przepisy korzystają z plików próbnych paczki w katalogu `assets/`:

| Plik | Zawartość |
|---|---|
| `dobra.html` | poprawna strona z `lang`, tytułem i nagłówkiem |
| `zla.html` | strona bez `lang` i z `<img>` bez `alt` |
| `styl.html` | strona z atrybutami bez cudzysłowów |

Wartości oczekiwane pochodzą z prób programu w wersji 11.16.1.

### 6.1. Próba działania z rejestru

```bash przepis
html-validate --version > /dev/null 2>&1 && echo validate-dziala
# oczekiwane: validate-dziala
```

### 6.2. Plik poprawny przechodzi cicho

```bash przepis
html-validate /danaco-nexus/danaco-programs/katalog/skille/html-validate/assets/dobra.html > /dev/null 2>&1 && echo poprawny
# oczekiwane: poprawny
```

### 6.3. Brak atrybutu alt i lang

```bash przepis
html-validate /danaco-nexus/danaco-programs/katalog/skille/html-validate/assets/zla.html 2>&1 | awk '/wcag\/h37/ {a = 1} /element-required-attributes/ {b = 1} END {print (a && b) ? "oba-bledy" : "inaczej"}'
# oczekiwane: oba-bledy
```

### 6.4. Błędy dają kod wyjścia 1

```bash przepis
html-validate /danaco-nexus/danaco-programs/katalog/skille/html-validate/assets/zla.html > /dev/null 2>&1
echo "kod: $?"
# oczekiwane: kod: 1
```

### 6.5. Wynik w formacie JSON

```bash przepis
html-validate --formatter=json /danaco-nexus/danaco-programs/katalog/skille/html-validate/assets/zla.html 2>&1 | awk '/ruleId/ {n++} END {print (n > 0) ? "json-z-regulami" : "brak"}'
# oczekiwane: json-z-regulami
```

### 6.6. Podgląd efektywnej konfiguracji

```bash przepis
html-validate --print-config /danaco-nexus/danaco-programs/katalog/skille/html-validate/assets/dobra.html 2>&1 | awk '/"rules"/ {n++} END {print (n > 0) ? "konfiguracja-ma-reguly" : "brak"}'
# oczekiwane: konfiguracja-ma-reguly
```

### 6.7. Wejście ze standardowego wejścia

```bash przepis
cat /danaco-nexus/danaco-programs/katalog/skille/html-validate/assets/zla.html | html-validate --stdin 2>&1 | awk '/stdin/ {n++} END {print (n > 0) ? "stdin-zgloszony" : "brak"}'
# oczekiwane: stdin-zgloszony
```

### 6.8. Plik konfiguracyjny wyłącza regułę i zachowuje resztę

```bash przepis
printf '%s\n' '{' '  "extends": ["html-validate:recommended"],' '  "rules": {"wcag/h37": "off"}' '}' > .htmlvalidate.json
cp /danaco-nexus/danaco-programs/katalog/skille/html-validate/assets/zla.html zla.html
html-validate zla.html 2>&1 | awk '/wcag\/h37/ {a = 1} /lang/ {b = 1} END {print (!a && b) ? "regula-wylaczona-reszta-zostala" : "inaczej"}'
# oczekiwane: regula-wylaczona-reszta-zostala
```

### 6.9. Brak cudzysłowów w atrybutach

```bash przepis
html-validate /danaco-nexus/danaco-programs/katalog/skille/html-validate/assets/styl.html 2>&1 | awk '/attr-quotes/ {n++} END {print (n > 0) ? "attr-quotes" : "brak"}'
# oczekiwane: attr-quotes
```

### 6.10. Walidacja katalogu stron projektu klienta

```bash przepis-bez-uruchomienia
# powód: wymaga katalogu dist/ ze stronami projektu klienta
html-validate --formatter codeframe dist/
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wyniki inne niż na validator.w3.org | preset `recommended` z regułami WCAG | zgodność ze specyfikacją sprawdź `vnu` |
| `--rule` wyłączył więcej niż jedną regułę | pojedyncza flaga nie scala się z presetem | plik `.htmlvalidate.json` z `extends` |
| katalog nie sprawdził szablonów | katalog obejmuje tylko pliki `.html` | wtyczki i konfiguracja `transform` |
| `--fix` nie poprawił `alt` i `lang` | wymagają decyzji o treści | uzupełnij ręcznie |
| `--fix` nadpisał plik | tak działa naprawa | uruchamiaj na kopii lub w repozytorium z commitem |
| brak zgłoszenia duplikatu `<h1>` | reguła poza domyślnym presetem | włącz `heading-level` w konfiguracji |
| brak trybu `--watch` | program go nie ma | `watchexec html-validate plik.html` |
| strona dynamiczna bez zgłoszeń | program widzi tylko statyczne źródło | audyt w przeglądarce (`pa11y`, `lighthouse`) |

## 8. Weryfikacja wyniku

- Kod wyjścia 0 dla wszystkich sprawdzanych plików.
- Zgłoszenia mają oceniony priorytet (błąd treści albo styl).
- Konfiguracja efektywna sprawdzona poleceniem `--print-config`.
- Błędy wymagające decyzji (`alt`, `lang`) uzupełnione ręcznie.
- Po `--fix` zmiany przejrzano w różnicach repozytorium.
- Zgodność ze specyfikacją sprawdzona `vnu`, jeśli jest wymagana.
- Martwe odnośniki sprawdzone osobnym programem.
- Wynik JSON zapisany w raporcie, jeśli kontrola działa w CI.

## 9. Licencja programu

`html-validate` jest udostępniany na licencji MIT.
Licencja zezwala na dowolne użycie, w tym komercyjne.
Nie nakłada limitów na liczbę plików ani wywołań.

Program nie zawiera modeli ani danych z osobną licencją.
Wyniki to tekst diagnostyczny, który wolno kopiować do dokumentacji i raportów dla klienta.

## 10. Procedury krok po kroku

### 10.1. Walidacja strony przed wdrożeniem

1. Wygeneruj stronę do katalogu wyjściowego.
2. Uruchom `html-validate katalog/`.
3. Popraw zgłoszone błędy w źródle.
4. Powtórz walidację, aż kod wyjścia wyniesie 0.
5. Przejdź do kontroli odnośników i audytu w przeglądarce.

### 10.2. Konfiguracja reguł projektu

1. Zapisz `.htmlvalidate.json` z `extends` na `html-validate:recommended`.
2. W sekcji `rules` włącz lub wyłącz wybrane reguły.
3. Sprawdź efektywną konfigurację poleceniem `--print-config`.
4. Dołącz plik do repozytorium projektu.

### 10.3. Bramka w CI

1. Uruchom `html-validate --formatter=json dist/`.
2. Zapisz wynik jako artefakt kontroli.
3. Przerwij proces przy kodzie wyjścia 1.
4. Dopiero po przejściu uruchom droższe kontrole.

### 10.4. Naprawa błędów stylu

1. Zapewnij commit lub kopię plików przed naprawą.
2. Uruchom `html-validate --fix plik.html`.
3. Przejrzyj zmiany w różnicach.
4. Błędy treści (`alt`, `lang`) uzupełnij ręcznie.

### 10.5. Walidacja HTML z potoku

1. Wygeneruj HTML programem szablonów.
2. Przekaż go na standardowe wejście: `... | html-validate --stdin`.
3. Odczytaj zgłoszenia i kod wyjścia.
4. Popraw szablon, a nie wynik.

### 10.6. Raport zbiorczy wielu stron

1. Uruchom walidację z `--formatter=json` dla każdej strony.
2. Zapisz każdy wynik w osobnym wierszu pliku.
3. Scal wiersze przez `jq -s`.
4. Zestaw liczby błędów na stronę w raporcie dla klienta.

### 10.7. Włączenie dodatkowych reguł struktury

1. Zdecyduj, które reguły są ważne, np. kolejność nagłówków.
2. Dodaj je do `rules` w `.htmlvalidate.json`.
3. Uruchom walidację na reprezentatywnych stronach.
4. Zapisz decyzję o regułach w dokumentacji projektu.

### 10.8. Zgodność ze specyfikacją

1. Uruchom `vnu` na tych samych plikach.
2. Porównaj zgłoszenia z wynikiem `html-validate`.
3. Popraw zgłoszenia obu programów.
4. Zapisz wyniki w raporcie dostawy.

### 10.9. Ciągła walidacja przy edycji

1. Uruchom `watchexec html-validate plik.html`.
2. Edytuj plik i obserwuj zgłoszenia.
3. Zatrzymaj obserwację po zakończeniu pracy.

### 10.10. Wyłączenie reguły dla jednego projektu

1. Zapisz `.htmlvalidate.json` z `extends` na `html-validate:recommended`.
2. W `rules` ustaw regułę na `off`.
3. Uruchom walidację i sprawdź, czy pozostałe reguły nadal działają.
4. Zapisz powód wyłączenia w dokumentacji projektu.

### 10.11. Kontrola przed oddaniem

1. Uruchom walidację na całym katalogu.
2. Sprawdź kod wyjścia.
3. Zapisz konfigurację i wynik w raporcie dostawy.

### 10.12. Sprzątanie

1. Usuń pliki HTML próbne poleceniem `rm`.
2. Usuń wynik JSON, jeśli nie jest potrzebny w dokumentacji.
3. Zostaw `.htmlvalidate.json` w projekcie.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| walidacja HTML | sprawdzenie poprawności i konwencji znaczników |
| preset | gotowy zestaw reguł, np. `html-validate:recommended` |
| `extends` | dziedziczenie reguł z presetu w konfiguracji |
| reguła | pojedyncza kontrola, np. `wcag/h37` |
| `wcag/h37` | wymagany atrybut `alt` w `<img>` |
| formatter | format wyniku |
| checkstyle | format wyniku dla narzędzi CI |
| `--fix` | automatyczna naprawa części błędów |
| `transform` | konfiguracja przetwarzania szablonów przed walidacją |
| WHATWG | specyfikacja HTML, według której sprawdza `vnu` |

## 12. Najczęstsze pytania

**Czy program wymaga sieci?**
Nie. Waliduje lokalnie.

**Czy sprawdza zgodność ze specyfikacją jak validator.w3.org?**
Nie. Do tego służy `vnu`.

**Jak zmienić reguły?**
W pliku `.htmlvalidate.json` z `extends` na preset i sekcją `rules`.

**Dlaczego nie używać flagi `--rule`?**
Pojedyncza flaga może wyłączyć więcej reguł niż zamierzono.

**Jak sprawdzić aktywne reguły?**
Poleceniem `html-validate --print-config plik.html`.

**Czy sprawdzi cały katalog?**
Tak, ale tylko pliki `.html`.

**Czy sprawdzi szablony Twig albo JSX?**
Tylko z wtyczkami i konfiguracją `transform`.

**Co naprawia `--fix`?**
Tylko część reguł mechanicznych. Błędy treści trzeba uzupełnić ręcznie.

**Czy `--fix` jest bezpieczny?**
Nadpisuje pliki. Uruchamiaj go na kopii lub w repozytorium z commitem.

**Jak walidować HTML z potoku?**
Opcją `--stdin`.

**Jaki format wyniku do CI?**
`--formatter=json` albo checkstyle.

**Czy program obserwuje zmiany plików?**
Nie. Użyj `watchexec`.

**Czy sprawdzi stronę budowaną w JavaScript?**
Tylko statyczne źródło. Audyt wyrenderowanej strony wykona `pa11y`.

## 13. Lista kontrolna przed oddaniem

- [ ] Kod wyjścia 0 dla wszystkich plików.
- [ ] Konfiguracja projektu zapisana w `.htmlvalidate.json`.
- [ ] Efektywną konfigurację sprawdzono.
- [ ] Błędy `alt` i `lang` uzupełniono ręcznie.
- [ ] Po `--fix` przejrzano różnice.
- [ ] Zgodność ze specyfikacją sprawdzono, jeśli jest wymagana.
- [ ] Martwe odnośniki sprawdzono osobnym programem.
- [ ] Wynik JSON zapisano w raporcie, jeśli dotyczy.
- [ ] Pliki próbne usunięto poleceniem `rm`.
- [ ] Parametry zapisano w raporcie dostawy.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/konfiguracja-i-reguly.md](references/konfiguracja-i-reguly.md) | gdy zmieniasz reguły, wynik różni się od validator.w3.org albo sprawdzasz aktywną konfigurację |
| [references/formaty-fix-i-integracja-ci.md](references/formaty-fix-i-integracja-ci.md) | gdy potrzebujesz wyniku maszynowego, walidujesz katalog lub potok albo planujesz naprawę |
| [assets/dobra.html](assets/dobra.html) | poprawna strona próbna do przepisów |
| [assets/zla.html](assets/zla.html) | strona próbna z błędami `alt` i `lang` |
| [assets/styl.html](assets/styl.html) | strona próbna z atrybutami bez cudzysłowów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `html-validate` · danaco-id-1084 · plik `SKILL.md`
