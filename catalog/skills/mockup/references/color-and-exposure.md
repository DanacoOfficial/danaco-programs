---
skill: mockup
danaco-id: danaco-id-0022
program: mockup
plik: references/color-and-exposure.md
temat: "Kolor marki w mockupie wizytówki: opcje --widok i --ekspozycja, pomiary i reguła doboru"
---

# Kolor marki w `mockup wizytowka`

## Kiedy czytać ten plik

Czytaj ten plik, gdy mockup ma pokazać kolor z księgi znaku wiernie: czerwień nie może różowieć, a biały
papier ma zachować fakturę i czytelny tekst. Jeżeli kolor nie jest przedmiotem zlecenia, a liczy się
nastrój światła, domyślne ustawienia wystarczą i ten plik nie jest potrzebny.

## Spis treści

1. Skąd bierze się przesunięcie koloru
2. Pomiar na scenie wizytówki
3. Reguła doboru
4. Procedura dopasowania ekspozycji
5. Zmiana dodana 02.10.2026
6. Pomiar koloru po renderze

## 1. Skąd bierze się przesunięcie koloru

Scena wizytówki działa na silniku `blenderproc`, który po inicjalizacji zostawia transformację widoku
`Filmic` (domyślną w Blenderze 4.2). Dlatego `mockup` bez dodatkowych opcji renderuje kolory inaczej, niż
są w pliku wejściowym: nasycona czerwień przesuwa się ku różowi, a papier wychodzi jako jasna szarość
zamiast bieli. To nie jest błąd grafiki klienta ani maski, tylko skutek domyślnej transformacji widoku.
Opcje `--widok` i `--ekspozycja` pozwalają to skorygować.

## 2. Pomiar na scenie wizytówki

Pomiar z 02.10.2026: czerwony blok `#E30613` na białej karcie, `--blat jasny`, 64 próbki.

| Ustawienie | Czerwień na karcie | Papier | Ocena |
|---|---|---|---|
| `Filmic`, ekspozycja 0 (domyślnie) | `#F15561` | `#F2F2F2` | kolor marki różowieje |
| `Filmic`, −1 EV | `#E13A44` | `#E3E3E3` | nadal przesunięty ku różowi |
| `Standard`, 0 EV | `#FF4C57` | `#FFFFFF` | przepalony papier, tekst się rozmywa |
| `Standard`, −2,5 EV | `#D21E24` | `#D8D8D9` | odcień marki zachowany, papier jasnoszary jak w realnym świetle |
| `Standard`, −3 EV | `#B4181D` | `#B9B9BA` | za ciemno |

Z tabeli wynikają dwa wnioski. Sama zmiana na `Standard` nie wystarcza, ponieważ przy ekspozycji 0 papier
jest przepalony do `#FFFFFF`, a czerwień jaśnieje do `#FF4C57`. Kolor marki jest tam, gdzie papier ma
wartość jasnoszarą, a nie białą: ekspozycję dobiera się więc według bieli papieru, a nie według „ładnego”
obrazu.

## 3. Reguła doboru

Gdy liczy się kolor marki: `--widok Standard` i ekspozycja dobrana tak, żeby papier miał wartość około
`#D0`–`#E0` w każdym kanale. Dla sceny wizytówki odpowiada temu `--ekspozycja -2.5`. `Filmic` (domyślny)
zostaw dla ujęć nastrojowych, w których miękkie światła są ważniejsze od zgodności z księgą znaku.
Wartość `AgX` jest dostępna w opcji `--widok`, ale pomiary dla niej nie zostały wykonane, więc nie ma
dla niej reguły.

Wywołanie wiernego koloru:

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
env -u DISPLAY nice -n 19 mockup wizytowka --front front.png --widok Standard --ekspozycja -2.5 --probki 24 --szer 800 --wys 533 -o wierny.png
test -s wierny.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

## 4. Procedura dopasowania ekspozycji

Gdy scena lub oświetlenie odbiega od pomiaru wzorcowego, ekspozycję trzeba dopasować, a nie
przenosić:

1. wyrenderuj podgląd (`--probki 24 --szer 800 --wys 533`) z `--widok Standard --ekspozycja -2.5`;
2. odczytaj pipetą wartość papieru w równomiernie oświetlonym miejscu;
3. jeśli papier jest wyraźnie jaśniejszy niż `#E0`, obniż ekspozycję (na przykład do −3); jeśli ciemniejszy
   niż `#D0`, podnieś;
4. odczytaj kolor bloku marki na płaskim fragmencie i porównaj z wartością z księgi znaku — odchyłka
   poniżej kilku jednostek w kanale jest akceptowalna dla prezentacji, większa wymaga korekty;
5. po ustaleniu wartości wykonaj render w pełnej jakości z tymi samymi opcjami `--widok` i `--ekspozycja`.

Tabela z sekcji 2 pokazuje, że krok ekspozycji o 0,5 EV zmienia czerwień o kilkadziesiąt jednostek w
kanale czerwonym przy przejściu od −2,5 do −3: z `#D21E24` do `#B4181D`. Dlatego dopasowanie wykonuje
się drobnymi krokami.

## 5. Zmiana dodana 02.10.2026

Opcje `--widok` i `--ekspozycja` dodano do sceny wizytówki 02.10.2026. Przed tą datą scena zawsze
renderowała z `Filmic` i ekspozycją 0, a kolor marki dało się zachować jedynie przez zmianę kodu
sceny. Jeżeli wcześniejsze renderowane wizytówki mają przesunięty kolor, powtórz je z `--widok
Standard --ekspozycja -2.5` i ponów pomiar.

## 6. Pomiar koloru po renderze

Wartość koloru w punkcie odczytasz programem `magick`:

```bash przepis
magick -size 64x64 xc:'#D21E24' kontrola.png
magick kontrola.png -format '%[hex:p{10,10}]' info:
# oczekiwane: D21E24
```

W renderze wskaż punkt wewnątrz płaskiego bloku koloru, z dala od krawędzi i cieni, bo na krawędzi
wartość miesza się z sąsiednim kolorem. Pomiar papieru wykonaj w miejscu równomiernie oświetlonym.
Papier nie może mieć 255/255/255 na dużej powierzchni, bo przepalenie rozmywa tekst.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mockup` · danaco-id-0022 · plik `references/color-and-exposure.md`
