---
skill: flutter
danaco-id: danaco-id-0940
program: flutter
plik: references/koncepcja-ekranu.md
temat: "Koncepcja ekranu aplikacji mobilnej przed pierwszą linią kodu: rdzeń, złoża, kierunki, karta"
---

# Koncepcja ekranu przed kodem

## Kiedy czytać ten plik

Zawsze przed zbudowaniem ekranu lub motywu, także gdy zlecenie jest krótkie („zrób aplikację do
rachunków”). Błąd typowy: wykonanie poprawne technicznie, ale płaskie — biały ekran, niebieski
`primary`, lista kart, przycisk dodawania w rogu. Aplikacja mogłaby należeć do kogokolwiek.
Metodę ogólną ma skill `myslenie-koncepcyjne`; tu jest jej wersja dla ekranu telefonu.

## Pięć kroków

1. **Rdzeń produktu w jednym zdaniu**, w języku użytkownika, bez nazw funkcji.
   Słabo: „aplikacja do zarządzania rachunkami”. Dobrze: „wiem, ile zostaje mi do końca miesiąca”.
2. **Co użytkownik robi 90% czasu** — to jest ekran główny i jedyna akcja główna. Reszta wędruje
   głębiej. Jeżeli nie umiesz wskazać jednej akcji, zlecenie jest za szerokie: wybierz i zapisz decyzję.
3. **Złoża znaczeń**: trzy źródła obrazu i charakteru z dziedziny, nie z biblioteki widżetów
   (papier i atrament rachunku; skala wagi; deska rozdzielcza zegara). Z nich bierzesz kolor, krój
   i typ ekranu.
4. **Trzy kierunki różniące się ideą**, nie wariantami koloru; każdy jedno zdanie. Przykład dla rachunków:
   (a) „papier” — ciepłe tło, atrament, jedna liczba wielkim pismem; (b) „zegar” — ciemny ekran,
   odliczanie dni do terminów; (c) „koperty” — rachunki jak koperty ułożone według pilności.
5. **Test koncepcji** — wybierasz kierunek, który przechodzi co najmniej 5 z 6 pytań:
   odpowiada rdzeniowi? ma jedną akcję główną? można go opisać kolorem i krojem w dwóch zdaniach?
   wygląda inaczej niż trzy wzorce z przeglądu? działa w trybie ciemnym bez zmiany idei?
   da się go zbudować standardowymi widżetami bez zewnętrznych pakietów graficznych?

## Karta koncepcji (wklej do README projektu lub notatek sesji)

| Pole | Treść |
|---|---|
| rdzeń | jedno zdanie |
| akcja główna | jedna, z czasownikiem |
| hierarchia ekranu głównego | 1. liczba/obraz, 2. akcja, 3. lista |
| kolor | tło, atrament, jeden akcent, jeden kolor stanu (pilne) — z wartościami hex |
| krój | nazwa, dwa-trzy ciężary, cyfry tabelaryczne tak/nie |
| ton tekstów | jedno zdanie (np. „spokojny, bez wykrzykników, na ty”) |
| trzy cechy wzorców, które przejmujesz | z przeglądu galerii (koncepcja, typografia, kolor, rytm, detal) |
| trzy banały, których unikasz | np. gradient na tle, ikona w kółku nad każdym wierszem, kafelki statystyk |

## Co z przeglądu wzorców `interfejsy-aplikacji` (obejrzane 10.10.2026)

Najlepsze wzorce łączy: (1) **jeden kolor marki zajmuje całe tło lub pole akcji**, nie jest ozdobą
na bieli (Boost, Babbel, Bird, Casey's); (2) **jedna wielka wartość lub zdjęcie jest bohaterem
ekranu**, reszta jest mała i cicha (Calm, AllTrails, kalorie); (3) **pismo ma wyraźny ciężar** —
nagłówek ciężki, tekst lekki, różnica większa niż 1,25× — i prawdziwa treść zamiast „Tytuł”.
Banały, które widać w słabych: biały ekran z szarą kartą i niebieskim przyciskiem; ikona w kolorowym
kółku przy każdym wierszu; pięć równorzędnych akcji w jednym rzędzie.

## Pułapka

Koncepcja nie jest dekoracją dodaną na końcu: kolor i krój zapisujesz w tokenach (`motyw-i-tokeny.md`)
w kroku 3, a nie „poprawiasz” po budowie ekranu. Kolor nałożony po fakcie daje ekran, w którym
akcent jest w dziesięciu miejscach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flutter` · danaco-id-0940 · plik `references/koncepcja-ekranu.md`
