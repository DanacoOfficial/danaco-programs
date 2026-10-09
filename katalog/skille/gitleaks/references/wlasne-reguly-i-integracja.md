# gitleaks — własne reguły TOML i integracja z bramką Danaco (materiał uzupełniający)

Ten plik czytaj, gdy trzeba: (a) napisać własną regułę gitleaks dla wzorców Danaco (np. tokeny
wewnętrznego API, klucze pod-domen poczty abonentów), albo (b) spiąć gitleaks z resztą bramki
jakości opisanej w `dyscyplina-inzynierska`/`weryfikatory-dyscypliny`.

## 1. Budowa pliku reguł TOML

Minimalna reguła to trzy pola: `id`, `regex`, opcjonalnie `description` i `tags`:

```toml
title = "reguly danaco"

[[rules]]
id = "danaco-klucz-wewnetrzny"
description = "Klucz wewnetrzny Danaco (prefiks DANACO_KLUCZ_)"
regex = '''DANACO_KLUCZ_[A-Za-z0-9]{16,}'''
tags = ["danaco", "internal"]
```

Sprawdzone na tym serwerze (patrz przepis 11 w SKILL.md): reguła z prefiksem `DANACO_KLUCZ_`
łapie ciąg `DANACO_KLUCZ_abcdef1234567890` z entropią 4.65, czas skanu ~3 ms.

### 1.1. Dodawanie reguły *obok* wbudowanych, nie zamiast nich

Samo `-c moja-regula.toml` **zastępuje** cały wbudowany zestaw — dla bramki produkcyjnej to
zwykle błąd (traci się pokrycie AWS/GitHub/Stripe itd.). Właściwy wzorzec to plik z sekcją
`extend`, który dokłada reguły do domyślnego zestawu:

```toml
title = "reguly danaco (rozszerzenie)"

[extend]
useDefault = true

[[rules]]
id = "danaco-klucz-wewnetrzny"
regex = '''DANACO_KLUCZ_[A-Za-z0-9]{16,}'''
tags = ["danaco"]
```

Ten wariant nie był testowany osobno na tym serwerze (wymaga wersji gitleaks obsługującej
`[extend]` — 8.30.1 obsługuje), ale jest to udokumentowany, standardowy sposób gitleaks na
rozszerzanie zestawu reguł. Przy pierwszym użyciu w realnym repo Danaco zweryfikuj przez
`gitleaks dir . -c reguly-danaco.toml -v` na repo z celowo wstrzykniętym testowym sekretem
`AKIAABCDEFGHIJKLMNOP` (łapie wbudowaną regułę `aws-access-token`) **i** własnym wzorcem
jednocześnie — jeśli oba trafienia się pojawiają, `[extend]` działa poprawnie.

### 1.2. Dopasowanie do allowlisty (unikanie szumu)

Reguła może mieć sekcję `[rules.allowlist]` z regexami/ścieżkami, które mimo dopasowania mają
być pomijane — przydatne dla katalogów `proby/`, `fixtures/`, `testdata/`:

```toml
[[rules]]
id = "danaco-klucz-wewnetrzny"
regex = '''DANACO_KLUCZ_[A-Za-z0-9]{16,}'''

[rules.allowlist]
paths = ['''.*/(testdata|fixtures|proby)/.*''']
```

## 2. Wzorce entropii (dla haseł/kluczy bez rozpoznawalnego prefiksu)

Wbudowana reguła generyczna gitleaks (`generic-api-key`) łączy krótki regex kontekstowy
(np. słowo `key`/`secret`/`password` w pobliżu) z progiem entropii Shannon. Własne reguły mogą
robić to samo:

```toml
[[rules]]
id = "danaco-generyczny-sekret"
regex = '''(?i)(password|haslo|sekret)\s*[:=]\s*['\"]([a-zA-Z0-9_\-!@#$%^&*]{12,})['\"]'''
[rules.entropy]
min = 3.5
group = 2
```

Wyższy próg entropii = mniej fałszywych trafień, ale też więcej pominiętych prostych haseł
słownikowych (te akurat *warto* łapać — hasło `qwerty123` w kodzie to też wyciek, mimo niskiej
entropii). W praktyce dla Danaco lepiej dodać regułę słownikową osobno niż podnosić próg.

## 3. Integracja z bramką dyscypliny Danaco

Kolejność w pełnej bramce przed scaleniem/wydaniem (spójna z `weryfikatory-dyscypliny` i
`lefthook.yml` z `/danaco-nexus/danaco-programs/zasoby/wzorce`):

1. `gitleaks git . --staged --redact` — hook `pre-commit`, blokuje **zanim** sekret trafi do
   historii.
2. `gitleaks git . --no-banner -f json -r .raport/sekrety.json --exit-code 0` — pełny skan
   historii przy PR/wydaniu, raport zbierany razem z innymi (osv-scanner, govulncheck, semgrep).
3. Agregacja: agent czyta `.raport/*.json` z wszystkich narzędzi bramki i buduje jedną listę
   ustaleń z wagami (krytyczne = klucz prywatny/token produkcyjny, wysokie = token API,
   informacyjne = wysoka entropia bez rozpoznanego wzorca).

## 4. Debugowanie reguł, które nie trafiają

Gdy reguła "powinna" złapać sekret, a nie łapie:

1. Sprawdź regex osobno: `python3 -c "import re; print(re.search(r'TWÓJ_REGEX', open('plik').read()))"` —
   TOML i Go używają składni RE2, bez lookahead/lookbehind (w przeciwieństwie do PCRE) — to
   częsta przyczyna cichej porażki reguły przeniesionej z innego narzędzia.
2. Uruchom z `-l debug` — pokaże, które reguły w ogóle są aktywne po wczytaniu configu.
3. Sprawdź, czy plik nie przekracza `--max-target-megabytes` (domyślnie brak limitu, więc to
   rzadka przyczyna, ale warto wykluczyć przy dużych plikach).
4. Sprawdź `.gitleaksignore` i komentarze `gitleaks:allow` w pliku — świadome wyciszenie z
   wcześniejszego audytu jest częstą przyczyną "zniknięcia" trafienia.
