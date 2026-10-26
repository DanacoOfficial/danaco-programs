---
skill: danaco-web-catalog
danaco-id: danaco-id-0099
program: danaco-web-catalog
plik: references/przyklad-piekarnia.md
temat: "Rozpracowany przykład: piekarnia rzemieślnicza z presetu restauracji, od karty koncepcji przez przeróbkę do pomiaru, z liczbami z uruchomienia"
---

# Przykład: piekarnia „Zakwas” z presetu restauracji

Kiedy czytać ten plik: gdy chcesz zobaczyć cały przebieg z liczbami i oceną albo gdy porównujesz własny wynik z poziomem
odniesienia (`assets/przyklad-zakwas/start-1280.webp` to zrzut strony głównej po przeróbce). Zlecenie: strona piekarni
rzemieślniczej w Lublinie, bez zdjęć na start, klient ma tylko opis procesu.

## 1. Koncepcja

Karta w `references/koncepcja-strony.md`. Wybrany kierunek „Doba chleba”: bohaterem jest czas (24 godziny od zmieszania do
bochenka), bo to jedyny prawdziwy fakt, który klient potrafi udowodnić bez zdjęć, a konkurent z drożdży nie może powtórzyć zdania.
Pierwszy ekran: „Mąka, woda, sól i dwadzieścia cztery godziny”. Dowód: proces (godziny), zakwas z datą, jeden piec.

## 2. Dobór

- Preset: `restaurant` (menu z cenami i alergenami, karta dnia, rezerwacja na zamówienia, 52 strony). Kandydaci motywu z macierzy:
  `warm-lifestyle` (pierwszy z listy presetu, terakota i oliwka), `warm-earth` (glina i len, Lora), `craft-workshop` (len i miedź,
  Literata). Wybór: `warm-earth`, bo kolor skórki chleba (brąz) mieści się w palecie gliny, a Lora w nagłówkach daje ciepło bez
  ozdobności; `warm-lifestyle` jest bliżej bistra niż piekarni.
- Skład strony: dowód to proces, więc archetyp „proces, czas, rzemiosło”: `hero/typographic` (editorial), `features/numbered-list`,
  `features/steps`, `cta/two-buttons` (`references/dobor-do-koncepcji.md`).

## 3. Złożenie i stan wyjściowy

```bash
sh $SKILL_DIR/scripts/zloz-witryne.sh $PWD/zakwas warm-earth restaurant
```

Zmierzone na `danaco-nexus`: łączny czas 16 s (instalacja 3 s, budowa 53 stron w 4 do 9 s). Stan wyjściowy presetu z motywem
`warm-earth` po samej podmianie motywu: hero „Bistro sezonowe w Lublinie” z atrapą okna, sześć kart „Od czego zacząć”, puste pole
na środku strony (strona `home.md` presetu jest pusta, a typ `home` składa układ domyślny), CTA „Porozmawiajmy o Twoim projekcie”,
nazwa „Bistro Sól” w nagłówku, stopce, adresie e-mail i domenie. Pomiar z `--zakazane "Bistro Sól,lorem"` wykrył 3 wystąpienia na
stronie głównej.

## 4. Przeróbka

| Krok | Polecenie albo plik | Wynik |
|---|---|---|
| motyw i układ strony głównej | `site.yaml`: `site.theme: warm-earth`, strona `/` z `replace: true` i sekcjami z `assets/przyklad-zakwas/home-sekcje.yaml` | cztery sekcje zamiast układu domyślnego |
| marka | `python3 -I $SKILL_DIR/scripts/podmien-marke.py . --nowa Zakwas --domena zakwas-przyklad.pl` | 7 plików zmienionych, 0 pozostałych wystąpień |
| kolor | `python3 -I $SKILL_DIR/scripts/blok-marki.py '#8A4B1F' --motyw themes/warm-earth/tokens.css --dopisz themes/warm-earth/tokens.css` | `--color-primary` = brand-700 `#7E4926` (5,92:1 na najsłabszym tle), w ciemnym brand-400 `#D09672` (6,50:1) |

Dlaczego kolor nie jest po prostu `#8A4B1F` ani stopniem 600: pierwsza wersja skryptu sprawdzała kontrast tylko względem bieli i
wybrała brand-600 `#9B5D35` (5,24:1 na bieli). Na kremowym tle motywu (`#FAF6F0`, powierzchnia `#EFE6D9`) linki w kolorze głównym
miały 4,24:1 i pomiar zgłosił trzy błędy kontrastu na `/menu` („Cały dział: Przystawki” i dwa podobne). Skrypt sprawdza dziś trzy tła
motywu, więc wybiera ciemniejszy stopień. To przykład błędu, którego oko nie widzi, a pomiar tak.

## 5. Pomiar i oglądanie

```bash
NODE_PATH=/danaco-nexus/danaco-programs/code/node/lib/node_modules \
  node $SKILL_DIR/scripts/kontrola-witryny.cjs dist wyniki --sciezki /,/menu,/o-nas,/rezerwacja \
  --zakazane "Bistro Sól,bistrosol,lorem" --tryb light
```

Wynik po przeróbce: 4 strony × 3 szerokości (375, 768, 1280) w trybie jasnym i w ciemnym, razem 0 błędów (h1=1, alt-brak=0,
kontrast<AA=0, zakazane=0, lang=pl, konsola=0). Uwaga o fałszywym trafieniu: słowo „Sól” samo w sobie nie może być zakazane, bo
występuje w nagłówku („Mąka, woda, sól…”); zakazuj całej nazwy „Bistro Sól”.

Oglądanie zrzutów (Read) i miary z przeglądarki: nagłówek h1 ma 124 px przy tekście 16 px (7,8 ×) na 1280 px i 44 px (2,75 ×) na
375 px; jedna fraza w kolorze skórki; trzy numerowane zasady z cienkimi liniami; kroki z czasem; jedno CTA „Zamów chleb”
powtórzone w hero i na końcu. Na telefonie link „Zamów chleb na piątek” zaczyna się na wysokości 619 px, czyli mieści się
w pierwszym ekranie 375 × 667 px, ale tuż przy krawędzi; na komputerze (1280 × 800) jest poniżej pierwszego ekranu, więc dla
komputera hero wymaga skrócenia o jedną linię treści albo przeniesienia CTA wyżej, jeśli klient chce konwersji od pierwszego
ekranu. Do poprawy przed oddaniem klientowi: zdjęcia wypieków zamiast braku obrazu, strony `/o-nas` i `/wnetrze` z treścią
piekarni (preset zostawia treść bistra).

## 6. Co ten przykład uczy

1. Idea („doba chleba”) decyduje o doborze sekcji: liczba godzin w nagłówku, kroki z czasem; żadna sekcja z liczbą, której nie ma.
2. Preset wystarcza jako szkielet wielu stron, a strona główna musi być własna.
3. Motyw spoza listy presetu (`warm-earth` zamiast `warm-lifestyle`) dał inny charakter bez kosztu przeróbki.
4. Mierzone progi znalazły usterkę (kontrast linków), której zrzut nie pokazał.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-catalog` · danaco-id-0099 · plik `references/przyklad-piekarnia.md`
