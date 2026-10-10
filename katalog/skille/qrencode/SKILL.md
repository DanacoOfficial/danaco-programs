---
name: qrencode
description: "Koduje tekst lub adres w zwykły kod QR, także Micro QR (qrencode 4.1.1), z tekstu lub adresu do PNG, SVG, EPS albo w terminalu (ASCII, UTF8), z poziomem korekcji od L do H, rozmiarem modułu, marginesem, DPI oraz kolorem planu i tła. OBOWIĄZKOWO użyj, gdy materiał (ulotka, wizytówka, opakowanie, plakat, strona, prezentacja) ma zawierać kod QR prowadzący do adresu lub tekstu, do kodu QR z adresem strony w PNG lub SVG, czarno-białego kodu na druk i do podglądu kodu w terminalu. Format wybiera opcja t, a nie rozszerzenie pliku; kod zawsze weryfikuj odczytem zbarimg. Kody w kolorach marki z logo daje qr-marka, wektorowe z osobnym kolorem wzorców segno, a EAN i DataMatrix zint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0603
  program: qrencode
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "4.1.1"
---

# qrencode

Skill opisuje polecenie `qrencode` w wersji 4.1.1 (`/usr/bin/qrencode`, pakiet systemowy), które koduje tekst lub adres w kod QR i zapisuje go jako obraz
gotowy do wstawienia w materiał albo druk. Do odczytu kodów służy pokrewne polecenie `zbarimg`, opisane w osobnym skillu.

## Do czego służy

`qrencode` koduje dowolny tekst (adres URL, numer telefonu, vCard, dane Wi-Fi) jako kod QR. Zastosowania:

- kod QR na materiał drukowany (ulotka, wizytówka, opakowanie) prowadzący na stronę lub landing,
- kod QR w prezentacji lub PDF, który widz skanuje telefonem,
- kod QR jako element identyfikacji wizualnej (link do portfolio, wydarzenia),
- generowanie wsadowe (unikalny kod na produkt lub zaproszenie) skryptem w pętli,
- szybki podgląd kodu w terminalu (`-t UTF8`, `-t ANSI`) bez otwierania pliku.

Program jest jednym z najszybszych na serwerze: pojedyncze wywołanie trwa około 1–2 ms, pracuje na CPU, bez okna i bez sieci.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| kod QR z adresem strony do PNG lub SVG | `qrencode` | format wybiera `-t` |
| czarno-biały kod na ulotkę lub wizytówkę | `qrencode` | `-s` i `-d` pod druk |
| podgląd kodu w terminalu | `qrencode -t UTF8` | bez pliku |
| odczyt lub weryfikacja kodu | `zbarimg` | `--raw -q` |
| kod w kolorach marki z logo | `qr-marka` | `qrencode` daje jednolity kolor |
| QR wektorowy z osobnym kolorem wzorców | `segno` | SVG z klasami CSS |
| kody kreskowe 1D (EAN, Code 128), DataMatrix, PDF417 | `zint` | `qrencode` robi tylko QR |
| odczyt kodu w skrypcie Pythona | `python-formaty` (zxing-cpp) | zamiast wywołania zewnętrznego |
| optymalizacja SVG | `svgo` | obowiązkowa przed publikacją |
| nałożenie kodu na tło | `magick` | z kodem `PNG32` |

Zasada rozstrzygania: `qrencode` jest prostym, szybkim rdzeniem generowania jednokolorowych kodów QR. Gdy potrzebne są logo, kolory marki, wektorowe "oczy" lub inna
symbolika, wybierz narzędzie z tabeli.

### Czego qrencode nie robi

- Nie dekoduje kodów; służy do tego `zbarimg`.
- Nie wstawia logo ani nie koloruje osobno wzorców pozycjonujących.
- Nie generuje kodów kreskowych ani DataMatrix.
- Nie określa formatu po rozszerzeniu pliku.
- Nie pomieści dużych danych binarnych (limit około 3 KB przy najniższej korekcji).

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `qrencode` |
| Ścieżka | `/usr/bin/qrencode` (pakiet systemowy, bez nakładki) |
| Wersja | 4.1.1 |
| Dekoder | `/danaco-nexus/danaco-programs/bin/zbarimg` (ZBar 0.23) |
| Alternatywy | `qr-marka`, `segno`, `zint` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `qrencode --version` |

Program jest bezstanowy: nie ma pamięci podręcznej ani plików konfiguracyjnych, tworzy tylko plik wskazany opcją `-o`. Wyniki zapisuj w katalogu projektu, a próby wsadowe
w `$TMPDIR`; nigdy w katalogu domowym konta ani w `/danaco-nexus/danaco-programs`.

## Zasady uruchamiania

1. **Format przez `-t`.** Rozszerzenie w `-o` niczego nie zmienia: bez `-t SVG` powstanie PNG o nazwie `.svg`.
2. **Zawsze `-o plik`.** Bez `-o` program wypisuje binarny PNG na standardowe wyjście.
3. **Treść ze znakami specjalnymi przez `-r` lub standardowe wejście.** Adresy z `&`, `#`, `?` psują się w argumencie powłoki.
4. **Weryfikacja odczytem.** `zbarimg --raw -q kod.png` ma zwrócić dokładnie zakodowaną treść.
5. **Domyślna korekcja to `L`.** Na opakowanie, naklejkę i pod logo podnieś do `Q` lub `H`.
6. **Margines co najmniej domyślny (4).** Kod z `-m 0` bywa nieskanowalny.
7. **Do druku `-d 300` i `-s` policzone pod rozmiar fizyczny.** Domyślny moduł ma 3 piksele.
8. **SVG przez `svgo`.** Surowy SVG jest nadmiarowy (19 256 B wobec 4 322 B po optymalizacji).
9. **Kontrast sprawdź telefonem.** Kolor marki na jasnym tle bywa nieczytelny.
10. **Kodów odwróconych (jasny na ciemnym) nie używaj.** Część skanerów ich nie czyta.

## Opcje

| Flaga | Działanie |
|---|---|
| `-o PLIK` | plik wyjściowy (`-` to standardowe wyjście) |
| `-t FORMAT` | `PNG`, `PNG32`, `SVG`, `EPS`, `XPM`, `ANSI`, `ANSI256`, `ASCII`, `ASCIIi`, `UTF8`, `UTF8i`, `ANSIUTF8` |
| `-s N` | rozmiar modułu w pikselach (domyślnie 3) |
| `-l {L,M,Q,H}` | poziom korekcji (domyślnie `L`) |
| `-m N` | margines w modułach (domyślnie 4) |
| `-d N` | DPI zapisywane w PNG |
| `-r PLIK` | treść z pliku |
| `--foreground`, `--background` | kolory RRGGBB |
| `-M` | Micro QR |
| `-S` | symbole strukturalne (z `-v`) |

Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź je w pomocy programu. Pełny opis, rozmiary i druk: `references/opcje-i-druk.md`.

## Przepisy

Przepisy uruchamiane generują kody w pustym katalogu i sprawdzają je odczytem `zbarimg` oraz narzędziem `identify`. Rozmiary obrazów pochodzą z pomiarów dla adresu
`https://danaco-group.pl/oferta`.

### Przepis 1: wersja programu

```bash przepis
qrencode --version 2>&1 | grep -o '4.1.1' | sort -u
# oczekiwane: 4.1.1
```

### Przepis 2: kod QR i odczyt kontrolny

```bash przepis
qrencode -o kod.png "https://danaco-group.pl/oferta"
zbarimg --raw -q kod.png
# oczekiwane: https://danaco-group.pl/oferta
```

### Przepis 3: poziom korekcji L (domyślny)

```bash przepis
qrencode -l L -o k_L.png "https://danaco-group.pl/oferta"
identify -format '%wx%h\n' k_L.png
# oczekiwane: 99x99
```

### Przepis 4: poziom korekcji H daje większy kod

```bash przepis
qrencode -l H -o k_H.png "https://danaco-group.pl/oferta"
identify -format '%wx%h\n' k_H.png
# oczekiwane: 123x123
```

### Przepis 5: margines wpływa na rozmiar

```bash przepis
qrencode -m 0 -o m0.png "test"
qrencode -m 4 -o m4.png "test"
echo "$(identify -format '%wx%h' m0.png) $(identify -format '%wx%h' m4.png)"
# oczekiwane: 63x63 87x87
```

### Przepis 6: większy moduł do druku

```bash przepis
qrencode -s 10 -o duzy.png "https://danaco-group.pl/oferta"
identify -format '%wx%h\n' duzy.png
# oczekiwane: 330x330
```

### Przepis 7: DPI zapisane w PNG

```bash przepis
qrencode -d 300 -s 10 -o dpi300.png "https://danaco-group.pl/oferta"
identify -format 'dpi=%x %U\n' dpi300.png
# oczekiwane: dpi=118.1
# oczekiwane: PixelsPerCentimeter
```

### Przepis 8: rozszerzenie nie decyduje o formacie

Bez opcji `-t SVG` plik `kod.svg` zawiera PNG.

```bash przepis
qrencode -o kod.svg "https://danaco-group.pl/oferta"
head -c 4 kod.svg | tail -c 3; echo
# oczekiwane: PNG
```

### Przepis 9: SVG tworzy opcja t

```bash przepis
qrencode -t SVG -o kod.svg "https://danaco-group.pl/oferta"
head -c 100 kod.svg | grep -o '<?xml' | sort -u
# oczekiwane: <?xml
```

### Przepis 10: podgląd w terminalu

```bash przepis
qrencode -t UTF8 -m 1 "https://danaco-group.pl/oferta" | wc -l | grep -qv '^0$' && echo podglad-wypisany
# oczekiwane: podglad-wypisany
```

### Przepis 11: treść ze standardowego wejścia

Treść czytana jest ze standardowego wejścia tylko wtedy, gdy nie podasz jej argumentem. Myślnik `-` na końcu nie oznacza wejścia: `qrencode` zakoduje znak „-” jako treść kodu (sprawdzone 10.10.2026), a potok zostanie pominięty.

```bash przepis
echo -n "https://danaco-group.pl/z/A001" | qrencode -o stdin.png
zbarimg --raw -q stdin.png
echo -n "https://danaco-group.pl/z/A001" | qrencode -o mysl.png -
zbarimg --raw -q mysl.png | sed 's/^/z myślnikiem: /'
# oczekiwane: https://danaco-group.pl/z/A001
# oczekiwane: z myślnikiem: -
```

### Przepis 12: adres ze znakami specjalnymi przez plik

```bash przepis
printf 'https://danaco-group.pl/?a=1&b=2#x' > tresc.txt
qrencode -r tresc.txt -o zpliku.png
zbarimg --raw -q zpliku.png
# oczekiwane: https://danaco-group.pl/?a=1&b=2#x
```

### Przepis 13: Micro QR

```bash przepis
qrencode -M -o micro.png "12345"
identify -format '%wx%h\n' micro.png
# oczekiwane: 45x45
```

### Przepis 14: przezroczyste tło

```bash przepis
qrencode -t PNG32 --background=FFFFFF00 -o alfa.png "https://danaco-group.pl/oferta"
identify -format '%[channels]\n' alfa.png
# oczekiwane: srgba
```

### Przepis 15: kod odwrócony nie jest czytany

Jasny kod na ciemnym tle nie daje odczytu, a `zbarimg` kończy się kodem 4.

```bash przepis
qrencode --foreground=FFFFFF --background=0B0D14 -o odwrocony.png "https://danaco-group.pl/oferta"
kod=0; zbarimg --raw -q odwrocony.png > /dev/null || kod=$?
echo "kod=$kod"
# oczekiwane: kod=4
```

### Przepis 16: wsad z weryfikacją skryptem z paczki

```bash przepis
printf 'https://danaco-group.pl/z/A001\nhttps://danaco-group.pl/z/A002\n' > lista.txt
sh "$SKILL_DIR/scripts/generuj-i-sprawdz.sh" lista.txt kody
# oczekiwane: zgodne=2 bledne=0
```

### Przepis 17: Wi-Fi

```bash przepis
qrencode -o wifi.png "WIFI:T:WPA;S:Nazwa-Sieci;P:HasloSieci;;"
zbarimg --raw -q wifi.png
# oczekiwane: WIFI:T:WPA;S:Nazwa-Sieci;P:HasloSieci;;
```

### Przepis 18: optymalizacja SVG

```bash przepis-bez-uruchomienia
# powód: wymaga programu svgo, a rozmiar wyniku zależy od wersji; test dotyczy tylko jego obecności w środowisku klienta
qrencode -t SVG -o kod.svg "https://danaco-group.pl/oferta"
svgo kod.svg -o kod.min.svg
```

## Scenariusze zleceń

### A. Kod QR na ulotkę

1. Ustal adres docelowy i rozmiar fizyczny kodu (na przykład 3x3 cm).
2. Wybierz format: SVG (skalowalny) lub PNG z `-d 300` i `-s` policzonym pod rozmiar.
3. Dobierz korekcję (`M` dla papieru) i zachowaj margines co najmniej 4.
4. Zweryfikuj `zbarimg --raw -q` i telefonem.
5. Oddaj SVG po `svgo` lub PNG z zapisanym DPI.

### B. Kod QR na stronę lub prezentację

1. Wygeneruj SVG (`-t SVG`) i zoptymalizuj `svgo`.
2. Wstaw do strony; sprawdź skanowanie z ekranu telefonu.
3. W prezentacji zapewnij duży rozmiar i jasne tło.

### C. Wsad: unikalny kod na produkt

1. Przygotuj listę treści (jedna w wierszu).
2. Uruchom `scripts/generuj-i-sprawdz.sh LISTA KATALOG`.
3. Sprawdź podsumowanie `zgodne=N bledne=N`; błędne wygeneruj ponownie.
4. Gotowy komplet przenieś do projektu.

### D. Wi-Fi lub wizytówka

1. Przygotuj treść w formacie `WIFI:...` albo plik vCard.
2. Użyj `-r` dla vCard i wieloliniowych treści.
3. Zweryfikuj odczytem i telefonem. Pamiętaj, że hasło lub dane osobowe są w kodzie jawne.

### E. Kod w kolorach marki

1. Jednolity kolor ciemny na jasnym tle: `--foreground` i `--background`, kontrast sprawdzony telefonem.
2. Logo w środku lub kolory wzorców: `qr-marka` lub `segno`.

## Najczęstsze pułapki

1. **Rozszerzenie zamiast `-t`.** Plik `.svg` bez `-t SVG` to PNG.
2. **Brak `-o`.** Binarny PNG leci na terminal.
3. **Znaki specjalne w argumencie.** `&` i `#` psują treść.
4. **Margines zero.** Kod nieskanowalny w realnych warunkach.
5. **Zbyt długa treść.** Gęsta siatka, trudny odczyt; koduj skrócony link.
6. **Za słaby kontrast koloru marki.** Odczyt zawodzi.
7. **Kod odwrócony.** `zbarimg` go nie czyta.
8. **Domyślny moduł 3 piksele na druk.** Zbyt mały; użyj `-s` i `-d`.
9. **Brak weryfikacji odczytem.** Zepsuty kod trafia do druku.
10. **Micro QR sprawdzany `zbarimg`.** Nie jest odczytywany; sprawdź telefonem.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik `.svg` nie otwiera się | brak `-t SVG` | dodaj `-t SVG` |
| kod nieskanowalny | `-m 0` lub słaby kontrast | `-m 4`, ciemny plan na jasnym tle |
| kod zbyt gęsty | długa treść, mały moduł | skróć link, zwiększ `-s` |
| adres obcięty | cytowanie w powłoce | `-r plik.txt` |
| `zbarimg` zwraca kod 4 | kod pusty, uszkodzony lub odwrócony | sprawdź kontrast, rozmiar i inwersję |
| potrzebne logo | `qrencode` ich nie wstawia | `qr-marka` |
| potrzebny EAN lub DataMatrix | `qrencode` robi tylko QR | `zint` |
| kolor marki znika na wydruku | mały kontrast jasnościowy | test telefonem na próbce |

## Weryfikacja wyniku

1. `zbarimg --raw -q kod.png` zwraca dokładnie zakodowaną treść (kod wyjścia 0).
2. Wymiary i DPI zgodne z oczekiwaniem (`identify`).
3. Dla SVG: format poprawny (`<?xml`) i po `svgo`.
4. Kod przetestowany telefonem w docelowym rozmiarze i na docelowym materiale.
5. W raporcie: treść, format, poziom korekcji, rozmiar, wynik odczytu.

## Łączenie z innymi programami

1. `zbarimg` weryfikuje kod odczytem.
2. `svgo` optymalizuje SVG.
3. `magick`, `vips` nakładają kod na tło i skalują.
4. `identify` sprawdza wymiary i DPI.
5. `rsvg-convert` renderuje SVG do PNG w wybranej rozdzielczości.
6. `qr-marka`, `segno`, `zint` zastępują `qrencode` tam, gdzie potrzeba logo, wektorowych wzorców lub innych symbolik.
7. Scribus przyjmuje EPS i SVG do składu DTP.

## Listy kontrolne

### Przed generowaniem

- [ ] Treść ostateczna, w razie znaków specjalnych w pliku.
- [ ] Format wybrany przez `-t`.
- [ ] Poziom korekcji i margines dobrane do zastosowania.
- [ ] Rozmiar fizyczny i DPI policzone dla druku.

### Po generowaniu

- [ ] Odczyt `zbarimg` zgodny z treścią.
- [ ] SVG po `svgo`.
- [ ] Test telefonem na próbce.
- [ ] Wynik w katalogu projektu.

## Wzór raportu

| Pole | Treść |
|---|---|
| Treść | zakodowany adres lub dane |
| Parametry | format, `-s`, `-d`, `-l`, `-m`, kolory |
| Rozmiar | wymiary w pikselach i docelowe w centymetrach |
| Weryfikacja | wynik `zbarimg` i test telefonem |
| Uwagi | ograniczenia (kontrast, długość treści) |

## Rozstrzyganie niejasności w zleceniu

- „Zrób kod QR”: ustal treść, format i miejsce użycia (druk, ekran).
- „QR z logo”: `qr-marka`.
- „QR w kolorach firmy”: ciemny kolor na jasnym tle ze sprawdzeniem kontrastu; logo wymaga `qr-marka`.
- „QR na opakowanie”: poziom `Q` lub `H`, duży margines, test na materiale.
- „Dużo danych w kodzie”: koduj link do zasobu zamiast danych.

## Najczęstsze pytania

**Czy mogę wybrać format po rozszerzeniu pliku?**
Nie. Format wybiera opcja `-t`.

**Jaki poziom korekcji wybrać?**
`L` lub `M` na zwykły papier, `Q` lub `H` na opakowania i pod logo.

**Czy qrencode czyta kody?**
Nie. Użyj `zbarimg`.

**Czy mogę zakodować polskie znaki?**
Tak; odczyt `zbarimg` zwrócił poprawnie adres z polskimi znakami.

**Ile danych zmieści kod?**
Do około 3 KB przy najniższej korekcji; im więcej, tym gęstszy kod.

## Słownik pojęć

- **Moduł:** pojedynczy kwadrat kodu QR.
- **Margines (quiet zone):** pusty obszar wokół kodu wymagany do odczytu.
- **Korekcja błędów:** nadmiarowość pozwalająca odczytać uszkodzony kod (L, M, Q, H).
- **Micro QR:** mniejszy wariant kodu QR dla krótkich danych.
- **Symbole strukturalne:** seria połączonych kodów dla danych ponad pojemność.
- **vCard:** format wizytówki kontaktowej.

## Granice zastosowania

`qrencode` generuje poprawny kod, ale nie gwarantuje czytelności w konkretnym użyciu: ostateczny test wykonuje człowiek telefonem w docelowym rozmiarze, na
docelowym materiale i w docelowym oświetleniu. Jeżeli zlecenie wymaga identyfikacji marki w kodzie lub niestandardowych symbolik, zgłoś zamawiającemu, że potrzebne jest
inne narzędzie z tabeli.

## Kolejność działań przy zleceniu

1. Ustal treść kodu i sprawdź, czy jest ostateczna; zmiana adresu po druku wymaga nowego kodu.
2. Ustal miejsce użycia: papier, opakowanie, ekran, prezentacja, terminal.
3. Wybierz format przez `-t`: SVG do skalowania, PNG z `-d` i `-s` do druku rastrowego, EPS do DTP, UTF8 do podglądu.
4. Dobierz poziom korekcji: `L` lub `M` na zwykły papier, `Q` lub `H` na opakowanie i pod logo.
5. Zachowaj margines co najmniej domyślny albo zapewnij go w kompozycji materiału.
6. Wygeneruj kod w katalogu projektu, a próby w `$TMPDIR`.
7. Odczytaj kod `zbarimg --raw -q` i porównaj z treścią.
8. Zoptymalizuj SVG przez `svgo`.
9. Opisz w raporcie parametry i wynik odczytu.

## Dane i prywatność

- Kod QR nie szyfruje treści: każdy, kto go zeskanuje, widzi całość. Hasło Wi-Fi, dane z vCard i adresy z tokenami są jawne.
- Nie koduj sekretów ani adresów z jednorazowymi tokenami dostępu w kodzie przeznaczonym do druku masowego.
- Plik z kodem zawierającym hasło traktuj jak hasło: nie zapisuj go w repozytorium ani w raporcie.
- Adres kodowany do druku powinien być stały; przekierowanie po stronie serwisu pozwala zmienić cel bez wymiany nakładu.
- Treść zakodowaną w kodzie podawaj w raporcie tylko wtedy, gdy nie jest poufna.

## Dobór poziomu korekcji do zastosowania

| Zastosowanie | Poziom | Powód |
|---|---|---|
| ekran, prezentacja, strona | `L` lub `M` | brak zabrudzeń i zagięć, mniejszy kod |
| ulotka, wizytówka, plakat | `M` | drobne zagięcia i zabrudzenia |
| opakowanie, naklejka zewnętrzna | `Q` lub `H` | ścieranie i uszkodzenia powierzchni |
| kod z logo na środku | `H` | logo zasłania część modułów (realizuje `qr-marka`) |

Wyższy poziom powiększa kod: dla adresu z przepisów rozmiar rośnie od 99x99 (`L`) do 123x123 (`H`). Przy długiej treści wyższa korekcja daje
bardzo gęsty kod, więc najpierw skróć adres, a dopiero potem podnoś poziom.

## Rachunek rozmiaru do druku

Rozmiar fizyczny kodu wynika z liczby pikseli i DPI zapisanego w PNG. Przy 300 DPI jeden centymetr to około 118 pikseli, więc kod o boku 3 cm potrzebuje
około 350 pikseli. Wynik kodu zależy też od liczby modułów, która rośnie z długością treści i poziomem korekcji. Sposób postępowania:

1. Wygeneruj kod z domyślnym `-s` i odczytaj jego wymiar przez `identify`.
2. Podziel docelową liczbę pikseli przez ten wymiar i zaokrąglij w górę, aby dostać `-s`.
3. Wygeneruj kod ponownie z tym `-s` i z `-d 300`.
4. Sprawdź wymiary i odczyt, a następnie wstaw plik do materiału bez skalowania nieproporcjonalnego.

Dla materiału wektorowego pomiń rachunek i użyj SVG, który skaluje się bez utraty ostrości.

## Zastosowanie wsadowe

Skrypt `scripts/generuj-i-sprawdz.sh` przyjmuje listę treści (jedna w wierszu) i katalog wynikowy, a opcjonalne dalsze argumenty przekazuje do `qrencode`. Dla każdego
wiersza tworzy `kod-001.png`, `kod-002.png` itd. i sprawdza go odczytem. Na końcu wypisuje `zgodne=N bledne=N` i kończy się kodem 1 przy dowolnym błędzie. Przykład z
wyższą korekcją i większym modułem:

```bash przepis-bez-uruchomienia
# powód: ilustruje przekazanie opcji do qrencode przez skrypt; wynik zależy od dostarczonej listy
sh scripts/generuj-i-sprawdz.sh lista.txt kody -l Q -s 8
```

Skrypt nie nadpisuje listy ani nie usuwa wyników; powtórne uruchomienie w tym samym katalogu nadpisuje pliki o tych samych numerach.

## Pliki paczki

- `references/opcje-i-druk.md`: sięgnij po nią, gdy dobierasz format, rozmiar, DPI, korekcję, margines i kolory, optymalizujesz SVG albo generujesz Micro QR i kody
  z przezroczystym tłem.
- `references/tresci-i-pojemnosc.md`: sięgnij po nią, gdy kodujesz adres ze znakami specjalnymi, dane Wi-Fi, vCard lub link otwierający akcję w telefonie, albo kod jest zbyt gęsty.
- `references/weryfikacja-i-alternatywy.md`: sięgnij po nią, gdy weryfikujesz kod odczytem, nakładasz go na tło, potrzebujesz logo, wektorowych wzorców lub kodów
  kreskowych, albo diagnozujesz nieskanowalny kod.
- `scripts/generuj-i-sprawdz.sh`: uruchom go z listą treści i katalogiem wynikowym, żeby wygenerować kody i sprawdzić każdy odczytem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qrencode` · danaco-id-0603 · plik `SKILL.md`
