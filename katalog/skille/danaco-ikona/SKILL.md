---
name: danaco-ikona
description: "Ikony SVG z lokalnego zbioru Iconify (222 zestawy, ponad 412 000 nazw, bez internetu): wyszukiwanie po angielskiej nazwie, podgląd licencji zestawu i zapis pojedynczej ikony jako czysty SVG z ustawialnym rozmiarem i kolorem. Sięgaj po danaco-ikona ZAWSZE, gdy budujesz stronę lub aplikację i potrzebujesz konkretnej ikony (strzałka, koszyk, użytkownik, ustawienia, logo marki), zamiast rysować SVG ręcznie albo pobierać ikonę z internetu. Słowa zlecenia: ikona do strony, znajdź ikonę, SVG w kolorze marki, licencja zestawu ikon, lucide, mdi, tabler."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program danaco-ikona: narzędzie wewnętrzne Danaco; licencje ikon zależą od zestawu"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0095
  program: danaco-ikona
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "Iconify, 222 zestawy"
---

# danaco-ikona — dobór i wstawianie ikon z lokalnego zbioru Iconify

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Polecenia i opcje
5. Zasady doboru ikon
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

Polecenie `danaco-ikona` daje dostęp do lokalnego lustra Iconify.
Zbiór liczy 222 zestawy i 412 503 nazwy z aliasami, a każda ikona jest czystym SVG.
Samo wyjęcie ikony jest proste.
Trudność leży gdzie indziej: jeden spójny zestaw na cały produkt, ikona zrozumiała bez podpisu albo z podpisem, dostępność i licencja.
Tego uczy ten skill.

### Kiedy użyć `danaco-ikona`

- ikona do strony albo aplikacji (zestawy `lucide`, `mdi`, `tabler`);
- znajdź ikonę strzałki, domu, koszyka po nazwie;
- SVG ikony w kolorze marki do pliku;
- sprawdzenie licencji zestawu ikon przed użyciem w pracy klienta.

### Kiedy nie używać

- Ikony 3D, ilustracje i inne zasoby: `danaco-zasoby`.
- Ikony jako komponenty React: `svgr` na pobranym SVG albo pakiet `lucide-react`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| ikony 3D, ilustracje, animacje Lottie | `danaco-zasoby` | szersze szukanie zasobów |
| ikony jako komponenty React | `svgr` | działa na pobranym SVG |
| optymalizacja SVG | `svgo` | na tym zbiorze daje około 0,3 %, bo pliki są już zoptymalizowane |
| ikony favicon w wielu rozmiarach | `favicons` | po wybraniu ikony |
| zamiana SVG na PNG | `resvg` | renderuj w docelowym rozmiarze |
| sprite z wielu ikon | `svg-sprite` | przy 10 i więcej ikonach |
| font ikon z katalogu SVG | `fantasticon` | po wybraniu ikon |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/danaco-ikona` |
| Zbiór ikon | `/danaco-nexus/danaco-programs/zasoby/web/ikony/iconify` |
| Rozmiar zbioru | 222 zestawy, 412 503 nazwy z aliasami |
| Opis w rejestrze | `danaco-id-0095`, dział `danaco` |
| Obowiązkowy dla działu | `web` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus, bez internetu.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-programy`.
- Każde wywołanie trwa około 20–25 ms (start Pythona).

## 4. Polecenia i opcje

| Podpolecenie | Do czego |
|---|---|
| `zestawy [--kategoria TEKST]` | wykaz zestawów: prefiks, liczba ikon, licencja SPDX, kategoria, nazwa |
| `szukaj FRAZA [--zestaw P] [--limit N]` | podłańcuchowe szukanie po angielskiej nazwie i aliasie; domyślnie 40 wyników; ostatni wiersz `pokazano N z M` |
| `svg ZESTAW:NAZWA [--rozmiar N] [--kolor CSS] [--wyjscie PLIK]` | jedna ikona; `--rozmiar` ustawia `width` i `height` (viewBox bez zmian) |
| `indeksuj --wyjscie PLIK` | pełny indeks nazw w TSV (412 503 wiersze, mniej niż 1 s) do własnego `grep` lub wyrażenia regularnego |

### Kody wyjścia

- 0: sukces.
- 2: brak ikony lub zestawu, z gotową podpowiedzią polecenia (`danaco-ikona szukaj … --zestaw …`).

### Szczegóły opcji

- `--kategoria` dopasowuje dokładny tekst kategorii (`"UI 24px"`, `"Material"`, `"Logos"`).
- `--kolor` ustawia `stroke` albo `fill` zależnie od zestawu; ikony wielobarwne (`logos:`) zachowują własne kolory.
- `--wyjscie` zapisuje SVG do pliku; bez niego SVG idzie na standardowe wyjście.
- Grubość obrysu nie ma opcji; sposób zmiany opisuje `references/dobor-ikony-rozmiar-i-dostepnosc.md`.

### Wzorce wywołań

Znalezienie ikony po angielskiej nazwie:

```
danaco-ikona szukaj home --limit 5
```

Ikona w kolorze marki do pliku:

```
danaco-ikona svg lucide:house --rozmiar 32 --kolor '#7c3aed' --wyjscie dom.svg
```

Ikona na standardowe wyjście, na przykład do potoku:

```
danaco-ikona svg lucide:bell --rozmiar 16
```

Wykaz zestawów jednej kategorii:

```
danaco-ikona zestawy --kategoria "UI 24px"
```

## 5. Zasady doboru ikon

Pełne omówienie: `references/wybor-zestawu-i-licencje.md` i `references/dobor-ikony-rozmiar-i-dostepnosc.md`.

- **Jeden zestaw podstawowy na cały produkt.** Mieszanie zestawów daje różne grubości linii i rogi.
- **Domyślny wybór do aplikacji i stron:** `lucide` (licencja ISC, obrys 2 px).
- **Szukaj po angielsku.** „dom” znajduje `file-icons:dom`, „house” znajduje właściwe domy.
- **Ikona bez podpisu** tylko dla powszechnie rozumianych motywów: dom, szukaj, menu, zamknij, koszyk, użytkownik, kosz, drukarka, telefon, mail.
- **Kolor w CSS (`currentColor`)**, a `--kolor` tylko do plików statycznych (favicon, PDF, e-mail).
- **Dostępność:** SVG z polecenia nie ma `aria-*`; dodaj je w HTML.
- **Licencja:** przed użyciem w pracy klienta sprawdź `danaco-ikona zestawy` (MIT, CC BY i GPL wymagają różnych decyzji).

### Słownik najczęstszych funkcji interfejsu

Nazwy z zestawu `lucide` sprawdzono 02.10.2026 na danaco-nexus.

| Funkcja w interfejsie | Nazwa w `lucide` | Uwaga |
|---|---|---|
| strona główna | `house` (alias `home`) | |
| konto, profil / zespół | `user` / `users` | |
| ustawienia | `settings` | koło zębate, nie narzędzia (`wrench`) |
| szukaj / filtruj | `search` / `filter` | |
| powiadomienia | `bell` | |
| koszyk / płatność / paragon | `shopping-cart` / `credit-card` / `receipt` | |
| dostawa / przesyłka | `truck` / `package` | |
| usuń / edytuj / kopiuj | `trash-2` / `pencil` / `copy` | `edit` to alias starszej nazwy |
| pobierz / wyślij plik | `download` / `upload` | |
| zaloguj / wyloguj | `log-in` / `log-out` | |
| menu / zamknij | `menu` / `x` | |
| dalej / wstecz | `chevron-right` / `arrow-left` | szewron to nawigacja w liście, strzałka to akcja „przejdź” |
| informacja / ostrzeżenie / błąd / sukces | `info` / `triangle-alert` / `circle-alert` / `circle-check` | aliasy `alert-triangle` i `alert-circle` działają |
| link zewnętrzny / udostępnij | `external-link` / `share-2` | |
| telefon / adres / e-mail | `phone` / `map-pin` / `mail` | |
| termin / godzina | `calendar` / `clock` | |
| pokaż / ukryj hasło | `eye` / `eye-off` | |
| firma | `building-2` | |
| ulubione / ocena | `heart` / `star` | |

### Zasady rozpoznawalności

- Bez podpisu rozumiane są ikony: dom, szukaj, menu, zamknij, koszyk, użytkownik, kosz, drukarka, telefon, mail.
- Wszystko inne (archiwizuj, synchronizuj, raporty) wymaga ikony i tekstu.
- Ikona bez podpisu dla abstrakcyjnej funkcji daje przeciętny wynik.
- Jedna ikona oznacza jedno znaczenie w całym produkcie.
- Jeśli `settings` to „Ustawienia”, nie używaj go też dla „Konfiguracja raportu”.
- Kierunkowe ikony (strzałki, „wstecz”) odwraca się w interfejsach RTL; w polskich nie.

### Logotypy marek

- Używaj zestawów `simple-icons` (jednobarwne) lub `logos` (wielobarwne).
- Nie przerabiaj kształtu ani kolorów logotypów; wytyczne marek tego zabraniają.
- Oficjalny kolor jednobarwnego logo podaj opcją `--kolor`, na przykład `simple-icons:facebook --kolor '#0866FF'`.
- W `logos` opcja `--kolor` jest po cichu ignorowana, bo kolory są zaszyte w ikonie.

## 6. Przepisy

Przepisy tworzą własne pliki w bieżącym katalogu.

### 6.1. Wyszukiwanie ikony

```bash przepis
danaco-ikona szukaj home --limit 1 | awk '/pokazano/'
# oczekiwane: pokazano 1 z
```

Ostatni wiersz wyniku podaje, ile wyników pokazano z ilu znalezionych.

### 6.2. Ikona w kolorze marki

```bash przepis
danaco-ikona svg lucide:house --rozmiar 32 --kolor '#7c3aed' --wyjscie dom.svg
grep -o 'width="32"' dom.svg
grep -o 'stroke="#7c3aed"' dom.svg | sort -u
# oczekiwane: width="32"
# oczekiwane: stroke="#7c3aed"
```

Zestaw `lucide` ustawia kolor jako `stroke`.

### 6.3. Wykaz zestawów

```bash przepis
danaco-ikona zestawy | awk '/lucide/'
# oczekiwane: lucide
```

### 6.4. Brak ikony daje kod 2

```bash przepis
danaco-ikona svg lucide:nie-ma-takiej-ikony --wyjscie brak.svg > /dev/null 2>&1; echo "kod: $?"
# oczekiwane: kod: 2
```

### 6.5. Pełny indeks nazw

```bash przepis
danaco-ikona indeksuj --wyjscie ikony.tsv
test "$(wc -l < ikony.tsv)" -gt 400000 && echo indeks-pelny
# oczekiwane: indeks-pelny
```

Plik ma około 412 503 wierszy; trzymaj go w `$TMPDIR`, nie w repozytorium.

### 6.6. Zmiana grubości obrysu

```bash przepis
danaco-ikona svg lucide:bell --rozmiar 16 | sed 's/stroke-width="2"/stroke-width="1.75"/' > dzwonek.svg
grep -o 'stroke-width="1.75"' dzwonek.svg
# oczekiwane: stroke-width="1.75"
```

### 6.7. Arkusz porównawczy kandydatów

```bash przepis
bash "$SKILL_DIR/scripts/arkusz-ikon.sh" arkusz.png lucide:house tabler:home ph:house mdi:home
# oczekiwane: arkusz: arkusz.png (4 ikon)
```

Każda ikona jest w rozmiarach 16, 24 i 48 px obok siebie, z podpisem.
Obejrzyj PNG i oceń spójność grubości oraz czytelność w 16 px.

### 6.8. PNG z ikony

```bash przepis
danaco-ikona svg lucide:house --rozmiar 64 --kolor '#7c3aed' --wyjscie dom.svg
resvg -w 512 dom.svg dom-512.png
test -s dom-512.png && echo png-gotowy
# oczekiwane: png-gotowy
```

### 6.9. Sprite z wielu ikon

```bash przepis-bez-uruchomienia
# powód: wymaga zainstalowanego svg-sprite i katalogu src/ikony z plikami SVG projektu
svg-sprite --symbol --symbol-dest . --symbol-sprite ikony.svg src/ikony/*.svg -D public
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ikony w pasku mają różne grubości i rogi | zmieszane zestawy | jeden zestaw podstawowy; arkusz przed wstawieniem |
| ikona nie zmienia koloru przy `:hover` | `--kolor` wpisał kolor na sztywno | generuj bez `--kolor`, kolor w CSS (`color:`) |
| `--kolor` nic nie zmienił | zestaw wielobarwny (`logos`) | to celowe; dla jednobarwnego logo użyj `simple-icons` |
| czytnik ekranu czyta „grafika” albo nic | brak `aria-label` lub `aria-hidden` | atrybuty w HTML (`references/dobor-ikony-rozmiar-i-dostepnosc.md`) |
| 0 wyników lub dziwne trafienia | polskie słowo lub podłańcuch | angielski temat, opcja `--zestaw` |
| ikona rozmyta przy 16 px | gęsty motyw, ułamkowe położenie | prostszy motyw; rozmiary 16, 20, 24, bez 17 i 18 |
| kod 2 `brak ikony` | nazwa z innego zestawu albo stara | wykonaj podpowiedziane `szukaj` |
| licencja CC-BY bez przypisania w produkcie | nie sprawdzono kolumny licencji | zestaw MIT, ISC albo Apache, albo przypisanie autora |

## 8. Weryfikacja wyniku

1. Wszystkie ikony pochodzą z jednego zestawu (wyjątki: logotypy, flagi).
2. Jedna wartość `stroke-width` w ikonach obrysowych: `grep -ho 'stroke-width="[0-9.]*"' src/ikony/*.svg | sort | uniq -c`.
3. Licencje użytych zestawów spisano w pliku licencji projektu.
4. Każda ikona bez tekstu ma `aria-label` na elemencie interaktywnym; dekoracyjne mają `aria-hidden`.
5. Arkusz obejrzano w docelowych rozmiarach i kolorze.
6. Poprawny XML: `xmllint --noout src/ikony/*.svg`.

## 9. Licencja programu

`danaco-ikona` to narzędzie wewnętrzne Danaco.
Licencje ikon zależą od zestawu:

- MIT, ISC, Apache-2.0 i CC0: użycie w produkcie klienta bez warunków przy ikonie;
- CC-BY i CC-BY-SA: wymagają przypisania autora;
- GPL: nie wstawiaj do zamkniętego produktu klienta;
- `cbi` (CC-BY-NC-SA-4.0): nigdy w materiale komercyjnym.

Szczegóły i liczby zestawów według licencji: `references/wybor-zestawu-i-licencje.md`.

## 10. Procedury krok po kroku

### 10.1. Zestaw ikon dla nowego projektu

1. Wypisz funkcje interfejsu wymagające ikon: nawigacja, akcje, statusy.
2. Uruchom `danaco-ikona zestawy --kategoria "UI 24px"` i wybierz zestaw; sprawdź licencję.
3. Dla każdej funkcji weź nazwę ze słownika w `references/dobor-ikony-rozmiar-i-dostepnosc.md` albo uruchom `danaco-ikona szukaj "TEMAT" --zestaw lucide --limit 10`.
4. Zbuduj arkusz kandydatów (przepis 6.7) i oceń spójność w 16 i 24 px.
5. Wygeneruj pliki i zapisz listę `funkcja → zestaw:nazwa` w projekcie, na przykład w `ikony.tsv`.

Generowanie plików z listy:

```
mkdir -p src/ikony
while IFS=$'\t' read -r funkcja id; do
  danaco-ikona svg "$id" --wyjscie "src/ikony/$funkcja.svg"
done < ikony.tsv
```

### 10.2. Ikona w kolorze marki

1. Znajdź ikonę (`szukaj`) i sprawdź zestaw (`zestawy`).
2. Zapisz SVG z `--kolor` i `--rozmiar`.
3. Sprawdź atrybuty `width` i `stroke` albo `fill` w pliku.
4. Dla logotypu marki użyj `simple-icons` z oficjalnym kolorem; nie przerabiaj kształtu.

### 10.3. Ikona jako favicon

1. Zapisz SVG w rozmiarze 64 z kolorem marki.
2. Wyrenderuj PNG w docelowym rozmiarze poleceniem `resvg`.
3. Dla faviconu weź wariant wypełniony albo pogrubiony (`ph:house-bold`, `tabler:home-filled`).
4. Sprawdź PNG 16 px wzrokiem.

### 10.4. Szukanie wzorcem, którego `szukaj` nie obsługuje

1. Zapisz indeks: `danaco-ikona indeksuj --wyjscie "$TMPDIR/ikony.tsv"`.
2. Przeszukaj go wyrażeniem regularnym, na przykład wypełnione ikony `tabler`: `grep -P '^tabler:.*-filled\t' "$TMPDIR/ikony.tsv"`.
3. Plik trzymaj w `$TMPDIR`.

### 10.5. Sprawdzenie licencji przed użyciem

1. Uruchom `danaco-ikona zestawy`.
2. Odczytaj kolumnę licencji dla użytego zestawu.
3. Zdecyduj według tabeli w rozdziale 9.
4. Zapisz licencję w pliku licencji projektu.

### 10.6. Przejęcie ikon do komponentu React

1. Zapisz wybrane ikony jako pliki SVG poleceniem `svg --wyjscie`.
2. Przepuść je przez `svgr`, który zamieni SVG na komponenty.
3. Jeśli projekt używa `lucide-react`, weź ten pakiet zamiast plików; rysunek jest ten sam, a pakiet daje tree-shaking.
4. Pamiętaj, że nazwy różnią się zapisem: `trash-2` to `Trash2`.

### 10.7. Sprite przy dużej liczbie ikon

1. Zapisz ikony do `src/ikony/`.
2. Złóż je poleceniem `svg-sprite` (przepis 6.9).
3. Odwołuj się przez `<use href="/ikony.svg#house"/>`, gdzie `id` to nazwa pliku.
4. Ustaw `aria-hidden="true"` na zewnętrznym `<svg>`, jeśli ikona jest dekoracyjna.

### 10.8. Stan aktywny ikony

1. Wybierz zestaw z wariantami stanu (`ph`, `tabler`).
2. Dla stanu zwykłego użyj `ph:house`, dla aktywnego `ph:house-fill`.
3. Dla `tabler`: `tabler:home` i `tabler:home-filled`.
4. Nie mieszaj zestawów w obrębie jednej pary stanów.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| Iconify | zbiór ikon wielu zestawów w jednym formacie |
| zestaw | grupa ikon jednego autora i stylu, np. `lucide` |
| prefiks | skrót zestawu przed dwukropkiem w `zestaw:nazwa` |
| alias | druga nazwa tej samej ikony |
| SPDX | standardowy identyfikator licencji, np. MIT |
| `currentColor` | kolor tekstu rodzica, przejmowany przez ikonę |
| sprite | jeden plik SVG z wieloma ikonami |
| viewBox | układ współrzędnych SVG, niezmieniany przez `--rozmiar` |
| `stroke` | kolor obrysu ikony (zestawy obrysowe, np. `lucide`) |
| `fill` | kolor wypełnienia ikony (zestawy wypełnione, np. `mdi`) |
| wariant | odmiana ikony w jednym zestawie, np. `-fill`, `-bold`, `-outline` |
| TSV | plik tekstowy z kolumnami rozdzielonymi tabulatorem, format indeksu |

## 12. Najczęstsze pytania

**Czy program potrzebuje internetu?**
Nie. Zbiór jest lokalny.

**Jak znaleźć ikonę domu?**
`danaco-ikona szukaj house`. Polskie „dom” trafia w przypadkowe podłańcuchy.

**Czy mogę zmienić grubość obrysu?**
Nie ma opcji. Zmień atrybut `stroke-width` przez `sed` (przepis 6.6).

**Dlaczego `--kolor` nie działa dla logotypu?**
Zestaw `logos` ma kolory zaszyte w ikonie.

**Jaki zestaw wybrać do aplikacji?**
`lucide`, chyba że brakuje motywu; wtedy `tabler`, bardzo bliski styl.

**Czy mogę użyć ikon z CC-BY w produkcie klienta?**
Tak, z przypisaniem autora w materiale. Zwykle wygodniej wybrać zestaw MIT.

**Czy SVG jest dostępny dla czytników ekranu?**
Nie sam z siebie. Dodaj `aria-hidden`, `aria-label` albo `role="img"` w HTML.

**Jakie rozmiary wybierać?**
16 px dla tekstu i etykiet, 20 px dla przycisków, 24 px dla nawigacji, 32–48 px dla pustych stanów.

**Co zrobić, gdy ikona jest za gruba przy 16 px?**
Zmień `stroke-width` na 1,75 jednakowo dla wszystkich ikon tego rozmiaru.

**Czy pojedyncza ikona ma jedno znaczenie?**
Tak. Ta sama ikona nie może oznaczać dwóch funkcji w produkcie.

**Jak sprawdzić kod wyjścia?**
Po poleceniu `echo "kod: $?"`. Kod 2 oznacza brak ikony lub zestawu.

**Ile ikon można wyszukać naraz?**
Domyślnie 40 wyników; zmieniasz to opcją `--limit`.

**Czy `svgo` jest potrzebny?**
Nie. Na tym zbiorze daje około 0,3 %, bo pliki są już zoptymalizowane.

## 13. Lista kontrolna przed oddaniem

- [ ] Wszystkie ikony z jednego zestawu podstawowego.
- [ ] Licencje użytych zestawów sprawdzone i spisane.
- [ ] Ikony niosące informację mają kontrast co najmniej 3:1.
- [ ] Przyciski z samą ikoną mają `aria-label` i cel dotykowy co najmniej 24 × 24 px.
- [ ] Kolor ustawiony w CSS albo świadomie na sztywno.
- [ ] Arkusz porównawczy obejrzany.
- [ ] Nazwy ikon wzięte z angielskiego słownika, nie z polskiego tłumaczenia.
- [ ] Ikony dla stanu aktywnego pochodzą z tej samej rodziny co zwykłe.
- [ ] Kod wyjścia każdego wywołania sprawdzony (kod 2 to brak ikony).
- [ ] Logotypy marek nie zostały przerobione.
- [ ] Lista `funkcja → zestaw:nazwa` zapisana w projekcie.
- [ ] Wyniki zapisane w katalogu projektu, a próby w `$TMPDIR`.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/wybor-zestawu-i-licencje.md](references/wybor-zestawu-i-licencje.md) | gdy wybierasz zestaw ikon dla projektu albo sprawdzasz, czy licencja zestawu pozwala na użycie w pracy klienta |
| [references/dobor-ikony-rozmiar-i-dostepnosc.md](references/dobor-ikony-rozmiar-i-dostepnosc.md) | gdy dobierasz ikonę do funkcji, ustalasz rozmiar, kolor i grubość, dbasz o dostępność albo składasz sprite i favicon |
| [scripts/arkusz-ikon.sh](scripts/arkusz-ikon.sh) | gdy trzeba porównać kandydatów w trzech rozmiarach na jednym arkuszu PNG |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-ikona` · danaco-id-0095 · plik `SKILL.md`
