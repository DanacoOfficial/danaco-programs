---
name: klienci-zewnetrznych-api-obrazu
description: "Dwa bezpłatne klienty zewnętrznych API obrazu: `colormind` (domyka paletę 5 barw z 1–2 kolorów marki, bez klucza; JSON, próbnik PNG, modele tematyczne) i `europeana` (wyszukiwanie i pobieranie dzieł z otwartą licencją — PD, CC0, CC-BY, CC-BY-SA — z europejskich muzeów i bibliotek cyfrowych, z metadanymi licencji do cytowania; bez klucza działa na publicznym kluczu demonstracyjnym). Sięgaj po ten skill przy: propozycji palety barw do identyfikacji lub interfejsu z koloru marki, materiale ilustracyjnym z domeny publicznej z muzeów europejskich (plakaty, grafiki, malarstwo, fotografia archiwalna) z pewną licencją."
license: "Skrypty własne (Python, napisane na serwerze). Usługi: Colormind (publiczne, bezpłatne API), Europeana (bezpłatne API; licencja każdego materiału w jego metadanych)."
---

# klienci-zewnetrznych-api-obrazu — colormind i europeana

Paczka zawiera dwa lekkie klienty Pythona (`/danaco-nexus/danaco-programs/bin/colormind`, `/danaco-nexus/danaco-programs/bin/europeana`).
Płatni klienci API obrazu (claid, firefly, magnific, openai-obraz, replicate i inni) zostali usunięci z
serwera decyzją właściciela 02.10.2026 — generowanie, powiększanie i usuwanie tła robi się lokalnie
(tabela niżej).

## 1. Do czego służy i kiedy sięgać

| Narzędzie | Funkcja | Koszt | Klucz |
|---|---|---|---|
| `colormind` | Domknięcie palety 5 barw z 1–2 kolorów marki (sieć neuronowa Colormind) | bezpłatne | brak |
| `europeana` | Szukanie i pobieranie dzieł z otwartą licencją (Rijksmuseum, Polona, muzea UE) z metadanymi licencji | bezpłatne | opcjonalny (bez niego demo `api2demo`, niski limit) |

**Kiedy NIE używać i czym zastąpić:**

| Zadanie | Zamiast tej paczki |
|---|---|
| Paleta wyciągnięta z konkretnego zdjęcia lub logo | `okolors`, `magick` (`-colors 6 -format %c histogram:info:`), `pastel` |
| Pełny system kolorów marki (odcienie, tokeny, tryb ciemny) | `tokeny-projektowe`, `style-dictionary`, `pastel` |
| Generowanie nowej grafiki z opisu | `comfyui`, `sd-cpp` (lokalnie) |
| Powiększanie, usuwanie tła | `realesrgan`, `rembg`, `transparent-background` |
| Zdjęcia stockowe i CC bez wymogu europejskiego pochodzenia | `szukaj-zdjec` (Openverse, Wikimedia), `muzea-cc0` (The Met, AIC, Smithsonian) |

## 2. Uruchamianie i warunki pracy

```
colormind --help
europeana --help
```

Oba wymagają sieci (`colormind` – zwykłe `http://`, `europeana` – `https://`). Klucz Europeany:
`EUROPEANA_API_KEY` albo `/etc/danaco/klucze/europeana`; bez niego klient sam używa publicznego klucza
`api2demo` (sprawdzone 02.10.2026: `europeana szukaj "plakat secesja"` → znaleziono 59; pobranie
`/90402/SK_A_1522` → JPEG 607 KB + JSON z licencją). Procesy lekkie – bez `nice`/`flock`.

## Co odróżnia dobry wynik

- **Paleta**: ma wyraźny podział ról (tło jasne/ciemne, tekst, akcent, neutralny), a pary używane do
  tekstu spełniają kontrast WCAG (≥ 4,5 tekst zwykły, ≥ 3 tekst duży i elementy UI). Sama „ładna”
  piątka bez sprawdzenia kontrastu to wynik przeciętny – `colormind` nie zna ról ani kontrastu.
- **Materiał z Europeany**: licencja otwarta potwierdzona w metadanych KONKRETNEGO obiektu (nie
  założona dla całej instytucji), rozdzielczość wystarczająca do użycia (druk A4 300 ppi ≈ 2480×3508,
  web hero ≈ 1920 px szerokości), zapisane źródło i autor do podpisu.

## 3. colormind — domknięcie palety kolorów (bezpłatne, bez klucza)

### Polecenia

```
colormind KOLOR [KOLOR2] [-m MODEL] [-n N] [--png PLIK] [--json] [--modele]
```

Pięć pozycji palety: podane kolory zostają na swoim miejscu, `-` oznacza miejsce do dobrania przez
sieć neuronową. Wynik jest **losowy** za każdym wywołaniem (ta sama sieć, różne propozycje) — `-n`
generuje kilka wariantów naraz do wyboru.

### Przepisy przetestowane

**1. Jeden kolor marki → paleta 5 barw (model domyślny „ui”).**
```bash
colormind '#6d5ce8'
```
Wynik (0,81 s): `#7364e4 #69666c #4b4c5f #1b4b7e #12151a` — pierwszy kolor zbliżony do zadanego
(sieć nie gwarantuje identyczności, tylko bliskość), pozostałe cztery dobrane jako spójna paleta
interfejsu (ciemne neutralne + jeden akcent).

**2. Dwa kolory marki na konkretnych pozycjach, środek do dobrania.**
```bash
colormind '#12112a' - - '#6d5ce8' -
```
Wynik: `#bebd95 #95dee7 #b95abf #705fe6 #48338c` — **UWAGA**: pierwszy i czwarty człon w wyniku NIE
odpowiadają dosłownie `#12112a`/`#6d5ce8` zadanym na tych pozycjach — sieć **reinterpretuje** nawet
pozycje „ustalone” w kontekście całej palety, nie kopiuje ich 1:1. Traktuj zadane kolory jako silną
**wskazówkę**, nie twardy wymóg identyczności w wyniku.

**3. Zapis próbnika do PNG, zweryfikowany.**
```bash
colormind '#6d5ce8' --png paleta.png
```
Wynik: plik **659 B**, `magick identify` → `800×160` (pięć swatchy po 160×160 px każdy) — realny,
gotowy do wklejenia obraz próbnika, nie tylko lista kodów szesnastkowych.

**4. Pełna lista dostępnych modeli (`--modele`).**
```bash
colormind --modele
```
Wynik: `ui, default, pokemon_gold_silver, paper_mario, flame_photography, game_of_thrones` — oprócz
dwóch neutralnych modeli (`ui` do interfejsów, `default` ogólny) sieć oferuje modele tematyczne
wytrenowane na paletach konkretnych gier/estetyk — użyteczne przy projekcie o wyraźnym klimacie (np.
`game_of_thrones` dla mrocznej, stonowanej palety materiału fantasy).

**5. Wynik w formacie JSON (do dalszego przetwarzania programowego).**
```bash
colormind '#6d5ce8' --json
```
Wynik: `["#7264e4", "#66646a", "#4b4e61", "#1c477a", "#13151b"]` — gotowa tablica do wczytania przez
`jq`/Python bez parsowania tekstu rozdzielonego spacjami.

**6. PUŁAPKA: nieprawidłowy format koloru powoduje nieobsłużony wyjątek, nie czytelny błąd.**
```bash
colormind 'nie-kolor'
```
Wynik: `Traceback ... ValueError: invalid literal for int() with base 16: 'ni'`, kod wyjścia **1** —
skrypt **nie waliduje** formatu przed próbą parsowania jako szesnastkowy; zawsze sprawdzaj samodzielnie
wzorzec `^#?[0-9a-fA-F]{6}$` po stronie wywołującej przed przekazaniem koloru, zamiast polegać na
komunikacie narzędzia (który w tym przypadku jest surowym stack trace'em Pythona, nieczytelnym dla
odbiorcy końcowego).

## 4. europeana — dzieła z otwartą licencją z muzeów europejskich (bezpłatne)

### Polecenia

```
europeana szukaj "ZAPYTANIE" [-n N] [--rijks] [--dostawca "NAZWA"] [--kraj KRAJ] [--wszystkie-licencje] [--json]
europeana pobierz IDENTYFIKATOR [IDENTYFIKATOR2 ...] -o KATALOG/
```

Domyślnie tylko obiekty **z obrazem** i **licencją otwartą** (PD, CC0, CC-BY, CC-BY-SA) —
`--wszystkie-licencje` znosi ten filtr. Klucz: `EUROPEANA_API_KEY` albo
`/etc/danaco/klucze/europeana` (darmowa rejestracja: pro.europeana.eu/pages/get-api); **bez klucza
narzędzie samo przełącza się na publiczny klucz demonstracyjny `api2demo`** (niski limit, ale w pełni
funkcjonalny) — wszystkie przepisy niżej testowano właśnie w tym trybie, bez żadnego klucza.

### Przepisy przetestowane

**1. Szukanie z kluczem demonstracyjnym — realne wyniki z otwartą licencją.**
```bash
europeana szukaj "plakat secesja" -n 5 --json
```
Wynik: 5 realnych obiektów, m.in. „Holländische Kunstausstellung in Krefeld” (Museum of Arts and
Crafts, Hamburg), licencja `creativecommons.org/publicdomain/zero/1.0/` (CC0) w każdym rekordzie —
`apikey` użyty automatycznie to `api2demo` (potwierdzone w komunikacie błędu przepisu 6).

**2. Filtr `--kraj` — działa, duży zbiór wyników.**
```bash
europeana szukaj "Warszawa" -n 3 --kraj Poland
```
Wynik: `znaleziono 1844, pokazano 3` — realne pozycje z Digital Library of the Maria
Curie-Skłodowska University, status licencji `mark` (bez znanych ograniczeń praw autorskich).

**3. Skrót `--rijks` (filtr dostawcy Rijksmuseum) — potwierdzony, kontrastowy wynik z `--dostawca`.**
```bash
europeana szukaj "tulip vase" -n 3 --rijks
```
Wynik: `znaleziono 5, pokazano 3` — trzy martwe natury z kwiatami z Rijksmuseum. **Dla porównania**,
`--dostawca "Rijksmuseum"` z zapytaniem `"plakat secesja"` (temat niepasujący do zbioru Rijksmuseum)
zwrócił **`znaleziono 0, pokazano 0`** — to poprawne, uczciwe zero wyników przy niedopasowanym
zapytaniu i dostawcy, nie błąd narzędzia; zawsze sprawdź szerszym zapytaniem przed założeniem awarii.

**4. Pobranie realnego pliku + metadanych licencji, zweryfikowane.**
```bash
europeana pobierz /90402/SK_A_1522 -o pobrane/
```
Wynik: `pobrane/90402_SK_A_1522.jpg` (1853×2520, potwierdzone `magick identify`) + plik `.json` obok
z metadanymi: `{"tytul":"Still Life with Flowers in a Wan-li Vase","instytucja":"Rijksmuseum",
"licencja":"http://creativecommons.org/publicdomain/mark/1.0/","zrodlo":"https://www.europeana.eu/item/90402/SK_A_1522"}`
— gotowe do bezpośredniego cytowania źródła i licencji przy publikacji materiału.

**5. PUŁAPKA POWAŻNA: `pobierz` może zawiesić się bez końca na wolnym serwerze źródłowym instytucji.**
Ten sam przepis co wyżej, ale na obiekcie z innej instytucji (Digital Library of the Maria
Curie-Skłodowska University) — **zawiesił się na ponad 90 s** bez żadnego wyjścia (`timeout 30`
zwrócił kod **124**, zero bajtów pobranych). Przyczyna: `europeana pobierz` pobiera plik obrazu
bezpośrednio z serwera **instytucji źródłowej** (nie z serwerów Europeany) — niezawodność zależy od
tej trzeciej strony, nie od samego narzędzia ani od Europeany. **Rijksmuseum odpowiedział błyskawicznie
(przepis 4), inna instytucja zawiesiła się całkowicie** — zawsze owijaj `europeana pobierz` w jawny
`timeout` (np. 30–60 s na plik) przy pobieraniu wielu obiektów z różnych, nieprzewidywalnych instytucji.

**6. Błąd na nieistniejącym identyfikatorze — czytelny, z ujawnieniem klucza demo.**
```bash
europeana pobierz /0/nieistnieje-na-pewno-123 -o pobrane/
```
Wynik: `Europeana: blad HTTP 404: {"apikey": "api2demo", "success": false, "error": "Invalid record
identifier..."}`, kod wyjścia **1** — potwierdza wprost w treści błędu, że **rzeczywiście** użyto klucza
demonstracyjnego `api2demo` (zgodnie z zapowiedzią `--help` przy braku własnego klucza), i że błędy
API przechodzą do użytkownika w czytelnej, ustrukturyzowanej formie.

## 5. Przepisy łączone (sprawdzone 02.10.2026)

### 5.1 Paleta z koloru marki → kontrola kontrastu → wybór ról

```bash
colormind '#6d5ce8' --json | python3 /danaco-nexus/danaco-programs/katalog/skille/klienci-zewnetrznych-api-obrazu/references/kontrast_palety.py
```
Wynik dla palety `#675de1 #2f6ea0 #4c4466 #555771 #181519` (skrypt dokłada biel i czerń):
`#181519 na #ffffff: 18.10 AAA`, `#4c4466 na #ffffff: 9.03 AAA`, `#2f6ea0 na #ffffff: 5.44 AA tekst`,
`#675de1 na #ffffff: 4.96 AA tekst`, `#675de1 na #181519: 3.65 AA duzy/UI`, a pary między środkowymi
barwami (np. `#675de1` na `#4c4466`: 1.82) – „tylko dekoracja”. Decyzja: tekst `#181519` na białym,
przyciski `#675de1` z białym napisem (4,96 – AA), `#4c4466`/`#555771` jako tła sekcji z białym tekstem;
NIE kłaść akcentu na ciemnych neutralnych. Gdy żadna para z akcentem nie przechodzi 4,5 – przyciemnij
akcent (`pastel darken 0.1 '#675de1' | pastel format hex` → `#4032d9`) i sprawdź ponownie.

Ponieważ wynik jest losowy, wygeneruj kilka wariantów (`-n 5`) i wybierz ten, w którym najwięcej par
przechodzi AA – nie pierwszy z brzegu.

### 5.2 Materiał z Europeany do projektu klienta

```bash
europeana szukaj "plakat secesja" -n 20 --json > wyniki.json        # tylko otwarte licencje (domyślnie)
timeout 60 europeana pobierz /90402/SK_A_1522 -o pobrane/          # zawsze z timeout (serwery instytucji bywają martwe)
magick identify pobrane/90402_SK_A_1522.jpg                         # czy rozdzielczość wystarcza do celu
python3 -c "import json;d=json.load(open('pobrane/90402_SK_A_1522.json'));print(d['tytul'],'|',d['instytucja'],'|',d['licencja'])"
```
Decyzje: licencja `publicdomain/zero` lub `publicdomain/mark` – wolno bez podpisu (podpis i tak
zalecany); `CC-BY` – podpis autora i instytucji obowiązkowy; `CC-BY-SA` – wynik pochodny na tej samej
licencji (zwykle NIE do materiałów reklamowych klienta). Zapisz JSON obok projektu – to dowód
pochodzenia.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Traceback … ValueError: invalid literal for int()` w `colormind` | kolor nie w formacie `#RRGGBB` | waliduj `^#?[0-9a-fA-F]{6}$` przed wywołaniem |
| Kolory „zadane” w wyniku różnią się od podanych | sieć reinterpretuje całą paletę | po wyborze palety podmień pozycje na dokładne kolory marki i sprawdź kontrast |
| `europeana pobierz` milczy bez końca | serwer instytucji źródłowej nie odpowiada | `timeout 60`; wybierz obiekt z innej instytucji |
| `znaleziono 0` przy `--dostawca` | temat nie pasuje do zbioru instytucji | szersze zapytanie albo bez filtra dostawcy |
| HTTP 429 / limit | klucz demonstracyjny `api2demo` | własny darmowy klucz w `EUROPEANA_API_KEY` |

## 7. Łączenie z innymi programami i weryfikacja

- `colormind --png` → próbnik do dokumentu marki (`scribus`, `soffice`); kody → `tokeny-projektowe`
  (`style-dictionary`) jako tokeny `color.brand.*`.
- `europeana pobierz` → `exiftool` (metadane), `magick`/`vips` (kadr, rozmiar), `kompresja-obrazow`
  przed publikacją; podpis z pliku `.json` do stopki lub `napisy`.
- Weryfikacja: kod wyjścia 0, istnienie i rozmiar pliku (`magick identify`), licencja z JSON,
  kontrast par tekstowych (5.1).

## Checklista

- [ ] Paleta: role przypisane, pary tekstowe ≥ 4,5 (UI ≥ 3), dokładne kolory marki podmienione.
- [ ] Europeana: licencja obiektu sprawdzona w JSON, rozdzielczość pasuje do celu, źródło zapisane.
- [ ] Pobieranie zawsze z `timeout`; brak sekretów w poleceniach i logach.

## Licencja

Skrypty własne serwera. Colormind – publiczne bezpłatne API. Europeana – bezpłatne API; licencja
każdego materiału jest w jego metadanych (PD, CC0, CC-BY, CC-BY-SA) i to ona rozstrzyga o użyciu.
