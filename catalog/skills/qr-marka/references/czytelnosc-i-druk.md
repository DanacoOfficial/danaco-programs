---
skill: qr-marka
danaco-id: danaco-id-0602
program: qr-marka
plik: references/czytelnosc-i-druk.md
temat: "Czytelność kodu QR i przygotowanie do druku: kontrast, korekcja błędów, logo, SVG, kontrola zbarimg, diagnostyka, łańcuchy z innymi programami"
---

# Czytelność i druk

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy kod z polecenia `qr-marka` ma trafić do druku (ulotka, wizytówka, opakowanie), na ciemny lub kolorowy materiał, gdy dodajesz logo, gdy kod się nie odczytuje i trzeba ustalić przyczynę albo gdy planujesz dalszą obróbkę kodu innymi programami. Plik nie opisuje poszczególnych opcji polecenia (to `opcje-i-style.md`); skupia się na tym, czy kod da się zeskanować i jak go bezpiecznie wydrukować.

## Spis treści

1. Zasada: stylizacja nie może zabić odczytu
2. Kontrast
3. Korekcja błędów i logo
4. Rozmiar, margines i odległość odczytu
5. SVG a PNG
6. Kontrola odczytu zbarimg
7. Diagnostyka kodu, który się nie odczytuje
8. Ciemne i kolorowe materiały
9. Łańcuch przygotowania do druku
10. Lista kontrolna przed oddaniem do drukarni

## 1. Zasada: stylizacja nie może zabić odczytu

Kod QR jest nośnikiem danych, a jego ozdobny wygląd to dodatek. Każda decyzja stylizacyjna (kolor, kształt punktów, logo) zabiera czytnikowi część informacji. Dlatego kolejność pracy jest stała: najpierw ustaw wygląd zgodny z marką, potem sprawdź odczyt, a dopiero po pozytywnej kontroli oddaj plik. Brak błędu ze strony polecenia `qr-marka` nie jest dowodem skanowalności: agresywna stylizacja daje kod poprawny strukturalnie, ale niemożliwy do zeskanowania przez aparat telefonu.

## 2. Kontrast

Czytnik rozróżnia ciemne i jasne moduły po różnicy jasności. Wymagania praktyczne:

- moduły wyraźnie ciemniejsze od tła, zawsze; jasny kolor modułów na jasnym tle obniża kontrast;
- brak odwrócenia: jasny kod na ciemnym tle nie odczytuje się. Sprawdzony przykład z 1 października 2026: kolor modułów `#E8E6F0` na tle `#0B0D14` dało kod nieodczytywalny dla `zbarimg` (kod wyjścia 4);
- przy gradiencie oba kolory spełniają wymaganie względem tła; jeden jasny koniec gradientu wystarczy, by część kodu zniknęła dla czytnika;
- dwa bliskie odcienie jednej barwy (ciemny granat na średnim granacie) to zły wybór nawet wtedy, gdy `zbarimg` w kontrolowanych warunkach odczyta kod: aparat telefonu w słabym świetle ma gorsze warunki niż program.

Prosty test kontrastu bez narzędzi: zmniejsz obraz kodu do skali szarości w dowolnym programie graficznym; moduły i tło muszą być wyraźnie różne w jasności. Jeśli zlewają się w szarość, kolory są złe.

## 3. Korekcja błędów i logo

Korekcja błędów (`--korekcja L|M|Q|H`) pozwala odczytać kod mimo zasłonięcia lub uszkodzenia jego części. Poziom `H` toleruje najwięcej (orientacyjnie około 30 procent powierzchni), a cena to gęstszy kod przy tej samej treści.

Zasady:

- z logo zawsze `H`: logo zasłania środek kodu, a odtwarza go właśnie korekcja;
- logo nie większe niż w wartościach z `opcje-i-style.md` (`--logo-rozmiar 0.3` to wartość z przykładu, bezpieczniej mniej); zbyt duże logo przekracza zapas korekcji;
- kody drukowane na materiałach narażonych na otarcia (opakowania, naklejki zewnętrzne) też wymagają `H`, nawet bez logo;
- krótka treść daje rzadszy kod, który lepiej znosi stylizację; skracaj adresy, zanim zaczniesz podnosić korekcję.

Nie mieszaj zasad: wyższa korekcja nie naprawia złego kontrastu ani zbyt małego marginesu; kompensuje wyłącznie zasłonięcie lub zabrudzenie modułów.

## 4. Rozmiar, margines i odległość odczytu

Czytnik musi odróżnić pojedynczy moduł, więc o czytelności decyduje wielkość modułu na materiale, a nie samego kodu. Im gęstszy kod (dłuższa treść, wyższa korekcja), tym więcej modułów i tym mniejszy każdy z nich przy tym samym rozmiarze wydruku. Wnioski praktyczne:

- dla małych powierzchni (wizytówka) używaj krótkiego adresu i prostych kształtów modułów;
- dla dużych powierzchni oglądanych z daleka (plakat, witryna) skaluj kod proporcjonalnie do odległości odczytu; ogólna reguła mówi, że kod powinien mieć rozmiar około jednej dziesiątej odległości, z której będzie skanowany;
- margines (`--margines`) zostaw szeroki: standard QR przewiduje pustą strefę o szerokości czterech modułów, a układ graficzny nie może jej zasłaniać ramkami, tekstem ani zdjęciami;
- minimalny rozmiar wydruku sprawdź na próbnym wydruku docelowej drukarni i na kilku telefonach, bo nie wynika z samego pliku.

## 5. SVG a PNG

| Cecha | SVG | PNG |
|---|---|---|
| skalowanie | bez utraty ostrości | pikselizuje się przy powiększeniu |
| zastosowanie | druk, plakat, opakowanie | strona, aplikacja, ekran |
| rozmiar pliku | w pomiarze 31 295 B przy `--korekcja H` | zależny od rozmiaru i stylizacji; gradient jest cięższy |
| kontrola odczytu | pośrednia (render do PNG) | bezpośrednia przez `zbarimg` |

Do druku zawsze SVG: unika pikselizacji przy dużym powiększeniu, a drukarnia dostaje wektor. Skoro `zbarimg` czyta obrazy rastrowe, kontrolę odczytu SVG wykonujesz na PNG wygenerowanym z identycznymi opcjami; dwa pliki powinny różnić się tylko rozszerzeniem po `-o`. Plik SVG przekaż drukarni razem z informacją o kolorach: kolor w SVG podany jest w RGB, więc jeśli drukarnia pracuje w CMYK, uzgodnij konwersję i sprawdź kontrast po niej na próbnym wydruku.

## 6. Kontrola odczytu zbarimg

Skrypt `scripts/sprawdz-odczyt.sh` wywołuje `zbarimg -q --raw` i porównuje odczytaną treść z oczekiwaną. Wypisuje `odczyt-zgodny` przy zgodności i `odczyt-niezgodny` (kod 1) w pozostałych przypadkach, także gdy czytnik nic nie odczytał; kod 2 oznacza błąd wywołania (zły argument albo brak pliku). Przykład ręczny:

```bash
zbarimg -q --raw qr.png
```

Komunikat D-Bus „Name Error” na wyjściu diagnostycznym `zbarimg` jest nieszkodliwy. Kod wyjścia `zbarimg` 4 oznacza, że w obrazie nie znaleziono kodu. Pamiętaj o granicy tej kontroli: `zbarimg` w kontrolowanych warunkach potwierdza, że kod jest poprawny technicznie, ale nie sprawdza, jak go odczyta aparat telefonu w słabym oświetleniu, pod kątem, z drgającej ręki. Przed drukiem większego nakładu zrób wydruk próbny i sprawdź kod na kilku różnych telefonach.

## 7. Diagnostyka kodu, który się nie odczytuje

| Objaw | Prawdopodobna przyczyna | Co zrobić |
|---|---|---|
| `zbarimg` nic nie znajduje | za niski kontrast lub odwrócone kolory | ciemne moduły na jasnym tle, wyraźna różnica jasności |
| odczyt działa na ekranie, nie działa na wydruku | zbyt mały moduł albo słaby kontrast po konwersji kolorów | większy wydruk, krótszy adres, sprawdzenie kolorów po konwersji |
| odczyt działa bez logo, nie działa z logo | logo za duże lub korekcja niższa niż H | `--korekcja H`, mniejsze `--logo-rozmiar` |
| kod odczytuje się z bliska, nie z daleka | za gęsty kod względem rozmiaru | krótsza treść, większy rozmiar |
| odczytana treść jest inna niż zamierzona | błąd w treści polecenia (cudzysłowy, znaki specjalne) | podaj adres w cudzysłowie, sprawdź `--raw` |
| kod ma niewłaściwy wymiar | brak jawnego `--rozmiar` | podaj `--rozmiar` jawnie |
| gradient psuje odczyt | jeden koniec gradientu jasny | oba kolory ciemne względem tła |
| ozdobne punkty psują odczyt | `dots` lub `classy` przy niskiej korekcji | `rounded` albo `square`, `--korekcja H` |

Metoda eliminacji: wróć do prostego kodu (`--punkty square`, jeden kolor, bez logo, korekcja `H`), sprawdź odczyt, a potem dodawaj elementy stylizacji po jednym, sprawdzając odczyt po każdym. Pierwszy krok, po którym odczyt znika, wskazuje winowajcę.

## 8. Ciemne i kolorowe materiały

Na ciemnych materiałach (czarne opakowanie, granatowa ulotka) nie odwracaj kodu. Rozwiązanie: ciemny kod na jasnej plakietce (tło kodu w jasnym kolorze, z marginesem pełniącym strefę ciszy), a plakietkę umieść na materiale. Na kolorowych materiałach o średniej jasności sprawdź kontrast kodu względem plakietki, nie względem materiału. Jeśli marka wymaga kodu w jasnych kolorach na ciemnym tle, to jest sprzeczne z zasadami czytelności: zaproponuj ciemny kod na jasnej plakietce zamiast spełniać życzenie kosztem odczytu.

## 9. Łańcuch przygotowania do druku

Kolejność typowa dla materiału drukowanego z kodem:

1. Wygeneruj SVG poleceniem `qr-marka` z `--korekcja H` i kolorami marki.
2. Wygeneruj PNG z identycznymi opcjami i sprawdź odczyt (`scripts/sprawdz-odczyt.sh`).
3. Złóż kod w układ materiału programem do składu (na przykład `scribus` albo `weasyprint`), zachowując margines kodu.
4. Przygotuj plik do drukarni narzędziami do PDF (`pdfcpu`, `gs`) według wymagań drukarni.
5. Zrób wydruk próbny i sprawdź kod na telefonach.

Gdy wystarczy zwykły kod czarno-biały, pomiń `qr-marka` i użyj `qrencode`. Gdy potrzebne są inne rodzaje kodów (kody kreskowe, DataMatrix), użyj `zint`. Do generowania kodów z poziomu skryptów Pythona służy `segno`.

## 10. Lista kontrolna przed oddaniem do drukarni

- format SVG, a w nim kolory uzgodnione z drukarnią;
- `--korekcja H` przy logo i przy narażeniu na otarcia;
- moduły wyraźnie ciemniejsze od tła, brak odwrócenia kolorów;
- treść kodu sprawdzona odczytem (`odczyt-zgodny`) na PNG o identycznych opcjach;
- margines kodu zachowany w układzie, bez ramek i tekstu przy kodzie;
- wydruk próbny odczytany przynajmniej na dwóch różnych telefonach, w świetle zbliżonym do docelowego;
- zapisana zasada, że kod wskazuje adres, który klient utrzyma przez cały okres życia materiału.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qr-marka` · danaco-id-0602 · plik `references/czytelnosc-i-druk.md`
