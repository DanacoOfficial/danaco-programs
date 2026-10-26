---
skill: depcruise-baseline
danaco-id: danaco-id-0685
program: depcruise-baseline
plik: references/linia-bazowa-i-ci.md
temat: "Plik linii bazowej dependency-cruiser 18.5.0, tryby aktualizacji, wdrożenie w starym projekcie i monorepo, kontrola w CI i hak przed commitem"
---

# Linia bazowa w praktyce

## Kiedy czytać ten plik

Czytaj, gdy wprowadzasz reguły zależności w projekcie z istniejącymi naruszeniami, ustalasz, jak
aktualizować linię bazową w CI, prowadzisz kilka linii bazowych w monorepo albo oceniasz zmianę pliku
`.dependency-cruiser-known-violations.json` w przeglądzie kodu.

## Budowa pliku

Tablica JSON; każdy wpis to jedno naruszenie (sprawdzone 10.10.2026 na 18.5.0):

| Pole | Znaczenie |
|---|---|
| `type` | `dependency`, `cycle`, `module` (np. sierota) |
| `from`, `to` | moduł źródłowy i docelowy (dla reguł modułowych, np. sieroty, `to` = `from`) |
| `unresolvedTo` | import w postaci z kodu, np. `../domena/faktura.js` |
| `dependencyTypes` | np. `local`, `import` |
| `rule` | `name` i `severity` naruszonej reguły |
| `cycle` | dla cykli: kolejne ogniwa cyklu |

Porównanie dopasowuje naruszenia po regule i modułach, więc przeniesienie pliku tworzy „nowe”
naruszenie i „nieaktualny” (stale) wpis — po przenosinach zaktualizuj linię bazową.

## Tryby aktualizacji (`depcruise --baseline --baseline-mode`)

| Tryb | Działanie | Kiedy |
|---|---|---|
| `full` (domyślny, też alias `depcruise-baseline`) | zastępuje plik bieżącym stanem: dopisuje nowe, usuwa naprawione | pierwszy zapis; świadoma akceptacja nowej reguły |
| `shrink-only` | usuwa naprawione, nowych nie dopisuje | automatyczna aktualizacja w CI po scaleniu |
| `format` | przepisuje bez zmiany zawartości | ujednolicenie formatowania pliku |

Podsumowanie po zapisie: `baseline : N violations`, `new`, `same`, `stale`.

## Wdrożenie w starym projekcie

1. Reguły w `.dependency-cruiser.js`, nowe na `warn`, obowiązujące na `error`.
2. `depcruise src` — obejrzyj skalę problemu.
3. `depcruise src --baseline` w korzeniu projektu; plik do repozytorium jednym commitem z regułami.
4. CI: `depcruise src --ignore-known` (kod > 0 tylko przy nowym błędzie).
5. Po każdej naprawie: `depcruise src --baseline --baseline-mode shrink-only` i commit mniejszego pliku.
6. Gdy plik jest pusty: usuń go i `--ignore-known` z CI — wracasz do pełnej kontroli.

Ustal w zespole, że wpisy do pliku dopisuje tylko właściciel architektury, i przeglądaj plik co wydanie.

## Monorepo

Pakiet z własnym plikiem reguł ma własną linię bazową w swoim katalogu. Uruchamiaj polecenia w katalogu
pakietu, w CI wywołuj `--ignore-known` osobno dla każdego pakietu. Jedna wspólna linia bazowa dla
całego repozytorium jest możliwa, gdy reguły są wspólne i analiza startuje z korzenia.

## Kontrola w CI i hak przed commitem

```
depcruise src --ignore-known                                   # kontrola
depcruise src --ignore-known -T json -f wynik.json || true     # artefakt
depcruise-fmt wynik.json -T err-html -f raport.html            # raport do przeglądu
depcruise src --affected origin/main --ignore-known            # hak: tylko zmienione pliki i ich zależni
```

Kod wyjścia równy liczbie błędów daje tylko format `err`; przy `-T json` czytaj `summary.error`.

## Ocena zmiany pliku w przeglądzie

- Lista się skraca — postęp; zatwierdź.
- Pojawiły się wpisy — ktoś zaakceptował nowe naruszenie trybem `full`; zapytaj o powód.
- Wpisy zmieniły ścieżki — przeniesienie plików; sprawdź, czy liczba naruszeń się nie zmieniła.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise-baseline` · danaco-id-0685 · plik `references/linia-bazowa-i-ci.md`
