---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/petla-wariantow.md
temat: "Pętla: kilka wariantów, zrzut i pomiar, poprawa, wybór; progi liczbowe i skrypt porównujący warianty"
---

# Pętla wariantów: zmierz, popraw, wybierz

Kiedy czytać ten plik: gdy masz kandydatów (bloki, własne układy, motywy) i musisz wybrać, albo gdy
chcesz poprawić wynik, zamiast ogłosić go gotowym po pierwszym podejściu. Pętla zastępuje „wydaje mi
się, że jest dobrze” liczbami i zrzutem; model zwykle ocenia własny pierwszy wynik zbyt łaskawie.

## Pętla

```
wygeneruj 2–3 warianty  →  zrzut + pomiar (3 szerokości)  →  odrzuć z błędami  →
oceń wzrokiem i punktami  →  popraw zwycięzcę (tokeny, treść, stany)  →  pomiar ponownie  →  wybierz
```

| Etap | Narzędzie | Wynik |
|---|---|---|
| warianty | `bloki-ui`, `danaco-web-katalog`, własne układy | 2–3 pliki HTML tej samej sekcji |
| zrzut i pomiar | `scripts/porownaj-warianty.sh` | tabela: błędy, ostrzeżenia, min. kontrast, wysokość, Lighthouse |
| ocena | Read na PNG, rubryka niżej | punkty 0–2 w sześciu kryteriach |
| poprawa | tokeny, treść, stany | wersja zwycięska |
| kontrola | `zrzuty-i-pomiar.mjs` na całej stronie | 0 błędów |

## Skrypt porównujący

```bash
$SKILL_DIR/scripts/porownaj-warianty.sh --wynik porownanie --lighthouse \
  wariant-a.html wariant-b.html wariant-c.html
```

Dla każdego wariantu: strona próbna (sam `<body>` bloku w `<main>`, `lang="pl"`), jeden przebieg
`tailwindcss` dla wszystkich, zrzuty 375 i 1280 px, pomiary i (z `--lighthouse`) wyniki dostępności i
wydajności. `--css wejscie.css` dołącza tokeny projektu, żeby warianty były oceniane w kolorach
projektu, nie w domyślnych. `--sekcja` jest włączone automatycznie (brak wymagania jednego `h1`).

Przykład z serwera (cennik, trzy bloki HTML z `bloki-ui`; pomiar sprzed wycofania bibliotek HyperUI i Meraki UI,
metoda dotyczy dowolnych wariantów):

| Wariant | Błędy | Ostrzeżenia | Min. WCAG | Wysokość 375 | Lighthouse dostępność | wydajność |
|---|---|---|---|---|---|---|
| `wariant A (blok usunięty z kolekcji)` | 0 | 0 | 6,46 | 832 px | 1 | 1 |
| `wariant B (blok usunięty z kolekcji)` | 0 | 0 | 6,46 | 1623 px | 1 | 1 |
| `wariant C (blok usunięty z kolekcji)` | 12 | 4 | 2,53 | 1352 px | 0,92 | 1 |

Wnioski z liczb: wariant 3 odpada (tytuły planów 2,53:1, przyciski 3,76:1: kontrast poniżej progu);
warianty 1 i 2 przechodzą kontrolę; o wyborze decyduje wzrok i koncepcja (wariant 2 jest dłuższy na
telefonie o 790 px, ale daje pełną listę funkcji; wariant 1 jest zwarty). Zrzuty:
`porownanie/wariant-N/wariant-375.png` i `wariant-1280.png` — obejrzyj je Read.

## Progi kontroli (przed oceną wzrokiem)

| Miara | Odpada | Cel |
|---|---|---|
| błędy pomiaru | ≥ 1 | 0 |
| min. kontrast WCAG tekstu | < 4,5:1 (< 3:1 dla dużego) | ≥ 7:1 dla treści głównej |
| APCA tekstu | < 75 (treść) | ≥ 90 dla akapitu, ≥ 75 dla pomocniczego |
| przepełnienie poziome | jakiekolwiek | brak |
| cele dotyku | < 24 px | ≥ 44 px (przyciski główne) |
| Lighthouse dostępność | < 0,9 | ≥ 0,95 (strona oddawana: 1) |
| Lighthouse wydajność | < 0,8 | ≥ 0,9 (wyniki lokalne wahają się o kilka punktów: mediana 3 przebiegów) |
| Lighthouse best-practices, SEO | < 0,9 | ≥ 0,95 |
| CLS (przeskok układu) | > 0,1 | 0 (obrazy z `width` i `height`) |
| rozmiar CSS po `--minify` | > 60 KB | 10–30 KB |

## Rubryka oceny wzrokiem (0–2 w każdym)

| # | Kryterium | 0 | 1 | 2 |
|---|---|---|---|---|
| 1 | hierarchia | wszystko równe | widać nagłówek | trzy poziomy, jedno główne działanie |
| 2 | rytm odstępów | losowe | równe, ale płaskie | grupy czytelne, sekcje zróżnicowane |
| 3 | zgodność z koncepcją | sprzeczny | neutralny | wzmacnia ideę |
| 4 | detal | brak stanów, ostre krawędzie | podstawowe stany | dopracowane (fokus, hover, puste) |
| 5 | czytelność w 375 px | psuje się | do czytania | wygodny |
| 6 | odrębność | szablon | typowy | rozpoznawalny |

Wybierz wariant o największej sumie; remis rozstrzyga kryterium 3. Zapisz powód wyboru w jednym
zdaniu (trafia do raportu).

## Poprawa zwycięzcy

Najczęstsze poprawki po pomiarze (kolejność od najtańszej):

1. **Tokeny**: kolory i kroje projektu zamiast domyślnych (`bg-indigo-600` → `bg-akcent`).
2. **Kontrast**: zmień kolor tekstu lub tła na zmierzony wariant (`kolor-i-kontrast.md`).
3. **Hierarchia**: powiększ największy element, zmniejsz resztę, dodaj odstęp przed nagłówkiem.
4. **Cele i fokus**: `min-h-11`, `focus-visible:`.
5. **Treść**: konkretne liczby, polskie typograficzne znaki.
6. **Stany**: brakujące z macierzy (`stany-komponentow.md`).

Po poprawce uruchom **ten sam pomiar** i porównaj liczby z poprzednim przebiegiem. Pętla kończy się,
gdy: błędy = 0, ostrzeżenia mają decyzję, suma rubryki ≥ 9/12, kryteria dostępności i wydajności
spełnione. Limit: trzy przebiegi poprawek; jeśli po trzecim wynik dalej jest poniżej progu, wróć do
koncepcji (problem leży w idei, nie w szczegółach).

## Pułapki

| Pułapka | Skutek | Naprawa |
|---|---|---|
| warianty różnią się tylko kolorem | pętla nic nie uczy | różny układ i przekaz |
| ocena po jednym zrzucie | regresje na innych szerokościach | 375 i 1280 w tabeli |
| Lighthouse z `file://` | strona nie wczytuje się poprawnie | serwer HTTP na wolnym porcie (skrypt robi to sam) |
| wydajność Lighthouse pojedynczy pomiar | rozrzut kilku punktów | mediana 3–5 przebiegów |
| odrzucenie wariantu z jednym ostrzeżeniem | strata dobrego układu | ostrzeżenie to decyzja, błąd to odpad |
| nieskończona pętla poprawek | brak oddania | limit trzech przebiegów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/petla-wariantow.md`
