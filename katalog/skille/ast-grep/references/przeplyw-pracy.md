---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do zatwierdzonej zmiany: decyzja narzędzie czy ręka, mapa, wzorzec, reguła z testem, podgląd, zapis, kontrola, commit"
---

# Przepływ pracy: zmiana kodu narzędziem zamiast z głowy

Kiedy czytać ten plik: na początku każdego zlecenia, w którym ta sama zmiana dotyczy więcej niż
kilku miejsc kodu albo zlecenie brzmi „znajdź wszystkie”, „zmień wszędzie”, „zakaż”, „zmigruj”.

## Dlaczego narzędzie, a nie edycja z głowy

Model edytujący kod ręcznie robi trzy typowe błędy przy powtarzalnej zmianie: pomija część miejsc
(zmęczenie kontekstu po kilkudziesięciu edycjach), zmienia miejsca podobne tekstem, ale inne
znaczeniem (komentarz, napis, inna metoda o tej samej nazwie) i nie jest w stanie po fakcie
udowodnić, że zrobił wszystko. Reguła ast-grep jest zapisem zamiaru: jedno miejsce definicji, liczba
trafień przed i po, test na przypadkach dobrych i złych. Kontrola jest maszynowa, a nie wzrokowa.

| Zmierzone przypadki (10.10.2026) | Miejsca | Pliki | Czas narzędzia | Weryfikacja |
|---|---|---|---|---|
| zmiana sygnatury pomocnika testów (TypeScript, `ky`) | 478 | 26 | 0,10 s | `tsc`: 987 błędów spada do 509, 4 miejsca zostają do ręki |
| ioutil, errors.New(Sprintf), %v na %w (Go, `cobra` 1.0.0) | 15 | 7 | 0,02 s | `go build`, `go vet`, te same testy |
| Optional i List na X \| None i list (Python, `httpx`) | 40 | 5 | poniżej 0,1 s, 2 przebiegi | 1397 testów przechodzi jak przed zmianą |
| skan 78 reguł całego drzewa serwera | 41 814 trafień | 164 689 skanowanych | 46 s przy `-j 4` (19 s przy powtórzeniu) | lista do przeglądu, bez zapisu |

## Decyzja: narzędzie czy ręka

| Sytuacja | Wybór |
|---|---|
| ta sama zmiana w 3 miejscach lub więcej, o tym samym kształcie składniowym | reguła ast-grep |
| jedno lub dwa miejsca, każde inne | ręka (Edit) |
| zmiana zależna od typu, zakresu lub importów (rename symbolu) | serwer języka: `serena`, `gopls rename` |
| zmiana z logiką (warunki na kilku węzłach, nowe importy, obliczenia) | `jscodeshift` (JS i TS), `openrewrite` (Java) |
| język bez gramatyki (szablony, konfiguracje) | `comby` |
| reguła ma już linter języka (`ruff`, `eslint`, `golangci-lint`) | linter z `--fix` |

Próg „3 miejsca” wynika z kosztu: napisanie reguły z testem to 5 do 10 minut, a każda ręczna edycja
to ryzyko pominięcia. Przy 3 miejscach reguła się jeszcze nie opłaca czasowo, ale opłaca się
dowodowo, gdy trzeba udowodnić „nie ma innych”.

## Kroki

1. **Mapa przed zmianą.** `scripts/raport-wzorca.sh -l JĘZYK -p WZORZEC -t REGEX_TEKSTOWY KATALOG`:
   ile trafień, w jakich plikach, jakie wartości metazmiennych i ile trafień dałby sam regex. Wynik
   zapisz w raporcie. Zero trafień przy oczekiwanych wielu to błąd wzorca, nie brak kodu: obejrzyj
   drzewo (`--debug-query=ast`, patrz `skladnia-wzorcow.md`).
2. **Reguła z testem.** Powtarzalną zmianę zapisz jako regułę YAML (`id`, `language`, `rule`, `fix`),
   a przypadki dobre i złe jako test: `scripts/nowa-regula.py` dopisuje oba i odrzuca regułę, której
   test nie przechodzi. Pojedynczą zmianę jednorazową można zrobić poleceniem `run -p … -r …`.
3. **Ograniczenie i idempotencja.** Wynik poprawki nie może być ponownie dopasowany do tej samej
   reguły (patrz `reguly-yaml.md`); `scripts/kontrola-zestawu.py` to sprawdza dla każdego
   przypadku `invalid`.
4. **Podgląd, potem zapis.** `scripts/refaktor-bezpieczny.sh` pokazuje pierwsze trafienia, zapisuje
   w przebiegach do ustalenia, uruchamia formater (`-F`) i kontrolę (`-s`) i przy porażce cofa
   dokładnie zmienione pliki (kod 4).
5. **Kontrola jest kompilatorem i testami, nie ast-grep.** ast-grep nie zna typów, importów ani
   wersji języka. Przykład z `cobra` 1.0.0: `interface{}` na `any` daje 15 poprawnych składniowo
   zmian i 4 pakiety, które przestają się kompilować, bo `go.mod` deklaruje `go 1.12`. Kompilacja
   wskazała to w 2 sekundy; bez niej zmiana trafiłaby do commita.
6. **Liczby w raporcie.** Trafienia przed, zmiany, trafienia po (musi być 0), wynik kontroli, lista
   miejsc zostawionych do ręki z powodem.
7. **Jeden commit na transformację**, z poleceniem ast-grep w opisie, żeby dało się ją powtórzyć.

## Rozmiar zmiany

Powyżej 200 trafień na krok skrypt zatrzymuje się (`MAKS`). Dziel zmianę po katalogach (`--globs`)
i po rodzaju (osobna reguła na osobny wzorzec), każdy kawałek z własną kontrolą. Zmiana, której
kontrola trwa dłużej niż minutę, wymaga węższej kontroli (pakiet, nie całe repozytorium) i
pełnej kontroli dopiero na końcu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/przeplyw-pracy.md`
