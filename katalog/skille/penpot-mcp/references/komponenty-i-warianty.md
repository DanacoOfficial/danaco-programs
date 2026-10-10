---
skill: penpot-mcp
danaco-id: danaco-id-0589
program: penpot-mcp
plik: references/komponenty-i-warianty.md
temat: "Komponenty, warianty i instancje w Penpocie: co jest komponentem, jak je zbudować w kodzie i nie zepsuć biblioteki"
---

# Komponenty i warianty

Kiedy czytać ten plik: gdy w ekranie powtarza się element (znacznik statusu, przycisk, wiersz, pozycja menu) albo klient prosi o bibliotekę.

## Co jest komponentem

Komponentem jest to, co występuje co najmniej trzy razy albo co projektant będzie zmieniał w jednym miejscu: znacznik statusu, przycisk,
pole formularza, pozycja menu, karta. Jednorazowy układ (nagłówek ekranu) to zwykła plansza. Za dużo komponentów jest tak samo
złe jak za mało: 5–12 w ekranie, nie 40.

## Budowa

1. Zbuduj wzorzec jako plansza flex (kropka plus tekst), nazwij ją po roli, nie „Board 7”.
2. `createComponent([plansza])`; nazwa „Grupa/Nazwa” tworzy ścieżkę w panelu zasobów.
3. **Wzorce zostaw na planszy poza ekranem** (`Biblioteka/Znaczniki`, y = 900). Usunięcie kształtu wzorca usuwa komponent z biblioteki:
   sprawdzono, po `remove()` biblioteka miała 0 komponentów, a instancje w tabeli zostały osierocone.
4. W ekranie wstawiaj `komponent.instance()`, nigdy `clone()` wzorca: klon nie podąża za zmianą wzorca.
5. Warianty (jeden komponent, kilka stanów): `penpot.createVariantFromComponents(komponenty.map(c => c.mainInstance()))`; wynik to plansza
   wariantów z właściwościami do przełączania w panelu projektanta.

## Stany, które komponent musi mieć

| Komponent | Stany do zbudowania |
|---|---|
| przycisk | domyślny, najechany, wciśnięty, wyłączony, ładowanie |
| pole | puste, wypełnione, aktywne, błąd z komunikatem, wyłączone |
| wiersz listy | zwykły, zaznaczony, najechany, ładowanie (szkielet) |
| znacznik statusu | po jednym wariancie na stan; tekst plus kropka, nie sam kolor |

Brak stanu błędu i stanu pustego to najczęstszy brak plików od agentów; patrz `bledy-typowe-agenta.md`.

## Nazwy

Po polsku, funkcjonalnie, ze ścieżką: `Znacznik statusu/Pilna`, `Przycisk/Główny`, `Pole/Błąd`. Bez „v2”, „final”, „kopia”; zmieniasz istniejący
komponent. Warstwy w ekranie też mają nazwy ról („Menu”, „Tabela spraw”, „Wiersz/I C 412/26”), bo projektant nawiguje po panelu warstw.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `penpot-mcp` · danaco-id-0589 · plik `references/komponenty-i-warianty.md`
