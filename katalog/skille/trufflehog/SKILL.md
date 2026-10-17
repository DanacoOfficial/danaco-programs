---
name: trufflehog
description: "Wyszukuje wycieki sekretów (klucze API, tokeny, webhooki, klucze prywatne, hasła w adresach baz) w historii git, katalogach, strumieniu i źródłach zdalnych; detektory nazwane według dostawców, z instrukcją rotacji, opcjonalną weryfikacją aktywności klucza u dostawcy (TruffleHog 3.97.9). Używaj przy audycie repozytorium przed publikacją lub przekazaniem klientowi, przy podejrzeniu wycieku, do przeszukania całej historii commitów oraz w haku i CI (--fail, kod 183). Zawsze z --no-verification i --no-update, chyba że świadomie sprawdzasz aktywność klucza. Szybka kontrola przed commitem bez sieci to gitleaks."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie trufflehog; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0090
  program: trufflehog
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "3.97.9"
---

# trufflehog — wycieki sekretów w repozytoriach i plikach

TruffleHog dzieli źródło (historię git, katalog, strumień) na fragmenty, dekoduje je (także base64,
obiekty `.git`, archiwa) i przepuszcza przez detektory rozpoznające konkretne typy sekretów: token
GitHuba, webhook Slacka, klucz prywatny PEM, adres PostgreSQL z hasłem, klucze AWS, Stripe i setki
innych. Każde trafienie ma typ detektora, instrukcję rotacji, miejsce (commit, plik, linia) i status
weryfikacji.

## 1. Weryfikacja — najważniejsza decyzja

Bez `--no-verification` trufflehog wysyła każdy znaleziony kandydat do API dostawcy, żeby sprawdzić,
czy działa. To ujawnia sekret zewnętrznej usłudze, zostawia ślad w jej logach i wymaga sieci.
Domyślnie na serwerze używaj zawsze `--no-verification --no-update`; weryfikację uruchamiaj tylko na
wyraźne polecenie, na konkretnym wyniku, gdy świadomie ustalasz, który klucz rotować najpilniej.

## 2. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| audyt repozytorium i całej historii git, nazwane detektory | `trufflehog` |
| szybki hak przed commitem, bez sieci, prosta konfiguracja | `gitleaks` |
| podatności zależności (CVE) | `pip-audit`, `govulncheck`, `osv-scanner` |
| błędy bezpieczeństwa w kodzie | `bandit`, `semgrep` |

## 3. Źródła i opcje

| Element | Działanie |
|---|---|
| `git URI` | repozytorium: `file://.`, `https://…` — cała historia wszystkich gałęzi |
| `filesystem ŚCIEŻKA` | pliki i katalogi (także `.git/objects`, archiwa, base64) |
| `stdin` | strumień wejściowy |
| `--no-verification` | bez kontaktu z dostawcami (domyślnie na serwerze) |
| `--no-update` | bez sprawdzania aktualizacji w sieci |
| `--fail` | kod wyjścia 183, gdy są wyniki |
| `--fail-on-scan-errors` | kod ≠ 0 także przy błędzie skanowania (zła ścieżka) |
| `-j, --json`, `--sarif`, `--github-actions` | formaty wyjścia |
| `-x PLIK` / `--exclude-globs` | wykluczenia ścieżek |
| `--include-detectors`, `--exclude-detectors` | ograniczenie detektorów |
| `--config PLIK` | własne detektory (regex) |
| `--since-commit REV`, `--branch` | zakres historii |

Kody wyjścia: 0 — koniec skanu (także gdy coś znaleziono, bez `--fail`); 183 — znaleziono wyniki
przy `--fail`.

## 4. Bezpieczeństwo wyników

Wynik tekstowy i `--json` zawierają surowy sekret (`Raw`). Raportów nie zapisuj do repozytorium ani
katalogów współdzielonych; trzymaj je w `$TMPDIR` z `umask 077` i usuwaj po obsłudze. Do przeglądu
używaj pól bez wartości: typ detektora, plik, linia, commit. Do systemów CI wysyłaj SARIF albo
adnotacje GitHub Actions — nie zawierają surowego sekretu — a nie `--json`.

## 5. Po znalezieniu sekretu

Usunięcie z bieżącej wersji pliku nie wystarcza — sekret zostaje w historii. Jedyna skuteczna naprawa
to rotacja (unieważnienie) klucza u dostawcy (link `Rotation_guide`), potem zastąpienie go odczytem
ze zmiennej środowiskowej, a dopiero na końcu ewentualne czyszczenie historii po uzgodnieniu z
zespołem.

## 6. Przepisy

Uruchamiaj w pustym katalogu.

### Przepis 1: wersja

```bash przepis
trufflehog --version 2>&1 | head -1
# oczekiwane: trufflehog 3.97.9
```

### Przepis 2: wykrycie sekretu w katalogu

```bash przepis
printf 'curl -X POST https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXXXXXX\n' > powiadom.sh
trufflehog filesystem . --no-verification --no-update --no-color > wynik.txt 2>/dev/null || true
grep -q 'SlackWebhook' wynik.txt && echo wykryto-webhook
# oczekiwane: wykryto-webhook
```

### Przepis 3: kontrola w CI — kod wyjścia 183 przy znaleziskach

```bash przepis
printf 'curl https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXXXXXX\n' > a.sh
if trufflehog filesystem . --no-verification --no-update --fail >/dev/null 2>&1; then echo kod=0; else echo "kod=$?"; fi
# oczekiwane: kod=183
```

### Przepis 4: czysty katalog — kod wyjścia 0

```bash przepis
echo "print('ok')" > czysty.py
trufflehog filesystem . --no-verification --no-update --fail >/dev/null 2>&1; echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 5: wynik JSON z nazwą detektora (bez wypisywania sekretu)

```bash przepis
printf 'url=https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXXXXXX\n' > k.env
umask 077
trufflehog filesystem . --no-verification --no-update --json 2>/dev/null > wynik.json
grep -q '"DetectorName":"SlackWebhook"' wynik.json && echo json-ma-detektor
# oczekiwane: json-ma-detektor
```

## 7. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sekret „usunięty”, a wciąż znajdowany | jest w historii git | rotacja klucza, nie samo usunięcie pliku |
| `--results=verified` zawsze puste | razem z `--no-verification` każdy wynik jest unverified | zostaw domyślny zestaw wyników |
| kod 0 mimo znalezisk | brak `--fail` | dodaj `--fail` (kod 183) |
| zła ścieżka skanuje się „pomyślnie” (kod 0) | brak kontroli błędów | `--fail-on-scan-errors`; sprawdzaj `chunks` > 0 |
| trafienia w `.git/objects/…` | `filesystem` na katalogu repozytorium | użyj `git file://.` albo wyklucz `^\.git/` |
| surowy sekret w raporcie CI | format `--json` | do CI wysyłaj SARIF lub `--github-actions` |

## 8. Weryfikacja wyniku

1. `trufflehog --version` wypisuje 3.97.9.
2. Dla znanego sekretu raport podaje typ detektora, miejsce i instrukcję rotacji; z `--fail` kod 183.
3. W automatyzacji licz obiekty JSON (pole `DetectorName`), nie wypisuj pola `Raw`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `trufflehog` · danaco-id-0090 · plik `SKILL.md`
