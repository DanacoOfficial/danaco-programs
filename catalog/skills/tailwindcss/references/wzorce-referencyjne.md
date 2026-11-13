---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/wzorce-referencyjne.md
temat: "Co daje jakość wizualną w wzorcach Danaco (Nexus Home, marka Nexus, e-kancelaria): rozpracowanie z progami liczbowymi i przeniesieniem na Tailwind"
---

# Wzorce referencyjne: co daje jakość

Kiedy czytać ten plik: gdy trzeba zdecydować, jak wysoko ustawić poprzeczkę, gdy własny wynik
wygląda poprawnie, ale „nie ma klasy”, albo gdy szukasz konkretnych wartości (skala, tracking,
odstępy, cienie, stany), które dają wygląd profesjonalny. Trzy wzorce powstały na serwerach Danaco
bez GPU i bez gotowych szablonów, samą metodą i warsztatem. Rozpracowano je tak: odczyt kodu
i dokumentacji, zrzuty w 375, 768 i 1280 px (skrypt paczki), obejrzenie zrzutów, pomiar.

| Wzorzec | Gdzie (tylko odczyt) | Co pokazuje |
|---|---|---|
| Nexus Home | `/danaco-nexus/danaco-projects/danaco-nexus-1.0/nexus-home/kod/strona/` (`css/strona.css`, 268 wierszy) | cisza i skala: jedno słowo 230 px; dwa kroje, jeden akcent |
| marka Nexus | `/danaco-nexus/danaco-projects/danaco-nexus-1.0/nexus/kod/marka/` (`branding/BRAND_GUIDE.md`, `logo/LOGO_CONCEPTS.md`, `branding/etap-0/matryca-12-koncepcji.png`) | proces koncepcji, geometria niosąca znaczenie, ton tekstów, kryteria odbioru |
| e-kancelaria | kontener Incus `danaco-ekancelaria-kvm` na danaco-kvm-gra2 (`ssh danaco-kvm-gra2`, `incus list`); na danaco-kvm-gra2 nie ma katalogu projektów (produkcja: e-kancelaria.app) | koncepcja z podłożem (powaga sądu), dyscyplina tokenów, fotografia pod nakładką |

Uwaga o roli wzorców: uczą **metody**, nie wyglądu. Nie kopiuj palet, krojów ani układów — przenieś
reguły i zrób własną koncepcję (`koncepcja.md`).

## Nexus Home: dziesięć reguł z progami

Zrzuty: `index.html` w 375, 768 i 1280 px (wysokość 9929, 8390 i 7237 px), formularze i plany.

### 1. Ekstremalny kontrast skali na pierwszym ekranie

Nazwa produktu ma 230 px (`clamp(96px, 18vw, 232px)`), hasło 60 px, opis 20 px, treść 16–17 px.
Stosunek największego do treści: **13,5 ×**. Stąd wrażenie pewności: oko ma jedno miejsce startu,
a reszta jest cichsza.

| Strona | Próg |
|---|---|
| marketingowa z hasłem marki | największy element ≥ 8 × treść (nazwa, godzina, liczba) |
| strona usługowa, treściowa | `h1` ≥ 2,5 × treść; ≥ 4 × przy dużych ekranach |
| aplikacja | `h1` 24 px przy treści 14 px (1,7 ×); kontrast niesie waga i kolor |

Test: przymruż oczy. Jeśli widać więcej niż jeden duży kształt, hierarchia jest rozproszona.

### 2. Tracking maleje wraz z rozmiarem

| Rozmiar | Tracking w Nexus Home | Reguła |
|---|---|---|
| 230 px (nazwa) | −0,055 em | ≥ 150 px: −0,05 do −0,06 em |
| 60–80 px (hasło, h1) | −0,035 do −0,04 em | 56–80 px: −0,03 do −0,04 em |
| 35–56 px (h2) | −0,03 em | 35–56 px: −0,02 do −0,03 em |
| 18–26 px (h3) | −0,02 em | −0,01 do −0,02 em |
| treść 16–17 px | 0 | 0 |
| etykieta WIELKIMI 13 px | +0,08 em | +0,06 do +0,14 em |

W Tailwind: `--text-tytul--letter-spacing: -0.04em;` w `@theme`; nie stosuj ujemnego trackingu do treści.

### 3. Interlinia ścisła przy dużych rozmiarach

Nazwa 0,9; h1 1,0; hasło 1,08; h2/h3 1,15; treść 1,6; wstęp 1,5. Reguła: im większy rozmiar, tym
bliżej 1,0 (u Tailwinda domyślnie `text-5xl` i większe mają 1 — to dobre dla jednej linii, za ciasne
dla trzech wierszy z polskimi znakami: dla nagłówków wielowierszowych 1,05–1,15).

### 4. Trzy tony tekstu o zmierzonym kontraście

| Rola | Kolor | Kontrast (APCA) | Użycie |
|---|---|---|---|
| tekst główny | `#191B25` na `#F9FAFE` | Lc 101 | nagłówki, treść |
| tekst drugi | `#595D69` | Lc 79,6 | opisy, hasło pod nazwą |
| tekst pomocniczy | `#787B87` | Lc 66 | tylko ≥ 14 px pomocniczy, nigdy akapit |

Tła i tekst mają odcień niebieski (`#F9FAFE`, `#191B25`), nie czystą biel i czerń. Różnica między tekstem
głównym a drugim to ok. 20 jednostek Lc — widoczna, ale oba przechodzą próg treści.

### 5. Akcent jest szczegółem, nie powierzchnią

Przycisk główny jest **atramentowy** (`#191B25`, biały tekst), nie kolorowy; hover zmienia go na
kolor akcentu. Akcent (fiolet) występuje w: ikonach „ptaszek” (18 px), linkach, fokusie, kropkach
list, plakietce planu. Gradient marki (Aurora) jest zasobem marki: znak, poświata za hero (rozmyte
koło `blur(80px)`, krycie 34%, „oddech” 2,4 s), kropka AI. **Zakaz: tekst w gradiencie, tło paneli.**
Proporcja: akcent do 3% powierzchni.

Dwa kolory akcentu o różnych rolach: **wypełnienie** (`#754DF7`, pod biały tekst, Lc 79,5) i
**tekst** (`#5F3ACD` na jasnym, Lc 80,7; `#A298FE` na ciemnym). Jeden kolor nie pełni obu ról
dobrze: jasne wypełnienie nie wystarcza jako tekst na białym, ciemny tekst nie pasuje jako tło
przycisku.

### 6. Rytm odstępów z `clamp()`

| Element | Wartość |
|---|---|
| kontener | `width: min(100% - 2 × clamp(20px, 5vw, 48px), 1200px)` |
| sekcja | `padding: clamp(72px, 10vw, 136px) 0` |
| kolumny i przerwy | `gap: clamp(40px, 6vw, 96px)` |
| wiersz listy | 28 px góra i dół, linia 1 px `#E0E3EC` |
| podział | 5/7 (`5fr 7fr`) i 1/1 z naprzemiennymi stronami |

Odpowiednik w Tailwind: `--spacing-sekcja: clamp(4.5rem, 2.5rem + 8vw, 8.5rem)` → `py-sekcja`
(`plynny-rozmiar.py` liczy wyrażenie). Sekcje oddzielają linie 1 px, nie tła.

### 7. Dowód to prawdziwy interfejs produktu

Zamiast zdjęć stockowych: „winiety” — karty z interfejsem produktu z realnymi danymi („Odśwież
zdjęcie babci i zrób z niego kartkę do druku”, „kartka-babcia.pdf, 1 strona, A6, 300 dpi”).
Karta: promień 28 px, obrys 1 px, cień `0 40px 80px -48px rgba(25,27,37,.35)` (długi, z ujemnym
rozproszeniem: miękki spód bez poświaty po bokach), wewnątrz kropki okna i rzeczywiste teksty.
W Tailwind: `rounded-[1.75rem] border border-linia shadow-[0_40px_80px_-48px_rgb(25_27_37/0.35)]`
jako token `--shadow-winieta` (wzorzec `produkt`).

### 8. Przyciski i pola: wymiary i stany

| Element | Wartość |
|---|---|
| przycisk | wysokość 48 px (`min-height`), `border-radius: 999px`, padding 24 px, 15 px/600 |
| przycisk mały | 40 px |
| naciśnięcie | `transform: scale(.97)`, 140 ms; reszta 200 ms |
| pole | wysokość 48 px, promień 12 px, obrys `#8A8E9B` (3,2:1 na bieli, WCAG 1.4.11) |
| hover pola | obrys przygaszony → tekst drugi |
| fokus | obrys 2 px w kolorze akcentu, odsunięty 1–3 px |
| błąd | obrys w kolorze błędu + tekst 13 px pod polem; pusty komunikat ukryty (`:empty`) |
| etykieta | 15 px/500, odstęp od pola 8 px |
| wskazówka | 13 px, kolor drugi |

Cel dotyku: nawigacja 44 px, przyciski ikon 44 × 44 px, `menu-przycisk` 44 px. To odpowiada
wzorcom `h-12`, `size-11` w paczce.

### 9. Szczegóły, które odróżniają od szablonu

- Nagłówek przyklejony z `backdrop-filter: blur(20px)` i tłem o kryciu 88%, wysokość 68 px, linia 1 px.
- Etykieta nad nagłówkiem: 13 px/600, wersaliki, +0,08 em, kolor drugi.
- Plakietki statusu: 12 px/600, +0,04 em, promień 999 px, pełny kolor (zielony z białym tekstem) albo obrys.
- Tabela planów zamieniana na telefonie w listę z etykietami z `data-plan` (zamiast przewijania w poziomie).
- Okno logowania w natywnym `<dialog>` z `::backdrop` (czerń 55% + blur 6 px).
- Stopka ciemna, nagłówki kolumn 14 px/600, linki 15 px z wysokością 32 px.
- Kroje lokalne: Figtree (nagłówki, 500–800) i Inter (treść, 400–600) jako dwa pliki woff2,
  `font-display: swap`.
- `prefers-reduced-motion`: bez animacji i płynnego przewijania; `[hidden] { display: none !important }`.

### 10. Dyscyplina nazw

Tokeny nazwane rolą: `--tlo`, `--tlo-2`, `--karta`, `--linia`, `--tekst`, `--tekst-2`, `--akcent`,
`--akcent-wypelnienie`, `--sukces`, `--blad`. Klasy komponentów (BEM): `.przycisk--glowny`,
`.produkt__opis`. W paczce ta sama dyscyplina: tokeny po roli w `@theme` (`bg-tlo`, `text-tekst-2`).

## Marka Nexus: proces koncepcji i dowody jakości

1. **Etap 0: dwanaście koncepcji w czterech kierunkach** (`matryca-12-koncepcji.png`): litera „N”
   w kafelku, sieć z węzłami, łuk i punkt, bryła chromowana. Cztery kierunki o różnym przekazie.
2. **Wybór z uzasadnieniem w trzech cechach**: jedyna mówi o posiadaniu i prywatności; działa jako
   ikona (kafel); gradient odróżnia od granatowo-srebrnych marek AI. Słabość nazwana: bliskość
   innej koncepcji z macierzy.
3. **Etap 1: trzy warianty z tabelą mocnych i słabych stron**, zmieniana jedna zmienna (położenie
   punktu); wybór wariantu, w którym punkt leży w środku okręgu łuku, bo konstrukcję da się opisać
   jednym zdaniem i odtworzyć cyrklem.
4. **Znaczenie z geometrii, nie z dekoracji**: łuk = dach i drzwi, punkt = AI na miejscu, razem „n”.
5. **Geometria w skrypcie** (`logo/zrodla/generuj.py`): gdy opis i plik się różnią, rozstrzyga kod.
6. **Proporcje barw**: tło ok. 70%, powierzchnie 18%, tekst 7%, akcent do 3%, gradient do 2%;
   tabela „gdzie gradient tak, gdzie nie”.
7. **Kontrast sprawdzony na tokenach** i zapisany w księdze, także pary, które nie przechodzą
   (np. tekst pomocniczy 4,04:1 — dozwolony tylko od 14 px pomocniczo).
8. **Ton tekstów jako część wyglądu**: błąd = co się stało → dlaczego → co dalej; stan pusty =
   nagłówek, jedno zdanie, jedna akcja; bez wykrzykników i emoji; statusy w czasie teraźniejszym.
9. **Kryteria odbioru sprawdzalne**: każda wartość barwy z pliku tokenów, brak `!` i emoji,
   kontrast wg tabeli.

Wniosek dla pracy w Tailwind: kartę koncepcji (`koncepcja.md`) oceniaj tak, jak etap 0: kilka
różnych idei, kryteria wyboru zapisane z góry, słabość nazwana, wybór uzasadniony.

## e-kancelaria: koncepcja z podłożem i dyscyplina tokenów

Zrzuty produkcji (375, 768, 1280 px) obejrzane; pomiar skryptem paczki wykonany.

Co daje jakość:

1. **Koncepcja wynikająca z powagi sądu, nie z oczywistej wagi i złota.** Ciemna zieleń `#0C1F14`
   (lex, sukno), złoto `#AE8A38` (pieczęć), papier `#F3F1EB` (akta), szeryf dwuznakowy
   Cormorant Garamond (kodeks, sentencja) + Plus Jakarta Sans (czytelna treść pism).
2. **Nagłówek dwutonowy**: „Masz pismo z sądu?” w kolorze papieru, „Przygotujemy odpowiedź.” w złocie —
   pytanie i odpowiedź rozdzielone kolorem, nie tłem.
3. **Fotografia pod nakładką**: posąg Temidy pod ciemnozieloną nakładką; tekst na obrazie leży
   w ciemnym obszarze. Zdjęcie ma służyć koncepcji, nie ozdobie.
4. **Etykieta z linią** (`── JAK TO DZIAŁA`): 14 px, wersaliki, złoto, linia 40 px po lewej — znak
   rozpoznawczy sekcji.
5. **Duże cyfry-widma „01 02 03”** (160 px, krycie ok. 8%) za kartami kroków: kolejność bez ikon.
6. **Dowód produktu**: makieta dokumentu „Analiza prawna” z numerem sprawy, polami POWÓD i SĄD,
   oceną i zaleceniem, plikami PDF — realistyczne dane, oznaczone jako przykład.
7. **Rytm jasne/ciemne**: hero ciemny, sekcje na papierze, baza prawa na ciemnej zieleni, stopka ciemna.
8. **Tokeny z uzasadnieniem w komentarzu**: złoto na papierze miało 2,86:1, więc dodano wariant
   „atrament złota” `#82661F` (Lc 68,6) do tekstu; drabina krycia bieli zredukowana z 11 do 4
   stopni („0,03, 0,04 i 0,05 są nierozróżnialne”); jedna drabina `z-index`; cztery promienie
   (8, 12, 16, 24 px); cztery czasy (100, 200, 300, 500 ms).

Czego **nie** przenosić (wynik pomiaru produkcji, 10.10.2026): baner cookies zakrywa główny przycisk
na pierwszym ekranie (375 i 1280 px); część elementów ma kontrast poniżej progu (np. plakietka
10 px/700 3,9:1, „Zaloguj się” 2,9:1 w nagłówku na obrazie); linki w stopce o wysokości 16 px
(poniżej 24 px); dwie animacje nieskończone działają mimo `prefers-reduced-motion: reduce`; wartości
arbitralne `text-[var(--color-brand-gold)]` zamiast tokenów `text-gold`. To wzorzec **wizualny i
koncepcyjny**, nie wzorzec zgodności — zachowaj jego jakość i dodaj pomiar paczki.

## Jak mierzyć własną pracę względem wzorców

```bash
node $SKILL_DIR/scripts/zrzuty-i-pomiar.mjs http://127.0.0.1:PORT/index.html --katalog zrzuty --nazwa strona
```

| Pytanie | Poziom wzorca |
|---|---|
| stosunek największego rozmiaru do treści | ≥ 8 × na stronach marki, ≥ 2,5 × w pozostałych |
| liczba kolorów akcentu na ekranie | ≤ 3 elementy, ≤ 3% powierzchni |
| tekst główny / drugi / pomocniczy (Lc) | ≈ 100 / 80 / 66 |
| padding sekcji na komputerze | 72–136 px, płynnie |
| wysokość przycisków głównych | 48 px (44 px minimum) |
| obrys pola | ≥ 3:1 względem tła |
| dowód produktu | prawdziwy interfejs z realnymi danymi |
| zdanie koncepcji | jedno, uzasadnia kolor, krój i rytm |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/wzorce-referencyjne.md`
