---
skill: hurl
danaco-id: danaco-id-1023
program: hurl
plik: references/ci-i-diagnoza.md
temat: "Kody wyjścia hurl, polecenie dla CI, raporty JUnit/HTML/JSON, diagnoza porażek, monitoring witryn"
---

# Uruchamianie w CI, raporty, diagnoza porażek

Kiedy czytać ten plik: gdy uruchamiasz testy w CI, czytasz kody wyjścia i raporty, diagnozujesz czerwony test („Assert failure”, „Undefined variable”, „Filter error”) albo ustawiasz cykliczną kontrolę witryny.

Sprawdzone 01.10.2026, hurl 8.0.1 (libcurl 8.18.0).

## 1. Kody wyjścia

| Kod | Znaczenie | Sprawdzone |
|---|---|---|
| 0 | wszystko przeszło | 4 pliki / 22 żądania / 10 ms |
| 1 | zła opcja wiersza poleceń | `--nieznana` |
| 2 | błąd składni pliku .hurl | `jsonpath "$.a" ===== 1` → `Parsing predicate value` |
| 3 | błąd wykonania (połączenie, zmienna niezdefiniowana, filtr) | brak serwera; `Undefined variable`; `Filter error` |
| 4 | asercja nie przeszła | `Assert failure` |

`hurlfmt --check`: 0 kanoniczny, 2 błąd składni, 3 „would reformat”.

## 2. Polecenie do CI

```bash
hurlfmt --check testy/*.hurl &&
hurl --test --jobs 4 --error-format long --no-color \
     --variables-file srodowiska/ci.env --secrets-file "$SEKRETY" --file-root dane \
     --report-junit wyniki/junit.xml --report-html wyniki/html --report-json wyniki/json \
     testy/*.hurl
```
Na Nexusie: `$SKILL_DIR/scripts/kontrola-api.sh testy --env … --sekrety … --serwer 'polecenie' --zdrowie URL`
(uruchamia i zatrzymuje serwer, podsumowuje porażki `plik:linia` z oczekiwanym/otrzymanym).
- `--test` uruchamia pliki równolegle (`--jobs N`; `--jobs 1` = po kolei).
- `--error-format long` dodaje do błędu pełną odpowiedź i polecenie `curl` do odtworzenia.
- `--continue-on-error` – wykonuj kolejne wpisy po porażce (kontrole witryn: chcesz widzieć wszystkie
  złamane obietnice naraz; testy przepływów: nie – kolejne wpisy zależą od poprzednich).
- Raporty: JUnit (CI), HTML (człowiek: każde żądanie i odpowiedź), JSON (`report.json` + `store/`
  z ciałami), TAP (`--report-tap`).

## 3. Diagnoza porażki – kolejność

1. Komunikat `--error-format long`: plik:linia, `actual`/`expected`, pełna odpowiedź.
2. Odtwórz pojedynczy wpis: `hurl --from-entry 3 --to-entry 3 --very-verbose plik.hurl`
   (uwaga: wpisy wcześniejsze z `[Captures]` są wtedy pominięte – podaj zmienne `--variable`).
3. Eksport do curl: `hurl --curl kurle.txt plik.hurl` (sekrety jako `***`).
4. Typowe przyczyny:

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Undefined variable` | brak `--variable`/`--variables-file` albo wpis z `[Captures]` się nie wykonał | sprawdź plik env; przy `--from-entry` podaj zmienne ręcznie |
| `Filter error … expected: list, bytes or nodeset` | `count` na obiekcie lub napisie | `jsonpath "$.obj.*" count`; dla napisu `matches /^.{32}$/` |
| test przechodzi lokalnie, w CI pada na liczbach | pliki równoległe dzielą dane | asercje relacyjne, własne dane (§2 projektowanie) |
| `actual value is <301>` przy oczekiwanym 200/404 | serwer przekierowuje (np. dopisuje `/`, wymusza https, www) | `[Options] location: true` albo jawny test przekierowania |
| `would reformat` w `hurlfmt --check` | `[Captures]` po `[Asserts]`, wcięcia JSON | `hurlfmt --in-place` |
| `certificate` / TLS błąd na stagingu | samopodpisany certyfikat | `--cacert ca.pem` (nie `--insecure` w CI produkcyjnym) |
| sekret w logu | wartość podana przez `--variable` | `--secret`/`--secrets-file`, przechwycenia z `redact` |
| `duration` czerwone sporadycznie | obciążony serwer współdzielony | luźny próg (alarm), pomiary wydajności w `k6` |

## 4. Kontrola cykliczna (monitoring syntetyczny)

`assets/witryna.hurl` + cron/systemd timer lub CI w harmonogramie:
`hurl --test --continue-on-error --variable domena=klient.pl witryna.hurl --report-junit …`.
Kod ≠ 0 → powiadomienie. Kontrole tylko do odczytu (GET/HEAD), z rozsądnym odstępem (≥ 5 min).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hurl` · danaco-id-1023 · plik `references/ci-i-diagnoza.md`
