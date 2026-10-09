---
name: odmiana
description: "odmiana odmienia polskie frazy przez siedem przypadków i liczby w Morfeuszu 2: zgoda przymiotnika z rzeczownikiem, homonimy (ekspresu, nie ekspresa), liczebniki (5 produktów), wołacz (Pani Anno); nazwy marek zostają nieodmienione. Przyjmuje frazę nominalną albo plik fraz, zwraca tabelę lub pojedynczą formę, także w JSON. Sięgaj po ten skill, gdy zlecenie brzmi: odmień nazwę produktu lub kategorii w szablonie, 5 produkt czy produktów, zgoda liczebnika, wołacz w mailu, masowa odmiana listy fraz, nazwa firmy w dopełniaczu. Synonimy w odpowiedniej formie daje synonimy, a połączenia wyrazowe kolokacje."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program odmiana: warsztat-copy Danaco; Morfeusz 2 i SGJP: BSD-2-Clause; wordfreq: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie odmiana; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0424
  program: odmiana
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# odmiana — nazwy produktów, liczebniki i wołacz w poprawnej polszczyźnie

## 1. Do czego służy i kiedy go użyć

`odmiana` odmienia polskie frazy przez siedem przypadków i dwie liczby, korzystając z Morfeusza 2 (słownik SGJP). Zachowuje
zgodę przymiotnika z rzeczownikiem, wybiera właściwy homonim („ekspresu”, a nie „ekspresa”), obsługuje liczebniki („5
produktów”) i wołacz („Pani Anno”), a nazwy marek zostawia nieodmienione. Program działa lokalnie, więc tekst klienta nie
wychodzi z serwera.

Użyj `odmiana`, gdy:

- nazwa produktu lub kategorii ma stanąć w innym przypadku w szablonie;
- trzeba dobrać formę przy liczebniku: „2 nowe kolory”, „5 produktów”;
- w e-mailu potrzebny jest wołacz imienia: „Pani Anno”;
- trzeba odmienić całą listę fraz do szablonów (kategorie sklepu, nazwy firm).

Wejście: fraza nominalna albo plik fraz. Wyjście: formy tekstowo albo JSON.

## 2. Kiedy innego programu

| Pytanie | Program |
|---|---|
| synonimy w odpowiedniej formie | `synonimy` |
| z czym łączy się słowo, kolokacje | `kolokacje` |
| lematy i analiza morfologiczna słów | `python-tekst-pl` |
| dynamiczny tekst w skrypcie Pythona | `python-copy` (funkcje `odmien_fraze`, `z_liczebnikiem`) |
| rymy i rytm | skill `copy-slogany-naglowki` |
| redakcja całego tekstu | skill `copy-redakcja` |
| pisownia i interpunkcja | `languagetool` |

## 3. Instalacja, ścieżki i wersja

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/odmiana` |
| wersja | 1.0 (warsztat-copy z 1 października 2026) |
| program | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/` (`odmiana_cli.py`, biblioteka `copylib/`) |
| środowisko | uv, Python 3.12, morfeusz2 1.99.15, wordfreq 3.1.1 |
| zależności | Morfeusz 2 (SGJP), wordfreq |
| test działania | `odmiana "darmowa dostawa" -p dop \| grep -q "darmowej dostawy"` |
| czas zapytania | około 0,3 s |

Zapis wyników kieruj do katalogu roboczego lub projektu. Program korzysta z danych w
`/danaco-nexus/danaco-programs/tresci/warsztat-copy/` (tylko do odczytu).

## 4. Opcje

| Opcja | Działanie |
|---|---|
| `"FRAZA"` | tabela siedmiu przypadków, liczba pojedyncza i mnoga |
| `-p PRZYPADEK` | jedna forma: `mian/m`, `dop/d`, `cel/c`, `bier/b`, `narz/n`, `miejsc/ms`, `wol/w` (albo `nom`, `gen`, `dat`, `acc`, `inst`, `loc`, `voc`) |
| `--lp` | tylko liczba pojedyncza |
| `--lm` | tylko liczba mnoga |
| `--liczba N` | fraza z jednym liczebnikiem, także ułamkowym (`2,5`) |
| `--liczby 1,2,5` | fraza z kilkoma liczebnikami |
| `--plik frazy.txt` | wiele fraz (jedna w wierszu), razem z `-p` i `--json` |
| `--json` | wynik maszynowy |

Przypadki: mianownik (M.), dopełniacz (D.), celownik (C.), biernik (B.), narzędnik (N.), miejscownik (Ms.), wołacz (W.).

## 5. Tabela odmiany

`odmiana "ekspres do kawy"` zwraca:

```
  M.  ekspres do kawy     ekspresy do kawy
  D.  ekspresu do kawy    ekspresów do kawy
  C.  ekspresowi do kawy  ekspresom do kawy
  B.  ekspres do kawy     ekspresy do kawy
  N.  ekspresem do kawy   ekspresami do kawy
  Ms. ekspresie do kawy   ekspresach do kawy
  W.  ekspresie do kawy   ekspresy do kawy
```

Narzędzie wybiera właściwy homonim („ekspresu”, nie „ekspresa” jak pociąg lub posłaniec) i zostawia dopełnienie („do kawy”)
bez zmian. Inne sprawdzone odmiany: „nowa kolekcja jesienna” w dopełniaczu to „nowej kolekcji jesiennej”, „świeżo palona kawa” w
bierniku to „świeżo paloną kawę”, „Biuro Rachunkowe Nowak” w narzędniku to „Biurem Rachunkowym Nowak” (nazwisko po nazwie
pospolitej zostaje).

## 6. Dobór przypadka w szablonie

| Miejsce w tekście | Przypadek | Przykład |
|---|---|---|
| „bez…”, „brak…”, „do…”, „dla…” | dopełniacz (`-p dop`) | darmowej dostawy |
| „dzięki…”, „przyglądając się…” | celownik (`-p cel`) | dzięki nowej kolekcji |
| „zamów…”, „wybierz…”, „kup…” | biernik (`-p bier`) | świeżo paloną kawę |
| „z…”, „za pomocą…” | narzędnik (`-p narz`) | z ekspresem do kawy |
| „o…”, „w…”, „przy…” | miejscownik (`-p ms`) | o ekspresie do kawy |
| zwrot do osoby | wołacz (`-p wol`) | Pani Anno |

### 6.1. Pytania przypadków (ściągawka)

| Przypadek | Skrót w `-p` | Pytanie | Typowe zastosowanie w tekście sprzedażowym |
|---|---|---|---|
| mianownik | `mian`, `m` | kto? co? | nagłówek, nazwa kategorii |
| dopełniacz | `dop`, `d` | kogo? czego? | „bez opłat”, „do kawy”, „dla klientów” |
| celownik | `cel`, `c` | komu? czemu? | „dzięki kolekcji”, „przyglądając się ofercie” |
| biernik | `bier`, `b` | kogo? co? | „zamów kawę”, „wybierz kolor” |
| narzędnik | `narz`, `n` | z kim? z czym? | „z ekspresem”, „za pomocą aplikacji” |
| miejscownik | `miejsc`, `ms` | o kim? o czym? | „o produkcie”, „w sklepie” |
| wołacz | `wol`, `w` | o! | „Pani Anno”, „kliencie” |

### 6.2. Scenariusze zleceń

| Zlecenie | Polecenie |
|---|---|
| „nazwa produktu w dopełniaczu do szablonu” | `odmiana "NAZWA" -p dop` |
| „wszystkie przypadki jednej frazy” | `odmiana "NAZWA"` |
| „koszyk: 1, 2, 5 produktów” | `odmiana "produkt" --liczby 1,2,5` |
| „wołacz do maila” | `odmiana "Pani Anna" -p wol` |
| „lista kategorii w miejscowniku” | `odmiana --plik kategorie.txt -p ms` |
| „wynik do skryptu” | `odmiana --plik frazy.txt -p dop --json` |
| „czasownik zgodny z liczbą sztuk” | `python3 scripts/forma-liczebnika.py N Forma1 Forma2 Forma3` |

### 6.3. Przykłady zdań szablonowych

| Szablon | Dane | Wynik |
|---|---|---|
| „Zamów {B}.” | świeżo palona kawa | Zamów świeżo paloną kawę. |
| „Bez {D}.” | darmowa dostawa | Bez darmowej dostawy. |
| „Dzięki {C}…” | nowa kolekcja jesienna | Dzięki nowej kolekcji jesiennej… |
| „Pracujemy z {N}.” | ekspres do kawy | Pracujemy z ekspresem do kawy. |
| „Zostało {liczba} {forma}” | 3 sztuki | Zostały 3 sztuki. |
| „Drogi {W},” | Pan Tomasz | Drogi Panie Tomaszu, |

W szablonach zawsze sprawdzaj nie tylko rzeczownik, ale też zgodę rodzaju i liczby w całym zdaniu.

## 7. Procedura: szablon opisu z odmianą nazw

1. Zbierz nazwy w mianowniku liczby pojedynczej, jedna w wierszu (`kategorie.txt`). Marka zostaje po rzeczowniku pospolitym.
2. Zdecyduj, w jakim przypadku nazwa stoi w każdym miejscu szablonu (sekcja 6).
3. Odmień listę: `odmiana --plik kategorie.txt -p ms`, a dla maszynowego wyniku dodaj `--json`.
4. Dla liczebników użyj `--liczby` (koszyk) albo `scripts/forma-liczebnika.py` (orzeczenie).
5. Sprawdź wyrywkowo homonimy i nazwy obce (sekcja 9).
6. Zapisz szablon i wynik próbnej generacji dla kilku produktów.
7. Przejrzyj wynik pod kątem zgody rodzaju i liczby w całym zdaniu, nie tylko w nazwie.

## 8. Przepisy

Przepisy uruchamiane używają programu `odmiana` i skryptu `$SKILL_DIR/scripts/forma-liczebnika.py`. Oczekiwane wartości
pochodzą z wyników sprawdzonych 1 października 2026.

**Przepis 1. Test działania programu**

```bash przepis
odmiana "darmowa dostawa" -p dop | grep -q "darmowej dostawy" && echo dziala
# oczekiwane: dziala
```

**Przepis 2. Tabela odmiany nazwy produktu**

```bash przepis
odmiana "ekspres do kawy"
# oczekiwane: ekspresu do kawy
# oczekiwane: ekspresowi do kawy
# oczekiwane: ekspresem do kawy
# oczekiwane: ekspresie do kawy
```

Program wybiera homonim „ekspresu” (urządzenie) i zostawia dopełnienie „do kawy” bez zmian.

**Przepis 3. Nazwa kategorii w dopełniaczu**

```bash przepis
odmiana "nowa kolekcja jesienna" -p dop
# oczekiwane: nowej kolekcji jesiennej
```

**Przepis 4. Fraza z przysłówkiem w bierniku**

```bash przepis
odmiana "świeżo palona kawa" -p bier
# oczekiwane: świeżo paloną kawę
```

**Przepis 5. Nazwa firmy z nazwiskiem**

```bash przepis
odmiana "Biuro Rachunkowe Nowak" -p narz
# oczekiwane: Biurem Rachunkowym Nowak
```

Nazwisko po nazwie pospolitej zostaje bez zmian.

**Przepis 6. Marka po rzeczowniku pospolitym**

```bash przepis
odmiana "ekspres Aroma 3000" -p narz
# oczekiwane: ekspresem Aroma 3000
```

Marka zostaje nieodmieniona, a odmienia się rzeczownik pospolity przed nią. Zasada redakcyjna: przed nazwą obcą stawiaj
rzeczownik pospolity („z ekspresem Aroma 3000”, „w aplikacji Fakturownia”).

**Przepis 7. Liczebniki przy nazwie produktu**

```bash przepis
odmiana "nowy produkt" --liczby 1,2,5,12,22,25
# oczekiwane: 1 nowy produkt
# oczekiwane: 2 nowe produkty
# oczekiwane: 5 nowych produktów
# oczekiwane: 12 nowych produktów
# oczekiwane: 22 nowe produkty
# oczekiwane: 25 nowych produktów
```

**Przepis 8. Liczebnik przy rzeczowniku męskoosobowym**

```bash przepis
odmiana "zadowolony klient" --liczby 1,2,5,22
# oczekiwane: 1 zadowolony klient
# oczekiwane: 2 zadowolonych klientów
# oczekiwane: 22 zadowolonych klientów
```

Poprawne są też „dwaj zadowoleni klienci” i „dwóch zadowolonych klientów”; program podaje formę z dopełniaczem.

**Przepis 9. Liczba ułamkowa**

```bash przepis
odmiana "litr" --liczba 2,5
# oczekiwane: 2,5 litra
```

Po liczbie ułamkowej rzeczownik stoi w dopełniaczu liczby pojedynczej („2,5 litra”, „1,5 kg”).

**Przepis 10. Wołacz imienia**

```bash przepis
odmiana "Anna" -p wol
# oczekiwane: Anno
```

**Przepis 11. Wołacz po zwrocie grzecznościowym**

```bash przepis
odmiana "Pan Tomasz" -p wol
odmiana "Pani Katarzyna" -p wol
# oczekiwane: Panie Tomaszu
# oczekiwane: Pani Katarzyno
```

W zwrocie z „Pan” lub „Pani” imię stoi w wołaczu: „Szanowna Pani Anno”, „Drogi Panie Tomaszu”.

**Przepis 12. Celownik i dopełniacz po tytule**

```bash przepis
odmiana "Pan Tomasz" -p dop
odmiana "Pan Tomasz" -p cel
# oczekiwane: Pana Tomasza
# oczekiwane: Panu Tomaszowi
```

**Przepis 13. Tytuł i nazwisko przy kobiecie są nieodmienne**

```bash przepis
odmiana "Pani profesor Nowak" -p dop
# oczekiwane: Pani profesor Nowak
```

**Przepis 14. Wołacz rzeczownika pospolitego**

```bash przepis
odmiana "klient indywidualny" -p wol
# oczekiwane: kliencie indywidualny
```

**Przepis 15. Lista kategorii z pliku**

```bash przepis
printf '%s\n' 'buty trekkingowe' 'kurtka puchowa' 'plecak turystyczny' > kategorie.txt
odmiana --plik kategorie.txt -p ms
# oczekiwane: kurtce puchowej
# oczekiwane: plecaku turystycznym
```

Plik zawiera jedną frazę w wierszu. Wynik to forma miejscownika dla każdej z nich.

**Przepis 16. Tylko liczba pojedyncza albo mnoga**

```bash przepis
odmiana "ekspres do kawy" --lp | grep -q "ekspresów" || echo lp-bez-liczby-mnogiej
odmiana "ekspres do kawy" --lm | grep -q "ekspresu do kawy" || echo lm-bez-liczby-pojedynczej
# oczekiwane: lp-bez-liczby-mnogiej
# oczekiwane: lm-bez-liczby-pojedynczej
```

**Przepis 17. Skrót przypadka i pełna nazwa dają ten sam wynik**

```bash przepis
[ "$(odmiana "ekspres do kawy" -p d)" = "$(odmiana "ekspres do kawy" -p dop)" ] && echo skroty-rowne
[ "$(odmiana "ekspres do kawy" -p gen)" = "$(odmiana "ekspres do kawy" -p dop)" ] && echo angielskie-rowne
# oczekiwane: skroty-rowne
# oczekiwane: angielskie-rowne
```

**Przepis 18. Wynik w formacie JSON**

```bash przepis
odmiana "ekspres do kawy" --json | python3 -c "import json,sys; json.load(sys.stdin); print('json-poprawny')"
# oczekiwane: json-poprawny
```

**Przepis 19. Orzeczenie zgodne z liczebnikiem**

```bash przepis
for n in 1 2 3 5 12 22 25 101; do
  python3 $SKILL_DIR/scripts/forma-liczebnika.py "$n" Została Zostały Zostało | tr '\n' ' '
done
echo
# oczekiwane: Została Zostały Zostały Zostało Zostało Zostały Zostało Zostało
```

Reguła: 1 daje formę pierwszą; końcówka 2–4 (poza 12–14) formę drugą; pozostałe, w tym 0, 5–21, 25 i 101, formę trzecią.

**Przepis 20. Ułamek wymaga jawnej formy**

```bash przepis
python3 $SKILL_DIR/scripts/forma-liczebnika.py 2,5 Został Zostały Zostało 2>&1 | head -n 1
python3 $SKILL_DIR/scripts/forma-liczebnika.py 2,5 Został Zostały Zostało --ulamek Zostało
# oczekiwane: liczba ułamkowa wymaga opcji --ulamek
# oczekiwane: Zostało
```

**Przepis 21. Lista fraz z pliku jako JSON**

```bash przepis
printf '%s\n' 'kurtka puchowa' 'plecak turystyczny' > kategorie.txt
odmiana --plik kategorie.txt -p dop --json | python3 -c "import json,sys; json.load(sys.stdin); print('json-poprawny')"
# oczekiwane: json-poprawny
```

Wynik w JSON nadaje się do wczytania w skrypcie generującym opisy produktów albo feed.

**Przepis 22. Odmiana w pętli po liście produktów**

```bash przepis
printf '%s\n' 'ekspres do kawy' 'młynek ręczny' 'dzbanek do mleka' > produkty.txt
while IFS= read -r produkt; do odmiana "$produkt" -p narz; done < produkty.txt
# oczekiwane: ekspresem do kawy
# oczekiwane: młynkiem ręcznym
# oczekiwane: dzbankiem do mleka
```

Zapytanie trwa około 0,3 s, więc dla kilkudziesięciu produktów pętla jest wystarczająca; dla setek użyj `--plik`.

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `odmiana` zostawia słowo bez zmian | marka, nazwa obca lub nieznana | rzeczownik pospolity przed nazwą |
| zła odmiana homonimu („zamek”) | wybrany homonim o częstszej formie | fraza z określeniem („zamek błyskawiczny”) |
| „5 produkt” w szablonie | liczebnik bez reguły | `--liczby` albo `scripts/forma-liczebnika.py` |
| czasownik nie zgadza się z liczebnikiem | tylko rzeczownik odmieniony | klasa liczebnika dla orzeczenia (przepis 19) |
| „Pani Anna” w formalnym mailu | mianownik zamiast wołacza | `-p wol`, kolumna `imie_wolacz` |
| wołacz nazwiska brzmi sztywno | „Panie Nowaku” | „Panie Tomaszu” albo „Szanowny Panie” |
| ułamek z rzeczownikiem w liczbie mnogiej | „2,5 litry” | „2,5 litra” (dopełniacz liczby pojedynczej) |
| plik fraz zawiera puste wiersze | pusty wiersz zamiast frazy | usuń puste wiersze |
| fraza w liczbie mnogiej na wejściu | program zakłada frazę nominalną | podaj mianownik liczby pojedynczej |
| tytuł i nazwisko męskie przy kobiecie odmienione | błędna oczekiwana reguła | tytuł i nazwisko pozostają nieodmienne |

### 9.1. Czego nie robić

- Nie wpisuj w szablonie „produkt(y/ów)”: policz klasę liczebnika i wybierz jedną poprawną formę.
- Nie odmieniaj ręcznie nazw, które program zna: ręczna odmiana zwykle ma błąd w homonimach.
- Nie odmieniaj nazw marek zmieniających znak towarowy; postaw przed nimi rzeczownik pospolity.
- Nie zakładaj, że wołacz jest zawsze wskazany: w luźnym tonie mianownik bywa dopuszczalny.
- Nie ufaj wynikowi dla frazy w liczbie mnogiej podanej jako mianownik pojedynczy.
- Nie generuj tekstów dla klienta bez wyrywkowej kontroli kilku produktów z liczebnikami 12, 22 i 25.
- Nie zapisuj wyniku bez listy fraz źródłowych: bez nich nie odtworzysz błędu.

### 9.2. Procedura kontroli gotowego szablonu

1. Wybierz do próby kilka produktów o różnym rodzaju gramatycznym (rodzaj męski, żeński, nijaki) i liczbie.
2. Wygeneruj teksty i przeczytaj je jak klient, nie jak programista.
3. Sprawdź zgodę przymiotnika, rzeczownika i orzeczenia w całym zdaniu.
4. Sprawdź liczebniki graniczne: 1, 2, 4, 5, 12, 14, 22, 25, 101.
5. Sprawdź nazwy obce i marki oraz zwroty do osoby (wołacz).
6. Sprawdź interpunkcję wokół wstawionych fraz: odmiana nie poprawia przecinków.
7. Zapisz wynik próbnej generacji razem z szablonem.

### 9.3. Dodatkowe pytania

**Czy program odmienia całe zdania?**
Nie. Odmienia frazy nominalne; zdanie budujesz w szablonie, wstawiając odmienione frazy.

**Co oznaczają skróty `m`, `d`, `c`, `b`, `n`, `ms`, `w`?**
To mianownik, dopełniacz, celownik, biernik, narzędnik, miejscownik i wołacz (sekcja 6.1).

**Czy mogę użyć angielskich nazw przypadków?**
Tak: `nom`, `gen`, `dat`, `acc`, `inst`, `loc`, `voc` działają tak samo jak polskie skróty (przepis 17).

**Dlaczego „2 klientów”, a nie „2 klienci”?**
Dla rzeczowników męskoosobowych program podaje formę z dopełniaczem; „dwaj klienci” jest poprawne w stylu uroczystym.

## 10. Weryfikacja wyniku

1. Zgoda przymiotnika z rzeczownikiem w całej frazie.
2. Właściwy homonim (urządzenie, a nie pociąg).
3. Marka po rzeczowniku pospolitym i nieodmieniona.
4. Rzeczownik i orzeczenie zgodne z liczebnikiem (1, 2–4, 5 i więcej, ułamki).
5. Wołacz tylko w formalnym zwrocie do osoby, w tonie zgodnym z kartą marki.
6. Wyrywkowa kontrola wygenerowanych zdań z kilkoma produktami, w tym z liczebnikami 12, 22 i 25.
7. Wynik zapisany z listą fraz źródłowych, żeby można go odtworzyć.

## 11. Pytania, które padają najczęściej

**Jak odmienić nazwę, której program nie zna?**
Postaw przed nazwą rzeczownik pospolity i odmieniaj jego. Nazwę własną zostaw w mianowniku.

**Czy mogę podać frazę w liczbie mnogiej?**
Podaj mianownik liczby pojedynczej. Liczbę mnogą dostaniesz w tabeli.

**Co zrobić z liczebnikami większymi niż sto?**
Reguła dotyczy ostatnich cyfr: 101 to „101 produktów”, a 102 to „102 produkty”. Skrypt `forma-liczebnika.py` liczy poprawnie.

**Jak odmienić wiele fraz naraz?**
`odmiana --plik frazy.txt -p PRZYPADEK`, a dla wyniku do skryptu `--json`.

**Czy tekst klienta wychodzi z serwera?**
Nie. Program działa lokalnie.

## 12. Łączenie z innymi programami

- `synonimy`: zamiennik słowa w odpowiedniej formie.
- `kolokacje`: sprawdzenie, czy połączenie wyrazowe jest naturalne.
- `python-copy`: te same funkcje w skryptach (szablony, feedy produktowe).
- `python-tekst-pl`: lematy i analiza morfologiczna.
- `languagetool`: pisownia i interpunkcja gotowego tekstu.

## 13. Licencja programu

Morfeusz 2 i słownik SGJP: BSD-2-Clause. wordfreq: Apache-2.0. Program `odmiana` jest częścią warsztatu copy Danaco.
Wyniki odmiany są zwykłym tekstem klienta bez ograniczeń licencyjnych.

## 14. Pliki paczki

- `references/liczebniki-wolacz-marki.md` — sięgnij przy budowie szablonów: reguła liczebnika, orzeczenie, ułamki, wołacz po tytułach, nazwy marek, homonimy i dobór przypadka.
- `scripts/forma-liczebnika.py` — wybiera formę rzeczownika lub czasownika zgodną z liczebnikiem; użyj w szablonach dynamicznych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `odmiana` · danaco-id-0424 · plik `SKILL.md`
