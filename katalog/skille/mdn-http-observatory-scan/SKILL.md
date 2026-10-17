---
name: mdn-http-observatory-scan
description: "Ocenia nagłówki bezpieczeństwa strony (MDN HTTP Observatory 1.7.1): 12 testów, w tym Content-Security-Policy, HSTS, przekierowanie na HTTPS, ciasteczka, X-Frame-Options, X-Content-Type-Options, Referrer-Policy i integralność podzasobów, z oceną literową A+ do F, punktami i wynikiem JSON. Używaj zawsze, gdy pada: ocena zabezpieczeń strony, sprawdź nagłówki bezpieczeństwa, czy CSP jest poprawne, czy HSTS jest ustawiony, audyt przed wdrożeniem, ocena Observatory, także gdy użytkownik nie wymienia MDN. Konfigurację TLS bada testssl, a luki aplikacji webowych nuclei i zap."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/mdn-http-observatory-scan), wymaga dostępu do skanowanego hosta przez Internet; pozostałe serwery: serwer MCP danaco-programs, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1309
  program: mdn-http-observatory-scan
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.7.1"
---

# mdn-http-observatory-scan — ocena nagłówków bezpieczeństwa strony

Program wysyła kilka zapytań HTTP i HTTPS do podanego hosta i sprawdza 12 zabezpieczeń widocznych w odpowiedziach:
polityki zawartości, przekierowanie, ciasteczka, nagłówki ramek i typów, politykę odsyłacza, mechanizmy
cross-origin. Każdy test daje wynik, modyfikator punktów i opis przyczyny; suma punktów przekłada się na ocenę
literową. Wynik jest dokumentem JSON na standardowym wyjściu.

| Element | Wartość (sprawdzone 12.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/mdn-http-observatory-scan` → `bezpieczenstwo/mdn-http-observatory/node_modules/.bin/…` |
| wersja | `@mdn/mdn-http-observatory 1.7.1` (algorytm w wersji 6), polecenie `-V` pokazuje wersję samego interfejsu |
| wejście | wyłącznie nazwa hosta (`danaco-group.pl`), bez schematu i ścieżki |
| wyjście | JSON: `scan` (ocena, punkty, nagłówki odpowiedzi) i `tests` (12 wyników) |
| czas | ułamek sekundy do kilku sekund |

## Zasady

- Skanuj tylko hosty własne i klientów, którzy wyrazili zgodę; skan generuje zapytania do serwera.
- Program ocenia **tylko nagłówki i przekierowanie** strony głównej. Nie sprawdza szyfrów TLS (`testssl`), luk w
  aplikacji (`nuclei`, `zap`), poprawności kodu ani zawartości.
- Skan jest jednorazowym zdjęciem: po zmianie nagłówków (Caddy, aplikacja) powtórz go, żeby potwierdzić poprawkę.

## Ocena i testy

Punkty zaczynają się od 100 i zmieniają o modyfikatory testów (kary, a dla części testów premie do 5 punktów).
Ocena literowa wynika z sumy: od 100 wzwyż A+, od 90 A, 85 A−, 80 B+, 70 B, 65 B−, 60 C+, 50 C, 45 C−, 40 D+,
30 D, 25 D−, niżej F. Opis dwunastu testów, ich kar i typowych poprawek: `references/testy-i-poprawki.md`.

## Przepisy

### Skan hosta: liczba i nazwy testów

```bash przepis
mdn-http-observatory-scan danaco-group.pl | python3 -c "
import json, sys
d = json.load(sys.stdin)
print('testy', d['scan']['testsQuantity'])
print(sorted(d['tests'])[:4])"
# oczekiwane: testy 12
# oczekiwane: 'content-security-policy'
```

### Ocena, punkty i testy niezaliczone

```bash przepis
mdn-http-observatory-scan danaco-group.pl | python3 -c "
import json, sys
d = json.load(sys.stdin)
s = d['scan']
print('ocena', s['grade'], 'punkty', s['score'], 'niezaliczone', s['testsFailed'])
for nazwa, t in d['tests'].items():
    if not t['pass']:
        print('do poprawy:', nazwa, t['result'], t['scoreModifier'])
print('sprawdzono', len(d['tests']))"
# oczekiwane: sprawdzono 12
```

`pass` oznacza spełnienie oczekiwania testu, a `result` to kod przyczyny, np.
`csp-not-implemented-but-reporting-enabled` (jest tylko `Content-Security-Policy-Report-Only`).

### Własne nagłówki żądania

```bash przepis
mdn-http-observatory-scan --headers '{"Accept-Language":"pl"}' danaco-group.pl | python3 -c "
import json, sys
print('grade' in json.load(sys.stdin)['scan'])"
# oczekiwane: True
```

`--headers` przyjmuje obiekt JSON i wysyła go tylko przez HTTPS (`--send-headers-over-http` dodaje HTTP). Przydatne
do skanu strony za kontrolą wymagającą nagłówka albo do porównania odpowiedzi dla innego języka.

### Host niedostępny

```bash przepis
mdn-http-observatory-scan host.invalid || echo "kod-$?"
# oczekiwane: The site seems to be down.
# oczekiwane: kod-1
```

Komunikat `{"error":"The site seems to be down."}` oznacza, że host nie odpowiada albo nie istnieje, a program kończy
się kodem 1. Przy `set -e` w skrypcie obsłuż ten kod (`|| …`), zamiast pozwolić, by przerwał całość.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `{"error":"The site seems to be down."}` | host nieosiągalny albo zła nazwa | sprawdź nazwę, `ping`, DNS; podaj samą nazwę hosta |
| błąd przy podaniu `https://host/` | argument to nazwa hosta, nie adres URL | usuń schemat i ścieżkę |
| zła ocena mimo ustawionego nagłówka | nagłówek tylko w innej ścieżce albo tylko w `…-Report-Only` | ustaw nagłówek w odpowiedzi strony głównej; `Report-Only` nie liczy się jako wdrożenie |
| `-V` zwraca 1.0.0 | numer wersji interfejsu, nie biblioteki | wersja biblioteki 1.7.1 jest w `package.json` zależności |
| skrypt z `set -e` przerywa po błędzie hosta | błąd hosta daje kod 1 i JSON z kluczem `error` | obsłuż kod wyjścia i sprawdź klucz `error` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/testy-i-poprawki.md](references/testy-i-poprawki.md) | gdy wynik wskazuje test niezaliczony i trzeba dobrać konkretny nagłówek oraz jego wartość |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mdn-http-observatory-scan` · danaco-id-1309 · plik `SKILL.md`
