---
skill: blenderproc
danaco-id: danaco-id-0011
program: blenderproc
plik: references/kolor-i-ekspozycja.md
temat: "Transformacja widoku i ekspozycja: zachowanie koloru marki w renderach blenderproc"
---

# Kolor marki w renderach: transformacja widoku i ekspozycja

## Kiedy czytać ten plik

Czytaj ten plik, gdy render ma pokazać kolor z księgi znaku wiernie — czerwień nie może różowieć, żółć
oliwkowieć, a biały papier ma zachować fakturę i czytelny tekst. Dotyczy to zarówno własnych scen
`blenderproc run`, jak i mockupu `mockup wizytowka` (opcje `--widok` i `--ekspozycja`). Jeśli
kolor nie ma znaczenia, a liczy się nastrój światła, ten plik nie jest potrzebny.

## 1. Skąd bierze się przesunięcie koloru

Funkcja `bproc.init()` zostawia w scenie transformację widoku `Filmic` (domyślną w Blenderze 4.2).
Transformacja ta zagęszcza jasne tony i desaturuje kolory nasycone, dlatego wartości z renderu różnią się
od wartości wejściowych. Pomiar na płaszczyznach emisyjnych w kolorach marki (wykonany 02.10.2026):

| Kolor wejściowy | Filmic (domyślny) | Standard |
|---|---|---|
| `#E30613` | `#C40814` | `#E30613` |
| `#0057B8` | `#0061AF` | `#0057B8` |
| `#FFD100` | `#CDBC00` | `#FED100` |

Przy `Standard` kolory emisyjne wracają praktycznie bez zmian (żółć różni się o jedną jednostkę w kanale
czerwonym). Wniosek jest prosty: jeżeli sceną ma być pokazany kolor z księgi znaku, transformację widoku
trzeba ustawić jawnie, bo domyślna jej nie zachowuje.

## 2. Kolor w scenie oświetlonej: wizytówka

Płaszczyzna emisyjna to przypadek graniczny. W scenie z kartą papierową oświetloną światłem (mockup
wizytówki: czerwony blok `#E30613` na białej karcie, `--blat jasny`, 64 próbki) wynik zależy od pary
transformacja–ekspozycja:

| Ustawienie | Czerwień na karcie | Papier | Ocena |
|---|---|---|---|
| `Filmic`, ekspozycja 0 (domyślnie) | `#F15561` | `#F2F2F2` | kolor marki różowieje |
| `Filmic`, −1 EV | `#E13A44` | `#E3E3E3` | nadal przesunięty ku różowi |
| `Standard`, 0 EV | `#FF4C57` | `#FFFFFF` | przepalony papier, tekst się rozmywa |
| `Standard`, −2,5 EV | `#D21E24` | `#D8D8D9` | odcień marki zachowany, papier jasnoszary jak w realnym świetle |
| `Standard`, −3 EV | `#B4181D` | `#B9B9BA` | za ciemno |

Dwie rzeczy wynikają z tej tabeli. Po pierwsze, sama zmiana na `Standard` nie wystarcza: przy ekspozycji 0
papier jest przepalony (`#FFFFFF`), a czerwień jaśnieje do `#FF4C57`. Po drugie, kolor marki jest tam,
gdzie papier ma wartość jasnoszarą, nie białą. Dlatego ekspozycję dobiera się według bieli papieru, nie
według „ładnego” obrazu.

## 3. Reguła doboru

Gdy liczy się kolor marki, użyj `Standard` i ekspozycji dobranej tak, żeby papier miał wartość w
przybliżeniu od `#D0` do `#E0` w każdym kanale. W scenie wizytówki odpowiada temu −2,5 EV. `Filmic`
zostaw dla ujęć nastrojowych, w których miękkie światła są ważniejsze od zgodności z księgą znaku.

Dobór ekspozycji dla nowej sceny jest iteracją z pomiarem, nie zgadywaniem:

1. wyrenderuj podgląd w małej rozdzielczości i niewielkiej liczbie próbek;
2. zmierz biel papieru (albo najjaśniejszej powierzchni referencyjnej) pipetą;
3. jeśli biel przekracza zakres, obniż ekspozycję; jeśli jest zbyt ciemna, podnieś;
4. zmierz kolor marki na płaskim fragmencie bloku koloru i porównaj z wartością wejściową;
5. dopiero ustalony zestaw ustawień wykonaj w pełnej jakości.

## 4. Ustawienie w skryptach i w mockupie

W skrypcie własnym:

```python
bpy.context.scene.view_settings.view_transform = "Standard"
bpy.context.scene.view_settings.exposure = -1.0      # dobierz pomiarem bieli
```

W mockupie wizytówki odpowiadają temu opcje `--widok Standard --ekspozycja -2.5`. Opcji `AgX` nie
oceniano na kolorach marki — tabela powyżej obejmuje `Filmic` i `Standard`.

## 5. Pomiar koloru po renderze

Wartość koloru w punkcie odczytasz poleceniem programu `magick`:

```bash przepis
magick -size 64x64 xc:'#E30613' kontrola.png
magick kontrola.png -format '%[hex:p{10,10}]' info:
# oczekiwane: E30613
```

Przepis pokazuje składnię pipety (`%[hex:p{X,Y}]`). W renderze wskaż współrzędne punktu leżącego
wewnątrz płaskiego bloku koloru, z dala od krawędzi i cieni, bo na krawędzi wartość miesza się z
sąsiednim kolorem. Odczyt na papierze wykonaj w miejscu równomiernie oświetlonym.

## 6. Ograniczenia pomiaru

Wartości w tabelach zmierzono na konkretnych scenach: płaszczyznach emisyjnych i scenie wizytówki z
jednym zestawem świateł. W innej scenie wartości liczbowe będą inne, a stały pozostaje sposób
postępowania: jawny `Standard`, ekspozycja dobrana według bieli, pomiar koloru marki po renderze. Nie
przenoś więc wartości −2,5 EV do sceny o innym oświetleniu bez ponownego pomiaru.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blenderproc` · danaco-id-0011 · plik `references/kolor-i-ekspozycja.md`
