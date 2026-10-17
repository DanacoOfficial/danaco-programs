---
skill: backstop
danaco-id: danaco-id-1004
program: backstop
plik: references/ci-i-zatwierdzanie.md
temat: "Wzorce w repozytorium, kontrola w CI, kody wyjścia, zatwierdzanie i reset"
---

# CI i zatwierdzanie wzorców

## Kiedy czytać ten plik

Gdy wpinasz regresję wizualną w potok, ustalasz, gdzie leżą wzorce, albo decydujesz, jak zatwierdzić zmianę.

## Co w repozytorium

| W repozytorium | Poza repozytorium |
|---|---|
| `backstop.json`, `engine_scripts/`, `wzorce/` | `wyniki/` (zrzuty testu, raport HTML i JSON, trójpanele) |

Duże zestawy wzorców (setki PNG) w Git LFS. `wyniki/` w `.gitignore`; w CI zapisuj je jako artefakt zadania, żeby człowiek zobaczył różnice bez uruchamiania lokalnie.

## Potok

```
kontrola                      # kod: testy, lint, typy
kontrola-backstop.sh backstop.json   # wygląd; kod 0 zgodne, 1 różnice, 3 błąd uruchomienia
```

Wzorce muszą pochodzić z tego samego środowiska co test: ten sam obraz kontenera, te same fonty systemowe. Wzorzec z innego komputera daje różnice w całym tekście. Fonty strony ładuj lokalnie, nie z CDN (CDN może być niedostępny, a hak `onBefore` odrzuca żądania zewnętrzne).

Raport JUnit: `report: ["CI", "json"]` zapisuje `wyniki/ci_report/xunit.xml`; potok czyta liczbę testów i błędów z tego pliku. Raport `browser` na serwerze bez ekranu zawiesza pracę.

## Zatwierdzanie

1. Test czerwony po zamierzonej zmianie.
2. Trójpanele obejrzane (`scripts/trojpanel.sh`), różnice zamierzone w całości.
3. `kontrola-backstop.sh backstop.json --zatwierdz [--filtr ETYKIETA]` (to `backstop approve`).
4. Ponowny test: kod 0.
5. Commit wzorców osobno od zmiany kodu, w opisie lista scenariuszy i powód.

`approve` kopiuje zrzuty ostatniego testu, więc wzorzec jest tym, co zmierzono przy teście. Nie uruchamiaj w międzyczasie drugiego testu z inną zmianą.

## Reset

`reference` kasuje wszystkie wzorce i robi nowe. Używaj tylko przy pierwszym przebiegu i świadomym resecie całego zestawu. Dla jednego scenariusza: `reference --filter=ETYKIETA -i` (z `-i` pozostałe wzorce zostają) albo `approve` po teście. Zmiana środowiska (nowy obraz CI, nowa wersja Chrome) to reset całości w osobnym commicie, po porównaniu kilku trójpaneli, żeby upewnić się, że różnica to tylko krój i antyaliasing.

## Porównanie dwóch adresów bez wzorców

Pole `referenceUrl` (np. produkcja jako wzorzec, staging jako test): `reference` robi zrzuty produkcji, `test` stagingu. Przydatne przy migracji i przy wydaniu bez historii wzorców. Dane na obu adresach muszą być takie same, inaczej różni je treść.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `backstop` · danaco-id-1004 · plik `references/ci-i-zatwierdzanie.md`
