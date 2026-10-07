---
skill: depcruise-fmt
danaco-id: danaco-id-0686
program: depcruise-fmt
plik: references/wynik-json-ci-i-pulapki.md
temat: "depcruise-fmt: zapis wyniku JSON poleceniem depcruise, przepływ analiza raport graf w CI, typowe błędy, powiązane programy depcruise dot depcruise-wrap-stream-in-html"
---

# Wynik JSON, CI i pułapki depcruise-fmt

**Kiedy czytać ten plik.** Sięgnij po niego, gdy zapisujesz wynik JSON do dalszej obróbki, budujesz w CI raport HTML z zapisanej analizy, program kończy się błędem parsowania albo graf jest nieczytelny. Fakty z rejestru (zweryfikowano 2026-10-01) i opisu pakietu depcruise.

## Zapis wyniku JSON

```
depcruise src --config .dependency-cruiser.js -T json > wynik.json
```

- Plik `wynik.json` jest jedynym wejściem dla `depcruise-fmt`.
- Analiza trwa raz; kolejne widoki powstają z pliku bez ponownego skanu kodu.
- Zapisuj plik w katalogu projektu lub w `$TMPDIR`.

## Przepływ w CI

1. `depcruise src -T json > wynik.json` wykonuje analizę.
2. `depcruise-fmt wynik.json -T err-html -f raport.html` przygotowuje raport do przeglądu.
3. `depcruise-fmt wynik.json -T mermaid --collapse 2 -f zaleznosci.mmd` przygotowuje graf do dokumentacji.
4. `depcruise-fmt wynik.json -T err -e` zwraca kod błędu przy naruszeniach i zatrzymuje proces.
5. Artefakty (`wynik.json`, raport, graf) zostają przy buildzie.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd parsowania wejścia | plik nie jest JSON z `depcruise -T json` | zapisz wynik poleceniem `depcruise … -T json` |
| kod wyjścia 0 mimo naruszeń | brak opcji `-e` | dodaj `-e` |
| wynik na ekranie zamiast w pliku | brak `-f` | dodaj `-f PLIK` |
| graf mermaid lub dot nieczytelny | za dużo modułów | `--collapse` albo `--focus` |
| brak obrazu | program nie rysuje | potok do `dot -T svg` |
| pusty graf po filtrze | wzorzec nie pasuje do ścieżek | sprawdź wzorzec względem ścieżek w JSON |

## Powiązane programy

| Program | Zastosowanie |
|---|---|
| `depcruise` | analiza kodu i kontrola reguł, źródło pliku JSON |
| `depcruise-baseline` | zapis znanych naruszeń |
| `dot` | obrazy z grafów `dot` |
| `depcruise-wrap-stream-in-html` | alias pakietu do opakowania strumienia w HTML |
| `d2` | rysowanie grafów w języku D2 |

## Kontrola artefaktów

1. Plik `wynik.json` istnieje i nie jest pusty.
2. Raport HTML i graf powstały po bieżącej analizie, a nie po poprzedniej.
3. Graf przeznaczony do dokumentacji jest czytelny przy zadanym `--collapse`.
4. Kod wyjścia kroku z `-e` zatrzymuje proces przy naruszeniach.
5. Artefakty są dołączone do buildu i opisane w raporcie dostawy.

## Wiele widoków z jednej analizy

Jedna analiza dużego projektu może zasilić kilka dokumentów: raport HTML dla zespołu, graf warstw dla dokumentacji architektury i graf pojedynczej funkcji dla zgłoszenia zmiany. Każdy widok powstaje z tego samego pliku `wynik.json` innymi opcjami `-T`, `--focus` i `--collapse`, więc zebranie wyników nie powtarza kosztownej analizy kodu.

## Miejsce zapisu

Pliki wynikowe i raporty zapisuj w katalogu projektu lub w `$TMPDIR`. Katalog domowy jest zamknięty do zapisu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise-fmt` · danaco-id-0686 · plik `references/wynik-json-ci-i-pulapki.md`
