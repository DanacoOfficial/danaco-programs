---
name: api-pl
description: "Pobiera odpis z KRS (publiczne API Ministerstwa Sprawiedliwości, bez klucza), ocenia z niego kontrahenta skryptem karty (reprezentacja, likwidacja, zaległości, sumy kontrolne NIP i REGON), wyszukuje paczkomaty i punkty InPost oraz obsługuje CEIDG, przesyłki ShipX i Furgonetkę z tokenem klienta. Używaj zawsze, gdy zadanie brzmi: sprawdź firmę po numerze KRS, zweryfikuj kontrahenta przed umową, kto może podpisać umowę za spółkę, czy spółka jest w likwidacji, znajdź paczkomaty w mieście albo przy kodzie, status przesyłki InPost lub Furgonetki, sprawdź działalność w CEIDG."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga dostępu do internetu (HTTPS); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0093
  program: api-pl
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "1.0"
---

# api-pl — KRS, CEIDG, InPost ShipX, Furgonetka

`api-pl` to skrypt Pythona (sama biblioteka standardowa, `dokumenty/api-pl/program/api_pl.py`) z czterema
podpoleceniami. Najczęstsze zadanie to weryfikacja kontrahenta z KRS. Program daje surowe dane; ta paczka
uczy, co z nich odczytać, czego w nich brak i czym je uzupełnić.

Stan 10.10.2026 na danaco-nexus: KRS i punkty InPost działają bez klucza (KRS ok. 0,35 s). `CEIDG_TOKEN`,
`INPOST_TOKEN` i `FURGONETKA_TOKEN` nie są ustawione, więc te ścieżki kończą się komunikatem `Brak klucza`.

## Kiedy który program

| Zadanie | Program | Klucz |
|---|---|---|
| dane rejestrowe spółki, fundacji, stowarzyszenia | `api-pl krs` | nie |
| ocena kontrahenta (reprezentacja, likwidacja, zaległości) | `api-pl --json krs` + `scripts/karta-kontrahenta.py` | nie |
| status VAT, rachunki z białej listy przed przelewem | `biala-lista-vat` | nie |
| dane z bazy REGON, PKD, także osoby fizyczne | `gus-regon` | `GUS_BIR_KLUCZ` (bez niego dane testowe) |
| jednoosobowa działalność gospodarcza | `api-pl ceidg` | `CEIDG_TOKEN` |
| kurs waluty do faktury | `nbp-kursy` | nie |
| paczkomaty i punkty w mieście lub pod kodem | `api-pl inpost punkty` | nie |
| przesyłki InPost, konto Furgonetki | `api-pl inpost …`, `api-pl furgonetka …` | token klienta |
| własny kod integracji w Pythonie | `python-api-pl` | zależnie od usługi |

Jednoosobowa działalność i spółka cywilna nie mają wpisu w KRS — „Jan Kowalski Usługi” szukaj w CEIDG,
REGON albo na białej liście.

## Wywołanie

```
api-pl [--json] krs NUMER [--rejestr P|S] [--pelny]
api-pl [--json] ceidg --nip N | --regon R | --nazwa TEKST
api-pl [--json] inpost punkty [--miasto M] [--kod NN-NNN] [--typ parcel_locker|pop] [--ile N]
api-pl inpost organizacje | przesylka ID | zapytanie METODA /ŚCIEŻKA [--plik ciało.json]
api-pl furgonetka konto | zapytanie METODA /ŚCIEŻKA [--plik ciało.json]
```

- `--json` jest opcją globalną i stoi przed podpoleceniem (`api-pl --json krs 6865`); po nim program kończy
  się `unrecognized arguments`.
- Numer KRS można podać bez zer wiodących (`6865` = `0000006865`).
- Kody wyjścia: 0 — dane; 1 — „Nie znaleziono”, błąd HTTP (treść na stderr) albo brak klucza.
- `CEIDG_URL`, `INPOST_URL`, `FURGONETKA_URL` przestawiają adres bazowy (np. piaskownica ShipX).
- Tokeny tylko w zmiennych środowiska, nigdy w argumentach (widoczne w `ps` i historii).

## Przepisy

### Odpis KRS w postaci czytelnej

```bash przepis
api-pl krs 6865
# oczekiwane: CD PROJEKT RED
# oczekiwane: NIP:     7342867148
```

### Karta kontrahenta bez ostrzeżeń

Skrypt czyta odpis JSON i wypisuje reprezentację, prokurę, kapitał, PKD, ostatnie sprawozdanie i sumy
kontrolne. Kod 0 oznacza brak sygnałów ostrzegawczych.

```bash przepis
api-pl --json krs 6865 | python3 "$SKILL_DIR/scripts/karta-kontrahenta.py"
# oczekiwane: Reprezentacja:
# oczekiwane: Ostrzezen brak.
```

### Karta kontrahenta w likwidacji

Kod 2 i lista ostrzeżeń z działu 6. Taki wynik zatrzymuje umowę do decyzji właściciela.

```bash przepis
api-pl --json krs 585084 > krs.json
python3 "$SKILL_DIR/scripts/karta-kontrahenta.py" < krs.json || echo "kod=$?"
# oczekiwane: dzial 6: likwidacja
# oczekiwane: kod=2
```

### Pola odpisu przez jq

```bash przepis
api-pl --json krs 6865 > krs.json
jq -r '.odpis.dane.dzial1.danePodmiotu.formaPrawna' krs.json
jq -r '.odpis.naglowekA.numerKRS' krs.json
# oczekiwane: SPÓŁKA AKCYJNA
# oczekiwane: 0000006865
```

### Podmiot nieznaleziony

```bash przepis
api-pl krs 100 2>&1 || echo "kod=$?"
# oczekiwane: Nie znaleziono podmiotu 100
# oczekiwane: kod=1
```

### Paczkomaty w mieście

`Znaleziono:` to liczba wszystkich dopasowań, `--ile` ogranicza tylko wypisane wiersze. Nazwa miasta musi
mieć polskie znaki: `Krakow` daje zero wyników z kodem 0.

```bash przepis
# opcja-spoza-pomocy: --miasto — api-pl inpost punkty --help
# opcja-spoza-pomocy: --ile — api-pl inpost punkty --help
api-pl inpost punkty --miasto Kraków --ile 2
api-pl inpost punkty --miasto Krakow --ile 2
# oczekiwane: Kraków
# oczekiwane: Znaleziono: 0
```

### Brak tokenu

```bash przepis
# opcja-spoza-pomocy: --nip — api-pl ceidg --help
env -u CEIDG_TOKEN api-pl ceidg --nip 5261040828 2>&1 || echo "kod=$?"
# oczekiwane: Brak klucza: ustaw zmienną CEIDG_TOKEN
# oczekiwane: kod=1
```

### Wywołania z tokenem klienta

```bash przepis-bez-uruchomienia
# powód: wymaga tokenu klienta CEIDG_TOKEN (brak na serwerze)
api-pl --json ceidg --nip 1234567890
```

```bash przepis-bez-uruchomienia
# powód: wymaga tokenu INPOST_TOKEN z Managera Paczek klienta
INPOST_URL=https://sandbox-api-shipx-pl.easypack24.net api-pl inpost organizacje
```

## Pułapki

1. **`--json` po podpoleceniu** kończy się błędem argumentów; zawsze `api-pl --json krs …`.
2. **Zero wyników InPost to kod 0.** Sprawdź pisownię miasta z polskimi znakami, zanim napiszesz „brak punktów”.
3. **Dane osobowe zarządu są zamaskowane** (`N**********`); tożsamość podpisującego ustala odpis PDF z
   ekrs.ms.gov.pl albo dokument od kontrahenta.
4. **REGON z KRS ma 14 cyfr z dopisanym `00000`** — to nie jest REGON-14; liczy się pierwsze 9 cyfr.
5. **Podmioty wykreślone** API zwraca jako „Nie znaleziono”; to nie dowód, że numer nie istniał.
6. **„Stan na”** to data ostatniego wpisu w rejestrze, nie data pobrania (`dataCzasOdpisu`).
7. **POST w `zapytanie`** tworzy realne przesyłki i koszty; najpierw piaskownica ShipX i zgoda użytkownika.
8. **Brak pamięci podręcznej**: każde wywołanie pyta API. Stan z danego dnia zapisz jako JSON z datą w nazwie.

## Weryfikacja kontrahenta: kiedy wynik jest dobry

1. NIP z faktury lub umowy = NIP z KRS = NIP z białej listy; suma kontrolna poprawna.
2. Wiadomo, kto podpisuje: sposób reprezentacji przeczytany, liczba podpisów zgodna z umową.
3. Działy 4 i 6 sprawdzone: skrypt karty zwrócił 0 albo każde ostrzeżenie jest opisane.
4. Rachunek do przelewu sprawdzony `biala-lista-vat sprawdz` w dniu zapłaty, `requestId` zapisany.
5. W raporcie podano `stanZDnia` i datę pobrania.

Samo „firma istnieje, NIP się zgadza” nie chroni przed żadnym z realnych ryzyk.

## Powiązane programy

`biala-lista-vat` (status VAT, rachunki), `gus-regon` (baza REGON, PKD), `nbp-kursy` (kurs do faktury),
`python-api-pl` (biblioteki do własnego kodu), `ksef` (e-faktury po weryfikacji nabywcy), `jq` i `duckdb`
(zestawienie wielu kart).

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/krs-extract-and-counterparty-evaluation.md](references/krs-extract-and-counterparty-evaluation.md) | gdy czytasz działy odpisu, odpis pełny, sumy kontrolne, decyzje po karcie albo weryfikujesz wiele numerów |
| [references/inpost-furgonetka-ceidg.md](references/inpost-furgonetka-ceidg.md) | gdy szukasz punktów InPost, najbliższych punktów, pracujesz z przesyłkami, Furgonetką albo CEIDG |
| [scripts/karta-kontrahenta.py](scripts/karta-kontrahenta.py) | gdy oceniasz kontrahenta z odpisu `api-pl --json krs` (kod 2 = ostrzeżenia) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `api-pl` · danaco-id-0093 · plik `SKILL.md`
