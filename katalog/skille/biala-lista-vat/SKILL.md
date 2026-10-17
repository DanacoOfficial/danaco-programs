---
name: biala-lista-vat
description: "Sprawdza w wykazie podatników VAT Ministerstwa Finansów (biała lista, wl-api.mf.gov.pl) status VAT i rachunki bankowe firmy po NIP, REGON albo numerze rachunku oraz potwierdza TAK albo NIE, czy rachunek z faktury należy do kontrahenta, z requestId jako dowodem sprawdzenia. Używaj zawsze, gdy zadanie brzmi: czy kontrahent jest czynnym podatnikiem VAT, czy rachunek z faktury jest na białej liście, sprawdź rachunek przed przelewem powyżej 15 000 zł, czyj jest ten rachunek, rachunki firmy do umowy, stan VAT na dzień wystawienia faktury."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga dostępu do internetu (HTTPS); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0094
  program: biala-lista-vat
  dziedzina: danaco
  plik: SKILL.md
---

# biala-lista-vat — wykaz podatników VAT

Skrypt Pythona (`dokumenty/api-pl/program/biala_lista.py`, środowisko `dokumenty/api-pl/srodowisko`) do
publicznego API wykazu podatników VAT. Klucz nie jest potrzebny, dane są produkcyjne i aktualne. Zapytanie
trwa ok. 1–1,5 s (10.10.2026).

Najważniejsze zastosowanie: przed przelewem za fakturę powyżej 15 000 zł brutto sprawdź, czy rachunek jest
na liście kontrahenta, i zachowaj `requestId`. Płatność na rachunek spoza listy odbiera koszt podatkowy
i grozi solidarną odpowiedzialnością za VAT (szczegóły: `references/podstawa-prawna-i-odpowiedzi.md`).

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| status VAT, rachunki, kontrola rachunku z faktury | `biala-lista-vat` |
| reprezentacja, likwidacja, zaległości spółki | `api-pl krs` |
| PKD, forma prawna, dane z bazy REGON | `gus-regon` |
| kurs waluty do faktury | `nbp-kursy` |
| własny kod integracji w Pythonie | `python-api-pl` |

## Wywołanie

```
biala-lista-vat [--data RRRR-MM-DD] [--test] nip NIP[,NIP…]
biala-lista-vat [--data RRRR-MM-DD] [--test] regon REGON[,REGON…]
biala-lista-vat [--data RRRR-MM-DD] [--test] rachunek NRB
biala-lista-vat [--data RRRR-MM-DD] [--test] sprawdz NIP NRB
```

- `--data` i `--test` stoją przed podpoleceniem. `--data` daje stan na dzień wstecz (czy kontrahent był
  czynnym podatnikiem w dniu wystawienia faktury).
- `nip` i `regon` przyjmują do 30 numerów po przecinku; struktura odpowiedzi jest wtedy inna (`entries[]`).
- `sprawdz` wypisuje wiersz `rachunek na liscie: TAK|NIE  requestId: …`, potem JSON. Kod wyjścia: 0 — TAK,
  3 — NIE, 1 — błąd (np. `WL-111` przy złej sumie kontrolnej NRB).
- `--test` to środowisko testowe MF: dla prawdziwych NIP zwraca `subject: null`.

## Przepisy

Podmiot wzorcowy: Główny Urząd Statystyczny, NIP 5261040828, rachunek 07101010100024791339300000 (dane
publiczne).

### Status VAT i rachunki po NIP

```bash przepis
biala-lista-vat nip 5261040828 > gus.json
jq -r '.result.subject | "\(.name) \(.statusVat) rachunkow: \(.accountNumbers | length)"' gus.json
# oczekiwane: GŁÓWNY URZĄD STATYSTYCZNY Czynny
```

### Rachunek na liście kontrahenta

```bash przepis
biala-lista-vat sprawdz 5261040828 07101010100024791339300000 | head -n 1
# oczekiwane: rachunek na liscie: TAK
# oczekiwane: requestId:
```

### Rachunek spoza listy: kod 3

Ten sam rachunek przypisany do innego NIP (Związek OSP RP) daje NIE i kod wyjścia 3.

```bash przepis
biala-lista-vat sprawdz 5260251411 07101010100024791339300000 > wynik.txt || echo "kod=$?"
sed -n '/^{/,$p' wynik.txt | jq -r .result.accountAssigned
# oczekiwane: kod=3
# oczekiwane: NIE
```

### Czyj jest rachunek

```bash przepis
biala-lista-vat rachunek 07101010100024791339300000 | jq -r '.result.subjects[].name'
# oczekiwane: GŁÓWNY URZĄD STATYSTYCZNY
```

### Wiele NIP w jednym zapytaniu

```bash przepis
biala-lista-vat nip 5261040828,7342867148 | jq -r '.result.entries[] | "\(.identifier) \(.subjects[0].statusVat)"'
# oczekiwane: 5261040828 Czynny
# oczekiwane: 7342867148 Czynny
```

### Kontrola przed przelewem z dziennikiem dowodów

Skrypt sprawdza status VAT i rachunek, dopisuje wiersz z `requestId` do dziennika CSV (rachunek skrócony do
pierwszych i ostatnich cyfr) i kończy się kodem 0 tylko wtedy, gdy można płacić. Przy kodzie 1 i kwocie
powyżej 15 000 zł wypisuje ostrzeżenie o ZAW-NR.

```bash przepis
bash "$SKILL_DIR/scripts/przed-przelewem.sh" 5261040828 07101010100024791339300000 20000 dziennik.csv
cut -d';' -f5,6 dziennik.csv
# oczekiwane: status VAT Czynny, rachunek na liście: TAK
# oczekiwane: Czynny;TAK
```

### Zły numer rachunku

```bash przepis
biala-lista-vat sprawdz 5261040828 26999999990000000000000000 2>&1 || echo "kod=$?"
# oczekiwane: WL-111
# oczekiwane: kod=1
```

### Stan na dzień w przeszłości

```bash przepis
biala-lista-vat --data 2026-01-15 nip 5261040828 | jq -r .result.subject.statusVat
# oczekiwane: Czynny
```

## Pułapki

1. **NIP spoza wykazu albo z błędną sumą kontrolną** daje `subject: null` z kodem 0, nie błąd. Brak
   podmiotu sprawdź w `gus-regon` i `api-pl krs`, sumę NIP policz sam.
2. **`sprawdz` z odpowiedzią NIE kończy się kodem 3** — skrypt z `set -e` przerwie się na nim.
3. **Pierwszy wiersz `sprawdz` jest tekstem**; przed `jq` usuń go `sed -n '/^{/,$p'`.
4. **`--test` nie daje prawdziwych danych.** Wyniku z `--test` nie podawaj jako weryfikacji.
5. **Sprawdzenie obowiązuje na dzień przelewu.** Wynik sprzed tygodnia nie jest dowodem dla dzisiejszej
   płatności; `requestId` zapisuj z datą.
6. **Limit dzienny API.** Łącz numery po przecinku (do 30) zamiast pętli.

## Raport z użycia

Podaj: NIP i nazwę, `statusVat`, wynik TAK albo NIE dla rachunku (rachunek skrócony), `requestId`,
`requestDateTime`, datę stanu (`--data`, gdy inna niż dziś) i decyzję: płacić albo przekazać człowiekowi.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/podstawa-prawna-i-odpowiedzi.md](references/podstawa-prawna-i-odpowiedzi.md) | gdy decyzja o przelewie zależy od wyniku, parsujesz JSON, dostajesz błąd `WL-…` albo planujesz wiele zapytań |
| [scripts/przed-przelewem.sh](scripts/przed-przelewem.sh) | gdy przed przelewem potrzebna jest jedna decyzja (kod 0 albo 1) i wpis do dziennika dowodów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `biala-lista-vat` · danaco-id-0094 · plik `SKILL.md`
