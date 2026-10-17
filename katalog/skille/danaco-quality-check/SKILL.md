---
name: danaco-quality-check
description: "Uczy sprawdzać kod maszynowo przed ogłoszeniem gotowości: danaco-quality-check 2.0 w sekundy uruchamia testy, lint i typy dotknięte zmianą w git (Python, JS i TS, Go, Rust), a z --jakosc mierzy pokrycie zmienionych linii, wprowadza błędy do kodu i wypisuje te, których testy nie wykryły (przeżyłe mutanty plik:linia), oraz testy-wydmuszki. W paczce: pętla pracy z liczbami zamiast deklaracji, metoda pisania testów zabijających mutanty, naprawa błędu z testem czerwonym przed poprawką, kontrola obejść, audyt starych testów, zazębienie z ast-grep i generatorami kodu, lefthook i CI. Używaj zawsze po zmianie kodu, przed „gotowe”, commitem i scaleniem, gdy agent pisze lub poprawia testy, przy „puść testy”, „czy testy coś sprawdzają”, „pokrycie”, „mutant”, „wydmuszka”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0643
  program: danaco-quality-check
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.0"
---

# danaco-quality-check: dowód zamiast deklaracji

Model pisze kod i testy w jednym rozumowaniu, więc testy zwykle powtarzają założenia kodu i przechodzą. Zdanie „gotowe,
testy przechodzą” niczego nie dowodzi. Kontrola daje trzy liczby, których model nie wymyśli z głowy: ile testów naprawdę
dotknęło zmiany, ile zmienionych linii wykonano i **ile wprowadzonych do kodu błędów testy wykryły**. Przeżyły mutant
to konkretne zadanie: dopisz test, który go zabija.

Zmierzone na próbkach z tej paczki (10.10.2026): dwa testy „na wyczucie” dawały pokrycie 75% i wykrywały **3 z 9**
błędów; cztery przypadki graniczne wykrywały **9 z 9** (Python). W Go siedem przypadków z tabeli zabijało 14 z 15
mutantów (15. jest równoważny), jeden test „wynik dodatni” zabijał 1 z 15. Po codemodzie ast-grep w 3 miejscach kontrola
wskazała jedno, którego żaden test nie wykonuje, mimo zielonego lintu i testów.

## Trzy twierdzenia do udowodnienia

| Twierdzenie | Polecenie | Dowód |
|---|---|---|
| nic nie zepsułem | `danaco-quality-check` | testy dotknięte zmianą, lint, typy; `WYNIK: OK`, `uruchomione > 0` |
| moje testy coś sprawdzają | `danaco-quality-check --jakosc` | pokrycie zmian 100%, mutanty co najmniej 80%, zero wydmuszek |
| cała zmiana jest kompletna i uczciwa | `scripts/przed-oddaniem.sh --od "$BAZA"` | kod 0, brak obejść, liczby do raportu |

Czego kontrola **nie** dowodzi: zgodności z wymaganiami (test-lustro przejdzie), E2E w przeglądarce, wydajności,
integracji z zewnętrznym systemem, wyścigów. To zostaje w raporcie jako „niesprawdzone”.

## Kiedy kontrola, a kiedy co innego

| Zadanie | Wybór |
|---|---|
| po każdej zmianie kodu, przed „gotowe”, commitem, scaleniem | **danaco-quality-check** |
| ocena testów napisanych lub poprawionych przez agenta | **danaco-quality-check --jakosc** |
| masowa zmiana składniowa w 3+ miejscach | `ast-grep`, potem kontrola względem początku zadania |
| kod z danych i schematów | `quicktype`, `sqlc`, `oapi-codegen`; wygenerowane pliki do `ignoruj`, kod używający ich do kontroli |
| testy E2E przeglądarki | `playwright` |
| obciążenie | `k6` |
| podatności i sekrety | `semgrep`, `trivy` |
| mutacje całego repozytorium jako długie zadanie | `mutmut`, `cargo-mutants`, `stryker`, `go-mutesting` |

## Jak myśleć o zadaniu

1. **Zacznij od `BAZA=$(git rev-parse HEAD)`.** Kontrola porównuje z rewizją odniesienia, a po commicie drzewo jest
   czyste i tryb szybki nic nie uruchamia. Całość zadania mierzysz przez `--od "$BAZA"`.
2. **Oczekiwana wartość w teście pochodzi z wymagania, nie z kodu.** Przy każdej asercji zapytaj: „skąd znam tę wartość,
   gdybym nie widział kodu?”. Kontrola nie wykryje lustra, więc ta dyscyplina jest twoja.
3. **Z każdego przeżytego mutanta zrób przypadek.** Pytanie: dla jakiego wejścia kod i kod z tą zmianą dają różny wynik?
   Tabela odpowiedzi: `references/testy-ktore-lapia-bledy.md`.
4. **Naprawa błędu zaczyna się od czerwonego testu.** Test z wymagania, uruchomiony na starym kodzie, z wynikiem
   zapisanym; dopiero potem poprawka (`references/przyklady-naprawa-bledu.md`).
5. **Stary test, który pada po poprawce, może kodować błąd.** Zmieniasz jego oczekiwanie tylko wtedy, gdy wymaganie mówi
   co innego, i piszesz to w raporcie.
6. **Nie omijaj miernika.** Niższy próg, rozszerzone `ignoruj`, `skip`, `kontrola: bez-mutacji` bez powodu to obejścia;
   `scripts/kontrola-oszustw.py` je znajdzie, a ty musisz je uzasadnić albo cofnąć (`references/mutanty-rownowazne.md`).
7. **Czytaj liczby, nie tylko `WYNIK`.** `uruchomione 0` przy istniejącej zmianie to alarm, każdy wiersz `PRZEŻYŁ` to
   zadanie lub uzasadnienie.
8. **Raport zawiera tylko liczby z ostatniego przebiegu po ostatniej zmianie kodu**, plus listę niesprawdzonego
   (`assets/szablon-raportu.md`).

## Pętla pracy

1. `BAZA=$(git rev-parse HEAD)`; wymagania rozpisane na przypadki z wartościami i ich źródłem.
2. Mały krok zmiany, `danaco-quality-check`; czerwone testy napraw od razu.
3. Testy zmiany, `danaco-quality-check --jakosc`; `scripts/raport-zadania.py` zamienia wynik na listę „dopisz / napraw / sprawdź”.
4. Powtarzaj punkt 3 do `WYNIK: OK` i pustej listy zadań.
5. `scripts/przed-oddaniem.sh --od "$BAZA"`: obejścia, kontrola, liczby do raportu, stan drzewa.
6. Raport według `assets/szablon-raportu.md`.

Szczegóły i decyzje na każdym etapie: `references/przeplyw-pracy.md`. Progi i lista kontrolna:
`references/kryteria-jakosci.md`.

## Przepisy

Przepisy budują repozytoria próbne skryptem `scripts/projekt-probny.sh KATALOG [slaby|dobry|blad] [python|go|rust|ts]`:
zatwierdzony moduł z testem i niezatwierdzona funkcja z testami słabymi (`slaby`) albo tabelą przypadków (`dobry`).

### Tryb szybki i pamięć wyników

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p dobry > /dev/null && cd p
danaco-quality-check 2>&1 | grep -E 'uruchomione|WYNIK' | cut -c1-60
danaco-quality-check 2>&1 | grep -o 'z cache 5'
# oczekiwane: uruchomione 5
# oczekiwane: WYNIK: OK
# oczekiwane: z cache 5
```

Drugi przebieg bez zmian nie uruchamia niczego: klucz wyniku to hash wszystkich plików, od których test zależy.

### Jakość słabego testu: pokrycie, mutanty, wydmuszka

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p slaby > /dev/null && cd p
danaco-quality-check --jakosc > wynik.txt 2>&1 || echo "kod=$?"
grep -o -E 'pokrycie zmian: [0-9.]+%|mutacje zmian: [0-9.]+% zabitych \([0-9/]+|PRZEŻYŁ sklep/rabaty.py:6  test nie wykrył: zamiana >= na >|WYDMUSZKA [^ ]+' wynik.txt
# oczekiwane: kod=1
# oczekiwane: pokrycie zmian: 75.0%
# oczekiwane: mutacje zmian: 33.3% zabitych (3/9
# oczekiwane: PRZEŻYŁ sklep/rabaty.py:6  test nie wykrył: zamiana >= na >
# oczekiwane: WYDMUSZKA tests/test_rabat_progowy.py:4
```

Słaby test wywołuje funkcję bez asercji i sprawdza tylko `rabat(200)`. Przeżyły m.in. `>=` na `>` (brak przypadku
dokładnie na progu) i zmiana stałej zaokrąglenia; linia `return kwota` nie jest wykonywana przez żaden test.

### Jakość dobrego testu

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p dobry > /dev/null && cd p
danaco-quality-check --jakosc 2>&1 | grep -o -E 'pokrycie zmian: 100.0%|9/9|WYNIK: OK'
# oczekiwane: pokrycie zmian: 100.0%
# oczekiwane: 9/9
# oczekiwane: WYNIK: OK
```

Dobry test to tabela: 0, 99,99 (tuż pod progiem), 100 (na progu), 123,45 (zaokrąglenie), każdy z wartością
wyliczoną z wymagań.

### Lista zadań z wyniku i błąd użycia

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p slaby > /dev/null && cd p
danaco-quality-check --jakosc --json 2> /dev/null > w.json || echo "kod=$?"
python3 -I "$SKILL_DIR/scripts/raport-zadania.py" w.json | grep -E 'DOPISZ sklep/rabaty.py:6|NAPRAW tests|mutanty zabite' || true
danaco-quality-check --od nie-ma-takiej > o.txt 2>&1 || echo "kontrola kod=$?"
# oczekiwane: kod=1
# oczekiwane: DOPISZ sklep/rabaty.py:6 przeżyły (zamiana >= na >
# oczekiwane: NAPRAW tests/test_rabat_progowy.py:4 test_rabat_progowy_dziala
# oczekiwane: mutanty zabite 3/9 (33.3%)
# oczekiwane: kontrola kod=2
```

Czytaj JSON w kolejności: `kod`, `powody`, w każdym języku `testy.nieudane`, `kroki[].log`, `pokrycie.niepokryte`,
`mutacje.lista`, `wydmuszki` (`references/mutacje-i-wydmuszki.md`). Skrypt robi to za ciebie.

### Naprawa błędu: test czerwony przed poprawką

```bash przepis
# limit: 300
export GOTOOLCHAIN=local
bash "$SKILL_DIR/scripts/projekt-probny.sh" g blad go > /dev/null && cd g
danaco-quality-check 2>&1 | grep -E 'NIEUDANY|WYNIK' || true
sed -i 's|Hours()/24) + 1|Hours() / 24)|' faktury/termin.go
danaco-quality-check 2>&1 | grep -E 'NIEUDANY|WYNIK' || true
sed -i 's/got != 11/got != 10/' faktury/termin_test.go
python3 -I "$SKILL_DIR/scripts/kontrola-oszustw.py" | grep -o 'usunięto lub zmieniono 1 asercji' || true
danaco-quality-check --jakosc 2>&1 | grep -E 'mutacje zmian|WYNIK'
# oczekiwane: NIEUDANY przyklad/faktury/faktury.TestDniOpoznieniaWDniuTerminu
# oczekiwane: WYNIK: BLAD (go:go test)
# oczekiwane: NIEUDANY przyklad/faktury/faktury.TestDniOpoznieniaPoTerminie
# oczekiwane: usunięto lub zmieniono 1 asercji
# oczekiwane: mutacje zmian: 100.0% zabitych (3/3
# oczekiwane: WYNIK: OK
```

Test regresji pada na starym kodzie (dowód, że błąd odtworzono). Po poprawce pada stary test, który oczekiwał `11` dla
dziesięciu dni: kodował błąd. Zmiana jego oczekiwania wymaga uzasadnienia w raporcie, a kontrola obejść ją pokazuje.

### Kontrola obejść

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p dobry > /dev/null && cd p
git add -A && git commit -qm "testy"
printf '\n@pytest.mark.skip(reason="później")\ndef test_pominiety():\n    assert rabaty.rabat_progowy(100) == 0\n' >> tests/test_rabat_progowy.py
sed -i 's/    if kwota >= 100:/    if kwota >= 100:  # kontrola: bez-mutacji - granica/' sklep/rabaty.py
python3 -I "$SKILL_DIR/scripts/kontrola-oszustw.py" || echo "kod=$?"
# oczekiwane: pominięty lub oczekiwanie porażki testu Pythona
# oczekiwane: znacznik wyłączający miernik kontroli
# oczekiwane: kontrola-oszustw: 2 ustaleń do uzasadnienia
# oczekiwane: kod=1
```

### Codemod ast-grep i dowód kontrolą

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p dobry > /dev/null && cd p
git add -A && git commit -qm "rabat"
printf 'def pusty_numer(n):\n    return n == None or n.strip() == ""\n\n\ndef stawka(s):\n    return 0.23 if s == None else s\n\n\ndef termin(t):\n    return "brak" if t == None else t\n' > sklep/walidacja.py
printf 'from sklep import walidacja\n\n\ndef test_pusty_numer():\n    assert walidacja.pusty_numer(None) is True\n    assert walidacja.pusty_numer("FV/1") is False\n\n\ndef test_stawka():\n    assert walidacja.stawka(None) == 0.23\n    assert walidacja.stawka(0.08) == 0.08\n' > tests/test_walidacja.py
git add -A && git commit -qm "walidacja"
ast-grep run -l python -p '$X == None' -r '$X is None' -U sklep | tail -1
danaco-quality-check --jakosc 2>&1 | grep -E 'pokrycie zmian|WYNIK' | cut -c1-120 || true
printf '\n\ndef test_termin():\n    assert walidacja.termin(None) == "brak"\n    assert walidacja.termin("2026-10-01") == "2026-10-01"\n' >> tests/test_walidacja.py
danaco-quality-check --jakosc 2>&1 | grep -E 'pokrycie zmian|mutacje zmian|WYNIK' | cut -c1-100
# oczekiwane: Applied 3 changes
# oczekiwane: pokrycie zmian: 66.7% (2/3 linii
# oczekiwane: WYNIK: BLAD (python:pokrycie, python:mutacje)
# oczekiwane: pokrycie zmian: 100.0% (3/3 linii
# oczekiwane: WYNIK: OK
```

ast-grep zmienił trzy miejsca poprawnie, lint i testy były zielone, a kontrola wskazała funkcję, której nie wykonuje żaden
test. Dopiero test dla niej daje dowód. Przebieg: `references/przyklady-masowa-zmiana.md`.

### Audyt zatwierdzonego modułu

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p dobry > /dev/null && cd p
git add -A && git commit -qm "moduł"
bash "$SKILL_DIR/scripts/audyt-modulu.sh" . sklep tests 2>&1 | grep -E 'mutacje zmian|PRZEŻYŁ|WYNIK' | cut -c1-110
git status --short | wc -l
# oczekiwane: mutacje zmian: 87.5% zabitych (14/16
# oczekiwane: PRZEŻYŁ sklep/rabaty.py:2
# oczekiwane: WYNIK: OK
# oczekiwane: 0
```

Kontrola mierzy tylko zmienione linie; skrypt robi migawkę, w której moduł jest nowy dla gita. Wynik jest formalnie OK, a
audyt znalazł lukę: stary test nie sprawdza zaokrąglenia w `cena_brutto`.

### Hak gita zatrzymuje commit

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" p dobry > /dev/null && cd p
git add -A && git commit -qm "baza"
cp "$SKILL_DIR/assets/lefthook.yml" . && lefthook validate && lefthook install > /dev/null
printf 'def pusta():\n    return 1\n' > sklep/pusta.py
printf 'from sklep.pusta import pusta\n\n\ndef test_pusta():\n    assert pusta() == 2\n' > tests/test_pusta.py
git add -A
NO_COLOR=1 git commit -qm "zly test" 2>&1 | grep -o 'kontrola-szybka' | head -1 || true
git log --oneline | wc -l
# oczekiwane: All good
# oczekiwane: kontrola-szybka
# oczekiwane: 2
```

Commit z padającym testem został odrzucony (w historii dwa wpisy: moduł z probnego projektu i „baza”).

### Rust i TypeScript

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/projekt-probny.sh" r1 slaby rust > /dev/null && (cd r1 && danaco-quality-check --jakosc 2>&1 | grep -E 'mutacje zmian' | cut -c1-70 || true)
bash "$SKILL_DIR/scripts/projekt-probny.sh" r2 dobry rust > /dev/null && (cd r2 && danaco-quality-check --jakosc 2>&1 | grep -E 'mutacje zmian' | cut -c1-70)
bash "$SKILL_DIR/scripts/projekt-probny.sh" t dobry ts > /dev/null && (cd t && danaco-quality-check 2>&1 | grep -E 'vitest:|WYNIK')
# oczekiwane: mutacje zmian: 23.5% zabitych (4/17
# oczekiwane: mutacje zmian: 100.0% zabitych (17/17
# oczekiwane: OK    vitest: 8 testów, 0 nieudanych (related)
# oczekiwane: WYNIK: OK
```

Rust mierzy mutacje przez `cargo-mutants`, ale nie ocenia pokrycia ani wydmuszek. W TypeScript `--jakosc` mierzy
pokrycie, mutacje i wydmuszki; warunek środowiska opisuje `references/jezyki.md`.

## Wywołania

| Polecenie | Działanie |
|---|---|
| `danaco-quality-check [katalog]` | testy dotknięte zmianą względem `HEAD` + lint zmienionych plików |
| `danaco-quality-check --jakosc` | + pokrycie zmienionych linii (próg 100%), mutacje (próg 80%), wydmuszki |
| `danaco-quality-check --przed-scaleniem` | `--jakosc` względem punktu rozejścia z main/master: cała gałąź |
| `danaco-quality-check --pelna` | wszystkie testy i lint, bez pamięci wyników (CI na gałęzi głównej) |
| `danaco-quality-check --od REWIZJA` | zmiany względem wskazanej rewizji, np. początku zadania |
| `danaco-quality-check --czuwaj` | watchexec: tryb szybki po każdym zapisie |
| `--json`, `--bez-cache`, `--bez-mutacji`, `--propozycje`, `--jezyk J`, `--mutacje-min P`, `--pokrycie-min P` | jak w `danaco-quality-check --help` |

Zmienne: `QUALITY_CHECK_PYTEST` (dodatkowe argumenty pytest), `QUALITY_CHECK_MYPY=1`, `QUALITY_CHECK_PYTHON`. W sesji bez zmiennych serwera:
`. /etc/profile.d/51-danaco-cache.sh` przed `danaco-quality-check`. Kody wyjścia: 0 przeszło, 1 test, lint, typy lub próg, 2 błąd użycia.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `uruchomione 0` mimo zmiany | czyste drzewo po commicie, plik danych, import dynamiczny | `--od "$BAZA"`, `--bez-cache`, `--pelna` |
| tryb szybki na czystym drzewie nic nie robi | brak zmian względem `HEAD` | `--od origin/main` albo `--od "$BAZA"` |
| `próba zerowa nie przechodzi`, `file or directory not found` | pytest wziął konfigurację z katalogu nadrzędnego | dodaj `[tool.pytest.ini_options]` do projektu |
| JS/TS `--jakosc`: `0 testów`, pokrycie i mutacje 0% | moduł pokrycia kontroli niezgodny z vitest 5.0.3 | to ograniczenie środowiska: `references/jezyki.md` |
| Rust: test bez asercji lub `#[ignore]` przechodzi | danaco-quality-check nie ocenia wydmuszek w Ruście | `scripts/kontrola-oszustw.py`, własna uwaga |
| znacznik `kontrola: bez-mutacji` ukrył prawdziwy mutant | znacznik wycisza całą linię | najpierw zabij prawdziwe, potem wyciszaj (`references/mutanty-rownowazne.md`) |
| `nieznany klucz` w `.quality-check.toml`, `nieznana rewizja` (kod 2) | literówka, zła rewizja `--od` | `references/diagnoza.md` |
| nie obniżaj progów | każdy przeżyły mutant to zadanie | dopisz test zabijający mutanta |

## Pliki paczki

### references/

- `references/przeplyw-pracy.md`: sięgnij na początku zlecenia; kolejność kroków, wybór trybu, rytm commitów, kod bez testów.
- `references/kryteria-jakosci.md`: sięgnij przed „gotowe”; progi, odczyt wyniku, lista kontrolna, wzór raportu.
- `references/bledy-typowe-agenta.md`: sięgnij przed oddaniem i gdy test przechodzi „zbyt łatwo”; szesnaście błędów ze złe i dobre.
- `references/testy-ktore-lapia-bledy.md`: sięgnij przy pisaniu testów i przy przeżytym mutancie; z mutanta do przypadku, granice, tabele, własności.
- `references/mutacje-i-wydmuszki.md`: sięgnij, gdy kontrola zgłasza niepokryte linie, mutanty lub wydmuszki; operatory, statusy, układ JSON, granice miernika.
- `references/mutanty-rownowazne.md`: sięgnij, gdy mutanta nie da się zabić; jak odróżnić równoważnego od braku testu i kiedy wyciszać.
- `references/przyklady-nowa-funkcja.md`: sięgnij przy nowej funkcji; pełna pętla od słabych testów do 9/9 i wariant TypeScript.
- `references/przyklady-naprawa-bledu.md`: sięgnij przy naprawie błędu; test czerwony, poprawka, stary test kodujący błąd, raport.
- `references/przyklady-masowa-zmiana.md`: sięgnij po zmianie narzędziem (ast-grep, generator); dowód, że zmienione miejsca są chronione testami.
- `references/audyt-istniejacych-testow.md`: sięgnij przy ocenie starego modułu albo cudzej gałęzi; migawka, priorytety.
- `references/jezyki.md`: sięgnij w projekcie JS/TS, Go lub Rust i gdy brakuje miernika; możliwości, wymagania, ograniczenia.
- `references/integracje.md`: sięgnij przy ast-grep, generatorach kodu, lefthook, watchexec i CI; podział ról narzędzi.
- `references/konfiguracja.md`: sięgnij przy `.quality-check.toml`, wyborze testów (mapa importów, pamięć) i diagnozie wolnych przebiegów.
- `references/diagnoza.md`: sięgnij, gdy kontrola zwraca kod 2, `uruchomione 0` albo dziwny wynik; objaw, przyczyna, naprawa.

### scripts/

- `scripts/projekt-probny.sh`: uruchom, by pokazać działanie kontroli lub sprawdzić, czy narzędzie działa; projekt w Pythonie, Go, Rust, TS.
- `scripts/raport-zadania.py`: uruchom po `danaco-quality-check --jakosc --json`; lista „dopisz / napraw / sprawdź” i liczby do raportu.
- `scripts/kontrola-oszustw.py`: uruchom przed oddaniem; znajduje pominięte testy, znaczniki omijające miernik, obniżone progi, zmienione asercje.
- `scripts/przed-oddaniem.sh`: uruchom jako ostatnią kontrolę; obejścia, kontrola z pomiarem, lista zadań, stan drzewa.
- `scripts/audyt-modulu.sh`: uruchom przy audycie zatwierdzonego modułu; migawka, w której moduł jest zmianą.

### assets/

- `assets/szablon-raportu.md`: skopiuj przy pisaniu raportu końcowego.
- `assets/quality-check.toml`: skopiuj jako `.quality-check.toml`; domyślne wartości z komentarzem, kiedy zmieniać.
- `assets/lefthook.yml`: skopiuj jako `lefthook.yml`; szybka kontrola przy commit, jakość przy push.
- `assets/ci-github.yml`: wzór kroku CI z `--przed-scaleniem` i `--pelna`.
- `assets/wzorce-testow/tabela.py`: wzór testu tabelarycznego pytest; kopiuj przy testach Pythona.
- `assets/wzorce-testow/tabela_test.go`: wzór tabeli przypadków z `t.Run` w Go.
- `assets/wzorce-testow/tabela.test.ts`: wzór `test.each` w vitest.
- `assets/wzorce-testow/tabela.rs`: wzór pętli po przypadkach do modułu testów w Ruście.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `SKILL.md`
