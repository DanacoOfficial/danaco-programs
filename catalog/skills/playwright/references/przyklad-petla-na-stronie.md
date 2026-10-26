---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/przyklad-petla-na-stronie.md
temat: "Rozpracowany obrót pętli wzroku na stronie z usterkami"
---

# Przykład: pętla na stronie z usterkami

## Kiedy czytać ten plik

Gdy chcesz zobaczyć pętlę na konkretnym przykładzie z poleceniami, raportem i wnioskami.


Zlecenie: „sprawdź stronę oferty przed oddaniem”. Materiał: `assets/responsywna/strona.html` (przed) i
`strona-poprawiona.html` (po). Wynik z uruchomienia 10.10.2026.

## Obrót 1: pomiar i oko

```bash
cp $SKILL_DIR/assets/responsywna/*.html .
$SKILL_DIR/scripts/petla-wzroku.sh . strona.html przed
```

Raport dla 375 px (przy 1280 px znika tylko przepełnienie):

```
BŁĄD  poziomy overflow: 916 px > 375 px (table.tabela-cen, tbody, tr)
BŁĄD  cele dotyku poniżej 24 px (WCAG 2.5.8): 3 (a, a, a)
BŁĄD  obrazy niezaładowane: 1
BŁĄD  HTTP 404: …/logo.svg
```

Zrzut `przed/chromium-375.png` pokazuje to samo, czego nie mówi raport: ucięta tabela przy prawej krawędzi,
ikona zepsutego obrazu zamiast logo, nawigacja z linkami wielkości kropki. Kolejność napraw: najpierw to,
co psuje treść (tabela, logo), potem cele dotyku.

## Obrót 2: po naprawach

Tabela w kontenerze `overflow-x:auto`, logo jako SVG z wymiarami zamiast brakującego pliku, linki nawigacji o wymiarach co najmniej 44×44 px:

```bash
$SKILL_DIR/scripts/petla-wzroku.sh . strona-poprawiona.html po
# razem błędów: 0; ostrzeżeń: 3
```

Ostrzeżenie „hierarchia pisma uboga: 2 rozmiary (16, 32 px)” zostało. Zrzut `po/chromium-1280.png` pokazuje
stronę poprawną i gołą: tytuł, zielony prostokąt w miejscu logo, tabela z cienką ramką, cała reszta to biała pustka.

## Wniosek, dla którego pętla ma oko

Maszyna zaliczyła stronę (0 błędów), a osiem pytań z `petla-wzroku.md` daje: brak punktu ciężkości (1),
płaska hierarchia (2), brak koncepcji i charakteru (7), puste miejsce jako dziura (8). To etap, w którym
wracasz do koncepcji: rdzeń marki, kilka idei, wybór (`tailwindcss`: `koncepcja.md`), potem do wykonania
z tokenami i skalą (`tailwindcss`, `shadcn`), a pętlę uruchamiasz od nowa. Pomiar zatrzymuje usterki;
jakość pochodzi z idei i obejrzenia.

## Zatwierdzenie

```bash
node $SKILL_DIR/scripts/ocena-wizualna.mjs http://127.0.0.1:$PORT/strona-poprawiona.html --katalog po --wzorzec wz --zatwierdz
node $SKILL_DIR/scripts/ocena-wizualna.mjs http://127.0.0.1:$PORT/strona-poprawiona.html --katalog po --wzorzec wz
# różnica od wzorca 0%, kod 0
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/przyklad-petla-na-stronie.md`
