---
skill: qr-marka
danaco-id: danaco-id-0602
program: qr-marka
plik: references/opcje-i-style.md
temat: "Opcje qr-marka: kolory, gradient, tło, kształty punktów i narożników, logo, margines, rozmiar, format, czas i waga plików"
---

# Opcje i style kodu QR

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy musisz zdecydować, jaką wartość nadać konkretnej opcji polecenia `qr-marka`, albo gdy wynik wygląda inaczej, niż oczekiwano. Plik opisuje opcje po kolei, wskazuje ich wpływ na wygląd i czytelność oraz podaje zmierzone czasy i rozmiary plików. Zasady kontrastu, korekcji błędów i druku są w `czytelnosc-i-druk.md`; tutaj są tylko tam, gdzie opcja bezpośrednio ich dotyczy.

## Spis treści

1. Pełna składnia
2. Treść kodu
3. Plik wynikowy i rozmiar
4. Kolor i gradient
5. Tło
6. Kształt punktów
7. Narożniki i środki
8. Logo
9. Margines
10. Korekcja błędów
11. Pomiary
12. Przykładowe zestawy

## 1. Pełna składnia

```
qr-marka "https://adres" [-o qr.svg|qr.png] [--rozmiar 1024] [--kolor '#1d1b4b']
  [--kolor2 '#8b7cf6'] [--tlo '#ffffff'|transparent]
  [--punkty square|dots|rounded|classy|classy-rounded|extra-rounded]
  [--narozniki square|dot|extra-rounded] [--srodki square|dot] [--kolor-naroznikow '#...']
  [--logo znak.svg|znak.png] [--logo-rozmiar 0.3] [--margines 24] [--korekcja L|M|Q|H]
```

Kolory podawaj w cudzysłowie lub apostrofach, bo znak `#` bez nich zostanie potraktowany przez powłokę jako początek komentarza.

## 2. Treść kodu

Pierwszy argument to tekst zakodowany w kodzie: najczęściej adres internetowy. Im krótszy tekst, tym prostszy (mniej gęsty) kod, a prosty kod łatwiej odczytać z daleka, z małego wydruku lub przy stylizacji. Jeśli klient ma bardzo długi adres z parametrami śledzącymi, rozważ krótki adres przekierowujący na jego stronie: kod z krótkiego adresu jest wyraźnie czytelniejszy. Treść podawaj w cudzysłowie, bo adres zawiera znaki specjalne powłoki (`?`, `&`).

## 3. Plik wynikowy i rozmiar

| Opcja | Znaczenie |
|---|---|
| `-o plik.svg` | wynik wektorowy |
| `-o plik.png` | wynik rastrowy |
| `--rozmiar N` | bok obrazu w pikselach (dla PNG) |

Format wynika z rozszerzenia po `-o`. Domyślny rozmiar PNG to 1024 px; podanie `--rozmiar 512` dało PNG 512 na 512. Podawaj `--rozmiar` jawnie w skryptach, gdy wymiar ma znaczenie dla układu. Do druku wybieraj SVG, bo skaluje się bez utraty ostrości; plik SVG ma poprawną strukturę z elementami `<clipPath>` dla poszczególnych części, co zapewnia ostre krawędzie modułów niezależnie od skali.

## 4. Kolor i gradient

| Opcja | Znaczenie |
|---|---|
| `--kolor` | kolor modułów (jednolity albo początek gradientu) |
| `--kolor2` | drugi kolor; jego podanie włącza gradient dwukolorowy |
| `--kolor-naroznikow` | osobny kolor narożników (trzech dużych znaczników pozycji) |

Zasada nadrzędna: moduły zawsze wyraźnie ciemniejsze od tła. Czytniki rozpoznają kod po kontraście jasności, nie po odcieniu, więc ciemny granat, ciemna zieleń czy bordo działają dobrze, a pastelowe kolory na białym tle nie. Przy gradiencie obu kolorów dotyczy ten sam wymóg: oba końce gradientu muszą mieć wysoki kontrast względem tła. Gradient daje cięższy plik niż kolor jednolity, bo w obszarach przejścia jest więcej unikalnych wartości pikseli: w pomiarze PNG z gradientem 1024 na 1024 miał 97 090 B, a jednolity 512 na 512 miał 15 753 B.

## 5. Tło

| Wartość `--tlo` | Efekt |
|---|---|
| `#ffffff` i inne kolory | tło w stałym kolorze |
| `transparent` | tło przezroczyste |

Tło przezroczyste ma sens, gdy kod będzie umieszczony na jasnym podłożu w układzie graficznym. Pamiętaj, że o kontraście decyduje ostateczne tło, na którym kod wyląduje, a nie ustawienie w poleceniu: kod z przezroczystym tłem położony na ciemnym materiale jest nieczytelny tak samo jak kod z ciemnym tłem. Dla bezpieczeństwa nadawaj kodowi własne jasne tło (plakietkę) i dopiero ją umieszczaj na ciemnym materiale.

## 6. Kształt punktów

Opcja `--punkty` wybiera kształt pojedynczego modułu:

| Wartość | Wygląd | Uwaga o czytelności |
|---|---|---|
| `square` | klasyczne kwadraty | najbezpieczniejszy |
| `rounded` | kwadraty z zaokrąglonymi rogami | bezpieczny |
| `dots` | okrągłe kropki | ryzykowny przy niskiej korekcji; zawsze sprawdź odczyt |
| `classy` | kształt ozdobny | sprawdź odczyt |
| `classy-rounded` | ozdobny z zaokrągleniem | sprawdź odczyt |
| `extra-rounded` | mocno zaokrąglone | sprawdź odczyt |

Im bardziej kształt odbiega od kwadratu, tym mniej koloru zostaje na styku sąsiednich modułów i tym trudniej czytnikowi odtworzyć siatkę. Zacznij od `rounded` albo `square`, a bardziej dekoracyjne kształty włączaj tylko razem z `--korekcja H` i z kontrolą odczytu. Przy małych wydrukach rezygnuj z dekoracji na rzecz prostych kształtów.

## 7. Narożniki i środki

| Opcja | Wartości | Znaczenie |
|---|---|---|
| `--narozniki` | `square`, `dot`, `extra-rounded` | kształt obramowania trzech znaczników pozycji |
| `--srodki` | `square`, `dot` | kształt wnętrza znaczników pozycji |
| `--kolor-naroznikow` | kolor | osobny kolor znaczników |

Znaczniki pozycji to trzy duże kwadraty w rogach kodu: czytnik znajduje po nich położenie i orientację kodu. Ich stylizacja jest dozwolona, ale muszą pozostać wyraźne i kontrastowe; kolor narożników inny niż moduły dobieraj tak, by oba nadal były wyraźnie ciemniejsze od tła. Zaokrąglone narożniki (`extra-rounded`) wyglądają miękko i współgrają z zaokrąglonymi punktami.

## 8. Logo

| Opcja | Znaczenie |
|---|---|
| `--logo plik` | logo w formacie SVG lub PNG umieszczone w środku kodu |
| `--logo-rozmiar` | część szerokości kodu zajęta przez logo, na przykład `0.3` |

Logo przesłania środkowe moduły, więc kod traci część danych; odtwarza je korekcja błędów. Warunki bezpiecznego użycia: `--korekcja H`, logo nieprzekraczające rozmiaru z przykładu (`0.3`), a najlepiej mniejsze, logo o wyraźnym kształcie na jasnym polu, kontrola odczytu po wygenerowaniu. Zbyt duże logo daje kod poprawny strukturalnie, ale niemożliwy do zeskanowania. Logo w formacie SVG skaluje się dobrze; PNG o małej rozdzielczości może wyglądać nieostro w dużym kodzie. W paczce leży przykładowe logo `assets/znak-przyklad.svg` do prób.

## 9. Margines

Opcja `--margines` ustawia pusty obszar wokół kodu (strefę ciszy). Czytniki wymagają jasnego pola wokół kodu; standard QR przewiduje strefę o szerokości czterech modułów. Zbyt mały margines to częsta przyczyna nieodczytywania kodu wklejonego do układu graficznego, w którym sąsiednie elementy dotykają kodu. Jeśli kod będzie oprawiony ramką lub wstawiony w układ, zostaw margines wyraźnie większy niż minimum albo zapewnij strefę ciszy w układzie.

## 10. Korekcja błędów

Opcja `--korekcja` przyjmuje `L`, `M`, `Q` lub `H`. To poziomy korekcji błędów Reed-Solomona: coraz wyższe pozwalają odczytać kod mimo coraz większej zasłoniętej lub uszkodzonej części (w standardzie QR orientacyjnie 7, 15, 25 i 30 procent). Cena wyższej korekcji to gęstszy kod przy tej samej treści. Wbudowane zalecenie programu: przy logo zawsze `--korekcja H`. Dla kodu bez logo i bez dekoracji wystarczy niższy poziom, który daje rzadszy, łatwiejszy do odczytu z daleka kod; do druku z dekoracją i ryzykiem otarcia zalecany jest `H`. Szerzej o doborze w `czytelnosc-i-druk.md`.

## 11. Pomiary

Pomiary z 1 października 2026 (serwer danaco-nexus):

| Wywołanie | Czas | Wynik |
|---|---|---|
| jednolity kolor, PNG, `--rozmiar 512` | 0,66 s | PNG 512 na 512, 15 753 B |
| gradient, `rounded` i `extra-rounded`, PNG | 0,42 s | PNG 1024 na 1024, 97 090 B |
| SVG, `--korekcja H` | 0,35 s | 31 295 B |

Czasy są rzędu ułamka sekundy, więc pętla po setkach adresów kończy się w minutach. Plik z gradientem jest wyraźnie cięższy od jednolitego; SVG jest lżejszy od PNG tej samej jakości i skalowalny.

## 12. Przykładowe zestawy

- Wizytówka, druk: `-o qr.svg --kolor '#1a2b6d' --punkty rounded --narozniki extra-rounded --korekcja H`; kontrola odczytu na PNG o tych samych opcjach.
- Ulotka z logo: `-o qr.svg --kolor '#1d1b4b' --logo znak.svg --logo-rozmiar 0.25 --korekcja H`.
- Strona i ekran: `-o qr.png --rozmiar 512 --kolor '#1a2b6d' --tlo transparent` na jasnym tle.
- Gradient marki: `-o qr.png --kolor '#1a2b6d' --kolor2 '#e0662a' --punkty rounded`, z kontrolą odczytu, bo oba kolory muszą być ciemne względem tła.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qr-marka` · danaco-id-0602 · plik `references/opcje-i-style.md`
