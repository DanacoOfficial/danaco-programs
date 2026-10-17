---
name: pip-audit
description: "Wyszukuje znane podatności (CVE, PYSEC, GHSA z bazy OSV i PyPI) w zależnościach Pythona: pliki requirements, pyproject oraz zainstalowane środowisko (pip-audit 2.10.1, zespół PyPA). Podaje identyfikator podatności i wersję z poprawką, potrafi naprawiać (--fix) i daje wynik tekst, JSON, CycloneDX, Markdown. Używaj, gdy pada: audyt zależności Pythona przed wdrożeniem, kontrola w CI blokująca podatne pakiety, czy nasze biblioteki Pythona mają luki. Zależności w innych językach skanują osv-scanner i trivy, a błędy w samym kodzie bandit."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie pip-audit; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0083
  program: pip-audit
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "2.10.1"
---

# pip-audit — podatności zależności Pythona

`pip-audit` sprawdza pakiety Pythona w bazie podatności OSV i PyPI. Działa na pliku `requirements`,
na projekcie (`pyproject.toml`) albo na zainstalowanym środowisku i zgłasza każdą zależność ze znaną
podatnością wraz z identyfikatorem i wersją, która ją naprawia. Wymaga sieci (zapytania do PyPI/OSV).

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| podatności zależności Pythona | `pip-audit` |
| zależności innych języków (npm, cargo, go) | `osv-scanner`, `trivy` |
| podatności modułów Go z analizą wywołań | `govulncheck` |
| błędy bezpieczeństwa w samym kodzie Pythona | `bandit` |

## 2. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-r PLIK` | audyt pliku requirements |
| `--no-deps` | audytuj tylko pakiety wymienione wprost, bez rozwiązywania zależności |
| `-f json\|cyclonedx-json\|markdown\|columns` | format wyniku |
| `--fix` | podnieś podatne pakiety do wersji z poprawką |
| `-s osv\|pypi` | źródło bazy podatności |
| `--require-hashes` | wymagaj haszy w pliku requirements |
| `--cache-dir KATALOG` | katalog pamięci podręcznej |

Kod wyjścia: 0 — brak znanych podatności; 1 — znaleziono podatności.

## 3. Praca na serwerze

- Wymaga sieci do zapytań OSV/PyPI; bez niej nie zadziała.
- Audyt zainstalowanego środowiska uruchamiaj z jego interpretera (`python -m pip_audit`), a nie z
  globalnego, bo inaczej sprawdzisz inny zestaw pakietów.
- Pamięć podręczną kieruj do katalogu zapisywalnego (`--cache-dir "$TMPDIR/pip-audit"`), gdy katalog
  domowy jest zamknięty.
- `--fix` zmienia pliki i wersje — uruchamiaj świadomie, potem testy.

## 4. Przepisy

Uruchamiaj w pustym katalogu. Przepisy odpytują bazę OSV przez sieć, dlatego mają limit czasu.

### Przepis 1: wersja

```bash przepis
pip-audit --version 2>&1 | head -1
# oczekiwane: pip-audit 2.10.1
# limit: 120
```

### Przepis 2: podatna zależność w pliku requirements

```bash przepis
printf 'jinja2==2.11.2\n' > requirements.txt
pip-audit -r requirements.txt --no-deps --cache-dir "$PWD/cache" > wynik.txt 2>&1 || true
grep -qiE 'PYSEC|GHSA|CVE' wynik.txt && echo wykryto-podatnosc
# oczekiwane: wykryto-podatnosc
# limit: 300
```

### Przepis 3: pakiet bez znanych podatności

```bash przepis
printf 'six==1.16.0\n' > requirements.txt
pip-audit -r requirements.txt --no-deps --cache-dir "$PWD/cache" > wynik.txt 2>&1 || true
grep -qi 'No known vulnerabilities found' wynik.txt && echo brak-podatnosci
# oczekiwane: brak-podatnosci
# limit: 300
```

### Przepis 4: wynik JSON z identyfikatorami

```bash przepis
printf 'jinja2==2.11.2\n' > requirements.txt
pip-audit -r requirements.txt --no-deps -f json --cache-dir "$PWD/cache" > wynik.json 2>&1 || true
grep -qiE '"id": *"(PYSEC|GHSA|CVE)' wynik.json && echo json-ma-podatnosc
# oczekiwane: json-ma-podatnosc
# limit: 300
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| narzędzie nie działa lub wisi | brak dostępu do sieci (OSV/PyPI) | sprawdź sieć |
| audyt pokazuje inny zestaw pakietów | uruchomiony z innego interpretera | `python -m pip_audit` z właściwego środowiska |
| kod wyjścia 1 w CI mimo akceptacji | każda podatność daje kod 1 | świadomie podnieś wersje (`--fix`) albo udokumentuj wyjątek |
| wolny przebieg | rozwiązywanie wszystkich zależności | `--no-deps` dla samych pinowanych pakietów |

## 6. Weryfikacja wyniku

1. `pip-audit --version` wypisuje 2.10.1.
2. Dla podatnego pakietu raport podaje identyfikator (PYSEC/GHSA/CVE) i wersję z poprawką; kod 1.
3. W automatyzacji czytaj `-f json`, nie tekst konsoli.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pip-audit` · danaco-id-0083 · plik `SKILL.md`
