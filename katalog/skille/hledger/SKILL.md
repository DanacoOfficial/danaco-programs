---
name: hledger
description: "Księgowość podwójnego zapisu w zwykłych plikach tekstowych (hledger 1.50.3): dziennik .journal, salda i rejestry kont, bilans, rachunek zysków i strat, przepływy pieniężne, budżet plan kontra wykonanie, asercje sald z wyciągu, import wyciągów CSV z regułami (średnik, przecinek dziesiętny, kategoryzacja), eksport CSV i JSON, wiele walut. Używaj zawsze, gdy klient chce prostej ewidencji przepływów firmy lub projektu, miesięcznego zestawienia wydatków, kategoryzacji wyciągu bankowego albo kontroli budżetu w pliku wersjonowanym w git. Nie zastępuje systemu księgowego z VAT i JPK; same sumy wyciągu bez podwójnego zapisu szybciej da duckdb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0142
  program: hledger
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.50.3"
---

# hledger

Dziennik to plik tekstowy: każda transakcja ma co najmniej dwie nogi, które sumują się do zera w każdej
walucie. hledger tylko czyta pliki i liczy raporty — źródła nie zmienia.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `hledger` (`hledger --version` → `hledger 1.50.3, linux-x86_64`) |
| plik danych | zawsze `-f plik` — bez niego szuka `LEDGER_FILE` albo `~/.hledger.journal` i kończy się błędem |
| kody wyjścia | 0 sukces; 1 błąd danych (niezbilansowana transakcja, nieudana asercja, brak reguł CSV) |
| sieć | niepotrzebna |

Kiedy co innego: zwykłe sumy i grupowanie wyciągu — `duckdb`, `mlr`; walidacja kolumn CSV — `frictionless`;
pełna księgowość firmy z VAT, JPK i deklaracjami — certyfikowany system księgowy.

## Zasady dziennika z polskimi nazwami kont

1. Raporty `is` (zyski i straty), `bs` (bilans) i `cf` (przepływy) rozpoznają typ konta po angielskich
   nazwach (`assets`, `expenses`…). Przy polskich nazwach zadeklaruj typy kont głównych na początku pliku:
   `account Aktywa  ; type: A` (L — pasywa, E — kapitał, R — przychody, X — koszty, C — gotówka dla `cf`).
   Konta podrzędne dziedziczą typ. Bez deklaracji te raporty są puste, a `bal` i `reg` działają — łatwo
   pomylić to z brakiem transakcji.
2. Komentarz z typem oddzielaj **co najmniej dwiema spacjami**. Po jednej spacji `; type: A` staje się
   częścią nazwy konta (sprawdzone: bilans z jedną spacją przy `Aktywa` pokazał Net −230,00 zł zamiast 800,00 zł).
3. Kwoty `1230,00 zł` z przecinkiem i walutą po liczbie hledger rozpoznaje sam.
4. Po każdym wyciągu dopisz asercję salda (`Aktywa:Bank   0 = 984,00 zł`) — rozjazd importu wychodzi od razu.

## Przepisy

### Kontrola, rachunek wyników i bilans

```bash przepis
cp "$SKILL_DIR/assets/firma.journal" .
hledger -f firma.journal check && echo dziennik-poprawny
hledger -f firma.journal is | tail -1
hledger -f firma.journal bs | tail -1
hledger -f firma.journal bal Aktywa -O csv
# oczekiwane: dziennik-poprawny
# oczekiwane: Net:             ||              800,00 zł
# oczekiwane: "Aktywa:Bank","984,00 zł"
```

### Rejestr konta i zapytania

```bash przepis
cp "$SKILL_DIR/assets/firma.journal" .
hledger -f firma.journal reg Aktywa:Bank | tail -1
hledger -f firma.journal reg desc:Zakup | head -1
hledger -f firma.journal reg 'amt:>500' | wc -l
# oczekiwane: 984,00 zł
# oczekiwane: Zakup materiałów
# oczekiwane: 2
```

`amt:>500` z liczbą bez znaku porównuje wartość bezwzględną — pasują i 1230,00, i −1000,00. Z liczbą ze
znakiem (`amt:<-100`) porównuje kwotę ze znakiem.

### Nieudana asercja salda

```bash przepis
sed 's/= 984,00 zł/= 1000,00 zł/' "$SKILL_DIR/assets/firma.journal" > zly.journal
hledger -f zly.journal bal > /dev/null 2> blad.txt || echo "kod=$?"
grep -o 'Balance assertion failed in Aktywa:Bank' blad.txt
# oczekiwane: kod=1
# oczekiwane: Balance assertion failed in Aktywa:Bank
```

### Import wyciągu CSV z polskiego banku

```bash przepis
printf 'Data;Opis;Kwota\n2026-03-01;Wpłata Acme;1500,00\n2026-03-03;Biedronka zakupy;-45,20\n' > wyciag.csv
hledger -f wyciag.csv --rules "$SKILL_DIR/assets/bank.rules" print | head -3
hledger -f wyciag.csv --rules "$SKILL_DIR/assets/bank.rules" bal Koszty
hledger -f wyciag.csv bal 2>&1 | grep -o 'openFile: does not exist' || true
# oczekiwane: Przychody:Usługi     -1500,00 zł
# oczekiwane: 45,20 zł  Koszty:Żywność
# oczekiwane: openFile: does not exist
```

Bez `--rules` hledger szuka `wyciag.csv.rules` obok pliku. Reguła `amount %kwota zł` daje walutę po
kwocie; dyrektywa `currency zł` dokleja symbol przed liczbą bez spacji (`zł1500,00`). Wynik importu
dopisz do dziennika: `hledger -f wyciag.csv --rules bank.rules print >> firma.journal`, potem `check`.

## Budżet i eksport

```bash
printf '~ monthly from 2026-01-01\n    Koszty:Materiały  300,00 zł\n    Aktywa:Bank\n' >> firma.journal
hledger -f firma.journal bal --budget -M Koszty
hledger -f firma.journal bal -M -O json > salda.json
```

Transakcja okresowa `~` deklaruje plan; `--budget` pokazuje wykonanie i procent planu w każdym miesiącu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `is`, `bs`, `cf` puste, `bal` pokazuje salda | brak typów kont przy polskich nazwach | deklaracje `account … ; type:` |
| konto z `; type: A` w nazwie | jedna spacja przed średnikiem | dwie spacje |
| `neither LEDGER_FILE nor …` | brak `-f` | zawsze `-f plik` |
| `openFile: does not exist` przy CSV | brak pliku reguł | `--rules plik.rules` |
| kwoty CSV o dwa rzędy za duże | przecinek dziesiętny | `decimal-mark ,` w regułach |
| `zł1500,00` | `currency` w regułach | `amount %kwota zł` |
| `This transaction is unbalanced` | nogi nie sumują się do zera | popraw kwoty; komunikat wskazuje wiersze |

Waluty obce: `50 USD @@ 205 PLN` (cena całkowita) albo `@ 4,10 PLN` (za jednostkę); hledger nie przelicza
walut sam, raport w PLN po cenach daje `-X PLN`. Znaczniki w komentarzu transakcji (`; klient:Acme`)
filtruje zapytanie `tag:klient=Acme`.

## Pliki paczki

- `assets/firma.journal` — dziennik wzorcowy z typami kont, polskimi kwotami i asercją salda; punkt wyjścia nowego dziennika.
- `assets/bank.rules` — reguły importu CSV z polskiego banku (średnik, przecinek, kategorie); dostosuj kolumny i wzorce.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hledger` · danaco-id-0142 · plik `SKILL.md`
