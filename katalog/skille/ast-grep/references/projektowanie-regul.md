---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/projektowanie-regul.md
temat: "Proces budowy reguły z testami, wybór między regułą ast-grep a linterem, zasady bezpiecznego codemodu"
---

# Projektowanie reguł i codemodów – jak myśli autor reguł

Kiedy czytać ten plik: gdy piszesz nową regułę projektu, zastanawiasz się, czy regułę ma już linter języka, albo planujesz codemod na wielu plikach.

## Proces (od przykładu do reguły z testami)

1. **Zbierz przykłady**: 2–3 fragmenty ZŁE (mają być zgłoszone) i 2–3 DOBRE, w tym podchwytliwe
   (komentarz, napis, podobna konstrukcja dozwolona, zagnieżdżona funkcja). To będą testy.
2. **Wzorzec najprostszy, jaki działa**: `pattern` wyglądający jak kod. Gdy nie trafia –
   `ast-grep run -l ts -p 'wzorzec' --debug-query=ast` i nazwy węzłów (`kind`).
3. **Kontekst relacjami**: `inside` / `has` / `follows` / `precedes`. Domyślnie sprawdzają TYLKO
   bezpośredniego rodzica/dziecko – prawie zawsze potrzebne `stopBy: end` albo `stopBy` z węzłem
   granicznym (np. definicja funkcji – `await` w strzałce wewnątrz pętli nie jest „await w pętli”).
4. **Wyjątki**: `not`, `constraints` z `regex` na meta-zmiennych (`x == null` dozwolone).
5. **Komunikat uczy**: CO jest źle, DLACZEGO (skutek), JAK poprawić. `note` – wyjątki i dowody.
6. **Waga**: `error` – blokuje CI (błąd poprawności, bezpieczeństwo); `warning` – wydajność, styl;
   `hint` – sugestia.
7. **`fix` tylko, gdy zamiana jest zawsze poprawna** (`== None` → `is None`); gdy wymaga decyzji
   (goły `except`, mutowalna wartość domyślna) – bez `fix`, komunikat z instrukcją.
8. **Testy**: `rule-tests/<id>-test.yml` (`valid`/`invalid`; kilka testów w jednym pliku rozdziela `---`),
   `ast-grep test -U` zapisuje snapshoty (także wynik `fix`) — przejrzyj je przed zatwierdzeniem. Kontrola negatywna: dopisz celowo zły przypadek i sprawdź, że test pada
   (sprawdzone: `FAIL ts-console-log N.....`).
9. **Skan prawdziwego kodu**: liczba trafień, przejrzyj 10 losowych – fałszywe trafienia = poprawka
   reguły, nie wyłączenie.

## Kiedy reguła ast-grep, a kiedy linter języka

| Potrzeba | Wybór |
|---|---|
| reguła istnieje w ruff / eslint / golangci-lint / staticcheck (np. E711 `== None`, E722 goły except, B006 mutowalny domyślny, eqeqeq, no-console, no-await-in-loop, gocritic deferInLoop) | linter języka – zna typy i ma wyjątki dopracowane latami |
| zasada projektu (własne API, zakazane wywołanie, konwencja, migracja) | ast-grep |
| jeden mechanizm dla kilku języków (szybki przegląd repozytorium wielojęzycznego) | ast-grep (`assets/reguly-danaco`) |
| bezpieczeństwo z gotowymi zestawami (SQLi, XSS, sekrety) | `semgrep` |
| zmiana zależna od typów / zakresu (rename symbolu) | serwer języka: `serena`, `gopls rename` |

Sprawdzone 02.10.2026: po naprawie `== None` regułą z `fix`, `ruff --select E711,E722,B006` zgłaszał
jeszcze 2 błędy – dokładnie te, które nasze reguły wskazały jako wymagające decyzji (bez `fix`).
Zestawy się pokrywają; w projektach z ruff/eslint traktuj reguły Danaco jako uzupełnienie.

## Codemod – zasady bezpieczeństwa (`scripts/refaktor-bezpieczny.sh`)

- Czyste drzewo git przed zmianą; jedna transformacja = jeden commit z poleceniem w opisie.
- Najpierw raport (`scripts/raport-wzorca.sh`): ile trafień, gdzie, jakie warianty (`$M`).
- Kolejność od wzorców BARDZIEJ szczegółowych: `api.get($URL, $OPC)` przed `api.get($URL)` –
  inaczej ogólny wzorzec z `$$$` złapie oba i zgubi rozróżnienie.
- Sprawdzenie po zapisie: kompilator/typy (`tsc`, `go build`, `mypy`/`pyrefly`), testy, formater.
  Sprawdzone: zamiennik z odwróconymi argumentami `api.request('POST', $C, $URL)` – `tsc` zgłosił
  TS2345 w 6 plikach, skrypt cofnął dokładnie 6 zmienionych plików.
- `MAKS` trafień na krok (domyślnie 200) – duże migracje dziel `--globs`.
- ast-grep nie zna typów: `obj.get(x)` na mapie i na kliencie HTTP to ta sama składnia – zawęź
  wzorzec (nazwa obiektu, import) albo przejrzyj raport `$M`/`$OBJ`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/projektowanie-regul.md`
