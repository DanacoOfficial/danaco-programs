---
name: nbp-kursy
description: "Pobiera z API NBP bez klucza kursy walut (tabela A średnie, B rzadkie waluty, C kupno i sprzedaż) bieżące, z dnia albo z zakresu dat, kurs do faktury walutowej z ostatniego dnia roboczego przed datą obowiązku podatkowego (art. 31a ustawy o VAT) z numerem tabeli oraz cenę 1 g złota. Używaj zawsze, gdy zadanie brzmi: przelicz fakturę w euro na złote, jaki kurs NBP do faktury, kurs dolara z konkretnego dnia, kursy z miesiąca do księgowości, historia kursu do wykresu, cała tabela kursów, cena złota NBP."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga dostępu do internetu (HTTPS); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0104
  program: nbp-kursy
  dziedzina: danaco
  plik: SKILL.md
---

# nbp-kursy — kursy walut i cena złota NBP

Skrypt Pythona (`dokumenty/api-pl/program/nbp_kursy.py`) do publicznego API `api.nbp.pl`. Klucz nie jest
potrzebny, dane są produkcyjne. Zapytanie trwa ok. 0,3 s.

## Kurs do faktury: reguła

Fakturę w walucie przelicza się kursem średnim NBP (tabela A) z ostatniego dnia roboczego poprzedzającego
dzień powstania obowiązku podatkowego (art. 31a ustawy o VAT; stan prawny sprawdź przy zmianie przepisów).
`nbp-kursy do-faktury WALUTA DATA` stosuje tę regułę: podajesz datę wystawienia albo dostawy, a program
cofa się do poprzedniego dnia z tabelą (do 14 dni). Na fakturze podaj kurs, numer tabeli i jej datę — pola
`kurs`, `tabela`, `data_tabeli`.

Sprawdzone 10.10.2026: `do-faktury EUR 2026-10-01` → tabela `190/A/NBP/2026` z 2026-09-30, kurs 4,3672;
`do-faktury USD 2026-09-28` (poniedziałek) → tabela z piątku 2026-09-25, kurs 3,8404.

## Wywołanie

```
nbp-kursy kurs WALUTA [--data RRRR-MM-DD | --od RRRR-MM-DD --do RRRR-MM-DD] [--tabela a|b|c]
nbp-kursy do-faktury WALUTA DATA [--tabela a|b]
nbp-kursy tabela [--tabela a|b|c] [--data RRRR-MM-DD]
nbp-kursy zloto [--data RRRR-MM-DD]
```

| Tabela | Zawartość | Publikacja |
|---|---|---|
| `a` (domyślna) | kurs średni `mid`, 32 waluty | każdy dzień roboczy |
| `b` | kurs średni walut rzadkich | raz w tygodniu (środa) |
| `c` | kupno `bid` i sprzedaż `ask` | każdy dzień roboczy |

- Litery tabeli małe: `--tabela C` kończy się `invalid choice`.
- `--data` w dniu bez notowania (weekend, święto) daje `brak notowania …` i kod 1; `do-faktury` sam szuka
  poprzedniego dnia.
- Zakres `--od`/`--do` ma limit API 367 dni (`blad HTTP 400 … Przekroczony limit 367 dni`). Dłuższy okres:
  `scripts/szereg-csv.sh`.
- Wynik `kurs` i `tabela` to surowy JSON NBP (`rates[]` z `no`, `effectiveDate`, `mid` albo `bid`/`ask`);
  `do-faktury` i `zloto` mają własny, krótszy JSON.

## Przepisy

### Kurs do faktury

```bash przepis
nbp-kursy do-faktury EUR 2026-10-01 | jq -r '"\(.kurs) \(.tabela) \(.data_tabeli)"'
# oczekiwane: 4.3672 190/A/NBP/2026 2026-09-30
```

### Faktura z poniedziałku bierze kurs z piątku

```bash przepis
nbp-kursy do-faktury USD 2026-09-28 | jq -r '"\(.data_tabeli) \(.kurs)"'
# oczekiwane: 2026-09-25 3.8404
```

### Kursy z zakresu dat

```bash przepis
nbp-kursy kurs EUR --od 2026-09-22 --do 2026-09-25 | jq -r '.rates[] | "\(.effectiveDate) \(.mid)"'
# oczekiwane: 2026-09-22 4.3463
# oczekiwane: 2026-09-25 4.375
```

### Kupno i sprzedaż (tabela C)

```bash przepis
nbp-kursy kurs EUR --tabela c --data 2026-09-25 | jq -r '.rates[0] | "kupno \(.bid) sprzedaz \(.ask)"'
# oczekiwane: kupno 4.3295 sprzedaz 4.4169
```

### Cała tabela A z dnia

```bash przepis
nbp-kursy tabela --data 2026-09-25 | jq -r '.[0] | "\(.no) walut: \(.rates | length)"'
# oczekiwane: 187/A/NBP/2026 walut: 32
```

### Cena złota

```bash przepis
nbp-kursy zloto --data 2026-09-25 | jq -r '.[0].cena'
# oczekiwane: 528.37
```

### Dzień bez notowania

```bash przepis
nbp-kursy kurs EUR --data 2026-09-26 2>&1 || echo "kod=$?"
# oczekiwane: brak notowania EUR
# oczekiwane: kod=1
```

### Szereg dłuższy niż 367 dni jako CSV

```bash przepis
bash "$SKILL_DIR/scripts/szereg-csv.sh" EUR 2025-01-01 2026-09-25 > eur.csv
head -n 2 eur.csv; tail -n 1 eur.csv
echo "notowan: $(($(wc -l < eur.csv) - 1))"
# oczekiwane: 2025-01-02;001/A/NBP/2025;4.2668
# oczekiwane: 2026-09-25;187/A/NBP/2026;4.375
# oczekiwane: notowan: 438
```

## Pułapki

1. **`do-faktury` przyjmuje datę obowiązku podatkowego**, nie dzień tabeli. Podanie daty tabeli daje kurs
   z dnia wcześniejszego.
2. **Do VAT i PIT stosuje się kurs średni z tabeli A**, nie kupno ani sprzedaż z tabeli C.
3. **Tabela B jest publikowana raz w tygodniu**; dla waluty spoza tabeli A `do-faktury --tabela b`
   cofa się najwyżej 14 dni.
4. **Liczby w JSON mają kropkę dziesiętną** (`4.3672`); w dokumentach po polsku zamień na przecinek.
5. **Pętla po dniach** to dziesiątki zapytań; zakres `--od`/`--do` daje szereg jednym zapytaniem.
6. **Zakres dłuższy niż 367 dni** kończy się błędem HTTP 400; użyj skryptu paczki.

## Powiązane programy

`biala-lista-vat` i `api-pl` (weryfikacja kontrahenta przed fakturą), `ksef` (e-faktura z kursem),
`python-api-pl` (własny kod integracji, `httpx`), `duckdb` (średnie miesięczne z CSV).

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/szereg-csv.sh](scripts/szereg-csv.sh) | gdy potrzebujesz kursów średnich z okresu dłuższego niż 367 dni albo gotowego CSV `data;tabela;kurs` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nbp-kursy` · danaco-id-0104 · plik `SKILL.md`
