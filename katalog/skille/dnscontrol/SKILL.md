---
name: dnscontrol
description: "Prowadzi strefy DNS jako kod (DNSControl 5.2.0): plik dnsconfig.js w repozytorium, walidacja bez łączenia z dostawcą (check), podgląd różnic do akceptacji (preview), wypchnięcie zmian (push), import istniejącej strefy (get-zones), pomocnicy SPF, DMARC i CAA, dostawcy Cloudflare, OVH, BIND i kilkudziesięciu innych. Używaj zawsze, gdy trzeba przygotować, zmienić albo przejrzeć rekordy DNS domeny klienta, przenieść strefę do repozytorium lub między dostawcami, zaostrzyć DMARC, dodać CAA przed certyfikatem albo pokazać właścicielowi dokładną różnicę przed zmianą produkcyjnego DNS."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0267
  program: dnscontrol
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "5.2.0"
---

# dnscontrol

DNSControl kompiluje `dnsconfig.js` (JavaScript z funkcjami `D()`, `A()`, `MX()`, `TXT()`,
pomocnikami `SPF_BUILDER`, `DMARC_BUILDER`, `CAA_BUILDER`) do stanu docelowego strefy, porównuje
go ze stanem u dostawcy i wypisuje korekty. `creds.json` mówi, jak połączyć się z dostawcą.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `dnscontrol` → `/danaco-nexus/danaco-programs/bin/dnscontrol` |
| wersja | v5.2.0 |
| dostawca bez konta | `BIND` — strefa jako plik `zones/<domena>.zone` (próby, przegląd, migracje) |
| prawdziwi dostawcy | `CLOUDFLAREAPI`, `OVH` i inni — token od właściciela w zmiennej środowiskowej |
| kody wyjścia | `check` 1 przy błędach walidacji; `preview` 0 także przy korektach |

Cykl pracy: `check` (bez sieci) → `preview` (dokument do akceptacji) → `push` → `preview` = 0 korekt.
`push` u prawdziwego dostawcy zmienia produkcyjny DNS od razu — tylko po akceptacji `preview`.

Kiedy co innego: co widać w sieci teraz — `dig`; poprawność SPF, DKIM i DMARC w świecie —
`checkdmarc`; wdrożenie strony na Cloudflare — `wrangler`; serwowanie strony i certyfikaty na
serwerze Danaco — `caddy`; nazwy z polskimi znakami — `idna` (punycode).

## Przepisy

Przepisy używają `assets/dnsconfig.js` (domena `sklep-przyklad.pl`, adresy z puli dokumentacyjnej
203.0.113.0/24) i dostawcy BIND.

### Pierwsze wypchnięcie i stan ustalony

```bash przepis
cp "$SKILL_DIR/assets/dnsconfig.js" .
echo '{"none":{"TYPE":"NONE"},"bind":{"TYPE":"BIND","directory":"zones"}}' > creds.json
mkdir -p zones
dnscontrol check
dnscontrol push 2>&1 | tail -1
dnscontrol preview 2>&1 | tail -1
grep '^_dmarc' zones/sklep-przyklad.pl.zone
# oczekiwane: No errors.
# oczekiwane: Done. 12 corrections.
# oczekiwane: Done. 0 corrections.
# oczekiwane: "v=DMARC1; p=none; rua=mailto:dmarc@sklep-przyklad.pl"
```

Bez katalogu `zones/` pierwszy `preview` i `push` kończą się kodem 1 (`directory "zones" does not
exist`), choć `push` zapisuje plik — zakładaj go przed pierwszym przebiegiem.

### Zmiana z podglądem różnicy (DMARC none → quarantine)

```bash przepis
cp "$SKILL_DIR/assets/dnsconfig.js" .
echo '{"none":{"TYPE":"NONE"},"bind":{"TYPE":"BIND","directory":"zones"}}' > creds.json
mkdir -p zones && dnscontrol push > /dev/null 2>&1
sed -i 's/policy: "none"/policy: "quarantine"/' dnsconfig.js
dnscontrol preview --no-colors 2>&1 | grep -E 'MODIFY|corrections' | cut -c1-60
# oczekiwane: MODIFY _dmarc.sklep-przyklad.pl TXT
# oczekiwane: Done. 1 corrections.
```

Wynik `preview` przekaż właścicielowi jako dokument zmiany. `DMARC_BUILDER` z `percent` daje
ostrzeżenie o przestarzałym tagu `pct` — pomijaj ten parametr.

### Walidacja łapie błędy przed dostawcą

```bash przepis
cp "$SKILL_DIR/assets/dnsconfig.js" .
sed -i 's|  CNAME("www"|  CNAME("@", "inny.example.com."),\n  CNAME("www"|' dnsconfig.js
dnscontrol check > bledy.txt 2>&1 || echo "kod=$?"
grep -o 'cannot create CNAME record for bare domain' bledy.txt
grep -o 'cannot have CNAME and A record with same name' bledy.txt
# oczekiwane: kod=1
# oczekiwane: cannot create CNAME record for bare domain
# oczekiwane: cannot have CNAME and A record with same name
```

Apeks (`@`) nie może mieć CNAME — użyj A/AAAA albo `ALIAS` u dostawcy, który go obsługuje.

### Import istniejącej strefy i pułapka szkicu

```bash przepis
cp "$SKILL_DIR/assets/dnsconfig.js" .
echo '{"none":{"TYPE":"NONE"},"bind":{"TYPE":"BIND","directory":"zones"}}' > creds.json
mkdir -p zones && dnscontrol push > /dev/null 2>&1
dnscontrol get-zones --format=js --out=import.js bind sklep-przyklad.pl 2> /dev/null
grep -E 'no_ns|//SOA|//NAMESERVER' import.js | tr -d '\t' | cut -c1-20
# oczekiwane: {no_ns: "true"},
# oczekiwane: //SOA("@", "default
# oczekiwane: //NAMESERVER("ns1.sk
```

Szkic z `get-zones` ma `SOA` i `NAMESERVER` zakomentowane oraz `{no_ns: "true"}`. Wypchnięty bez
poprawek zmieniłby SOA na `default_not_set.` i skasował rekordy NS. Przed pierwszym `push`
odkomentuj oba, usuń `no_ns` i dopiero `preview` pokazujący wyłącznie zamierzone zmiany uznaj za
gotowy.

## Prawdziwy dostawca

```json
{"cloudflare": {"TYPE": "CLOUDFLAREAPI", "apitoken": "$CLOUDFLARE_API_TOKEN"}}
```

`dnsconfig.js` zmienia się tylko w `NewDnsProvider("cloudflare")`. Wartości `$ZMIENNA` w
`creds.json` są czytane ze środowiska, więc plik może być w repozytorium bez sekretów.
`dnscontrol check-creds cloudflare CLOUDFLAREAPI` sprawdza token bez zmian. Po `push`: `dig @<NS dostawcy>
rekord +short` (odpowiedź autorytatywna), potem resolwery publiczne po upływie TTL.

## Kryteria dobrej strefy

- Apeks ma A/AAAA, nigdy CNAME; cel MX ma rekord A/AAAA.
- Jeden rekord SPF na nazwę, najwyżej 10 zapytań DNS w rozwinięciu (`SPF_BUILDER` spłaszcza `include:`).
- DMARC `p=none` tylko na czas obserwacji raportów, docelowo `quarantine` albo `reject`.
- CAA wskazuje faktycznie używany urząd (Let's Encrypt dla Caddy) — inaczej certyfikat nie powstanie.
- TTL 300 s dobę przed planowaną zmianą, 3600 s i więcej w stanie stabilnym.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `preview` chce `default_not_set.` w SOA i usunięcia NS | szkic z `get-zones` | odkomentuj `SOA` i `NAMESERVER`, usuń `no_ns` |
| `cannot create CNAME record for bare domain` | CNAME na `@` | A/AAAA albo ALIAS |
| kod 1 przy pierwszym `push` mimo zapisu | brak `zones/` | `mkdir zones` |
| kody kolorów w dokumencie zmiany | kolorowanie wyjścia | `--no-colors` |
| token w repozytorium | wartość wpisana do `creds.json` | `$ZMIENNA` w `creds.json` |

## Pliki paczki

- `assets/dnsconfig.js` — sięgaj po niego jako wzorzec nowej strefy (A, CNAME, MX, SPF, DMARC, CAA)
  i do prób składni z dostawcą BIND.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dnscontrol` · danaco-id-0267 · plik `SKILL.md`
