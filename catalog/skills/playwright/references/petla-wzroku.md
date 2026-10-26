---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/petla-wzroku.md
temat: "Pętla zbuduj, zrzut, oceń, popraw: obrót, osiem pytań do zrzutu, warunki zakończenia"
---

# Pętla „zbuduj → zrzut → oceń → popraw”

## Kiedy czytać ten plik

Gdy zbudowałeś lub zmieniłeś stronę, ekran albo komponent i przed oddaniem musisz ocenić wynik zrzutem i pomiarem.


Model Claude pisze HTML i CSS z głowy poprawnie składniowo, ale nie widzi wyniku, więc zgaduje:
odstępy, kontrast, zachowanie na telefonie, fokus. Playwright zamienia zgadywanie w pomiar i w obraz,
który możesz obejrzeć. Pętla jest obowiązkowa dla każdej strony, ekranu i komponentu.

## Obrót pętli

1. **Zbuduj** (tailwindcss, shadcn, ręczny HTML). Strona ma się otwierać z `http://127.0.0.1:PORT`
   albo `file://`; port powyżej 20000, serwer zamykany przez `trap`.
2. **Zrzuć i zmierz**: `scripts/petla-wzroku.sh KATALOG plik.html wyniki` (serwer, trzy szerokości
   375/768/1280, pomiary, przejście Tab, zrzuty). Dla gotowego adresu: `node scripts/ocena-wizualna.mjs URL`.
3. **Przeczytaj raport maszynowy**. Każdy BŁĄD naprawiasz przed oceną wzrokową — to są fakty, nie opinie
   (kontrast, przepełnienie, fokus). Ostrzeżenia rozstrzygasz wzrokiem.
4. **Obejrzyj zrzuty** (Read na każdy PNG, po kolei 375, 768, 1280). Odpowiedz na osiem pytań poniżej.
   Zrzut nieoglądnięty nie istnieje: raport z zerem błędów nie dowodzi, że strona jest dobra.
5. **Popraw jedną rzecz naraz** (najgorszą), wróć do kroku 2. Zwykle 2–4 obroty; po czwartym bez poprawy
   zmień koncepcję, nie drobiazgi.
6. **Zatwierdź wzorzec** dopiero po obejrzeniu: `--wzorzec wz --zatwierdz`; od tej chwili zmiany
   pilnuje `odiff` (`regresja-wizualna.md`).

## Osiem pytań do zrzutu (odpowiedz na piśmie, jednym zdaniem każde)

1. Co oko widzi pierwsze i czy to jest to, co miało być pierwsze (jeden punkt ciężkości)?
2. Czy hierarchia pisma jest czytelna bez czytania treści (tytuł, śródtytuł, tekst, drobny druk — różnią się
   wyraźnie, co najmniej o 1,25 skali)?
3. Czy odstępy mają rytm (te same wielokrotności jednej jednostki), a grupy powiązane są bliżej niż niepowiązane?
4. Czy kolor ma funkcję (jeden akcent na akcję główną), czy jest ozdobą?
5. Czy coś jest obcięte, nachodzi na siebie albo wisi samotnie przy krawędzi (zwłaszcza 375 px)?
6. Czy na 375 px układ jest przemyślany, a nie tylko „ściśnięty desktop”?
7. Czy strona ma charakter związany z marką i treścią, czy mogłaby należeć do dowolnej firmy (banał)?
8. Czy puste miejsca są świadome (oddech), czy to dziura po brakującej treści?

## Co maszyna widzi, a czego nie

| Maszyna widzi | Tylko wzrok widzi |
|---|---|
| kontrast tekstu do tła jednolitego, rozmiary pisma, overflow, obcięty tekst, cele dotyku, fokus, kolejność Tab, brak alt | czy układ jest ładny, czy kolor pasuje do marki, czy zdjęcie pasuje do treści |
| różnicę od wzorca w pikselach | czy różnica jest poprawą |
| tło z gradientu lub obrazu: oznacza „sprawdź wzrokiem” | czytelność tekstu na zdjęciu |

Strona potrafi przejść wszystkie pomiary i być goła, nijaka (zobacz `przyklad-petla-na-stronie.md`).
Pomiar jest dolną granicą, nie celem.

## Warunki zakończenia

Zero BŁĘDÓW w trzech szerokościach, każde ostrzeżenie wyjaśnione albo usunięte, osiem odpowiedzi bez
„nie”, zrzuty obejrzane po ostatniej zmianie (nie po przedostatniej), wzorzec zatwierdzony.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/petla-wzroku.md`
