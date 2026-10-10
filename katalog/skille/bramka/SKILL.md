---
name: bramka
description: "Bramka jakości kodu 2.0 Danaco: w trybie szybkim uruchamia w sekundach tylko testy, lint i typy dotknięte zmianą względem git (Python z mapą importów i pamięcią wyników, JS/TS z vitest related, oxlint i tsc, Go z go list, Rust z cargo nextest), a z --jakosc obiektywnie ocenia testy zmiany: pokrycie zmienionych linii, testy mutacyjne z listą przeżyłych mutantów (plik:linia + zmiana) i wykrywanie testów-wydmuszek. Używaj po każdej zmianie kodu, przed commitem i scaleniem, zawsze gdy agent pisze lub poprawia testy, przy „puść testy”, „bramka”, „czy testy coś sprawdzają”, „przeżył mutant”, „pokrycie zmian”, „wydmuszka”, „.bramka.toml”, lefthook i CI. Testy E2E to playwright, mutacje całego repozytorium mutmut lub cargo-mutants."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0643
  program: bramka
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.0"
---

# bramka

Bramka odpowiada na dwa pytania. Tryb szybki: „czy to, co zmieniłem, nie zepsuło testów” — bez
uruchamiania testów, na które zmiana nie mogła wpłynąć. Tryb jakości: „czy testy tej zmiany
wykryłyby błąd” — wprowadza do zmienionych linii drobne błędy (mutanty) i sprawdza, czy któryś
test upada. Przeżyły mutant to konkretne zadanie: dopisz test, który go zabije.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `bramka` → `kod/bramka/bramka/` ze środowiskiem `kod/bramka/srodowisko` (pytest, pytest-xdist, hypothesis, coverage) i `kod/bramka/node` (`@vitest/coverage-v8`) |
| wersja | bramka 2.0 |
| pamięć | `$XDG_CACHE_HOME/bramka/<hash ścieżki projektu>/` — w projekcie zostaje tylko `.bramka.toml` |
| zależności | git, ruff, oxlint, tsc, vitest, ast-grep, go, cargo-nextest, cargo-mutants, watchexec |
| czasy | projekt próbny: tryb szybki 2–3 s, `--jakosc` z 9 mutantami 2–3 s, powtórka bez zmian 0,02 s |

Kod wyjścia: `0` wszystko przeszło; `1` test, lint, typy albo próg jakości; `2` błąd użycia (zła
opcja, zła rewizja `--od`, błąd `.bramka.toml`, nierozpoznany projekt).

Kiedy co innego: testy E2E przeglądarki — `playwright`; obciążenie — `k6`; bezpieczeństwo —
`semgrep`, `trivy`; mutacje całego repozytorium jako długie zadanie — `mutmut`, `cargo-mutants`,
`stryker`, `go-mutesting`.

## Przepisy

Przepisy budują repozytorium próbne skryptem `scripts/projekt-probny.sh`: zatwierdzony moduł
z testem i niezatwierdzona funkcja `rabat_progowy` z testem słabym (`slaby`) albo dobrym (`dobry`).

### Tryb szybki i pamięć wyników

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p dobry > /dev/null && cd p
bramka 2>&1 | grep -E 'uruchomione|WYNIK' | cut -c1-60
bramka 2>&1 | grep -o 'z cache 5'
# oczekiwane: uruchomione 5
# oczekiwane: WYNIK: OK
# oczekiwane: z cache 5
```

Drugi przebieg bez zmian nie uruchamia niczego: klucz wyniku to hash wszystkich plików, od
których test zależy, więc zmiana dowolnego z nich unieważnia wynik.

### Jakość słabego testu: pokrycie, mutanty, wydmuszka

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p slaby > /dev/null && cd p
bramka --jakosc > wynik.txt 2>&1 || echo "kod=$?"
grep -o -E 'pokrycie zmian: [0-9.]+%|mutacje zmian: [0-9.]+% zabitych \([0-9/]+|PRZEŻYŁ sklep/rabaty.py:6  test nie wykrył: zamiana >= na >|WYDMUSZKA [^ ]+' wynik.txt
# oczekiwane: kod=1
# oczekiwane: pokrycie zmian: 75.0%
# oczekiwane: mutacje zmian: 33.3% zabitych (3/9
# oczekiwane: PRZEŻYŁ sklep/rabaty.py:6  test nie wykrył: zamiana >= na >
# oczekiwane: WYDMUSZKA tests/test_rabat_progowy.py:4
```

Słaby test sprawdza tylko `rabat_progowy(200)` i wywołuje funkcję bez asercji. Przeżyły m.in.
zamiana `>=` na `>` (brak przypadku dokładnie na progu) i zmiana stałej zaokrąglenia; linia
`return kwota` nie jest wykonywana przez żaden test.

### Jakość dobrego testu

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p dobry > /dev/null && cd p
bramka --jakosc 2>&1 | grep -o -E 'pokrycie zmian: 100.0%|9/9|WYNIK: OK'
# oczekiwane: pokrycie zmian: 100.0%
# oczekiwane: 9/9
# oczekiwane: WYNIK: OK
```

Dobry test to tabela przypadków: 0, 99,99 (tuż pod progiem), 100 (dokładnie na progu), 123,45
(zaokrąglenie), każdy z dokładną wartością oczekiwaną wyliczoną z wymagań.

### JSON dla agenta i błąd użycia

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p dobry > /dev/null && cd p
bramka --jakosc --json 2>/dev/null > w.json
python3 -c "import json; d=json.load(open('w.json')); m=d['jezyki'][0]['mutacje']; print('kod', d['kod'], 'zabite', m['zabite'], 'z', m['wygenerowane'])"
bramka --od nie-ma-takiej > o.txt 2>&1 || echo "kod=$?"
# oczekiwane: kod 0 zabite 9 z 9
# oczekiwane: kod=2
```

Czytaj JSON w kolejności: `kod`, `powody`, potem w każdym języku `testy.nieudane`, `kroki[].log`,
`pokrycie.niepokryte`, `mutacje.lista`, `wydmuszki`. Pełny układ — `references/mutacje-i-wydmuszki.md`.

## Wywołania

| Polecenie | Działanie |
|---|---|
| `bramka [katalog]` | testy dotknięte zmianą względem `HEAD` + lint zmienionych plików |
| `bramka --jakosc` | + pokrycie zmienionych linii (próg 100%), mutacje (próg 80%), wydmuszki |
| `bramka --przed-scaleniem` | `--jakosc` względem merge-base z main/master — cała gałąź |
| `bramka --pelna` | wszystkie testy i lint, bez pamięci wyników — CI na gałęzi głównej |
| `bramka --od REWIZJA` | zmiany względem wskazanej rewizji (np. początku zadania) |
| `bramka --czuwaj` | watchexec: tryb szybki po każdym zapisie |
| `--bez-cache`, `--bez-mutacji`, `--propozycje`, `--jezyk J`, `--mutacje-min P`, `--pokrycie-min P` | jak w `bramka --help` |

Zmienne: `BRAMKA_PYTEST` (dodatkowe argumenty pytest), `BRAMKA_MYPY=1`, `BRAMKA_PYTHON`.
W sesji bez zmiennych serwera: `. /etc/profile.d/51-danaco-cache.sh` przed `bramka`.

## Pętla pracy agenta

1. Zmiana kodu → `bramka`. Czerwone testy naprawiaj od razu.
2. Nowe lub poprawione testy → `bramka --jakosc`.
3. Każda linia `niepokryte` — test wchodzący w tę gałąź; każdy `PRZEŻYŁ` — test, który
   przechodzi na obecnym kodzie i upada po tej zmianie; każda `WYDMUSZKA` — prawdziwa asercja.
4. Powtarzaj do `WYNIK: OK`. Nie obniżaj progów i nie dopisuj znaczników `bez-mutacji` ani
   `wydmuszka-ok` bez uzasadnienia — to oszukiwanie miernika, przed którym bramka chroni.
5. Przed oddaniem: `bramka --przed-scaleniem` (albo `--od <początek zadania>`), przy dużej
   zmianie też `--pelna`; `git status --porcelain --ignored` — nic poza zamierzonymi zmianami.
6. W raporcie podaj: testy uruchomione/wszystkie, pokrycie zmian, wynik mutacyjny.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `próba zerowa (kod bez mutacji) nie przechodzi`, w logu `file or directory not found: …::test` | pytest wziął konfigurację z katalogu nadrzędnego (np. `pyproject.toml` w `$TMPDIR`), bo projekt nie ma `[tool.pytest.ini_options]` | dodaj tę sekcję do `pyproject.toml` projektu |
| `uruchomione 0` mimo zmiany | zmieniony plik danych albo import dynamiczny — mapa importów go nie widzi | `--bez-cache` albo `--pelna`; w CI zawsze `--pelna` |
| tryb szybki na czystym drzewie nic nie robi | brak zmian względem `HEAD` | `--od origin/main` albo `--pelna` |
| `git: nieznana rewizja odniesienia` (kod 2) | zła rewizja, płytki klon | `git fetch`, poprawna rewizja |
| `nieznany klucz …` (kod 2) | literówka w `.bramka.toml` | nazwy z `references/konfiguracja-i-integracja.md` |
| `nie rozpoznano typu projektu` (kod 2) | katalog bez `pyproject.toml`, `package.json`, `go.mod`, `Cargo.toml` | uruchom w katalogu głównym projektu albo `--jezyk` |
| `BLAD ruff` przy dobrym kodzie | ruff ocenia też porządek importów (`I001`) | `ruff check --fix` na wskazanym pliku |
| Rust: słaby test przechodzi mutacje | cargo-mutants nie robi mutantów granicy `>=`→`>` | dopisz testy brzegowe sam |
| `__pycache__` albo `.hypothesis` w projekcie | narzędzie uruchomione ręcznie, poza bramką | uruchamiaj przez bramkę |

## Pliki paczki

- `scripts/projekt-probny.sh` — repozytorium próbne (`slaby` albo `dobry`); użyj, by pokazać
  działanie bramki albo sprawdzić, czy bramka działa, zanim uznasz błąd za winę projektu.
- `references/mutacje-i-wydmuszki.md` — czytaj, gdy trzeba zrozumieć przeżyłego mutanta,
  dopisać zabijający go test, ocenić wydmuszkę albo przeczytać pełny JSON.
- `references/konfiguracja-i-integracja.md` — czytaj przy `.bramka.toml`, wyborze testów
  (mapa importów, pamięć), lefthook, watchexec, CI i przy diagnozie wolnych przebiegów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bramka` · danaco-id-0643 · plik `SKILL.md`
