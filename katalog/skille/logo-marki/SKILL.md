---
name: logo-marki
description: "Polecenie logo-marki wyszukuje logotypy marek w lokalnym indeksie 28,7 tys. znaków (12,9 tys. marek dozwolonych komercyjnie; zbiory cbi i VectorLogoZone ze znacznikiem NIEKOMERCYJNE, arcticons, brandico i entypo-social ze znacznikiem SA), a także w Wikidata i Wikimedia Commons, logo.dev i Brandfetch, i eksportuje SVG razem z plikiem licencji. Sięgaj po ten skill, gdy pada: logo partnera lub integracji, sekcja zaufali nam, logo metody płatności, logo technologii na stronie, brakuje logo w Iconify, logo marki w kolorze marki, czy logo wolno użyć komercyjnie, logo do makiety wewnętrznej."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Logotypy są znakami towarowymi właścicieli marek, a rysunki mają licencje zbiorów (Simple Icons CC0, gilbarbara, svgl i inne); licencję każdego eksportu opisuje plik zapisywany przez program obok SVG"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0580
  program: logo-marki
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.1"
---

# logo-marki

Skill programu `logo-marki`: wyszukiwarka i eksporter logotypów marek. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `logo-marki`

`logo-marki` znajduje logotyp marki i zapisuje go jako plik SVG razem z plikiem licencji. Źródłami są:

- lokalny indeks `/danaco-nexus/danaco-programs/zasoby/logotypy/indeks.tsv` (28,7 tys. marek; 12,9 tys. marek dozwolonych
  komercyjnie),
- zestawy Iconify (Simple Icons, gilbarbara, theSVG, selfh.st, Devicon i inne) oraz svgl,
- Wikidata i Wikimedia Commons (około 147 tys. elementów z logo, plik online),
- logo.dev i Brandfetch (tylko z kluczem, online).

Typowe zlecenia:

- sekcja integracji lub partnerów na stronie,
- logo metody płatności albo technologii,
- brak logo marki w Iconify pod znaną nazwą,
- logo do makiety wewnętrznej, gdy nie ma wersji komercyjnej.

Wejściem jest nazwa marki albo `--domena`. Wyjściem jest lista trafień albo plik SVG z plikiem licencji.

Czego `logo-marki` nie robi:

- nie przygotowuje logo własnego klienta od zera (to `danaco-ikona` i `inkscape`),
- nie zmienia kształtu logotypu,
- nie nadaje praw do znaku towarowego: licencja rysunku nie znosi znaku towarowego marki,
- nie działa online bez kluczy `LOGO_DEV_TOKEN` lub `BRANDFETCH_KLUCZ`.

## 2. Kiedy `logo-marki`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| logo marki lub technologii | `logo-marki` |
| ikona interfejsu (strzałka, dom, lupa) | `danaco-ikona` |
| logo własne klienta od zera | `inkscape`, `danaco-ikona` |
| optymalizacja SVG | `svgo` |
| rasteryzacja SVG do PNG | `resvg` |
| zestawy ikon przez API | `iconify-api` |
| flagi, mapy, ilustracje | skill `zasoby-stron-www` |

Zasada wyboru: gdy chodzi o rozpoznawalny znak konkretnej firmy, produktu lub technologii, użyj `logo-marki`;
gdy o symbol ogólny, użyj `danaco-ikona`.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `logo-marki` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/logo-marki` |
| indeks | `/danaco-nexus/danaco-programs/zasoby/logotypy/indeks.tsv` |
| zestawy Iconify | `/danaco-nexus/danaco-programs/zasoby/web/ikony/iconify` |
| zbiór niekomercyjny | `/danaco-nexus/danaco-programs/zasoby/tylko-niekomercyjnie/logotypy/vectorlogozone` |
| wersja programu | 1.1 |
| dziedzina w rejestrze | grafika |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| powiązane programy | `danaco-ikona`, `iconify-api`, `svgo`, `resvg` |

Gdzie działa:

- na `danaco-nexus` polecenie `logo-marki` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Biblioteka jest tylko do odczytu dla kont. Eksporty zapisuj w katalogu projektu (na przykład `public/logos`), a
pliki tymczasowe w `$TMPDIR`, nigdy w `~`.

## 4. Opcje

| Opcja | Znaczenie |
|---|---|
| nazwa marki (argument) | wyszukiwanie w indeksie lokalnym i w Wikidata |
| `--limit N` | liczba trafień |
| `--zrodlo Z` | tylko jeden zestaw, na przykład `simple-icons` |
| `--komercyjne` | tylko wyniki dozwolone komercyjnie |
| `--svg REF` | eksport SVG; REF to `iconify:<zestaw>:<nazwa>` albo ścieżka pliku SVG |
| `-o PLIK` | plik wyjściowy eksportu |
| `--kolor '#RRGGBB'` | nadaje logo kolor zamiast `currentColor` |
| `--online` | dodaje Wikimedia Commons (licencja pliku) |
| `--domena D` | logo po domenie przez logo.dev lub Brandfetch |
| `--pobierz URL` | pobranie pliku z Commons po adresie |
| `--licencja T` | tekst licencji zapisany obok pobranego pliku |

Bez klucza tryby `logo.dev` i `Brandfetch` nie działają: program wypisuje, gdzie klucz uzyskać, i korzysta z
indeksu lokalnego oraz Wikidata.

## 5. Jak czytać wynik

Wynik to lista trafień. Każde trafienie ma markę, zestaw źródłowy, referencję do eksportu, licencję i kolor marki.
Zasady czytania:

- Trafienia lokalne ustawiają się według jakości źródła; komercyjne są zawsze wyżej niż niekomercyjne.
- Znacznik [NIEKOMERCYJNE] oznacza zbiory cbi i VectorLogoZone, a [SA] zbiory arcticons, brandico i entypo-social.
- Referencję trafienia wklejasz do `--svg`.
- Kolor marki z wyniku podajesz opcją `--kolor`, gdy logo ma być kolorowe.

Opis źródeł, kolejności trafień i znaczników: `references/indeks-zrodla-i-licencje-logotypow.md`.

## 6. Zasady działania

1. Logo to znak towarowy: używaj go tylko do oznaczenia integracji, partnera lub technologii.
2. Do prac dla klienta dodawaj `--komercyjne`.
3. Eksport zawsze zapisuj w katalogu projektu razem z plikiem licencji.
4. Plik SVG z Simple Icons ma `currentColor`, więc przed użyciem w `<img>` nadaj kolor opcją `--kolor`.
5. Zmieniaj kolor tylko zgodnie z wytycznymi marki (kolumna `wytyczne`).
6. Tryb online używaj dopiero po wyczerpaniu źródeł lokalnych.
7. Klucze `LOGO_DEV_TOKEN` i `BRANDFETCH_KLUCZ` trzymaj w zmiennych środowiskowych, nigdy w plikach.
8. Sekcję „zaufali nam” buduj tylko z marek, które klient rzeczywiście obsługuje i które się zgodziły.

## 7. Skala indeksu

| Zbiór | Liczba |
|---|---|
| wpisy w indeksie lokalnym | 56 849 |
| marki lokalnie, razem | 28,7 tys. |
| marki dozwolone komercyjnie | 12,9 tys. (35 344 wpisy) |
| elementy Wikidata z logo | 147 262 |
| plik SVG w svgl | 1106 |
| VectorLogoZone (niekomercyjnie) | 3844 SVG, 1769 marek |

Pełne zestawienie: `references/indeks-zrodla-i-licencje-logotypow.md`.

## 8. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Przepisy
zapisują pliki w bieżącym katalogu i nie wymagają sieci ani kluczy. Każdy przepis jest samodzielny.

### Przepis 1: wyszukanie marki w indeksie lokalnym

```bash przepis
logo-marki allegro --limit 1 | tee allegro.txt
# oczekiwane: simple-icons
```

### Przepis 2: kilka trafień

```bash przepis
logo-marki allegro --limit 3 | tee trafienia.txt
wc -l trafienia.txt
# oczekiwane: allegro
```

W praktyce zapytanie o `allegro` z limitem 3 zwraca 4 trafienia lokalne.

### Przepis 3: tylko wyniki dozwolone komercyjnie

```bash przepis
logo-marki netflix --komercyjne | tee netflix.txt
grep -c -i 'NIEKOMERCYJNE' netflix.txt
# oczekiwane: 0
```

### Przepis 4: jeden zestaw

```bash przepis
logo-marki stripe --zrodlo simple-icons --limit 3 | tee stripe.txt
# oczekiwane: simple-icons
```

### Przepis 5: eksport SVG

```bash przepis
logo-marki --svg iconify:simple-icons:allegro -o allegro.svg
ls allegro.svg
# oczekiwane: allegro.svg
```

### Przepis 6: plik licencji obok eksportu

```bash przepis
logo-marki --svg iconify:simple-icons:allegro -o allegro.svg
ls | grep -i licencja
# oczekiwane: licencja
```

Program zapisuje plik z licencją obok każdego eksportu. Zostaw go w repozytorium projektu.

### Przepis 7: logo w kolorze marki

```bash przepis
logo-marki --svg iconify:simple-icons:allegro --kolor '#FF5A00' -o allegro-kolor.svg
grep -io '#ff5a00' allegro-kolor.svg | head -n 1 | tr 'A-Z' 'a-z'
# oczekiwane: #ff5a00
```

SVG z Simple Icons ma domyślnie `fill="currentColor"`, a po `--kolor` ma kolor marki.

### Przepis 8: logo ze zbioru svgl

```bash przepis
logo-marki --svg /danaco-nexus/danaco-programs/zasoby/web/ikony/svgl/vercel_dark.svg -o vercel.svg
ls vercel.svg
# oczekiwane: vercel.svg
```

### Przepis 9: wiele logo naraz skryptem

```bash przepis
sh $SKILL_DIR/scripts/eksport-logotypow.sh logos 'iconify:simple-icons:allegro=#FF5A00' iconify:simple-icons:stripe
# oczekiwane: allegro.svg
```

Skrypt tworzy katalog, eksportuje każde logo i wypisuje wykaz plików.

### Przepis 10: logo z Wikimedia Commons (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: tryb online wymaga sieci, której nie ma w piaskownicy agenta
logo-marki orlen --online
```

Plik z Commons ma własną licencję, którą program wypisuje przy wyniku.

### Przepis 11: logo po domenie (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: tryb domeny wymaga sieci oraz klucza LOGO_DEV_TOKEN lub BRANDFETCH_KLUCZ
logo-marki --domena inpost.pl
```

### Przepis 12: pobranie pliku z Commons po adresie (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: pobranie wymaga sieci i adresu pliku znalezionego wcześniej w trybie online
logo-marki --pobierz "$ADRES_Z_COMMONS" -o orlen.svg --licencja "Public domain (PD-textlogo)"
```

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| logo w `<img>` wychodzi czarne | SVG ma `currentColor` | eksport z `--kolor` |
| w wynikach jest `[NIEKOMERCYJNE]` | zbiory cbi i VectorLogoZone | `--komercyjne` |
| w wynikach jest `[SA]` | zbiory z licencją CC BY-SA | omijaj w materiałach klienta albo przyjmij warunek |
| brak logo marki lokalnie | marka nie ma wpisu | `--online`, następnie `--domena` z kluczem |
| tryb domeny nic nie zwraca | brak klucza | ustaw `LOGO_DEV_TOKEN` lub `BRANDFETCH_KLUCZ` |
| plik z Commons ma licencję CC BY-SA | wymóg tych samych zasad | szukaj wersji PD lub CC0 |
| logo wygląda inaczej niż u marki | zmieniony kolor lub proporcje | wytyczne marki, kolumna `wytyczne` |
| kilka wariantów jednej marki | wiele zestawów | `--zrodlo` i wybór według roli |

## 10. Mapa: cel i polecenie

| Cel zlecenia | Polecenie |
|---|---|
| znaleźć logo marki | `logo-marki marka` |
| znaleźć logo komercyjne | `logo-marki marka --komercyjne` |
| ograniczyć do zestawu | `logo-marki marka --zrodlo simple-icons` |
| wyeksportować SVG | `logo-marki --svg iconify:simple-icons:slug -o plik.svg` |
| nadać kolor marki | `logo-marki --svg ... --kolor '#RRGGBB' -o plik.svg` |
| logo ze zbioru svgl | `logo-marki --svg /danaco-nexus/danaco-programs/zasoby/web/ikony/svgl/plik.svg -o plik.svg` |
| szukać w Commons | `logo-marki marka --online` |
| logo po domenie | `logo-marki --domena domena.pl` |
| pobrać plik z Commons | `logo-marki --pobierz URL -o plik.svg --licencja "..."` |
| wiele logo naraz | `scripts/eksport-logotypow.sh` |

## 11. Logo na stronie w skrócie

1. Wyszukaj markę i wybierz wariant (mono do paska, kolorowy do kart).
2. Wyeksportuj SVG do `public/logos`.
3. Wstaw `<img>` ze stałymi wymiarami i nazwą marki w `alt`.
4. Ujednolić wysokość logotypów, a nie szerokość pudełek.
5. Zachowaj plik licencji w repozytorium.

Pełna procedura, HTML i wyrównanie optyczne: `references/logo-na-stronie.md`.

## 12. Diagnoza: brak oczekiwanego logo

### Marka nie ma wyniku

1. Zapytaj krótszą nazwą bez formy prawnej (na przykład `allegro`, nie `Allegro sp. z o.o.`).
2. Zapytaj angielską nazwą lub nazwą produktu.
3. Usuń `--zrodlo`, jeśli zawężałeś.
4. Dodaj `--online`, aby sprawdzić Wikimedia Commons.
5. Z kluczem użyj `--domena`.

### Wynik ma znacznik

1. [NIEKOMERCYJNE] oznacza prace wyłącznie niekomercyjne i wewnętrzne.
2. [SA] oznacza komercyjne użycie z podpisem i zachowaniem licencji.
3. Brak znacznika oznacza użycie dozwolone według licencji zbioru, z zastrzeżeniem znaku towarowego.

### Eksport się nie udaje

1. Sprawdź, czy referencja ma postać `iconify:<zestaw>:<nazwa>` albo czy ścieżka pliku istnieje.
2. Sprawdź uprawnienia zapisu w katalogu docelowym.
3. Użyj referencji skopiowanej z wyniku wyszukiwania.

## 13. Wzorce wywołań

Wzorzec wyszukania:

```
logo-marki marka --komercyjne --limit 5
```

Wzorzec eksportu:

```
logo-marki --svg iconify:simple-icons:slug --kolor '#RRGGBB' -o public/logos/slug.svg
```

Wzorzec ma część wyboru i część wyniku:

- część wyboru: nazwa marki, `--zrodlo`, `--komercyjne`, `--limit`,
- część wyniku: `--svg`, `-o`, `--kolor`,
- tryb online: `--online`, `--domena`, `--pobierz` i `--licencja`.

## 14. Szablon notatki do zlecenia

Przy zleceniu na logotypy zapisz w notatce zadania (nie w repozytorium):

| Pole | Wartość |
|---|---|
| marka | nazwa i domena |
| zapytanie | pełne polecenie `logo-marki` |
| wybrany zestaw | Simple Icons, gilbarbara, svgl, inny |
| referencja | `iconify:<zestaw>:<nazwa>` lub ścieżka pliku |
| licencja rysunku | z pliku licencji |
| znacznik | brak, [SA] albo [NIEKOMERCYJNE] |
| wytyczne marki | odsyłacz z kolumny `wytyczne` |
| plik wyniku | ścieżka SVG |

## 15. Decyzje, które podejmujesz sam

| Sytuacja | Decyzja |
|---|---|
| praca dla klienta | zawsze `--komercyjne` |
| pasek integracji | wariant mono, jedna wysokość |
| karty integracji | wariant kolorowy z kolorem marki |
| brak logo lokalnie | najpierw `--online`, dopiero potem `--domena` |
| wynik [SA] | zgłoś warunek licencji, wybierz inny zestaw, gdy istnieje |
| wynik [NIEKOMERCYJNE] | użyj tylko w makiecie wewnętrznej |

## 16. Czego nie robić

- Nie używaj logo marki jako wzoru ani części własnego logo.
- Nie sugeruj poparcia lub partnerstwa, którego nie ma.
- Nie zmieniaj kształtu ani proporcji logotypu.
- Nie używaj logo z [NIEKOMERCYJNE] w materiałach klienta.
- Nie wpisuj kluczy API do plików projektu ani do poleceń zapisywanych w dzienniku.
- Nie kopiuj całych zbiorów logotypów do projektu: eksportuj tylko potrzebne.
- Nie zapisuj wyników w `~` ani w `/danaco-nexus/danaco-programs/zasoby`.

## 17. Pytania do zleceniodawcy

Pytaj tylko wtedy, gdy odpowiedzi nie da się ustalić ze zlecenia:

1. Czy marki są partnerami klienta, czy chodzi o samą oznakę technologii?
2. Czy projekt jest komercyjny?
3. Czy logo mają być w kolorach marek, czy jednolite?
4. Na jakim tle będą stały logotypy (jasne, ciemne)?
5. Czy klient ma zgodę partnerów na publikację logo?

## 18. Pomiary

| Zapytanie | Wynik |
|---|---|
| `allegro --limit 3` | 4 trafienia lokalne |
| `--svg iconify:simple-icons:allegro --kolor '#FF5A00'` | SVG z kolorem #FF5A00 i plikiem licencji |

Wyszukiwanie lokalne czyta jeden plik TSV, więc odpowiedź jest natychmiastowa; tryb online zależy od sieci.

## 19. Lista kontrolna przed oddaniem wyniku

- [ ] Wyszukanie miało `--komercyjne` w pracach dla klienta.
- [ ] Wybrane logo nie ma znacznika [NIEKOMERCYJNE].
- [ ] Kolor logo zgodny z wytycznymi marki.
- [ ] Plik licencji zachowany obok SVG.
- [ ] `<img>` ma stałe wymiary i `alt` z nazwą marki.
- [ ] Logotypy mają wspólną wysokość.
- [ ] Wyniki w katalogu projektu; nic w `~`.

## 20. Scenariusze zleceń

### Pasek „integracje” na stronie

1. `logo-marki marka --komercyjne --limit 3` dla każdej marki.
2. Wybierz wariant mono (Simple Icons lub theSVG).
3. `scripts/eksport-logotypow.sh public/logos iconify:simple-icons:slug1 iconify:simple-icons:slug2`.
4. Ujednolicony styl w CSS i pełny kolor na `:hover`, jeśli wytyczne marek pozwalają.

### Karty partnerów

1. Wybierz wariant kolorowy (gilbarbara `logos:` lub svgl).
2. Eksportuj z `--kolor`, gdy zestaw ma `currentColor`.
3. Dodaj odnośnik do strony partnera i `aria-label`.

### Logo metody płatności

1. Wyszukaj nazwę metody płatności w indeksie.
2. Gdy brak, sprawdź w `danaco-ikona` zestawy płatności.
3. Zachowaj wytyczne operatora płatności.

### Makieta wewnętrzna

1. Gdy nie ma wersji komercyjnej, użyj wyniku [NIEKOMERCYJNE].
2. Oznacz w makiecie, że logo jest tylko do użytku wewnętrznego.
3. Przed publikacją zamień na wersję dozwoloną komercyjnie.

### Marka spoza indeksu

1. `logo-marki marka --online` sprawdza Commons.
2. Wybierz plik z licencją Public domain, CC0 albo CC BY.
3. `logo-marki --pobierz URL -o plik.svg --licencja "..."` zapisuje plik z licencją.
4. Z kluczem spróbuj `--domena`.

## 21. Pojęcia

| Pojęcie | Znaczenie |
|---|---|
| referencja | adres logo w postaci `iconify:<zestaw>:<nazwa>` lub ścieżka pliku |
| wordmark | logo złożone z samej nazwy marki |
| wariant mono | logo w jednym kolorze |
| `currentColor` | kolor dziedziczony z tekstu; w `<img>` wychodzi czarny |
| wytyczne marki | zasady użycia znaku: kolor, pole ochronne, rozmiar |
| PD-textlogo | licencja Commons dla logo z samego tekstu |
| CC BY | licencja wymagająca podania autora |
| CC BY-SA | licencja wymagająca tej samej licencji dla utworu zależnego |
| znak towarowy | prawo marki niezależne od licencji rysunku |
| Iconify | zbiór zestawów ikon i logotypów, z którego pochodzi większość lokalnych wpisów |
| svgl | zbiór SVG logotypów marek i technologii w wariantach jasnym i ciemnym |

## 21a. Co zapisać po zakończeniu pracy

- polecenie `logo-marki` z użytymi opcjami, żeby wynik dało się powtórzyć,
- referencję i zestaw każdego wybranego logo,
- licencję rysunku i ewentualny znacznik [SA],
- odsyłacz do wytycznych marki,
- ścieżki wyeksportowanych plików SVG i plików licencji,
- decyzję o kolorze i jej uzasadnienie.

## 22. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/indeks-zrodla-i-licencje-logotypow.md` | gdy trzeba znać źródła, kolejność trafień, tryb online, znaczniki licencji i znak towarowy |
| `references/logo-na-stronie.md` | gdy logotypy mają trafić na stronę: wariant, kolor, HTML, wyrównanie i dostępność |
| `scripts/eksport-logotypow.sh` | gdy trzeba wyeksportować wiele logotypów naraz do jednego katalogu (przepis 9) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logo-marki` · danaco-id-0580 · plik `SKILL.md`
