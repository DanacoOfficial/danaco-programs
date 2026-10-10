---
name: bandit
description: "Wyszukuje błędy bezpieczeństwa w kodzie Pythona przez analizę drzewa składni: shell=True w subprocess, SQL sklejany z napisów, słaba kryptografia (MD5, DES), zahardkodowane hasła, niebezpieczny yaml.load, assert w kodzie produkcyjnym, bind na 0.0.0.0 (bandit 1.9.4). Filtruje po poziomie pewności i wadze, wynik tekst, JSON, CSV, SARIF, obsługuje linię bazową i adnotacje #nosec. Używaj przy audycie bezpieczeństwa kodu Pythona i przed wdrożeniem aplikacji FastAPI lub Django; głębszą analizę przepływu danych daje semgrep, a reguły stylu ruff."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie bandit; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0054
  program: bandit
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.9.4"
---

# bandit — statyczna analiza bezpieczeństwa kodu Pythona

`bandit` czyta drzewo składni (AST) modułów Pythona i dopasowuje wzorce typowych błędów
bezpieczeństwa. Działa offline, szybko, bez uruchamiania kodu. Każde trafienie ma identyfikator
(`Bxxx`), wagę (Severity) i pewność (Confidence), co pozwala sterować progiem zgłoszeń.

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| typowe błędy bezpieczeństwa w kodzie Pythona | `bandit` |
| głęboka analiza przepływu danych i reguły własne | `semgrep`, `codeql` |
| podatności zależności (CVE) | `pip-audit` |
| styl, nieużywane importy, podstawy `S...` w linterze | `ruff --select S` (szybciej w CI) |
| sekrety w całym repozytorium i historii | `trufflehog` |

`ruff` ma część reguł bandita (rodzina `S`) i jest szybszy w potokach, ale `bandit` ma pełny zestaw
reguł i tryb linii bazowej.

## 2. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-r KATALOG` | przejdź katalog rekurencyjnie |
| `-ll` | zgłaszaj tylko wagę medium i wyższą (powtórz `-l` zmienia próg) |
| `-ii` | tylko pewność medium i wyższą |
| `-f text\|json\|csv\|sarif\|xml` | format wyniku |
| `-o PLIK` | zapis wyniku do pliku |
| `-s B602,B105` / `-t ...` | pomiń lub ogranicz do wskazanych testów |
| `-x KATALOG` | wyklucz ścieżki (np. `-x tests`) |
| `-b bazowa.json` | porównaj z linią bazową, pokaż tylko nowe trafienia |
| `-c bandit.yaml` | plik konfiguracyjny |

Kod wyjścia: 0 — brak trafień w ramach progu; 1 — są trafienia.

## 3. Progi i fałszywe alarmy

Testy często generują pozorne trafienia (`assert`, `shell=True` w narzędziach pomocniczych).
Wyklucz katalog testów (`-x tests`), podnieś próg wagi (`-ll`) albo oznacz pojedynczą linię
komentarzem `# nosec B602` z uzasadnieniem. `bandit` nie śledzi przepływu danych między funkcjami —
do tego służy `semgrep`. „Brak trafień” znaczy tylko „brak znanych wzorców”, nie „kod bezpieczny”.

## 4. Przepisy

Uruchamiaj w pustym katalogu.

### Przepis 1: wersja

```bash przepis
bandit --version 2>&1 | head -1
# oczekiwane: bandit 1.9.4
```

### Przepis 2: wykrycie shell=True

```bash przepis
cat > zly.py <<'EOF'
import subprocess


def uruchom(polecenie):
    subprocess.call(polecenie, shell=True)
EOF
bandit zly.py > wynik.txt 2>&1 || true
grep -q 'B602' wynik.txt && echo wykryto-shell-true
# oczekiwane: wykryto-shell-true
```

### Przepis 3: wynik JSON z identyfikatorami testów

```bash przepis
cat > zly.py <<'EOF'
import subprocess


def uruchom(p):
    subprocess.call(p, shell=True)
EOF
bandit -f json -o wynik.json zly.py 2>/dev/null || true
grep -q '"test_id": "B602"' wynik.json && echo json-ma-b602
# oczekiwane: json-ma-b602
```

### Przepis 4: czysty plik nie daje trafień

```bash przepis
cat > czysty.py <<'EOF'
def suma(ceny):
    return sum(c for c in ceny if c > 0)
EOF
bandit czysty.py 2>&1 | grep -E 'No issues identified'
# oczekiwane: No issues identified
```

### Przepis 5: słaba kryptografia (MD5)

```bash przepis
cat > hasz.py <<'EOF'
import hashlib


def skrot(dane):
    return hashlib.md5(dane).hexdigest()
EOF
bandit hasz.py > wynik.txt 2>&1 || true
grep -q 'B324' wynik.txt && echo wykryto-slaby-hasz
# oczekiwane: wykryto-slaby-hasz
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dużo trafień w testach | `assert`, `shell=True` w narzędziach testowych | `-x tests` albo `-ll` |
| kod wyjścia 1 w CI mimo akceptacji | każde trafienie daje kod 1 | linia bazowa `-b` albo `# nosec` z uzasadnieniem |
| nie wykrył wstrzyknięcia przez kilka funkcji | brak analizy przepływu danych | `semgrep` |
| B404 (import subprocess) uznane za szum | reguła niskiej wagi | `-ll` pomija wagę low |

## 6. Weryfikacja wyniku

1. `bandit --version` wypisuje 1.9.4.
2. Dla znanego błędu raport zawiera identyfikator `Bxxx`, wagę i pewność; kod wyjścia 1.
3. W automatyzacji czytaj `-f json` (pole `results[].test_id`), nie tekst konsoli.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bandit` · danaco-id-0054 · plik `SKILL.md`
