---
name: ksef
description: "Obsługuje Krajowy System e-Faktur KSeF 2.0 z wiersza poleceń (ksef-client 0.17.1): profile środowisk TEST, DEMO i PROD, logowanie tokenem albo podpisem XAdES, wysyłka faktur FA(3) online i wsadowo z czekaniem na status i UPO, lista i pobieranie faktur, sesje wznawialne, eksport, status awarii w Latarni, wynik JSON. Używaj zawsze, gdy zadanie brzmi: wyślij fakturę do KSeF i pobierz UPO, pobierz faktury zakupowe firmy z KSeF, sprawdź, czy KSeF ma awarię, skonfiguruj integrację fakturowania klienta z KSeF, przećwicz cykl logowanie, wysyłka, UPO na środowisku testowym."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga dostępu do api-test.ksef.mf.gov.pl (TEST) albo środowiska klienta; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0102
  program: ksef
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "ksef-cli 0.17.1"
---

# ksef — klient KSeF 2.0

`ksef` (ksef-cli 0.17.1 z pakietu `ksef-client`, środowisko `dokumenty/api-pl/srodowisko`) prowadzi pełny cykl:
profil środowiska, uwierzytelnienie, wysyłka faktury, status i UPO, odczyt faktur. Przygotowanie i kontrolę XML
przed wysyłką robi osobny program `ksef-narzedzia` (walidacja XSD i skrypt kontroli merytorycznej w jego skillu).

**KSeF sprawdza tylko schemat.** Faktura z błędną kwotą zostaje przyjęta i dostaje numer KSeF (sprawdzone
02.10.2026 na TEST), a przyjętej faktury nie da się usunąć — tylko skorygować. Przed `ksef send` zawsze
kontrola merytoryczna i `ksef-narzedzia waliduj`.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| wysyłka faktury, status, UPO | `ksef send online` |
| lista i pobieranie faktur sprzedaży i zakupu | `ksef invoice list`, `ksef invoice download` |
| awaria KSeF | `ksef lighthouse status` |
| walidacja XML wobec XSD, kontrola sum, token TEST | `ksef-narzedzia` |
| status VAT nabywcy, kurs do faktury w walucie | `biala-lista-vat`, `nbp-kursy do-faktury` |
| własny kod integracji | `python-api-pl` (biblioteki `ksef_client`, `ksef2`) |

## Przygotowanie sesji

`~` jest zamknięte do zapisu, a profil i sesja trafiają do `$HOME/.config/ksef-cli`. Keyringu brak, więc bez
`KSEF_CLI_TOKEN_STORE_KEY` sesja nie przetrwa do następnego wywołania (`has_tokens: False`).

```bash
export HOME=$TMPDIR/ksef-dom KSEF_CLI_TOKEN_STORE_KEY='fraza-lokalna-zadania'
mkdir -p "$HOME"
```

## Cykl od faktury do UPO

```bash
ksef-narzedzia test-token --nip 5261040828 --opis "integracja-proba" --zapisz "$TMPDIR/tok.txt"
ksef init --name t --env TEST --context-type nip --context-value 5261040828 --non-interactive --set-active
KSEF_TOKEN=$(cat "$TMPDIR/tok.txt") ksef auth login-token
ksef send online --invoice faktura.xml --wait-status --wait-upo --save-upo upo.xml
```

Sprawdzone 02.10.2026: wysyłka ze statusem i UPO 3,1 s → `status_code: 200`, numer KSeF, `upo.xml` 5460 B.
10.10.2026: token 4 s, logowanie, `health check` PASS, lista faktur.

- Token klienta (PROD) tylko w zmiennej `KSEF_TOKEN`, nigdy jako `--ksef-token` w argumencie (widoczny w `ps`).
- NIP `Podmiot1` faktury musi być NIP kontekstu logowania, inaczej brak uprawnień.
- Numer KSeF zapisuj przy fakturze w systemie sprzedaży — jest potrzebny do korekty.

## Przepisy

Każdy przepis ustawia `HOME` na katalog przepisu, więc nie zostawia profili w koncie.

### Wersja

```bash przepis
export HOME=$PWD
ksef --version
# oczekiwane: ksef-cli 0.17.1
```

### Status Latarni w JSON

```bash przepis
export HOME=$PWD
ksef --json lighthouse status | jq -r '"ok=\(.ok) status=\(.data.status != null)"'
# oczekiwane: ok=true status=true
```

### Profil środowiska TEST

```bash przepis
export HOME=$PWD KSEF_CLI_TOKEN_STORE_KEY=fraza-przepisu
ksef init --name t --env TEST --context-type nip --context-value 5261040828 --non-interactive --set-active > /dev/null
ksef --json profile list | jq -r '.data.profiles[0] | "\(.name) \(.env) \(.base_url)"'
# oczekiwane: t TEST https://api-test.ksef.mf.gov.pl
```

### Polecenie bez logowania: AUTH_ERROR i kod 3

```bash przepis
export HOME=$PWD KSEF_CLI_TOKEN_STORE_KEY=fraza-przepisu
ksef init --name t --env TEST --context-type nip --context-value 5261040828 --non-interactive --set-active > /dev/null
ksef --json invoice list --from 2026-10-01 --to 2026-10-10 > wynik.json || echo "kod=$?"
jq -r '.errors[0].code' wynik.json
# oczekiwane: kod=3
# oczekiwane: AUTH_ERROR
```

### Pełny cykl na TEST: token, logowanie, diagnostyka, lista

```bash przepis
# limit: 300
export HOME=$PWD KSEF_CLI_TOKEN_STORE_KEY=fraza-przepisu
ksef-narzedzia test-token --nip 5261040828 --opis "przepis-skilla-ksef" --zapisz "$PWD/tok.txt" > /dev/null
ksef init --name t --env TEST --context-type nip --context-value 5261040828 --non-interactive --set-active > /dev/null
KSEF_TOKEN=$(cat tok.txt) ksef auth login-token | grep -o 'saved: True'
ksef --json health check | jq -r .data.overall
ksef --json invoice list --from 2026-10-01 --to 2026-10-10 --page-size 10 | jq -r '"ok=\(.ok) has_more_typ=\(.data.has_more | type)"'
# oczekiwane: saved: True
# oczekiwane: PASS
# oczekiwane: ok=true has_more_typ=boolean
```

### Zakres dat powyżej 100 dni

```bash przepis
# limit: 300
export HOME=$PWD KSEF_CLI_TOKEN_STORE_KEY=fraza-przepisu
ksef-narzedzia test-token --nip 5261040828 --opis "przepis-skilla-ksef" --zapisz "$PWD/tok.txt" > /dev/null
ksef init --name t --env TEST --context-type nip --context-value 5261040828 --non-interactive --set-active > /dev/null
KSEF_TOKEN=$(cat tok.txt) ksef auth login-token > /dev/null
ksef invoice list --from 2026-01-01 --to 2026-10-10 2>&1 || echo "kod=$?"
# oczekiwane: Date range exceeds KSeF limit
# oczekiwane: kod=2
```

### Wysyłka faktury z UPO

```bash przepis-bez-uruchomienia
# powód: tworzy fakturę z numerem KSeF we współdzielonym środowisku TEST przy każdym uruchomieniu
ksef send online --invoice faktura.xml --wait-status --wait-upo --save-upo upo.xml
```

### Pobranie faktury i logowanie podpisem

```bash przepis-bez-uruchomienia
# powód: wymaga numeru KSeF faktury dostępnej w kontekście; logowanie XAdES wymaga certyfikatu klienta
ksef invoice download --ksef-number NUMER_KSEF --out faktura.xml --overwrite
ksef auth login-xades --help
```

## Pułapki

1. **Bez `KSEF_CLI_TOKEN_STORE_KEY`** sesja nie jest zapisywana; każde polecenie po logowaniu kończy się
   `AUTH_ERROR` (kod 3).
2. **`HOME`** przestaw na katalog zadania — `~` jest zamknięte do zapisu.
3. **Zakres `invoice list`** najwyżej 100 dni (`VALIDATION_ERROR`, kod 2); dziel okres na części.
   Kontrola uprawnień (`AUTH_ERROR`, kod 3) jest wcześniej niż kontrola zakresu.
4. **`--page-size`** przyjmuje 10–250.
5. **PROD wysyła prawdziwe faktury** — ćwicz na `--env TEST`; TEST jest publiczny, z cudzymi fakturami próbnymi.
6. **Latarnia** pokazuje też stare komunikaty bez `end`; oceniaj daty `start` i `published`.
7. **`--json`** stoi przed podpoleceniem (`ksef --json invoice list`); wynik ma pola `ok`, `command`, `profile`,
   `data`, `errors`, `meta`.
8. **`send batch`, `session`, `iz`, `export`** są dostępne, ale nie sprawdzone w tej paczce; zacznij od
   `--help` i limitów (`ksef-narzedzia test-logowanie`).

## Wynik jest dobry, gdy

Kontrola merytoryczna i XSD dały OK, `status_code` 200, UPO zapisane na dysku, numer KSeF zapisany przy fakturze,
a środowisko (TEST albo PROD) podane w raporcie.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/obowiazek-i-tryby-awaryjne.md](references/obowiazek-i-tryby-awaryjne.md) | gdy ustalasz terminy obowiązku klienta, skutki prawne wysyłki, korektę albo postępowanie przy awarii KSeF |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ksef` · danaco-id-0102 · plik `SKILL.md`
