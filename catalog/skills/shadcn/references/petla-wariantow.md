---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/petla-wariantow.md
temat: "Pętla wzroku dla ekranów shadcn/ui: warianty, zrzuty w trzech szerokościach, pomiar, oglądanie, poprawa, wybór; skrypty i progi; jak czytać zrzut"
---

# Pętla: wariant, zrzut, pomiar, poprawa, wybór

Kiedy czytać ten plik: przy każdym ekranie przed oddaniem i zawsze, gdy zmieniasz motyw albo układ.
Agent bez pętli zgaduje: pisze ekran, uznaje go za dobry po przeczytaniu własnego kodu i oddaje.
Z pętlą ma liczby (błędy, kontrast, cele dotyku, fokus) i obraz, który obejrzał.

## Pętla w sześciu krokach

1. **Zbuduj 2–3 warianty** tego samego ekranu z różnych kierunków koncepcji (`koncepcja-ekranu.md`): inny odcień
   tła i akcentu, inny układ nagłówka, inna gęstość. Warianty różnią się ideą, nie tylko kolorem przycisku.
   Każdy w osobnym projekcie: `szkielet-aplikacji.sh proby/ksiega`, `proby/skrzynka`.
2. **Zmierz wszystkie jednym poleceniem:**

   ```bash
   $SKILL_DIR/scripts/porownaj-warianty.sh wyniki proby/ksiega proby/skrzynka
   ```

   Tabela: `kod` (kontrola-kodu-ui), `tokeny` (kontrast-tokenow), `pomiar` (przeglądarka, wszystkie
   scenariusze i szerokości), `wariantow` (przycisków). Wariant z błędami odpada albo wraca do poprawki.
3. **Obejrzyj zrzuty** (Read na PNG) wszystkich, które przeszły. Kolejność oglądania: 1280 jasny →
   375 jasny → ciemny → każdy stan (pusty, ładowanie, błąd) → nakładki (szczegóły, okno, menu).
4. **Nazwij trzy najsłabsze miejsca** i popraw każde w źródle (token, klasa, opakowanie), nie w pliku
   wynikowym. Najczęściej: tytuł za mały, akcent w pięciu miejscach, zbyt ciasny wiersz, kolumna ucięta
   na 768, pusty stan „martwy”.
5. **Powtórz pomiar tylko na zmienionych scenariuszach** (`--scenariusze wzorzec.json --bez-budowy` przy
   ręcznej budowie, albo pełny przebieg ~45 s).
6. **Wybierz** wariant o najmniejszej liczbie błędów, który najlepiej niesie ideę z karty. Odrzucone
   kierunki zapisz w raporcie jednym zdaniem każdy.

## Zrzut: co mierzy skrypt, a co widzisz tylko Ty

| Mierzy `zrzuty-i-pomiar.mjs` | Widzisz tylko oglądając |
|---|---|
| przewijanie poziome, ucięcia `overflow`, kontrast, cele dotyku, nazwy, `h1`, `lang`, fokus, animacje | czy tytuł jest największy i pierwszy |
| błędy konsoli i ostrzeżenia Radix | czy akcent jest tylko tam, gdzie powinien |
| rozmiary tekstu, odstępy poza siatką | czy rytm odstępów jest równy, czy ściśnięty |
| wysokość strony | czy układ „oddycha”, czy kolumna jest martwą pustką |
| | czy kolor stanu (status) jest czytelny bez opisu i czy ikony mają jeden styl |
| | czy cyfry w kolumnie kwot wyrównują się |

## Opcje pomiaru (`zrzuty-i-pomiar.mjs`)

```
node zrzuty-i-pomiar.mjs ADRES [--katalog WYNIKI] [--nazwa PRZEDROSTEK] [--szerokosci 375,768,1280]
     [--ciemny] [--pelna] [--bez-fokusu] [--sekcja]
     [--akcje 'klik:SELEKTOR|wpisz:SELEKTOR::tekst|klawisz:Escape|czekaj:300']
```

`--akcje` otwiera nakładki i wpisuje frazy przed pomiarem; selektory Playwright (`button:has-text("Odrzuć")`,
`button[aria-label^="Więcej"]`) filtrowane do widocznych. Z akcjami zrzut obejmuje widoczny ekran, bo
nakładki są ustalone względem okna; `--pelna` wymusza cały dokument.

`zrzuty-projektu.sh` zamyka to w jednym poleceniu dla wielu scenariuszy z pola `scenariusze` pliku `wzorzec.json`
(nazwa, adres, akcje), buduje projekt, uruchamia `vite preview` na wolnym porcie i go zatrzymuje.

## Szerokości

| Szerokość | Co sprawdza |
|---|---|
| 375 | telefon: powłoka z arkuszem, tabela zwarta, pola 44 px, brak przewijania poziomego |
| 768 | tablet z sidebarem: treść ma ~512 px, więc tabela musi być w układzie zwartym (container queries) |
| 1280 | komputer: pełna tabela, dwie kolumny ustawień |

Dodaj 1024 i 1536, jeśli projekt ma układy zależne od `lg` i `2xl`.

## Przykład z wzoru (liczby z uruchomień)

Pierwszy pomiar listy faktur: 34 błędy w trzech szerokościach. Poprawki w kolejności znalezienia:

| Wykryte | Przyczyna | Poprawka |
|---|---|---|
| przewijanie poziome strony o 256 px (375) | `SidebarInset` bez `min-w-0`, tabela rozpycha | `min-w-0` na `SidebarInset` |
| kontrast 4,17:1 (karty `Tabs`) | domyślne `text-foreground/60` | `text-muted-foreground` |
| cel < 24 px ×16 | checkbox 16 px, przycisk numeru 20 px | pole kliknięcia `after:-inset-*`, `min-h-10` |
| tabela ucięta w 768 | `md:` liczone od okna, sidebar zabiera 256 px | `@container` + `@2xl:` |
| APCA 74,7 < 75 | `muted-foreground` L 0,47 | L 0,43 |
| cel dotyku 32 px | domyślne `h-8` | blok `@media (pointer: coarse)` |
| pole ucięte w ustawieniach 768 | dwie kolumny od okna | `@container` + `@3xl:` |
| 30 animacji nieskończonych | `Skeleton` | `.animate-pulse { animation: none }` przy reduced-motion |
| fokus nie wraca po zamknięciu arkusza | okno bez `DialogTrigger` | `onCloseAutoFocus` + `przywrocFokus` |
| kontrast 3,97:1 (przycisk i znacznik destrukcyjny) | `destructive` L 0,5 | L 0,46 |
| w trybie ciemnym 4,29:1 („Usuń 214 faktur”) i 3,69:1 („Spróbuj ponownie”) — widoczne dopiero w przebiegu `--ciemny` | `destructive` L 0,72 na tle `destructive/20`; przycisk `outline` w `Alert` dziedziczy czerwony tekst | L 0,80; `text-foreground` na przycisku w alercie |

Przebieg jasny i `--ciemny` to dwa osobne przebiegi: część błędów kontrastu widać tylko w jednym z nich.

Wynik: `Razem błędów: 0` we wszystkich 10 scenariuszach w obu trybach, 0 par tokenów poniżej progu, 0 błędów
kontroli kodu, 22 sprawdzenia klawiatury przeszły.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/petla-wariantow.md`
