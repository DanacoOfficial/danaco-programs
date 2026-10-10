---
name: kroj-zastepczy
description: "Liczy regułę @font-face kroju zastępczego (size-adjust, ascent-override, descent-override, line-gap-override) dla kroju webowego, żeby tekst nie skakał przy ładowaniu fontu (mniejszy CLS): metryki z bazy capsize dla Google Fonts i krojów systemowych albo z pliku WOFF2, TTF, OTF (fontaine). Używaj zawsze, gdy zadanie brzmi: strona skacze przy ładowaniu fontu, popraw CLS od krojów, fallback dla Inter, Lora albo kroju spoza Google Fonts, font-display swap bez przeskoku, size-adjust, także gdy użytkownik nie wymienia kroju zastępczego."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1087
  program: kroj-zastepczy
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "1.0.0"
---

# kroj-zastepczy — @font-face kroju zastępczego bez przeskoku tekstu

Przy `font-display: swap` przeglądarka najpierw rysuje tekst krojem systemowym, a po pobraniu
fontu webowego podmienia go. Gdy krój systemowy ma inne proporcje, akapity zmieniają wysokość
i strona „skacze” (CLS). `kroj-zastepczy` (skrypt Node w `web/prototypy-ui/program`, biblioteki
fontaine i capsize) liczy regułę `@font-face` z krojem lokalnym przeskalowanym tak, żeby zajmował
tyle miejsca co krój docelowy.

## Kiedy kroj-zastepczy, a kiedy inny program

- **kroj-zastepczy** — reguła zastępcza dla kroju webowego na stronie (Inter, Lora, krój marki).
- **pyftsubset**, **glyphhanger** — podzbiór znaków i konwersja pliku kroju do WOFF2.
- **kroje-szukaj** — wybór kroju z polskimi znakami.
- **lighthouse** — pomiar CLS całej strony przed i po zmianie.

## Zasady pracy

1. **Krój spoza bazy capsize wymaga `--plik`.** Bez pliku narzędzie zna kroje Google Fonts
   i systemowe; dla kroju spoza bazy (np. Satoshi) kończy się `brak metryk … - podaj --plik`
   z kodem 1.
2. **Podawaj plik, który naprawdę ładuje strona.** Dla krojów zmiennych baza i plik potrafią się
   różnić: Bricolage Grotesque z bazy — `size-adjust: 105.4283%`, z pliku zmiennego —
   `100.0447%`. Wartość z pliku odpowiada temu, co dostaje przeglądarka.
3. **`src: local("Arial")` nie wystarcza na Linuksie.** Na serwerze (i u wielu użytkowników
   Linuksa) Ariala nie ma, więc reguła jest pomijana i przeskok zostaje. Uzupełnij listę źródeł
   krojami o metrykach Ariala (Liberation Sans, Arimo) — `scripts/zrodla-local.sh`. Pomiar
   z 02.10.2026 (Chromium, akapit 40 zdań, 800 px, 18 px): krój docelowy Inter 525 px, Arial bez
   korekty 483 px, reguła z samym `local("Arial")` 483 px, reguła z listą `local()` 525 px.
4. **Nie podawaj `--lokalny "Liberation Sans"`.** Narzędzie nie zna jego metryk i wypisuje
   `size-adjust: 100%` (bez korekty); licz dla Ariala i dodaj Liberation do listy źródeł.
5. **Dla krojów szeryfowych `--lokalny "Times New Roman"`** (na Linuksie: Liberation Serif, Tinos).
6. **Reguła działa dopiero w `font-family`:** `font-family: "Inter", "Inter fallback", sans-serif;`
   oraz `font-display: swap` w `@font-face` kroju webowego.

## Przepisy

Krój z bazy capsize, krój szeryfowy z innym krojem lokalnym, krój spoza bazy bez pliku:

```bash przepis
kroj-zastepczy "Inter" > inter.css
grep -o 'size-adjust: 107.1194%' inter.css
kroj-zastepczy "Lora" --lokalny "Times New Roman" | grep -o 'src: local("Times New Roman")'
kroj-zastepczy "Satoshi" 2> blad.txt || echo "kod $?"
cat blad.txt
# oczekiwane: size-adjust: 107.1194%
# oczekiwane: src: local("Times New Roman")
# oczekiwane: kod 1
# oczekiwane: brak metryk dla "Satoshi" - podaj --plik
```

Metryki z pliku kroju zmiennego zamiast bazy i własna nazwa rodziny zastępczej:

```bash przepis
F="/danaco-nexus/danaco-programs/zasoby/kroje/BricolageGrotesque[opsz,wdth,wght].ttf"
kroj-zastepczy "Bricolage Grotesque" | grep -o 'size-adjust: [0-9.]*%'
kroj-zastepczy "Bricolage Grotesque" --plik "$F" --nazwa "Bricolage zapas" > bricolage.css
grep -oE 'font-family: "Bricolage zapas"|size-adjust: [0-9.]*%' bricolage.css
# oczekiwane: size-adjust: 105.4283%
# oczekiwane: font-family: "Bricolage zapas"
# oczekiwane: size-adjust: 100.0447%
```

Lista źródeł `local()` działająca także na Linuksie i wzór użycia w arkuszu:

```bash przepis
kroj-zastepczy "Inter" | bash "$SKILL_DIR/scripts/zrodla-local.sh" > zapas.css
grep -o 'src: .*;' zapas.css
fc-list : family | grep -cxE 'Liberation Sans|Arimo'
# oczekiwane: src: local("Arial"), local("ArialMT"), local("Liberation Sans"), local("Arimo");
# oczekiwane: 2
```

```css
@font-face { font-family: "Inter"; src: url("/kroje/Inter.woff2") format("woff2"); font-display: swap; }
/* reguła z kroj-zastepczy + zrodla-local.sh */
body { font-family: "Inter", "Inter fallback", sans-serif; }
```

## Opcje

| Opcja | Działanie |
|---|---|
| `"Nazwa rodziny"` | rodzina kroju docelowego (do bazy capsize i nazwy reguły) |
| `--plik kroj.woff2\|ttf\|otf` | metryki z pliku zamiast bazy |
| `--lokalny "Times New Roman"` | krój lokalny do przeskalowania (domyślnie Arial) |
| `--nazwa "Rodzina fallback"` | nazwa rodziny zastępczej (domyślnie „<Rodzina> fallback”) |

## Weryfikacja wyniku

Wysokość bloku tekstu z samym krojem zastępczym równa wysokości z krojem docelowym (np.
`shot-scraper javascript` z `document.fonts.ready.then(() => el.getBoundingClientRect().height)`
na stronie z blokowanym fontem i z fontem), potem CLS w `lighthouse` przed i po zmianie.

## Pliki paczki

- `scripts/zrodla-local.sh [plik.css]` — zamienia `local("Arial")` i `local("Times New Roman")` na
  listy krojów o tych samych metrykach (Liberation, Arimo, Tinos); użyj zawsze przed wklejeniem
  reguły do arkusza strony.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kroj-zastepczy` · danaco-id-1087 · plik `SKILL.md`
