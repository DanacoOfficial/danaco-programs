---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/przyklady-cennik.md
temat: "Rozpracowany przykład: cennik z przełącznikiem okresu bez JavaScriptu, planem polecanym i tabelą porównawczą"
---

# Przykład: cennik (Biuro Lipka)

Kiedy czytać ten plik: przy cennikach, ofertach i tabelach porównawczych. Pliki:
`assets/wzorce/cennik/index.html` i `wejscie.css`. Odtworzenie:
`buduj-wzorzec.sh $SKILL_DIR/assets/wzorce/cennik wyniki --nazwa cennik`.

## Karta koncepcji

```
Rdzeń:      Księgowość bez niespodzianek: cena jak na paragonie, bez gwiazdek i opłat za dokumenty.
Złoża:      paragon z kasy (duże cyfry, kolumna cen), pieczątka, faktura (pozycje, kwoty netto),
            rzepak (żółty kwiat w czasie wiosennego rozliczenia), tusz granatowy urzędowych druków.
Idea:       Paragon — ceny jak wydruk z kasy: duże tabelaryczne cyfry, granat atramentowy i jeden
            żółty znacznik, który wskazuje wybór (plan polecany, rabat roczny, końcowe wezwanie).
Paleta:     ciepła biel #f7f5ee, granat #101a2b (tekst i plan polecany), żółty rzepak #f5c518
            (znacznik, < 5%), zieleń ptaszka #1d6b45 (tylko ikony funkcji).
Typografia: Bricolage Grotesque (nagłówki i ceny: osobowość, szerokie cyfry) + Manrope (czytelny
            tekst); cena 64 px przy treści 16 px (4 ×), tytuł 76 px.
Rytm:       trzy plany o nierównym ciężarze (środkowy podniesiony i ciemny), tabela porównawcza
            w jednej ramce, linie, pigułkowe przyciski 48–56 px.
Czego nie:  trzy identyczne karty, gradienty, „wykres w górę”, drobny druk poniżej cen.
```

## Decyzje

| Element | Decyzja | Dlaczego |
|---|---|---|
| układ planów | trzy kolumny z nierównym ciężarem: plan polecany ciemny, uniesiony, z plakietką | wybór jest wskazany, nie ukryty w równych kartach |
| przełącznik okresu | dwa `radio` i `group-has-[#rocznie:checked]:hidden` | cena miesięczna/roczna bez JavaScriptu, dostępne z klawiatury |
| ceny | `tabular-nums`, 64 px, jednostka „zł netto / mies.” obok | kolumna cen czytelna jak paragon |
| przycisk polecany | żółty z granatowym tekstem (Lc > 90) | jedyne użycie koloru znacznika w sekcji |
| tabela porównawcza | `overflow-x-auto relative`, `min-w-[30rem]`, ikona + `sr-only` „tak”/„nie” | dostępna dla czytników, nie ucina się |
| FAQ | `details` z obracaną ikoną, `min-h-11` | rozwijane natywnie |
| baner końcowy | pełna szerokość w żółtym, granatowy przycisk | zamknięcie akcją |

## Pomiar i poprawki

| Znalezisko | Wartość | Poprawka |
|---|---|---|
| strona szersza niż okno w 375 px | +75 px; winowajca `span.sr-only` w tabeli | `relative` na kontenerze `overflow-x-auto` (elementy `absolute` uciekały spod `overflow`) |
| opisy planów na telefonie | zbędna wysokość `min-h-12` | `lg:min-h-12` (wyrównanie tylko w układzie trzykolumnowym) |

Pierwszy pomiar: 0 błędów w 768 i 1280 px, **1 błąd w 375 px** (poziome przewijanie). Przyczynę —
pozycjonowane absolutnie `sr-only` w tabeli — ujawnił dopiero poprawiony skrypt, który wskazuje element
winny zamiast ukrywać go jako „wewnątrz przewijanego kontenera”. Po poprawce: **0 błędów, 0 ostrzeżeń**
w trzech szerokościach; wysokość strony 3203 px (375), 3207 px (768), 2203 px (1280).

## Co obejrzano

1280 px: nagłówek z przełącznikiem po prawej, trzy plany (środkowy ciemny, wyższy), tabela z kolumną
„Rozwój” w ciemnym nagłówku i lekkim tle komórek, FAQ w układzie 1/2, żółty baner. 375 px: plany jeden
pod drugim, polecany z plakietką, przełącznik w pigułce.

## Ocena

Hierarchia 2 (cena i polecany plan), rytm 2, koncepcja 1 (paragon wyraźny w cyfrach i znaczniku, ale
brak graficznego motywu kolumny cen), detal 2, czytelność w 375 px 2, odrębność 1. Suma 10/12; kolejna
iteracja: kolumna cen z kropkowanym wypełnieniem („………… 149 zł”) wzmocniłaby ideę paragonu.

## Porównanie z gotowcem z Kitu

`danaco-web-catalog szukaj cennik --json` zwraca `pricing/billing-toggle` — cennik z przełącznikiem
okresu, polecany plan w obrysie i szeryfowym nagłówkiem (zrzut `law-classic`, jasny, komputer).
Układ gotowca jest spójny i poprawny; wzorzec `cennik` wykonano od zera, bo koncepcja „paragon” wymaga
własnego znacznika i nierównego ciężaru planów. Gdy koncepcja nie wymaga własnej formy, wybierz gotowiec
i zaadaptuj go do tokenów (`gotowce.md`).

## Wnioski dla cenników

1. Plan polecany wyróżnij kolorem tła i wysokością, nie samą plakietką.
2. Przełącznik okresu zbuduj w CSS (`group-has-[…]`), nie w JavaScript.
3. Ceny tabelaryczne i duże; jednostka i „netto” zawsze obok.
4. Tabela porównawcza: ikona + tekst dla czytnika, `relative` na kontenerze przewijanym.
5. Koniec strony: jedna akcja, bez nowych pytań.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/przyklady-cennik.md`
