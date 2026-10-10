---
name: logo-marki
description: "Polecenie logo-marki wyszukuje logotypy marek w lokalnym indeksie 28,7 tys. znaków (Simple Icons, gilbarbara, theSVG, svgl, selfh.st, Devicon i inne zestawy), a także w Wikidata i Wikimedia Commons, logo.dev i Brandfetch, i eksportuje SVG w kolorze marki. Sięgaj po ten skill, gdy pada: logo partnera lub integracji, sekcja zaufali nam, logo metody płatności, logo technologii na stronie, brakuje logo w Iconify, logo marki w kolorze marki, logo do makiety."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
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

`logo-marki` znajduje logotyp marki i zapisuje go jako plik SVG. Źródłami są:

- lokalny indeks `/danaco-nexus/danaco-programs/zasoby/logotypy/indeks.tsv` (28,7 tys. marek,
  56 849 wpisów),
- zestawy Iconify (Simple Icons, gilbarbara, theSVG, selfh.st, Devicon i inne) oraz svgl,
- Wikidata i Wikimedia Commons (około 147 tys. elementów z logo, plik online),
- logo.dev i Brandfetch (tylko z kluczem, online).

Typowe zlecenia:

- sekcja integracji lub partnerów na stronie,
- logo metody płatności albo technologii,
- brak logo marki w Iconify pod znaną nazwą,
- logo do makiety.

Wejściem jest nazwa marki albo `--domena`. Wyjściem jest lista trafień albo plik SVG.

Czego `logo-marki` nie robi:

- nie przygotowuje logo własnego klienta od zera — to ścieżka logo w skillu `inkscape` (koncepcja z modelu, wektoryzacja `vtracer`, logotyp z kroju),
- nie zmienia kształtu logotypu,
- nie nadaje praw do znaku towarowego marki,
- nie działa online bez kluczy `LOGO_DEV_TOKEN` lub `BRANDFETCH_KLUCZ`.

## 2. Kiedy `logo-marki`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| logo marki lub technologii | `logo-marki` |
| ikona interfejsu (strzałka, dom, lupa) | `danaco-ikona` |
| logo własne klienta od zera | ścieżka logo w skillu `inkscape` |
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
| wersja programu | 1.1 |
| dziedzina w rejestrze | grafika |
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
| `--svg REF` | eksport SVG; REF to `iconify:<zestaw>:<nazwa>` albo ścieżka pliku SVG |
| `-o PLIK` | plik wyjściowy eksportu |
| `--kolor '#RRGGBB'` | nadaje logo kolor zamiast `currentColor` |
| `--online` | dodaje Wikimedia Commons |
| `--domena D` | logo po domenie przez logo.dev lub Brandfetch |
| `--pobierz URL` | pobranie pliku z Commons po adresie |

Bez klucza tryby `logo.dev` i `Brandfetch` nie działają: program wypisuje, gdzie klucz uzyskać, i korzysta z
indeksu lokalnego oraz Wikidata.

## 5. Jak czytać wynik

Wynik to lista trafień. Każde trafienie ma markę, zestaw źródłowy, referencję do eksportu i kolor marki.
Zasady czytania:

- Trafienia lokalne ustawiają się według jakości źródła (Simple Icons, gilbarbara, svgl, theSVG, pozostałe).
- Referencję trafienia wklejasz do `--svg`.
- Kolor marki z wyniku podajesz opcją `--kolor`, gdy logo ma być kolorowe.

Opis źródeł, kolejności trafień i trybu online: `references/indeks-i-zrodla-logotypow.md`.

## 6. Zasady działania

1. Logo to znak towarowy: używaj go tylko do oznaczenia integracji, partnera lub technologii.
2. Eksport zawsze zapisuj w katalogu projektu.
3. Plik SVG z Simple Icons ma `currentColor`, więc przed użyciem w `<img>` nadaj kolor opcją `--kolor`.
4. Zmieniaj kolor tylko zgodnie z wytycznymi marki (kolumna `wytyczne`).
5. Tryb online używaj dopiero po wyczerpaniu źródeł lokalnych.
6. Klucze `LOGO_DEV_TOKEN` i `BRANDFETCH_KLUCZ` trzymaj w zmiennych środowiskowych, nigdy w plikach.
7. Sekcję „zaufali nam” buduj tylko z marek, które klient rzeczywiście obsługuje i które się zgodziły.

## 7. Przepisy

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

### Przepis 3: marka z wieloma wariantami

```bash przepis
logo-marki netflix --limit 3 | tee netflix.txt
grep -c 'iconify:logos:netflix' netflix.txt
# oczekiwane: 2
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

### Przepis 6: logo w kolorze marki

```bash przepis
logo-marki --svg iconify:simple-icons:allegro --kolor '#FF5A00' -o allegro-kolor.svg
grep -io '#ff5a00' allegro-kolor.svg | head -n 1 | tr 'A-Z' 'a-z'
# oczekiwane: #ff5a00
```

SVG z Simple Icons ma domyślnie `fill="currentColor"`, a po `--kolor` ma kolor marki.

### Przepis 7: logo ze zbioru svgl

```bash przepis
logo-marki --svg /danaco-nexus/danaco-programs/zasoby/web/ikony/svgl/vercel_dark.svg -o vercel.svg
ls vercel.svg
# oczekiwane: vercel.svg
```

### Przepis 8: wiele logo naraz skryptem

```bash przepis
sh $SKILL_DIR/scripts/eksport-logotypow.sh logos 'iconify:simple-icons:allegro=#FF5A00' iconify:simple-icons:stripe
# oczekiwane: allegro.svg
```

Skrypt tworzy katalog, eksportuje każde logo i wypisuje wykaz plików.

### Przepis 9: logo z Wikimedia Commons (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: tryb online wymaga sieci, której nie ma w piaskownicy agenta
logo-marki orlen --online
```

### Przepis 10: logo po domenie (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: tryb domeny wymaga sieci oraz klucza LOGO_DEV_TOKEN lub BRANDFETCH_KLUCZ
logo-marki --domena inpost.pl
```

### Przepis 11: pobranie pliku z Commons po adresie (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: pobranie wymaga sieci i adresu pliku znalezionego wcześniej w trybie online
logo-marki --pobierz "$ADRES_Z_COMMONS" -o orlen.svg
```

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| logo w `<img>` wychodzi czarne | SVG ma `currentColor` | eksport z `--kolor` |
| brak logo marki lokalnie | marka nie ma wpisu | `--online`, następnie `--domena` z kluczem |
| tryb domeny nic nie zwraca | brak klucza | ustaw `LOGO_DEV_TOKEN` lub `BRANDFETCH_KLUCZ` |
| logo wygląda inaczej niż u marki | zmieniony kolor lub proporcje | wytyczne marki, kolumna `wytyczne` |
| kilka wariantów jednej marki | wiele zestawów | `--zrodlo` i wybór według roli |

## 9. Mapa: cel i polecenie

| Cel zlecenia | Polecenie |
|---|---|
| znaleźć logo marki | `logo-marki marka` |
| ograniczyć do zestawu | `logo-marki marka --zrodlo simple-icons` |
| wyeksportować SVG | `logo-marki --svg iconify:simple-icons:slug -o plik.svg` |
| nadać kolor marki | `logo-marki --svg ... --kolor '#RRGGBB' -o plik.svg` |
| logo ze zbioru svgl | `logo-marki --svg /danaco-nexus/danaco-programs/zasoby/web/ikony/svgl/plik.svg -o plik.svg` |
| szukać w Commons | `logo-marki marka --online` |
| logo po domenie | `logo-marki --domena domena.pl` |
| pobrać plik z Commons | `logo-marki --pobierz URL -o plik.svg` |
| wiele logo naraz | `scripts/eksport-logotypow.sh` |

## 10. Logo na stronie w skrócie

1. Wyszukaj markę i wybierz wariant (mono do paska, kolorowy do kart).
2. Wyeksportuj SVG do `public/logos`.
3. Wstaw `<img>` ze stałymi wymiarami i nazwą marki w `alt`.
4. Ujednolić wysokość logotypów, a nie szerokość pudełek.

Pełna procedura, HTML i wyrównanie optyczne: `references/logo-na-stronie.md`.

## 11. Diagnoza: brak oczekiwanego logo

### Marka nie ma wyniku

1. Zapytaj krótszą nazwą bez formy prawnej (na przykład `allegro`, nie `Allegro sp. z o.o.`).
2. Zapytaj angielską nazwą lub nazwą produktu.
3. Usuń `--zrodlo`, jeśli zawężałeś.
4. Dodaj `--online`, aby sprawdzić Wikimedia Commons.
5. Z kluczem użyj `--domena`.

### Eksport się nie udaje

1. Sprawdź, czy referencja ma postać `iconify:<zestaw>:<nazwa>` albo czy ścieżka pliku istnieje.
2. Sprawdź uprawnienia zapisu w katalogu docelowym.
3. Użyj referencji skopiowanej z wyniku wyszukiwania.

## 12. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/indeks-i-zrodla-logotypow.md` | gdy trzeba znać źródła, kolejność trafień, tryb online i zasady znaku towarowego |
| `references/logo-na-stronie.md` | gdy logotypy mają trafić na stronę: wariant, kolor, HTML, wyrównanie i dostępność |
| `scripts/eksport-logotypow.sh` | gdy trzeba wyeksportować wiele logotypów naraz do jednego katalogu (przepis 8) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logo-marki` · danaco-id-0580 · plik `SKILL.md`
