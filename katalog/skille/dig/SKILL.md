---
name: dig
description: "Zapytania DNS (BIND 9.20): rekordy A, AAAA, MX, TXT (SPF, DKIM, DMARC), CNAME, NS, CAA, SOA i odwrotne PTR, do wybranego resolvera (@1.1.1.1) albo serwera autorytatywnego, z TTL i czasem odpowiedzi, +short do skryptów, +trace od serwerów głównych. Używaj zawsze, gdy domena nie działa, poczta nie dochodzi, trzeba sprawdzić SPF, DKIM albo DMARC, ustalić, czy zmiana DNS już się rozeszła, kto obsługuje strefę albo czy certyfikat może wystawić dany urząd (CAA). Trasę sieciową bada mtr, a zmiany w strefie wprowadza dnscontrol."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, resolver systemowy 127.0.0.53; w piaskownicy run_program DNS nie przechodzi przez pośrednika (DNS-over-HTTPS przez curl); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0265
  program: dig
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "BIND 9.20.24"
---

# dig — zapytania DNS

## Zasady

1. Bez `@serwer` pyta resolver systemowy (`127.0.0.53`, systemd-resolved) z pamięcią podręczną.
   Przy sprawdzaniu, czy zmiana się rozeszła, pytaj kilku resolverów (`@1.1.1.1`, `@8.8.8.8`)
   i serwera autorytatywnego z `+norecurse`.
2. Liczba w drugiej kolumnie odpowiedzi to pozostały TTL w sekundach: tyle jeszcze resolver może
   podawać starą wartość.
3. W skryptach ustaw limity: `+time=3 +tries=2`, inaczej przy braku odpowiedzi czeka kilkanaście
   sekund.
4. Rekord DKIM leży pod `selektor._domainkey.domena`; bez znajomości selektora nie da się go znaleźć.
5. Pusta odpowiedź `+short` może oznaczać brak rekordu (NOERROR) albo brak domeny (NXDOMAIN).
   Rozstrzyga pole `status` w pełnej odpowiedzi.

## Składnia

```bash
dig [@serwer] nazwa [typ] [+opcje]
dig -x adres_IP                    # rekord odwrotny PTR
```

| Opcja | Znaczenie |
|---|---|
| `+short` | same wartości |
| `+noall +answer` | sekcja odpowiedzi z TTL |
| `+stats` | czas odpowiedzi i serwer |
| `+trace` | ścieżka od serwerów głównych |
| `+norecurse` | pytanie bez rekurencji (do serwera autorytatywnego) |
| `+time=S +tries=N` | limit czasu i liczba prób |
| `+dnssec` | rekordy podpisów DNSSEC |

## Przepisy

### Przepis 1. Rekord odwrotny przez resolver lokalny

```bash przepis
dig +short -x 127.0.0.1
# oczekiwane: localhost.
```

### Przepis 2. Odpowiedź z TTL od wybranego resolvera

```bash przepis
dig +noall +answer +time=3 +tries=2 example.com A @1.1.1.1
# oczekiwane: IN	A
```

### Przepis 3. Serwery autorytatywne strefy

```bash przepis
dig +short +time=3 +tries=2 NS pl. @1.1.1.1 | sort | head -2
# oczekiwane: dns.pl.
```

### Przepis 4. Status odpowiedzi: domena nie istnieje

```bash przepis
dig +time=3 +tries=2 nie-istnieje.invalid A @1.1.1.1 | grep -o 'status: [A-Z]*'
# oczekiwane: status: NXDOMAIN
```

### Przepis 5. Poczta domeny: MX, SPF i DMARC

```bash przepis
D=danacogroup.com.pl
dig +short +time=3 +tries=2 MX "$D" @1.1.1.1
dig +short +time=3 +tries=2 TXT "_dmarc.$D" @1.1.1.1
# oczekiwane: mail.danaco-group.pl.
# oczekiwane: v=DMARC1
```

Jak czytać: MX musi wskazywać host z rekordem A i zgodnym PTR. DMARC `p=none` tylko raportuje;
ochrona przed podszywaniem zaczyna się od `p=quarantine` albo `p=reject`. Pełną ocenę SPF (limit
10 zapytań) i DMARC daje `checkdmarc`.

### Przepis 6. Ścieżka od serwerów głównych

```bash przepis-bez-uruchomienia
# powód: +trace odpytuje wiele serwerów zewnętrznych i trwa kilka sekund; wynik zmienny
dig +trace danacogroup.com.pl A | tail -6
```

## Zmiana DNS „nie działa”

1. `dig +short NS domena` — kto jest autorytatywny.
2. `dig @serwer-NS domena A +norecurse` — co jest u źródła.
3. Źródło ma nową wartość, resolver starą — poczekaj TTL z drugiej kolumny.
4. Źródło ma starą wartość — zmiana nie została zapisana u operatora strefy.
5. Przed migracją obniż TTL (na przykład do 300) dobę wcześniej.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `connection timed out` w `run_program` | UDP 53 nie przechodzi przez pośrednika HTTP | DNS-over-HTTPS: `curl -s -H 'accept: application/dns-json' 'https://cloudflare-dns.com/dns-query?name=D&type=MX'` |
| różne odpowiedzi resolverów | pamięć podręczna, TTL | pytaj serwer autorytatywny |
| pusty `+short` | brak rekordu albo domeny | pełna odpowiedź, pole `status` |
| DKIM nie znaleziony | nieznany selektor | selektor z nagłówka `DKIM-Signature: s=` |

## Aliasy

`host` (z tego samego pakietu): krótkie zapytanie (`host -t MX domena`, `host adres_IP`).

## Powiązane programy

`mtr` i `ping` (trasa i osiągalność), `curl` (DNS-over-HTTPS, test usługi), `dnscontrol` (zmiany
w strefie), `checkdmarc` (ocena poczty domeny), `openssl` (certyfikat).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dig` · danaco-id-0265 · plik `SKILL.md`
