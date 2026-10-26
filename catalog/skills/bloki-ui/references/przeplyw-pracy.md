---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do strony z gotowców: kolejność kroków, kontrole liczbowe i miejsce każdego skryptu paczki"
---

# Przepływ pracy: od zlecenia do strony z gotowców

Kiedy czytać ten plik: na początku każdego zlecenia, w którym strona, sekcja albo ekran aplikacji ma powstać z gotowych
bloków, zanim wpiszesz `bloki-ui szukaj`. Gotowiec daje to, czego model sam nie osiąga: rytm odstępów, proporcje, stany i
dopracowane detale. Ty dokładasz to, czego gotowiec nie ma: koncepcję, treść klienta, tokeny marki i pomiar. Przepływ
chroni przed dwoma błędami: startem od pustej kartki (wynik średni) i kopiowaniem pierwszego trafienia bez oglądania
(wynik cudzy, angielski i niespójny).

## Kolejność i kontrole

| # | Krok | Wynik | Kontrola przed następnym krokiem |
|---|---|---|---|
| 0 | zlecenie w jednym zdaniu: kto, po co, jedno działanie | zdanie | użytkownik strony i jedno działanie nazwane |
| 1 | karta koncepcji: rdzeń, 3 kierunki, wybór, 5 pól (`dobor-blokow.md`) | karta | test zamiany nazwy konkurenta: strona przestaje pasować |
| 2 | plan sekcji: 5–8 pozycji z rolą każdej | lista | każda sekcja ma rolę (obietnica, dowód, oferta, cena, wątpliwości, akcja, kontakt) |
| 3 | kandydaci: `bloki-ui arkusz <kategoria>` dla HTML i dla React, obejrzane | 3 id na sekcję | obejrzane co najmniej 2 arkusze na sekcję, 3 id i jedno zdanie uzasadnienia przy każdym |
| 4 | tokeny marki: kopia `assets/tokeny.css`, zmiana kolorów i krojów | plik tokenów | kontrast tekstu ≥ 4,5:1 i APCA Lc ≥ 75 na obu tłach |
| 5 | adaptacja: tokeny, treść po polsku, motyw przewodni (`adaptacja-na-marke.md`) | sekcja marki | `kontrola-gotowca.py`: 0 błędów |
| 6 | pętla wzroku: 2–3 warianty sekcji, zrzuty, pomiar (`petla-wzroku.md`) | wybrany wariant | 0 błędów pomiaru w 375, 768 i 1280 px, zrzuty obejrzane |
| 7 | skład strony: kolejność, tła naprzemienne, jeden zrzut całości | strona | test mrużenia: widać jeden dominujący kształt na ekran |
| 8 | kontrola końcowa (`kryteria-jakosci.md`) | lista kontrolna | osiem pytań wzrokowych odpowiedzianych, 0 błędów |
| 9 | oddanie: ślad źródeł, decyzje, ścieżki, liczby z uruchomień | raport | id bloków źródłowych wypisane przy każdej sekcji |

## Krok 3: jak szukać, żeby znaleźć dobre

1. `bloki-ui arkusz hero --framework html --limit 12` i to samo z `--framework react`. Arkusz składa miniatury z
   różnych bibliotek (po jednym bloku z każdej, potem kolejne), więc od razu widać rozrzut poziomu wykonania.
2. Obejrzyj arkusz narzędziem Read i zapisz numery 3 kandydatów. Kryterium wyboru to koncepcja z karty, nie to, co
   „ładne w ogóle”: blok pasuje, gdy jego układ niesie ten sam przekaz (`dobor-blokow.md`, macierz).
3. `bloki-ui miniatura <id>` daje ścieżkę większego podglądu; `bloki-ui pokaz <id>` kod. Bloków bez miniatury nie
   odrzucaj z tego powodu: zbuduj podgląd (`podglad-bloku.sh` dla HTML, `podglad-react.md` dla React).
4. Nie sięgaj po bibliotekę, której nie widziałeś na arkuszu. Nazwa biblioteki niczego nie gwarantuje; wygląd tak.

## Wybór formatu

| Projekt | Format bloku | Koszt |
|---|---|---|
| strona statyczna (Hugo, Zola, Astro, czysty HTML), prototyp | HTML z Tailwind 4 (`bloki-html-tailwind-4`) | zero: blok działa po zbudowaniu arkusza `tailwindcss` |
| aplikacja React (Vite, Next) | React z shadcn (shadcn-space, shadcn-ui-blocks, Tailark, Launch UI) | `zaleznosci-bloku.py` liczy komponenty i pakiety do dodania |
| Vue, Svelte, Astro | biblioteki frameworka (Nuxt UI, shadcn-vue, shadcn-svelte, Skeleton) | zależności frameworka |
| strona statyczna, a najlepszy blok jest w React | przepisz układ na HTML (`adaptacja-na-marke.md`, sekcja „React do HTML”) | godzina na sekcję; opłaca się, gdy układ jest wyraźnie lepszy |

## Plan sekcji: domyślne zestawy

| Typ strony | Sekcje po kolei |
|---|---|
| usługi lokalne, biuro, gabinet | hero (obietnica + jedno działanie), dowód (liczby albo opinie), oferta (lista, nie karty), cennik, FAQ, kontakt w stopce |
| produkt cyfrowy | hero z oknem produktu, dowód (logotypy klientów), 3–4 funkcje z różną wagą, cennik, FAQ, CTA, stopka z mapą serwisu |
| ekspert, wizytówka | hero typograficzny, o mnie (zdjęcie i fakty), realizacje, opinie, kontakt |
| instytucja, raport | hero z liczbami, spis treści, treść, pobierz raport, stopka z danymi prawnymi |

Każda sekcja ma **jedną rolę**: sekcja, która obiecuje, dowodzi i sprzedaje naraz, nie robi żadnej z tych rzeczy.

## Czego nie robisz

- Nie kopiujesz bloku, którego zrzutu nie obejrzałeś.
- Nie składasz strony z pięciu bibliotek bez przejścia przez tokeny: każda ma własny promień, cień i kolor, razem dają
  patchwork (`bledy-typowe-agenta.md`, błąd 3).
- Nie zostawiasz tekstu zastępczego, `lang="en"`, obrazów z obcych hostów i emoji w ikonach.
- Nie ogłaszasz gotowości bez zrzutów w trzech szerokościach i pomiaru z kodem 0.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/przeplyw-pracy.md`
