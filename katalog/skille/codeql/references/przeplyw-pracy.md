---
skill: codeql
danaco-id: danaco-id-0059
program: codeql
plik: references/przeplyw-pracy.md
temat: "Od zlecenia audytu do raportu z potwierdzoną poprawką: kolejność kroków i decyzje"
---

# Przepływ pracy: od zlecenia do potwierdzonej poprawki

Kiedy czytać ten plik: na początku każdego zlecenia „przeanalizuj kod pod kątem podatności” albo „czy dane od użytkownika docierają do bazy / plików / odpowiedzi HTML”.

## Zasada

CodeQL jest wolniejszy od skanu wzorcami, więc używasz go tam, gdzie wzorzec nie wystarcza: dane przechodzą przez
funkcje i pliki, a pytanie brzmi „czy ta wartość jest kontrolowana przez użytkownika, kiedy trafia do ujścia”. Wynik
oddajesz dopiero wtedy, gdy każdy alert jest oceniony (prawdziwy albo fałszywy z uzasadnieniem), prawdziwe są naprawione
w kodzie, a **ponowna analiza na świeżej bazie** pokazuje, że alert zniknął i nie pojawił się nowy.

## Kroki

| Krok | Decyzja | Narzędzie / plik |
|---|---|---|
| 1. Zakres | języki w repozytorium, framework, czy to usługa HTTP czy narzędzie wiersza poleceń (wpływa na model zagrożeń) | `references/zestawy-i-modele.md` |
| 2. Wybór narzędzia | pełny audyt przepływu → CodeQL; szybki skan, tryb PR, reguła YAML → `semgrep` | `references/codeql-czy-semgrep.md` |
| 3. Baza | interpretowane: bez budowy; Java, C#: `--build-mode=none`; Go: autobuild; C/C++, Rust: polecenie budowy | `references/budowa-bazy.md`, `scripts/budowa-bazy.sh` |
| 4. Analiza | zestaw `security-extended`; model zagrożeń dobrany do typu aplikacji | `references/zestawy-i-modele.md` |
| 5. Odczyt | `scripts/sarif-miejsca.py --kroki`: ujście, źródło, kroki przepływu; ocena prawdziwy/fałszywy | `references/czytanie-sarif.md` |
| 6. Luka w pokryciu | własny framework, własne opakowanie SQL → model (data extension) albo własne zapytanie z testem | `references/wlasne-zapytanie-ql.md`, `references/modele-ramy-wlasne.md` |
| 7. Poprawka | przyczyna, nie objaw (parametryzacja, normalizacja ścieżki, kodowanie wyjścia) | `references/poprawka-i-reanaliza.md` |
| 8. Potwierdzenie | nowa baza, ta sama analiza, alert znika; testy aplikacji dalej przechodzą | `scripts/kontrola-codeql.sh` |
| 9. Kontrola | CI i `danaco-quality-check` | `references/ci-i-kontrola.md` |

## Kolejność przy dużym projekcie

1. Zacznij od jednego języka i jednego zestawu, zmierz czas budowy i analizy (`budowa-bazy.sh` wypisuje oba).
2. Baza powyżej 4 wątków (budowa C/C++ dużego projektu, setki tysięcy plików) to ciężka próba: przez `ciezka-proba.sh`,
   długie zadanie w tle (`run_in_background`), proces zatrzymujesz po zapisanym PID, nigdy po nazwie.
3. Bazy buduj w `$TMPDIR` albo katalogu projektu poza repozytorium, nigdy w `~`.
4. Wyniki SARIF z wielu języków oceniaj osobno: reguły i szum różnią się między językami.

## Czego nie robisz

- Nie oddajesz surowej listy alertów. Oddajesz listę miejsc z oceną, ścieżką źródło → ujście i poprawką.
- Nie ogłaszasz „brak podatności” po pustym wyniku, jeśli nie sprawdziłeś, że baza zawiera pliki
  (`codeql database print-baseline`, sekcja „pliki” w `baza.log`) i że model zagrożeń pasuje do aplikacji.
- Nie wyłączasz zapytania, żeby alert zniknął. Wyłączenie jest uzasadnione tylko dla klasy szumu, którą zmierzyłeś
  (`references/kryteria-jakosci.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `references/przeplyw-pracy.md`
