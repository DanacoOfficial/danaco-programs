---
name: modele-obrazu-specjalistyczne
description: "Koloryzacja archiwalnych zdjęć czarno-białych modelem DDColor na CPU (`koloryzuj`): pojedynczy plik albo cały katalog, kontrola rozdzielczości przetwarzania i wątków, bramka nasycenia i pomiar wierności barw. Sięgaj po ten skill przy: „ożyw kolorami stare zdjęcie firmowe do historii/kroniki\", „pokoloruj skan czarno-biały\"."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# Modele obrazu specjalistyczne: koloryzuj

## 1. Do czego służy ta paczka i kiedy sięgać

Mały model AI uruchamiany jako pojedyncze polecenie CLI na CPU, bez potrzeby GPU ani długiego
oczekiwania (sekundy, nie minuty, dla typowego obrazu):

| Narzędzie | Funkcja | Model | Czas typowy |
|---|---|---|---|
| `koloryzuj` | Koloryzacja zdjęcia czarno-białego | DDColor (ICCV 2023) | 2–5 s/zdjęcie |

**Kiedy NIE używać i czym zastąpić:**
- Kolorowanie z pełną kontrolą artystyczną/referencją stylu → ręczna praca w `gimp`/`krita` z warstwą
  koloru — `koloryzuj` daje **automatyczną**, jedną, w pełni zdeterminowaną propozycję kolorów bez
  możliwości wskazania „niebo ma być bardziej błękitne" ani podobnych korekt kierunkowych.
- Duże/wysokorozdzielcze zdjęcia archiwalne wymagające jednocześnie koloryzacji i naprawy
  zarysowań/uszkodzeń → `koloryzuj` **tylko** koloruje, nie naprawia uszkodzeń fizycznych skanu (do
  tego osobne narzędzia restauracji, np. GFPGAN/CodeFormer dla twarzy — skill `danaco-twarze`).

**Zamienniki na serwerze:** `danaco-twarze` (restauracja twarzy na starych zdjęciach), `realesrgan` (powiększanie/poprawa
ostrości — dobry krok **po** koloryzacji dla zdjęć niskiej rozdzielczości).

## 2. Uruchamianie na serwerze Nexusa

```
koloryzuj --help     # DDColor (ICCV 2023) na CPU
```

W `PATH` przez `/danaco-nexus/danaco-programs/bin/koloryzuj`. `koloryzuj` przyjmuje `--rozmiar`
(rozdzielczość przetwarzania wewnętrznego), `--model` (ścieżka do alternatywnych wag) i `--watki`
(liczba wątków CPU).

**Warunki pracy agenta**: model mieści się bezpiecznie w domyślnym limicie czasu `run_program`
(600 s) nawet dla wielu obrazów pod rząd — pojedyncze wywołanie to kwestia kilku sekund. Mimo to, jako
modele AI (zasada „ciężkie modele serwer uruchamia po jednym, reszta czeka w kolejce"), testy w tym
skillu wykonano przez `flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3
timeout 900 …` — dla pojedynczych, sporadycznych wywołań w zadaniu agenta `flock` nie jest ściśle
konieczny (koszt czasowy pojedynczego zapytania jest niski), ale zalecany przy planowaniu **wsadu**
wielu obrazów, żeby nie obciążać współdzielonego CPU serwera równolegle z innymi autorami/modelami.

## 3. koloryzuj — koloryzacja zdjęć czarno-białych (DDColor)

### Opcje istotne w praktyce

```
koloryzuj WEJŚCIE [-o WYJŚCIE] [--rozmiar N] [--model ŚCIEŻKA] [--watki N]
```
Akceptuje zarówno pojedynczy plik, jak i **katalog** (przetwarza wszystkie obrazy w środku, model
ładowany raz dla całego wsadu — wydajniejsze niż wywoływanie osobno na każdym pliku).

### Przepisy przetestowane

**1. Koloryzacja pojedynczego zdjęcia.**
```bash
koloryzuj szary1.png -o kolor1.png
```
Wynik próby: **4,03 s** całkowicie (z czego samo przetwarzanie modelem: **2,4 s**, reszta to
załadowanie wag — „Loading weights from local directory"). Wynik: PNG **sRGB/TrueColor** (potwierdzone
`magick identify`), podczas gdy wejście było w trybie `Gray`.

**2. Koloryzacja całego katalogu naraz (wsad).**
```bash
koloryzuj stare-zdjecia/ -o kolor-katalog/
```
Wynik próby: **4,8 s łącznie** dla **dwóch** zdjęć („czas 3,2 s" zgłoszone przez samo narzędzie jako
czysty czas przetwarzania) — wagi modelu załadowane **raz** dla całego wsadu, nie osobno na plik.
Dla większej liczby zdjęć (kronika firmowa z kilkunastu/kilkudziesięciu archiwalnych fotografii)
zawsze przekazuj **cały katalog na raz**, nie pętlę powłoki wywołującą `koloryzuj` osobno na każdym
pliku — oszczędza to czas ładowania modelu (który w teście stanowił większość całkowitego czasu
pojedynczego wywołania: 4,03 s całości vs 2,4 s samego przetwarzania).

**3. Weryfikacja obiektywna: czy wynik faktycznie ma nasycenie koloru (nie jest nadal odcieniem szarości).**
```bash
magick szary1.png -colorspace HSB -channel G -separate -format "%[fx:mean*255]" info:   # przed: 0
magick kolor1.png -colorspace HSB -channel G -separate -format "%[fx:mean*255]" info:   # po: 205,3
```
Wynik próby: nasycenie **0** (czysta szarość) przed → **205,3 z 255** po koloryzacji — liczbowe,
obiektywne potwierdzenie, że model faktycznie dodał znaczące nasycenie koloru, nie tylko subtelną,
niezauważalną zmianę. To dobra, powtarzalna bramka jakości do automatycznego potwierdzenia w skrypcie
agenta: kanał nasycenia (S w HSB) średnio blisko zera = koloryzacja się nie powiodła/plik nadal szary.

**4. Kontrola rozmiaru przetwarzania (`--rozmiar`) — wpływ na czas, nie na wymiar wyjściowy.**
```bash
koloryzuj szary2.png -o kolor2-maly.png --rozmiar 256
```
Wynik próby: **„czas 1,8 s"** (szybciej niż domyślne ~2,4–3,2 s) — **ale wymiar pliku wyjściowego
pozostał 500×350**, taki sam jak wejście. **Wniosek**: `--rozmiar` steruje **rozdzielczością
wewnętrznego przetwarzania** modelu (DDColor koloruje w niższej rozdzielczości, potem
przeskalowuje/mapuje kolor z powrotem na oryginalny rozmiar), **nie** finalnym wymiarem obrazu — do
przyspieszenia koloryzacji dużych skanów obniż `--rozmiar`, zachowując pełną rozdzielczość wyjściową;
zbyt niska wartość może obniżyć precyzję dopasowania koloru do drobnych detali (nietestowane na ile
punktów — testuj wizualnie dla konkretnego materiału przed przyjęciem niskiej wartości jako standard).

**5. Kontrola liczby wątków CPU (`--watki`) — mniej wątków, dłuższy czas.**
```bash
koloryzuj szary1.png -o kolor1-watki.png --watki 4
```
Wynik próby: **„czas 3,8 s"** — wolniej niż domyślne ustawienie (2,4 s w przepisie 1, prawdopodobnie
korzystające z większej liczby wątków domyślnie). Obniżaj `--watki` **tylko**, gdy serwer jest mocno
obciążony przez inne równoległe zadania i priorytetem jest nieblokowanie całego CPU, nie gdy zależy
na czasie pojedynczego zadania.

**6. Przypadek brzegowy potwierdzony testem: uruchomienie na obrazie JUŻ kolorowym.**
```bash
magick -size 400x300 gradient:"#e0662a"-"#1a2b6d" juz-kolorowe.png
koloryzuj juz-kolorowe.png -o juz-kolorowe-wynik.png
magick compare -metric AE juz-kolorowe.png juz-kolorowe-wynik.png diff-kolor.png
```
Wynik próby: **`AE 120000, fraction 1`** — **wszystkie** 120 000 pikseli (400×300) różnią się od
oryginału, czyli **100% obrazu zostało zmienione**. `koloryzuj` **nie wykrywa**, że wejście jest już
kolorowe, i **zawsze** nakłada własne, wyuczone mapowanie kolorów na kanał luminancji wejścia,
niezależnie od tego, czy oryginalne kolory były już poprawne/zamierzone (np. gradient w dokładnych
kolorach marki). **Pułapka krytyczna dla automatyzacji wsadowej**: nigdy nie kieruj do `koloryzuj`
katalogu **mieszanego** (część zdjęć już kolorowych, część czarno-białych) bez wcześniejszego
rozdzielenia — np. przez sprawdzenie nasycenia każdego pliku (`magick plik -colorspace HSB -channel G
-separate -format "%[fx:mean*255]" info:`, technika z przepisu 3) i skierowania do `koloryzuj`
**wyłącznie** plików z nasyceniem bliskim zeru.

### Wierność barw koloryzacji — pomiar na zdjęciach z kolorowym wzorcem (sprawdzone 02.10.2026)

Cztery kolorowe zdjęcia (800 px, zasób `unsplash-lite`) zamieniono na szarość, pokolorowano i
porównano z oryginałem skryptem `references/ocena-koloryzacji.py` (barwność Haslera-Süsstrunka,
ΔE2000, różnica jasności L):

| `--rozmiar` | czas (4 zdjęcia, 8 wątków) | RAM | barwność wynik / oryginał | ΔE2000 średnio |
|---|---|---|---|---|
| 256 | 4,6 s | 2,2 GB | 0,5–2,4× | 7,6–14,6 |
| 512 (domyślnie) | 8,1 s | 2,4 GB | 0,9–2,5× | 11,5–17,4 |
| 1024 | 23,0 s | 5,0 GB | 1,1–1,9× | 12,6–21,3 |
| kontrola: sama szarość | — | — | 0 | 4,1–12,3 |

Wnioski:
- **Jasność zostaje nietknięta** (średnia różnica L 0,13–0,32) — model zmienia tylko barwę.
- **Barwy są wiarygodne, ale nie prawdziwe.** Portret w niebiesko-fioletowych neonach wyszedł
  ciepły, pomarańczowy; nocny tramwaj z żółto-niebieskimi smugami — czerwono-pomarańczowy. Skóra,
  niebo, roślinność — trafnie. Średnie ΔE2000 po koloryzacji bywało **wyższe niż dla samej szarości**
  (zdjęcie 1: 13,1–21,3 vs 12,3) — błędny kolor jest „dalej” od oryginału niż jego brak.
- **Częste przesycenie**: barwność do 2,5× oryginału; wyższy `--rozmiar` nie poprawia wierności (ΔE
  rośnie), zwiększa czas i pamięć. Do archiwów: `--rozmiar 256–512`.

Zastosowanie: ożywienie archiwalnych zdjęć jako ilustracji (z opisem „koloryzacja cyfrowa”). Nie
nadaje się, gdy kolor jest informacją: barwy produktu, mundury, flagi, logotypy, dokumentacja — tam
koloryzuj ręcznie według źródeł. Bramka techniczna: nasycenie (przepis 3) > 0 oznacza tylko, że
kolor dodano, nie że jest poprawny.

## 4. Jakość studyjna, wydajność, limity, pułapki — zbiorczo

- **`koloryzuj` na wsadzie oszczędza czas ładowania modelu** (sekcja 3, przepis 2) — zawsze wsad
  katalogiem, nie pętla wywołań pojedynczych dla więcej niż jednego zdjęcia.
- **`koloryzuj` niszczy kolor już istniejący** (sekcja 3, przepis 6) — zawsze filtruj wsad do plików
  faktycznie czarno-białych (nasycenie ≈ 0) przed przetworzeniem; nigdy nie zakładaj, że narzędzie
  samo rozpozna i pominie już kolorowe pliki.
- **Poziom studyjny**: dla materiałów „O nas"/kroniki firmowej Danaco po koloryzacji zawsze
  przeprowadź **wizualną** kontrolę człowieka (kolory DDColor bywają stonowane/konserwatywne, czasem
  niedopasowane do rzeczywistych realiów historycznych — np. kolor munduru/tapicerki z epoki) —
  automatyczna koloryzacja to **punkt startowy** do ewentualnej ręcznej korekty w `gimp`, nie
  gotowy, ostateczny wynik bez przeglądu.

## 5. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch archiwalnego zdjęcia do publikacji na stronie „O nas"**: skan czarno-biały →
(opcjonalnie, jeśli skan ma ramkę/tło do usunięcia — wykadrowanie w `magick`/`gimp`, zgodnie z
`kiedy_NIE_uzywac` rejestru) → `koloryzuj` → kontrola nasycenia (sekcja 3, przepis 3) → opcjonalnie
`realesrgan` (powiększenie/wyostrzenie, jeśli skan niskiej rozdzielczości) → `mozjpeg-cjpeg`/`oxipng`
(kompresja finalna, skill `kompresja-obrazu-maksymalna`).

**Weryfikacja wyniku**:
- `koloryzuj`: `magick ... -colorspace HSB -channel G -separate -format "%[fx:mean*255]" info:`
  (sekcja 3, przepis 3) jako automatyczna bramka „czy w ogóle doszło do koloryzacji"; poza tym zawsze
  przegląd wizualny człowieka dla materiałów publikowanych.
