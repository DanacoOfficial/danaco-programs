---
skill: mockup
danaco-id: danaco-id-0022
program: mockup
plik: references/przygotowanie-wejsc.md
temat: "Przygotowanie grafiki przodu, maski folii i mapy normalnych dla sceny wizytówki mockup"
---

# Przygotowanie wejść dla `mockup wizytowka`

## Kiedy czytać ten plik

Czytaj ten plik, zanim pierwszy raz uruchomisz `mockup wizytowka` z grafiką klienta, i za każdym razem,
gdy wynik ma niewyraźny tekst, przesuniętą folię albo tłoczenie w złych miejscach. Jakość mockupu zależy
od wejść bardziej niż od ustawień renderu, a większość problemów pojawia się już na etapie plików.

## Spis treści

1. Grafika przodu
2. Rozdzielczość
3. Maska folii
4. Mapa normalnych (tłoczenie)
5. Folia i tło karty
6. Wejścia testowe
7. Kolejność przygotowania

## 1. Grafika przodu

Opcja `--front` wymaga grafiki w proporcji dokładnie 85:55. Plik ma przedstawiać kartę po cięciu: bez
spadów i znaczników cięcia. Dla 1700×1100 px zachodzi 508 ppi, czyli 20 px na milimetr.

Źródłem bywa PDF z drukarni. Zamień go poleceniem `pdftoppm -r 508 -png`, a następnie przytnij spady.
Spad 3 mm to 60 px z każdej strony przy 508 ppi, więc z obrazu o rozmiarze karty ze spadami trzeba odciąć po
60 px z każdego brzegu, żeby wróciła proporcja 85:55.

```bash
pdftoppm -r 508 -png wizytowka.pdf strona
```

Przepis jest ilustracją i nie jest uruchamiany: nie ma w nim pliku wejściowego, który można by utworzyć
w pustym katalogu, bo PDF pochodzi od klienta lub z drukarni.

## 2. Rozdzielczość

Karta zajmuje w kadrze o szerokości 1600 px około 980 px. Źródło 1700 px daje więc zapas około 1,7 raza,
a tekst pozostaje ostry. Zasada: im większa rozdzielczość renderu, tym większy front.

| Rozdzielczość renderu | Zalecany front |
|---|---|
| 800 px szerokości (podgląd) | wystarcza 1700×1100 |
| 1600 px szerokości (domyślna) | 1700×1100 |
| 3200 px szerokości (`--szer 3200`) | 3400×2200 |

Jeżeli najmniejszy tekst w powiększeniu 100% jest nieczytelny, przyczyną jest za mały front albo za mała
rozdzielczość renderu — szukaj w tej kolejności.

## 3. Maska folii

Maska to obraz czarno-biały: biel oznacza folię, czerń papier. Wymagania:

- ten sam rozmiar co front;
- czysta biel i czerń, ostre krawędzie, bez antyaliasingu w szarościach tam, gdzie krawędź ma być
  ostra;
- dokładne spasowanie z grafiką — eksport z tej samej warstwy wektorowej, z której powstał front.

Szarości są niechciane: dają „półfolię” (mieszanie shaderów). Jeżeli maska powstała z grafiki rastrowej
i ma szarości, zaostrz ją progiem:

```bash przepis
magick -size 400x200 gradient:black-white szare.png
magick szare.png -threshold 50% czyste.png
magick czyste.png -format '%k\n' info:
# oczekiwane: 2
```

Przepis tworzy gradient, a progowanie 50% zamienia go w obraz czarno-biały. Odczyt `%k` podaje liczbę
unikalnych kolorów: wynik 2 potwierdza, że w masce zostały wyłącznie biel i czerń.

## 4. Mapa normalnych (tłoczenie)

Mapa normalnych (`--normal`) odwzorowuje wypukłość tłoczenia. Wygeneruj ją z maski folii, nie z
kolorowej grafiki:

```bash przepis-bez-uruchomienia
# powód: wymaga programu deepbump i maski folii klienta (maska.png)
deepbump maska.png normal.png color_to_normals
```

Z kolorowej grafiki wytłoczyłaby się każda zmiana koloru, więc tłoczenie byłoby widoczne w całej karcie.
Siła tłoczenia w scenie wynosi 1,2. Mapa normalnych działa tylko pod folią, a więc razem z `--folia`.

## 5. Folia i tło karty

- Folia na ciemnym tle karty wygląda najlepiej.
- Złota folia na białym papierze ma mały kontrast. Pokaż ją pod większym kątem, `--kat 45`–`55`, wtedy
  łapie odblask.
- Kolor folii ustawia `--kolor-folii`: `zloto`, `srebro`, `miedz` albo `#RRGGBB`. Konkretny kolor z księgi
  znaku podawaj jako wartość szesnastkową.

## 6. Wejścia testowe

Do prób bez materiałów klienta służy skrypt `$SKILL_DIR/scripts/wejscia-wizytowki.sh`. Tworzy on trzy
pliki w proporcji 85:55 o rozmiarze 1700×1100 px: `front.png` z czerwonym blokiem na białej karcie,
`tyl.png` jako ciemną kartę i `folia.png` jako maskę pokrywającą czerwony blok.

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh wejscia
magick identify -format '%f %wx%h\n' wejscia/front.png wejscia/tyl.png wejscia/folia.png
# oczekiwane: front.png 1700x1100
# oczekiwane: folia.png 1700x1100
```

## 7. Kolejność przygotowania

1. Przytnij front do karty po cięciu, w proporcji 85:55.
2. Wyeksportuj maskę folii z tej samej warstwy, czysta biel i czerń.
3. Wygeneruj mapę normalnych z maski.
4. Wykonaj szybki podgląd z niskimi `--probki`, ustaw kadr, kąt i kolor folii.
5. Dopiero potem ustal kolor marki (`references/kolor-i-ekspozycja.md`) i wykonaj finał.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mockup` · danaco-id-0022 · plik `references/przygotowanie-wejsc.md`
