---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/hierarchia-i-kompozycja.md
temat: "Hierarchia wizualna, kompozycja ekranu, obrazy i ikony oraz treść niosąca układ"
---

# Hierarchia i kompozycja

Kiedy czytać ten plik: gdy ekran jest „poprawny, ale nijaki”, gdy trzeba zdecydować, co ma być
największe, najciemniejsze i najbliżej, oraz przy układaniu sekcji strony. Hierarchia to odpowiedź
na pytanie „na co użytkownik patrzy najpierw, potem, na końcu”. Model zwykle daje wszystkiemu tę
samą wagę.

## Trzy poziomy, nie pięć

Każdy ekran ma **trzy** poziomy wyróżnienia:

| Poziom | Ile na ekranie | Środki |
|---|---|---|
| 1. Główny | 1 (nagłówek albo główne działanie) | największy rozmiar lub kolor akcentu, wypełniony przycisk |
| 2. Pomocniczy | 3–6 (nagłówki sekcji, drugorzędne działania) | średni rozmiar, grubość 600, obrys |
| 3. Tło | reszta (treść, podpisy, metadane) | 14–17 px, grubość 400, kolor przygaszony |

Środki wyróżnienia są wymienne: **rozmiar**, **grubość**, **kontrast**, **kolor**, **przestrzeń wokół**,
**położenie**. Zasada: wyróżniaj dwoma środkami naraz (np. rozmiar + przestrzeń), a nie wszystkimi.
Gdy wszystko jest pogrubione i kolorowe, nic się nie wyróżnia.

### Liczby

| Zależność | Próg |
|---|---|
| rozmiar `h1` do treści | ≥ 2,5 × (np. 17 px → 44+ px) |
| rozmiar `h2` do treści | ≥ 1,6 × |
| różnica jasności tekstu głównego i przygaszonego | Lc różnica ≥ 10 (np. 90 i 78); przygaszony nie schodzi poniżej Lc 75 |
| elementy w kolorze akcentu | 1–3 widoczne naraz |
| przyciski wypełnione | 1 na widok bez przewijania |

## Test mrużenia i test pierwszych trzech sekund

1. Zmniejsz zrzut (`magick zrzut.png -resize 300x s.png`) i obejrzyj: widać układ bloków, nagłówek,
   przycisk? To, co widać, jest hierarchią; to, czego nie widać, jest szczegółem.
2. Zadaj pytanie „co robi ten ekran?” patrząc 3 sekundy. Odpowiedź ma być jedna.
3. Zasłoń kolor (obraz czarno-biały: `magick zrzut.png -colorspace Gray s.png`): hierarchia, która
   zależy tylko od koloru, jest słaba i niedostępna dla osób z zaburzeniami widzenia barw.

## Kompozycja: ruch oka

- Oko wchodzi w lewym górnym rogu (kultura pisma od lewej) i opada po przekątnej. Główne działanie
  umieść **po drodze oka**, nie w prawym górnym rogu.
- Układ asymetryczny (tekst po lewej 7/12, rysunek po prawej 5/12) buduje ruch; symetryczny
  wyśrodkowany daje spokój i jest uzasadniony przy krótkich komunikatach (potwierdzenie, błąd 404).
- **Punkt skupienia**: jeden element większy i bardziej kontrastowy niż reszta w sekcji.
- Powtarzalność buduje rytm: lista z liniami (`divide-y`) i numerami czyta się szybciej niż siatka
  kart, gdy elementy są sekwencją albo katalogiem.
- Białą przestrzeń traktuj jak materiał: sekcja z 40% pustej powierzchni wygląda drożej niż
  sekcja wypełniona.

## Grupowanie: odstęp zamiast ramki

Hierarchia ramek: najpierw odstęp, potem zmiana tła (`bg-wglebiona`), potem linia (`border-b`),
na końcu ramka. „Karta w karcie w karcie” to znak, że struktura jest słaba; zamień wewnętrzne ramki
na linie i odstępy. Karty mają sens, gdy element jest **obiektem** (zamówienie, plan, osoba), który
użytkownik porównuje, otwiera lub przesuwa.

## Anatomia pierwszego ekranu strony usługowej (bez schematu „hero + 3 karty”)

| Element | Decyzja | Wzorzec |
|---|---|---|
| nagłówek | konkretna obietnica, 2–3 wiersze, rozmiar `text-tytul` | „Meble, które pasują do wnęki co do milimetra” |
| podtytuł | jedno–dwa zdania z liczbą lub metodą | „Mierzymy w domu, projektujemy w tydzień…” |
| główne działanie | jedno, w akcencie, z czasownikiem | „Umów bezpłatny pomiar” |
| działanie drugorzędne | link z podkreśleniem, nie drugi przycisk | „Zobacz, co wykonujemy” |
| obraz | niesie treść (rysunek techniczny, zdjęcie produktu, zrzut aplikacji) | rysunek szafy z wymiarami |
| dowód | pasek 3 liczb pod nagłówkiem | 27 lat · 6–8 tygodni · 5 lat gwarancji |

## Obrazy, ikony i ilustracje

- **Brak zdjęć nie jest problemem.** Rysunek techniczny, wykres, schemat, duża typografia i
  zrzut produktu niosą więcej niż stockowy uśmiechnięty zespół. Wzorzec: SVG inline w
  `assets/wzorce/stolarnia/index.html` (kolory przez klasy `fill-*` i `stroke-*` z tokenów).
- Zdjęcia: jeden spójny kierunek (światło, kolor, kadrowanie), proporcje `aspect-[4/3]` lub
  `aspect-video`, `object-cover`, atrybut `alt` opisujący treść; ciemna nakładka 50–70% pod tekstem
  na zdjęciu i pomiar najgorszego miejsca.
- Ikony: jeden zestaw (liniowy, grubość 1,5–2 px), rozmiary 16/20/24 px, kolor `currentColor`;
  sprite `<symbol>` w jednym `<svg>` na początku dokumentu. Ikona zawsze z tekstem lub z `aria-label`.
- Ilustracje i obrazy z generatorów (programy z dziedziny `ai` i `grafika`): ten sam styl
  w całym projekcie; obraz sprawdź po zmniejszeniu do 300 px.

## Treść jako element układu

Układ zależy od długości treści. Dlatego:

1. Pisz prawdziwe nagłówki przed ostatecznym układem; nagłówek 4-wyrazowy i 12-wyrazowy wymagają
   innej szerokości.
2. Liczby i nazwy własne dają „dowód”: „1 400 realizacji”, „4,9 z 5 w 212 opiniach”.
3. Przyciski: czasownik + obiekt („Umów pomiar”, „Zarezerwuj wizytę”), nie „Dowiedz się więcej”.
4. Komunikaty błędów mówią, co się stało i co zrobić („W adresie brakuje znaku @. Przykład: jan@poczta.pl”).
5. Stany puste uczą: dlaczego jest pusto i jaka jest następna akcja.

## Różnorodność sekcji

Strona o sześciu sekcjach ma mieć co najmniej cztery różne układy: np. hero asymetryczny, lista
z liniami, sekcja ciemna z osią procesu, cytat dużą czcionką, FAQ rozwijane, kontakt z dużym
numerem telefonu. Zmieniaj: liczbę kolumn, tło, gęstość, wielkość pisma. To najtańszy sposób, by
strona nie wyglądała jak szablon.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/hierarchia-i-kompozycja.md`
