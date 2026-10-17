---
name: gitleaks
description: "Wykrywa sekrety (klucze API, tokeny, webhooki, klucze prywatne, hasła) w plikach, w całej historii git i na stdin regułami i entropią, w pełni offline (Gitleaks 8.30.1); raport JSON, CSV, JUnit, SARIF, baseline, własne reguły TOML. Używaj zawsze przed commitem, przed publikacją repozytorium lub przekazaniem kodu klientowi, w haku pre-commit i w kontroli CI, a także gdy pada pytanie, czy w repozytorium albo jego historii nie wyciekło hasło, token lub klucz. Audyt z weryfikacją aktywności klucza u dostawcy to trufflehog, podatności zależności to osv-scanner i trivy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie gitleaks; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0062
  program: gitleaks
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "8.30.1"
---

# gitleaks — sekrety w plikach i historii git

Gitleaks przepuszcza tekst przez ponad 150 nazwanych reguł (AWS, GitHub, Slack, Stripe, klucze
prywatne PEM i OpenSSH) oraz reguły ogólne z progiem entropii. Działa bez sieci, w milisekundach
na małym repozytorium. Jest obowiązkową kontrolą jakości dla dziedzin `kod` i `web`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gitleaks` → `/danaco-nexus/danaco-programs/bin/gitleaks` (pojedyncza binarka Go) |
| wersja | 8.30.1, reguły wbudowane, nic nie pobiera |
| kody wyjścia | 0 — brak trafień; 1 — są trafienia (zmiana: `--exit-code N`); inne — błąd |

Kiedy co innego: sprawdzenie, czy znaleziony klucz jest aktywny, detektory dostawców z instrukcją
rotacji — `trufflehog`; podatności zależności — `osv-scanner`, `trivy`, `pip-audit`; błędy
bezpieczeństwa w kodzie — `semgrep`, `opengrep`, `bandit`.

## Tryby

| Podkomenda | Co skanuje |
|---|---|
| `gitleaks dir ŚCIEŻKA` (aliasy `file`, `directory`) | pliki na dysku teraz; nie widzi historii ani katalogu `.git` |
| `gitleaks git ŚCIEŻKA` | każdy commit historii (`--log-opts` zawęża zakres); `--staged` — zmiany dodane do indeksu, `--pre-commit` — niezacommitowane |
| `gitleaks stdin` | strumień, np. diff albo `strings binarka` |

Stare `detect` i `protect` są ukryte i przestarzałe — w nowych skryptach pisz `git` albo `dir`.

Najważniejsze opcje: `--redact` (sekret jako `REDACTED` w konsoli i w raporcie), `-f json|csv|junit|sarif`
z `-r PLIK` (`-r -` = stdout), `-c PLIK.toml` (własna konfiguracja), `-b raport.json` (baseline),
`--enable-rule ID`, `--exit-code 0`, `--ignore-gitleaks-allow`, `--max-target-megabytes N`,
`--max-archive-depth N` (domyślnie archiwa nie są otwierane), `--no-banner`.

## Przepisy

### Sekret w historii, którego nie widać w plikach

```bash przepis
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
git init -q r && cd r
echo 'slack = "https://hooks.slack.com/services/T0ABCDEFG/B0ABCDEFG/Zx9Qw3Er5Ty7Ui9Op1As3Df5"' > conf.py
git add . && git commit -qm dodanie && git rm -q conf.py && git commit -qm usuniecie
gitleaks dir . --no-banner --redact 2>&1 | tail -1
gitleaks git . --no-banner --redact -f json -r wynik.json 2>/dev/null || echo "kod=$?"
jq -r '.[] | "\(.RuleID) \(.File)"' wynik.json
# oczekiwane: no leaks found
# oczekiwane: slack-webhook-url conf.py
# oczekiwane: kod=1
```

Sekret usunięty w kolejnym commicie nadal jest wyciekiem: `dir` go nie widzi, `git` tak. Przed
publikacją repozytorium zawsze skanuj historię.

### Klucz prywatny i raport bez wartości sekretu

```bash przepis
{ echo '-----BEGIN OPENSSH PRIVATE KEY-----'; head -c 400 /dev/urandom | base64 -w 70; echo '-----END OPENSSH PRIVATE KEY-----'; } > id_ed25519
gitleaks dir . --no-banner --redact -f json -r - --exit-code 0 2>/dev/null | jq -r '.[] | "\(.RuleID) \(.Secret) \(.Fingerprint)"'
# oczekiwane: private-key REDACTED id_ed25519:private-key:1
```

Bez `--redact` pole `Secret` i `Match` w JSON, CSV i SARIF zawiera surowy sekret. Raport bez
redakcji trzymaj poza skanowanym katalogiem (`$TMPDIR`, `umask 077`) — zapisany w katalogu
projektu sam staje się trafieniem w kolejnym skanie.

### Własna reguła obok wbudowanych i wyłączenie ścieżek

```bash przepis
cat > reguly.toml <<'EOF'
title = "reguly firmowe"
[extend]
useDefault = true
[[rules]]
id = "firma-klucz-wewnetrzny"
description = "Klucz wewnętrzny z prefiksem FIRMA_KLUCZ_"
regex = '''FIRMA_KLUCZ_[A-Za-z0-9]{16,}'''
[[rules.allowlists]]
paths = ['''(^|/)testdata/''']
EOF
mkdir -p src testdata
echo 'k = "FIRMA_KLUCZ_abcdef1234567890XY"' > src/a.py
cp src/a.py testdata/
echo 'w = "https://hooks.slack.com/services/T0ABCDEFG/B0ABCDEFG/Zx9Qw3Er5Ty7Ui9Op1As3Df5"' > src/b.py
gitleaks dir . --no-banner -c reguly.toml -f json -r - --exit-code 0 2>/dev/null | jq -r '.[] | "\(.RuleID) \(.File)"' | sort
# oczekiwane: firma-klucz-wewnetrzny src/a.py
# oczekiwane: slack-webhook-url src/b.py
```

Bez sekcji `[extend] useDefault = true` plik `-c` zastępuje cały wbudowany zestaw reguł i kontrola
traci pokrycie dostawców. Plik `.gitleaks.toml` w skanowanym katalogu jest wczytywany sam. Regex to
składnia RE2 (Go): bez lookahead i lookbehind. `[[allowlists]]` na najwyższym poziomie działa dla
wszystkich reguł.

### Świadome wyjątki: komentarz, baseline

```bash przepis
echo 'T = "https://hooks.slack.com/services/T0ABCDEFG/B0ABCDEFG/Zx9Qw3Er5Ty7Ui9Op1As3Df5"  # gitleaks:allow' > fixture.py
gitleaks dir fixture.py --no-banner 2>&1 | tail -1
gitleaks dir fixture.py --no-banner --ignore-gitleaks-allow >/dev/null 2>&1 || echo "audyt=$?"
echo 'U = "https://hooks.slack.com/services/T0ABCDEFG/B0ABCDEFG/Qa1Ws2Ed3Rf4Tg5Yh6Uj7Ik8"' > stary.py
gitleaks dir stary.py --no-banner -f json -r "$TMPDIR/baseline-$$.json" --exit-code 0 2>/dev/null
gitleaks dir stary.py --no-banner -b "$TMPDIR/baseline-$$.json" 2>&1 | tail -1
rm -f "$TMPDIR/baseline-$$.json"
# oczekiwane: no leaks found
# oczekiwane: audyt=1
```

`gitleaks:allow` i `.gitleaksignore` (lista `Fingerprint`) wyciszają fałszywe trafienia, np. dane
testowe. W audycie cudzego kodu dodaj `--ignore-gitleaks-allow`, bo komentarz mógł dopisać autor
wycieku. Baseline wprowadza kontrolę w starym repozytorium: znane trafienia są pomijane, kontrola
pilnuje tylko nowych.

### Hak przed commitem

```bash przepis
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
git init -q r && cd r
echo 'x = "https://hooks.slack.com/services/T0ABCDEFG/B0ABCDEFG/Zx9Qw3Er5Ty7Ui9Op1As3Df5"' > a.py
git add a.py
gitleaks git . --staged --no-banner --redact >/dev/null 2>&1 || echo "staged=$?"
# oczekiwane: staged=1
```

W `.git/hooks/pre-commit` (albo w `lefthook.yml`) wpisz `gitleaks git . --staged --redact`: sekret
zatrzymany przed commitem nie trafia do historii, więc nie trzeba jej przepisywać.

## Kontrola w CI i pełny audyt

- CI: `gitleaks git . --no-banner --redact -f sarif -r gitleaks.sarif` — kod 1 przy trafieniu
  zatrzymuje potok, SARIF trafia do code scanning.
- Duża historia: `--log-opts="--since=2025-01-01"` albo `--log-opts="HEAD~500..HEAD"` w kontroli,
  pełny skan rzadziej.
- Archiwa (`.zip`, `.tar.gz`) w repozytorium: dodaj `--max-archive-depth 2`.
- Pliki binarne są pomijane; tekst zaszyty w binarce: `strings plik | gitleaks stdin --no-banner`.

## Po znalezieniu sekretu

1. Unieważnij (zrotuj) klucz u dostawcy — tylko to zamyka wyciek, bo kopie repozytorium już istnieją.
2. Zastąp sekret odczytem ze zmiennej środowiskowej albo menedżera sekretów (`sops`).
3. Czyszczenie historii (`git-filter-repo`) dopiero po uzgodnieniu z zespołem, potem ponownie
   `gitleaks git .`, żeby potwierdzić brak trafień w każdym commicie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `no leaks found`, a sekret był w repozytorium | użyto `dir`, sekret jest tylko w historii | `gitleaks git .` |
| po dodaniu `-c` zniknęły trafienia AWS, GitHub | plik zastąpił reguły wbudowane | `[extend] useDefault = true` |
| przykładowy klucz z dokumentacji nie trafia | reguły wymagają realnego formatu i entropii | brak trafień to nie dowód braku sekretów; przejrzyj `.env*` i konfiguracje |
| raport sam staje się trafieniem | raport bez `--redact` zapisany w skanowanym katalogu | raport do `$TMPDIR` albo `--redact` |
| potok skryptu przerywa się przy trafieniu | kod 1 | `--exit-code 0`, gdy chcesz tylko raport |
| reguła z PCRE nie działa | lookahead w RE2 | przepisz regex bez lookaround |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gitleaks` · danaco-id-0062 · plik `SKILL.md`
