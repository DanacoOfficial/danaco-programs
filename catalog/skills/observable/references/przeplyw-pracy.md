---
skill: observable
danaco-id: danaco-id-0156
program: observable
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do oddanego raportu: kolejność kroków i decyzje na każdym etapie"
---

# Przepływ pracy: od zlecenia do raportu

## Kiedy czytać ten plik

Na początku każdego zlecenia raportu lub pulpitu. Model zwykle zaczyna od kodu wykresu; tu zaczynasz od pytania.

## Kroki

1. **Pytania zamiast wykresów.** Zapisz 2–4 pytania, na które odbiorca ma odpowiedzieć po 30 sekundach czytania
   (np. „czy przychód rośnie?”, „kiedy mamy szczyt?”). Każde pytanie dostaje dokładnie jeden wykres. Wykres bez pytania
   wypada. Odbiorca, okres i jednostka wchodzą do tytułu.
2. **Wniosek jako tytuł.** Tytuł strony to zdanie z wnioskiem („Przychód rośnie wobec roku poprzedniego”), a nie nazwa
   tabeli („Przychód miesięczny”). Liczby w zdaniu wyliczaj z danych (`${…}`), nie wpisuj ręcznie: ręcznie wpisana liczba
   rozjedzie się z wykresem po pierwszej aktualizacji danych.
3. **Dane.** Obejrzyj plik i zagreguj w ładowarce (`ladowacze-danych.md`). Przed budową po zmianie danych usuń cache ładowarek (`ladowacze-danych.md`, sekcja 6). Zapisz sumę kontrolną (liczba wierszy, suma
   kwot) i po budowie porównaj ją z wartością na stronie.
4. **Forma wykresu.** Dobierz według pytania (`dobor-formy-wykresu.md`), nie według tego, co model pamięta z przykładów.
5. **Szkielet.** `bash $SKILL_DIR/scripts/nowy-raport.sh KATALOG [dane.csv]` daje działający układ ze wzorcem polskich
   formatów, paletą i kartami. Zmieniasz treść, nie wymyślasz układu od zera.
6. **Budowa i zrzut.** `observable build`, potem `node $SKILL_DIR/scripts/kontrola-raportu.mjs dist kontrola`. Obejrzyj
   zrzuty narzędziem Read (1280 i 375 px). Dopiero zrzut jest dowodem, że wykres wygląda dobrze: kod bez zrzutu nic nie
   mówi o odstępach, kolizjach etykiet i czytelności.
7. **Popraw i powtórz.** Dwa obroty pętli to norma. Lista kontrolna: `kryteria-jakosci.md`.
8. **Oddanie.** `dist/`, data danych, polecenie budowy, wynik kontroli, zatrzymany podgląd.

## Decyzje, które zapadają na początku

| Pytanie | Rozstrzygnięcie |
|---|---|
| Czy to w ogóle Framework? | tabela z filtrem i typowe wykresy z SQL: `evidence-nowy`; logowanie i dane na żywo: `metabase` |
| Dane w przeglądarce czy w ładowarce? | ładowarka, gdy dane są zagregowane i raport jest stały; DuckDB-WASM, gdy odbiorca ma filtrować i przeliczać (`ladowacze-danych.md`, sekcja 4) |
| Jedna strona czy kilka? | jedna strona na jeden temat odbiorcy; pasek nawigacji własny (`uklad-i-wyglad.md`) |
| Czy dane są poufne? | wszystko, co strona czyta, trafia do `dist/` i jest do pobrania; agreguj i usuwaj kolumny |
| Gdzie host? | `base` w konfiguracji, jeśli podkatalog; `konfiguracja-i-hostowanie.md` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `references/przeplyw-pracy.md`
