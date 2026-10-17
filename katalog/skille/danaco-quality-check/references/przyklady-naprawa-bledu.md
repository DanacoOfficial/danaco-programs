---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/przyklady-naprawa-bledu.md
temat: "Rozpracowany przykład naprawy błędu w Go: test regresji czerwony przed poprawką, poprawka, test kodujący błąd, kontrola przed scaleniem"
---

# Przykład: naprawa błędu z dowodem

Kiedy czytać ten plik: przy każdym zleceniu typu „napraw”, „nie działa”, „źle liczy”. Pokazuje kolejność, w której
każdy krok daje liczbę, a naprawa nie opiera się na przekonaniu. Projekt: `scripts/projekt-probny.sh KATALOG blad go`
(zatwierdzony błąd i niezatwierdzony test regresji).

## Zgłoszenie

„Odsetki naliczają się już w dniu terminu płatności. W dniu terminu opóźnienie powinno wynosić 0 dni, dzień po terminie 1.”

## Stan zastany

```go
// DniOpoznienia zwraca liczbę pełnych dni po terminie płatności.
func DniOpoznienia(termin, dzis time.Time) int {
	if dzis.Before(termin) {
		return 0
	}
	return int(dzis.Sub(termin).Hours()/24) + 1
}
```

Istniejący test przechodzi: dla terminu 1 października i dnia 11 października oczekuje `11` dni.

## Krok 1: odtwórz błąd testem

Dwa testy z wymagania (nie z kodu): w dniu terminu `0`, dzień po terminie `1`. Nie dotykam kodu produkcyjnego.

```
$ kontrola
  === RUN   TestDniOpoznieniaWDniuTerminu
      termin_regresja_test.go:11: w dniu terminu opóźnienie to 1 dni, oczekiwano 0
  --- FAIL: TestDniOpoznieniaWDniuTerminu (0.00s)
  === RUN   TestDniOpoznieniaDzienPoTerminie
      termin_regresja_test.go:19: dzień po terminie to 2 dni, oczekiwano 1
  --- FAIL: TestDniOpoznieniaDzienPoTerminie (0.00s)
    NIEUDANY przyklad/faktury/faktury.TestDniOpoznieniaWDniuTerminu
    NIEUDANY przyklad/faktury/faktury.TestDniOpoznieniaDzienPoTerminie
WYNIK: BLAD (go:go test)  [kod 1]
```

To jest dowód 1: błąd odtworzony, dwa testy czerwone, komunikaty wskazują przyczynę (`+ 1`). Zapisuję tę liczbę do raportu
(„2 nieudane przed poprawką”). Gdyby oba testy przeszły, nie odtworzyłem błędu i poprawka byłaby zgadywaniem.

## Krok 2: poprawka minimalna

```go
return int(dzis.Sub(termin).Hours() / 24)
```

Jedna zmiana, bez „przy okazji”. Uruchomienie:

```
$ kontrola
    NIEUDANY przyklad/faktury/faktury.TestDniOpoznieniaPoTerminie
WYNIK: BLAD (go:go test)  [kod 1]
```

Nowe testy przeszły. Pada **stary** test, który oczekuje `11` dla dziesięciu dni po terminie.

## Krok 3: stary test, który kodował błąd

Rozstrzygnięcie według wymagań, nie według koloru paska: 1 października → 11 października to dziesięć pełnych dni po
terminie, więc `11` było błędem zapisanym w teście. Poprawiam oczekiwanie do `10` i **zapisuję to w raporcie**:
plik, stara i nowa wartość, źródło (zgłoszenie: „dzień po terminie to 1”).

`scripts/kontrola-oszustw.py` pokazuje taką zmianę jako uwagę, żebyś jej nie przeoczył:

```
UWAGA faktury/termin_test.go: usunięto lub zmieniono 1 asercji istniejących testów; uzasadnij z wymagań,
np.: if got := DniOpoznienia(termin, dzis); got != 11 {
```

Czego nie wolno: poprawić `11` na `10` dlatego, że kod teraz zwraca 10. Różnica między tymi dwoma powodami to różnica
między naprawą a dopasowaniem testu do błędu. Gdyby wymaganie dopuszczało 11 (liczenie włączające), poprawka kodu
byłaby błędem, a nie test.

## Krok 4: pomiar zmiany

```
$ danaco-quality-check --jakosc
  OK    go test: 1/1 pakietów, 4 testów, 0 pakietów z cache Go
  OK    go vet:
  OK    pokrycie zmian: 100.0% (1/1 linii, próg 100.0%)
  OK    mutacje zmian: 100.0% zabitych (3/3, próg 80.0%, 0.64 s, kontrola-tekst+overlay)
WYNIK: OK  [kod 0]
```

Zmieniona jest jedna linia, ma trzy mutanty (dzielenie na mnożenie, stała 24 na 25 i na 0) i wszystkie giną dzięki
przypadkowi dzień po terminie i przypadkowi dziesięć dni. Przypadek „w dniu terminu” chroni przed powrotem błędu `+ 1`.

## Krok 5: kontrola całości

```
$ scripts/przed-oddaniem.sh . --od HEAD
== kontrola obejść
UWAGA faktury/termin_test.go: usunięto lub zmieniono 1 asercji istniejących testów; ...
kontrola-oszustw: 0 ustaleń do uzasadnienia, 1 uwag
== danaco-quality-check --jakosc --od HEAD
WYNIK: OK (kod 0), powody: brak
LICZBY DO RAPORTU:
  go: testy 4/4, pokrycie zmian 100.0%, mutanty zabite 3/3 (100.0%), wydmuszki 0
== stan drzewa
bez artefaktów narzędzi
```

## Raport

```
Naprawa: DniOpoznienia liczyło o jeden dzień za dużo (+ 1 w wyrażeniu).
Test regresji: 2 nieudane przed poprawką (w dniu terminu: 1 zamiast 0; dzień po terminie: 2 zamiast 1), 0 po poprawce.
Zmienione oczekiwanie: termin_test.go, 11 -> 10 dla 10 dni po terminie; źródło: zgłoszenie (dzień po terminie = 1).
Kontrola (--od <BAZA>): testy 4/4, pokrycie zmian 100%, mutanty 3/3, wydmuszki 0.
Niesprawdzone: strefy czasowe i zmiana czasu (funkcja liczy różnicę w godzinach).
```

Ostatni wiersz nie jest ozdobą: `Hours()/24` dla dat w strefie ze zmianą czasu może dać o dzień mniej niż różnica dat
kalendarzowych. To obserwacja do zgłoszenia, nie do rozwiązania w tej zmianie.

## Co ten przebieg zastępuje

Bez kontroli naprawa wyglądałaby tak: zmiana `+ 1`, jeden test w dniu terminu, „działa”. Stary test z `11` pozostałby
niezauważony, jeśli nie byłby uruchamiany (albo agent pominąłby go jako „niezwiązany”), a kod zostałby zatwierdzony razem
z testem, który wymusza błąd. Kontrola w trzech miejscach dała dowód: czerwony test przed poprawką, czerwony stary test po
poprawce i pomiar mutacji zmienionej linii.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/przyklady-naprawa-bledu.md`
