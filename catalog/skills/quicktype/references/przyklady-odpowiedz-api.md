---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/przyklady-odpowiedz-api.md
temat: "Rozpracowany przykład: typy i konwertery dla odpowiedzi API bez specyfikacji, z pomiarem na świeżych danych"
---

# Przykład: typy dla odpowiedzi API faktur bez specyfikacji

Kiedy czytać ten plik: jako wzór pełnego przebiegu zadania „zrób modele danych z odpowiedzi
zewnętrznego API”: zlecenie, rozumowanie, polecenia, wyniki z liczbami i ocena.

## Zlecenie

Partner udostępnia punkt końcowy `GET /faktury/{id}` bez dokumentacji. Mamy 12 zapisanych odpowiedzi.
Program ma czytać faktury w TypeScript (aplikacja), a usługa rozliczeń w Go ma przyjmować te same
dane. Trzeba oddać typy i walidację dla obu języków oraz dowód, że poprawne odpowiedzi nie są
odrzucane.

## Rozumowanie przed pierwszym poleceniem

1. Źródło prawdy: tylko odpowiedzi, więc `quicktype` (`references/wybor-generatora.md`).
2. Kod ma być w dwóch językach: **jeden schemat**, dwa przebiegi `-l`, nie dwa osobne wnioskowania.
3. Miara sukcesu: 0 odrzuceń na zestawie sprawdzającym. Bez niego sukces nie jest zmierzony. Zestaw to
   osobne, świeże odpowiedzi (tu 400, w pracy: zapisy z innego dnia).
4. Pułapki do sprawdzenia z góry: wyliczenia zgadnięte z próbek, daty jako `Date`, nazwy typów, pola
   zawsze `null`.

## Krok 1: ślepe uruchomienie (żeby zobaczyć problemy)

```bash
# opcja-spoza-pomocy: --just-types — opcja języków docelowych, `quicktype --help` wypisuje ją w sekcjach „Options for …”
quicktype kontrakt/probki/*.json -l ts --just-types --top-level Faktura
```

Fragment wyniku:

```ts
export interface Faktura {
    data_wystawienia:  Date;
    sprzedawca:        Wca;
    nabywca:           Wca;
    pozycje:           Pozycje[];
    status:            Status;
    termin_platnosci?: Date;
    ...
}
export type Status = "oplacona" | "wyslana" | "nowa";
```

Ocena: cztery wady widoczne gołym okiem. Wspólna klasa `Wca` (zła nazwa), `Pozycje` w liczbie mnogiej
dla jednego elementu, `Date` dla pola, które w JSON jest napisem `RRRR-MM-DD`, i `Status` z trzema
wartościami, choć dokumentacja partnera (od właściciela API) podaje pięć: `anulowana` i `korekta` nie
trafiły do próbek.

## Krok 2: pomiar ślepego wyniku

```bash
quicktype kontrakt/probki/*.json -l ts --top-level Faktura --quiet -o naiwny.gen.ts
node $SKILL_DIR/scripts/pomiar-odrzucen.mjs naiwny.gen.ts Faktura kontrakt/swieze
```

| Wariant | Odrzucone z 400 | Powód |
|---|---|---|
| typy z 1 odpowiedzi (odpowiednik ręcznych typów) | 399 | pola opcjonalne i zerowalne wyglądają na wymagane |
| typy z 3 odpowiedzi | 203 | brakujące pola opcjonalne, unie |
| 12 próbek, domyślne | 15 | `Expected one of [nowa, oplacona, wyslana]`: status spoza próbek |
| 12 próbek, `--no-enums` | 0 | wyliczenie nie jest zgadywane |

Pierwszy wiersz to dokładnie to, co powstaje z oglądania jednego pliku. Trzeci jest groźniejszy: wygląda
jak działający kod i pada dopiero przy rzadkim statusie.

## Krok 3: potok ze schematem i poprawkami

Schemat surowy (bez wyliczeń):

```bash
bash $SKILL_DIR/scripts/zbuduj-typy.sh -p kontrakt/probki -t Faktura -o src/wygenerowane -l ts
python3 -c "import json; print(sorted(json.load(open('src/wygenerowane/schemat.surowy.json'))['definitions']))"
# ['Adres', 'Faktura', 'Metadane', 'Platnosci', 'Pozycje', 'Wca']
```

Plik `kontrakt/poprawki.json` (14 wierszy; wzór: `assets/poprawki-faktura.json`):

- `nazwy`: `Wca` na `Podmiot`, `Pozycje` na `Pozycja`, `Platnosci` na `Platnosc`;
- `ustaw`: `Faktura.status` z pięcioma wartościami, `Faktura.metadane` jako mapa napisów, daty jako napisy
  ze wzorcem, `Podmiot.nip` ze wzorcem dziesięciu cyfr, `Pozycja.vat` z czterema stawkami;
- `wymagane`: puste.

```bash
bash $SKILL_DIR/scripts/zbuduj-typy.sh -p kontrakt/probki -t Faktura -o src/wygenerowane \
  -d kontrakt/poprawki.json -l ts,go,python,zod
```

Wynik, 4 języki z jednego schematu:

| Plik | Wiersze |
|---|---|
| `faktura.gen.ts` | 277 |
| `faktura_gen.go` | 85 |
| `faktura_gen.py` | 244 |
| `faktura.zod.gen.ts` | 70 |

Interfejsy TypeScript po poprawkach:

```ts
export interface Faktura {
    data_wystawienia:  string;
    metadane:          { [key: string]: string };
    nabywca:           Podmiot;
    sprzedawca:        Podmiot;
    status:            Status;
    termin_platnosci?: string;
    uwagi:             null | string;
    ...
}
export type Status = "nowa" | "wyslana" | "oplacona" | "anulowana" | "korekta";
```

## Krok 4: dowód

```bash
bash $SKILL_DIR/scripts/kontrola-kontraktu.sh -s src/wygenerowane/schemat.json -p kontrakt/swieze \
  -g src/wygenerowane/faktura.gen.ts -t Faktura \
  src/wygenerowane/faktura.gen.ts src/wygenerowane/faktura_gen.go src/wygenerowane/faktura_gen.py
```

```
OK    sprawdzian: 400 świeżych odpowiedzi
OK    schemat: 0 z 400 odpowiedzi niezgodnych
OK    konwerter TypeScript: 0 odrzuconych
OK    typy dowolne: 0 w 3 plikach
WYNIK: OK
```

Kompilatory (`tsc --noEmit`, `go vet`) i import Pythona sprawdza `scripts/pomiar-jezykow.sh`; w tym
przykładzie przeszły we wszystkich trzech językach.

## Ocena wyniku

| Miara | Wynik |
|---|---|
| wiersze kodu, których nie napisano ręcznie | 676 (TS, Go, Python) + 70 (Zod) |
| wiersze wejścia człowieka | 14 (poprawki) |
| odrzucone przez konwerter | 0 z 400 (typy z 1 próbki: 399 z 400) |
| niezgodne ze schematem | 0 z 400 |
| wyliczenia | z dokumentacji, 5 wartości |
| czas generowania | ok. 2,6 s dla czterech języków |

Co zostaje niesprawdzone: zestaw sprawdzający jest syntetyczny; w pracy z prawdziwym API zestaw to
zapisy z innego okresu, a w raporcie stoi liczba odpowiedzi i okres.

## Co z tego wynika dla następnych zadań

- Ślepe uruchomienie jest tanie (jedno polecenie) i pokazuje, co poprawiać; nie jest produktem.
- Najgroźniejsze błędy nie wyglądają jak błędy: kompilator zadowolony, pierwsza rzadka wartość w
  produkcji odrzucona.
- Poprawki są małe, czytelne i przeglądane przez człowieka; 676 wygenerowanych wierszy nie jest.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/przyklady-odpowiedz-api.md`
