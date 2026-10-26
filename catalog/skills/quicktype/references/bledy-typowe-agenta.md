---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/bledy-typowe-agenta.md
temat: "Błędy agenta przy generowaniu kodu z danych i schematów: złe i dobre postępowanie, z liczbami"
---

# Błędy typowe agenta przy generowaniu kodu z danych

Kiedy czytać ten plik: przed oddaniem typów, schematów albo klienta wygenerowanego z danych; gdy ręcznie
piszesz interfejsy po obejrzeniu odpowiedzi API; gdy wygenerowany plik trzeba „tylko poprawić”.

Agent najchętniej robi tu to samo: ogląda jedną odpowiedź, pisze typy, które do niej pasują, i ogłasza
gotowość. Poniższe błędy są uporządkowane od najdroższych. Liczby pochodzą z pomiarów w
`references/pomiary.md` (odpowiedzi faktur, 400 świeżych odpowiedzi jako sprawdzian).

## 1. Typy z głowy po obejrzeniu jednej odpowiedzi

Słabo:

```ts
// po obejrzeniu faktura-001.json
interface Faktura { id: number; nip: string; kraj: string; rabat_procent: number; /* ... */ }
```

Co się dzieje: pole `nip` bywa `null`, `kraj` i `rabat_procent` bywają nieobecne, `ilosc` bywa
ułamkowa. Typy zbudowane z jednej próbki (tym jest `quicktype` z jednego pliku) odrzuciły **399 z 400**
poprawnych odpowiedzi, z trzech próbek **290 z 400**.

Dobrze: 12 lub więcej prawdziwych odpowiedzi, `scripts/zbuduj-typy.sh`, poprawki, pomiar na świeżych
danych. Zero odrzuceń na 400 świeżych odpowiedzi to warunek oddania.

## 2. Zaufanie domyślnym ustawieniom

quicktype zamienia napisy, które się powtarzają w próbkach, w **wyliczenia zamknięte**. Z 12 próbek
status, kraj, nazwa firmy i nawet wolny tekst uwag stały się typem `"A" | "B"`. Pierwsza odpowiedź
z nową wartością jest odrzucana jako błąd danych: **54 z 400** odrzuconych przy 12 próbkach, 6 przy 40,
0,4 przy 100.

Słabo: `quicktype próbki/*.json -l ts -o typy.ts`.

Dobrze: `--no-enums` (zero odrzuceń już przy 12 próbkach), wyliczenia wpisane w poprawkach z dokumentacji
dostawcy. Nie czekaj na „więcej próbek”: rzadka wartość nie zjawi się w próbkach, dopóki nie zepsuje
produkcji.

## 3. Ręczna poprawka wygenerowanego pliku

Słabo: w `faktura.gen.ts` zmieniasz `Wca` na `Podmiot` albo dopisujesz pole. Przy następnej regeneracji
poprawka znika, a nikt nie wie dlaczego.

Dobrze: zmiana trafia do `poprawki.json` (nazwy, wyliczenia, wzorce), próbek albo opcji generatora, a
potem regeneracja. `zbuduj-typy.sh --sprawdz` w haku i CI kończy się kodem 1, gdy plik różni się od wyniku
generatora; to jedyny mechanizm, który łapie ręczne łatki.

## 4. Typ `Date`, którego dane nie mają

Z `--just-types` pole `data_wystawienia` dostaje typ `Date`, ale `JSON.parse` zwraca napis. Kompilator
jest zadowolony, a `faktura.data_wystawienia.getFullYear()` rzuca wyjątek w produkcji. Konwerter
(`Convert.toFaktura`) zamienia napis w `Date`, a zapis wraca jako `2026-07-12T00:00:00.000Z`: data bez
godziny zyskuje godzinę i strefę.

Dobrze: pole bez godziny jako napis ze wzorcem (poprawka), pole z godziną jako `date-time`. Jeśli
używasz `--just-types`, każde `Date` w wyniku to powód do poprawki.

## 5. Rzutowanie zamiast konwersji

Słabo: `const f = JSON.parse(tekst) as Faktura;` obok wygenerowanego `Convert.toFaktura`. Rzutowanie nie
sprawdza niczego; błędne dane przechodzą dalej jako „Faktura” i psują obliczenia daleko od źródła
(napis `"123.45"` w polu `kwota_brutto` skleja się zamiast dodawać się).

Dobrze: reguły ast-grep z `assets/ast-grep/` zamieniają wzorzec we wszystkich plikach i blokują nowe
wystąpienia; po zmianie kompilator wskazuje zbędny import typu. Przykład w
`references/przyklady-wygenerowany-kod-w-potoku.md`.

## 6. Ostrzeżenia generatora na stderr zignorowane

quicktype kończy z kodem 0 także wtedy, gdy napisał `Issue in line N: The only value for this in the
input is null` i zostawił `interface{}` albo `any` w typie. Agent czytający tylko kod wyjścia oddaje
typ, który niczego nie opisuje.

Dobrze: `zbuduj-typy.sh` zatrzymuje się z kodem 1 na każdym `Issue in line`. Rozwiązanie to więcej
próbek z wartością w tym polu albo poprawka z typem.

## 7. Python: cichy zamach na typy napisów

Dla Pythona quicktype zamienia napisy złożone z cyfr w `int`, `"true"` w `bool`, napisy z UUID w `UUID`,
a datę `RRRR-MM-DD` w `datetime`. Numer lokalu `"12"` staje się liczbą, a `"12A"` z następnej odpowiedzi
kończy się `AssertionError`. W TypeScript i Go to samo pole zostaje napisem, więc dwa języki jednego
kontraktu rozjeżdżają się.

Dobrze: `--no-integer-strings --no-boolean-strings --no-uuids --no-date-times` (w `zbuduj-typy.sh`
domyślnie), a daty i liczby zapisane napisem opisuje poprawka.

## 8. Nazwy wygenerowane „z pogody”

Wspólna klasa dla `sprzedawca` i `nabywca` dostała nazwę `Wca` (wspólna końcówka), elementy tablicy
`pozycje` nazwę `Pozycje` (liczba mnoga), a wolne pola `nazwa` i `uwagi` typy `Nazwa` i `Uwagi`. Nazwy
trafiają do interfejsu aplikacji i do kodu klientów.

Dobrze: sekcja `nazwy` w poprawkach; nazwa opisuje pojęcie z dziedziny (`Podmiot`, `Pozycja`), nie
ma przedrostków wersji ani znaczników `Enhanced`, `New`.

## 9. Kod wygenerowany w mierniku jakości

W projekcie próbnym model wygenerowany (246 wierszy) dał w `danaco-quality-check --jakosc`: pokrycie zmian
**66,3%** (130 z 196), 18 z 45 zabitych mutantów (**40%**), 25 przeżytych mutantów w pliku, którego
nikt nie pisał, i błędy lintu. Własny kod (13 wierszy) miał 100% pokrycia. Agent ma wtedy dwie złe
drogi: pisać testy wygenerowanego kodu albo obniżyć progi.

Dobrze: `ignoruj = ["*.gen.ts", "*_gen.py", "*_gen.go", "*_gen.rs"]` w `.quality-check.toml` w osobnym
commicie z powodem (po wpisie: 100% pokrycia, 14 z 14 mutantów). Testuj kod, który z wygenerowanego korzysta, a
poprawność samego generatora sprawdzaj pomiarem odrzuceń, schematem i `--sprawdz`.

## 10. Zły generator dla źródła

Próbki JSON, gdy istnieje specyfikacja OpenAPI, tracą ścieżki, kody błędów, wymagane pola, wyliczenia i
opisy. Odwrotnie: OpenAPI wymyślone po fakcie z jednej odpowiedzi to ten sam błąd nr 1 w szerszej
formie. Zasada: **generator pasuje do artefaktu, który jest źródłem prawdy** (`references/wybor-generatora.md`).

## 11. Konwerter ścisły tam, gdzie wystarczy tolerancyjny

Domyślny konwerter TypeScript odrzuca odpowiedź z **nowym polem** („Invalid value for key `nowe_pole`”).
Dostawca dodaje pole, a konsument pada. Wersja tolerancyjna (`--runtime-typecheck-ignore-unknown-properties`)
przyjmuje nowe pola i dalej pilnuje typów znanych.

Dobrze: tolerancyjny konwerter w kodzie produkcyjnym, ścisły (domyślny) w testach kontraktu, które mają
głośno zgłaszać każdą zmianę, oraz `roznica-schematow.py` w CI, żeby zmiana nie była niespodzianką.

## 12. Regeneracja z nowych próbek bez porównania

Nowe próbki dały nowy schemat i nowe typy, a diff w repozytorium to 200 wierszy wygenerowanego kodu,
których nikt nie czyta. Zmiana kontraktu (np. kwota jako napis) przeszła niezauważona.

Dobrze: przed zatwierdzeniem `scripts/roznica-schematow.py stary.json nowy.json` pokazuje kilka
wierszy po polsku (`ZMIANA TYPU Faktura.kwota_brutto: number -> number | string`); dopiero decyzja
(błąd dostawcy czy nowy format) przesądza, czy regenerujesz.

## 13. Dane osobowe w próbkach

Zapisane odpowiedzi produkcyjne trafiają do repozytorium razem z NIP-ami, adresami i e-mailami.
Dobrze: zamień wartości na wymyślone przed zapisem, zachowując kształt; poprawki mają wzorce, więc
zbyt skrócony NIP wyjdzie przy walidacji.

## 14. Oddanie bez uruchomienia

„Typy wygenerowane” bez kompilacji, bez pomiaru i bez próbnego odczytu świeżej odpowiedzi to deklaracja,
nie dowód. Minimum przed oddaniem: kompilator (`tsc --noEmit`, `go vet`, import w Pythonie, `cargo
check`), pomiar odrzuceń na świeżych odpowiedziach i `--sprawdz`. Lista kontrolna: `references/kryteria-jakosci.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/bledy-typowe-agenta.md`
