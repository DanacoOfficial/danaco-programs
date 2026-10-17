---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do oddania: kolejność kroków, decyzje i kontrole przy budowie interfejsu w Tailwind"
---

# Przepływ pracy: od zlecenia do oddania

Kiedy czytać ten plik: na początku każdego zlecenia, które daje wynik widoczny na ekranie (strona,
sekcja, panel, formularz, komponent). Kolejność kroków jest tu ważniejsza niż szczegóły stylu:
model zwykle zaczyna od pisania klas, a powinien zacząć od decyzji, i dlatego wynik wygląda jak
szablon.

## Zasada naczelna

Wygląd jest wynikiem **idei i decyzji**, a nie klas. Tailwind pozwala napisać dowolny układ w kilka minut,
więc o jakości przesądza to, co postanowisz przed pierwszą klasą i co zmierzysz po ostatniej.
Domyślne klasy (`bg-gradient-to-r from-purple-500`, `rounded-2xl shadow-lg p-6`, `text-gray-500`,
trzy równe karty) to decyzje podjęte przez kogoś innego dla kogoś innego.

## Kroki

| # | Krok | Wynik | Kontrola przejścia dalej |
|---|---|---|---|
| 1 | Zlecenie na jedno zdanie: dla kogo, po co, jedno główne działanie | zdanie w notatce | umiesz powiedzieć, co użytkownik ma zrobić po wejściu |
| 2 | Koncepcja (`koncepcja.md`): karta koncepcji | karta koncepcji: rdzeń, złoża, idea w zdaniu, uzasadnienie palety, kroju i rytmu | przeszła test koncepcji (nie da się zamienić nazwy marki) |
| 3 | Gotowce zamiast pustej kartki (`gotowce.md`) | 2–4 kandydaci: blok, sekcja, motyw, wzorzec | masz punkt wyjścia z profesjonalnym układem |
| 4 | Tokeny w `@theme` (`tokeny-theme.md`), karta stylów | `wejscie.css` i obejrzana `karta-stylow.html` | skala pisma i paleta wyglądają dobrze bez treści |
| 5 | Struktura HTML z prawdziwą treścią | semantyczny dokument, treść po polsku | żadnego tekstu zastępczego; jeden `h1`; landmarki |
| 6 | Pętla wariantów (`petla-wariantow.md`) | 2–3 warianty zmierzone i obejrzane | wybór na podstawie liczb i zrzutu |
| 7 | Stany, responsywność, tryb ciemny (osobne pliki) | pełna macierz stanów, 3 szerokości | `zrzuty-i-pomiar.mjs` = 0 błędów |
| 8 | Przegląd wzrokiem (`kryteria-jakosci.md`) | zrzuty obejrzane narzędziem Read | lista kontrolna bez „nie” |
| 9 | Oddanie: opis decyzji, ścieżki, wynik pomiarów | krótki raport | liczby w raporcie pochodzą z uruchomienia |

## Krok 1: zlecenie na jedno zdanie

Zadaj sobie cztery pytania i odpowiedz na nie z treści zlecenia (pytaj klienta tylko wtedy, gdy
odpowiedzi nie da się ustalić):

1. **Kto patrzy?** Właściciel stolarni na telefonie w przerwie, księgowa przez osiem godzin przy
   panelu, rodzic wypełniający formularz w kolejce. Od tego zależy gęstość, wielkość pisma i kontrast.
2. **Jedno główne działanie?** „Umów pomiar”, „zmień status zamówienia”, „zarezerwuj wizytę”, „wybierz plan”.
   Dokładnie jeden przycisk w kolorze akcentu na ekran widoczny bez przewijania.
3. **Jakie wrażenie?** Rzemiosło i zaufanie, szybkość i spokój, powaga, energia. Jedno słowo, nie pięć.
4. **Czego nie wolno?** Kolory i krój marki, wymogi prawne, tryb ciemny, języki.

## Krok 2: koncepcja przed klasami

Zanim zaczniesz szukać gotowców i pisać klasy, napisz **kartę koncepcji** (`koncepcja.md`): rdzeń marki
(co jest prawdziwe i ważne), złoża znaczeń (światy, z których pożyczasz formę), 3–4 idee w jednym
zdaniu każda, test koncepcji (m.in. zamiana nazwy marki), wybór i uzasadnienie palety, kroju i
rytmu. Strona bez idei jest poprawna technicznie i płaska: ładne odstępy, zmierzony kontrast, żadnego
charakteru. Karta zajmuje 10–15 minut i oszczędza wszystkie późniejsze poprawki „żeby wyglądało
lepiej”. Wzorce z serwerów Danaco (`wzorce-referencyjne.md`) pokazują, jak wysoko ustawić poprzeczkę.

## Krok 3: gotowce przed pustą kartką

Zaczynaj od profesjonalnego układu, nie od pustego pliku: `bloki-ui` (19 727 bloków), `danaco-web-katalog`
(261 sekcji, 51 motywów), `motyw-shadcn` (42 presety), `dembrandt` i `designlang` (system ze strony
wzorcowej). Gotowiec daje układ, rytm i stany, które model rzadko wymyśli sam; ty dokładasz tokeny
marki, treść i poprawki z pomiaru. Szczegóły i polecenia: `gotowce.md`. Od zera piszesz wtedy, gdy
żaden gotowiec nie pasuje do **kierunku** z kroku 2 (lepiej odrzucić gotowiec, niż naginać kierunek).

## Krok 4: tokeny przed klasami

```bash
$SKILL_DIR/scripts/szkielet-projektu.sh projekt        # wejscie.css, podstawy.css, karta stylów
cd projekt && tailwindcss -i wejscie.css -o style.css --minify
node $SKILL_DIR/scripts/zrzuty-i-pomiar.mjs file://$PWD/index.html --katalog zrzuty --nazwa karta
```

Obejrzyj `zrzuty/karta-1280.png`. Jeśli skala pisma, paleta albo przyciski wyglądają przeciętnie na
karcie stylów, nie poprawią się w gotowej stronie: popraw tokeny teraz. Zmiana tokenu kosztuje jedną
linię, a zmiana po złożeniu strony — przegląd każdego ekranu.

## Krok 5: struktura i treść

- Treść pisz po polsku, konkretną, z liczbami i nazwami („6–8 tygodni”, „od 18 000 zł”) zamiast haseł
  („Rewolucjonizujemy Twoje doświadczenie”). Tekst zastępczy ukrywa problemy układu: prawdziwy,
  dłuższy tytuł łamie się inaczej niż „Tytuł sekcji”.
- Najpierw układ na telefonie (375 px), potem poszerzaj: `class="grid gap-8 lg:grid-cols-12"`.
- Semantyka: `header`, `nav`, `main`, `section` z nagłówkiem, `footer`, `button` dla działań, `a` dla
  przejść. Pola formularza z `label`. To nie jest dodatek: pomiar sprawdza nazwy dostępne i `h1`.

## Krok 6: pętla, nie pierwszy strzał

Pierwsza wersja jest szkicem. Zbuduj 2–3 warianty kluczowej sekcji (inny układ, nie inny kolor),
zmierz je, obejrzyj i wybierz. Opis pętli i progów: `petla-wariantow.md`. Czas: pętla na jednej
sekcji to 3–5 minut, a odpowiada za różnicę między „działa” a „wygląda profesjonalnie”.

## Krok 8: przegląd wzrokiem

Pomiar nie widzi estetyki. Po każdym przebiegu otwórz zrzuty narzędziem Read (PNG) i odpowiedz na
pytania z `kryteria-jakosci.md`, sekcja „Przegląd wzrokiem”: gdzie oko ląduje najpierw, czy to ma być
główne działanie, czy odstępy grupują treść, czy nic nie jest ucięte. Zrzut 1280 px przeglądaj
w całości; 375 px w dwóch–trzech fragmentach (`magick zrzut.png -crop 375x1500+0+0 +repage c.png`),
bo obraz o proporcjach 1:6 jest zmniejszany do nieczytelności.

## Czego unikać w przepływie

| Pokusa | Skutek | Zamiast tego |
|---|---|---|
| zacząć od `<h1 class="text-5xl font-bold text-center bg-gradient...">` | szablon generatora | kierunek, tokeny, potem klasy |
| poprawiać wygląd „na oko” po jednym zrzucie | regresje na innych szerokościach | pomiar w 3 szerokościach po każdej większej zmianie |
| kopiować blok i zostawić jego kolory | patchwork z cudzych palet | blok na tokeny projektu |
| dodać bibliotekę komponentów „na wszelki wypadek” | dwa systemy stylów | jeden system tokenów |
| ogłosić gotowość po `Done in 40ms` | CSS zbudowany, wygląd niesprawdzony | zrzut obejrzany i pomiar = 0 błędów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/przeplyw-pracy.md`
