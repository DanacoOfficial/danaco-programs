---
name: tailwindcss
description: "Buduje interfejsy w Tailwind CSS 4 (samodzielna binarka 4.3, bez Node w projekcie) i uczy decyzji wizualnych, dzięki którym strony, panele, formularze i cenniki wyglądają profesjonalnie, a nie jak szablon AI: koncepcja przed klasami, skala typografii i rytm, siatka, hierarchia, kolor i kontrast APCA/WCAG, tryb ciemny, stany komponentów, responsywność, tokeny @theme, ruch, gotowce (bloki-ui, danaco-web-katalog, motyw-shadcn, dembrandt) i pętla zrzut–pomiar–poprawa. Używaj zawsze, gdy zadanie dotyczy wyglądu strony, interfejsu, komponentu, stylowania, cennika, formularza, panelu, trybu ciemnego, kontrastu albo CSS z klas utility, także gdy użytkownik nie wymienia Tailwind."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1246
  program: tailwindcss
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "4.3.3"
---

# tailwindcss — interfejsy, które nie wyglądają jak szablon

Tailwind CSS 4.3.3 jako samodzielna binarka buduje arkusz z klas użytych w szablonach: jedno polecenie,
bez `node_modules`. Ta paczka uczy więcej niż obsługi: **jak decydować o wyglądzie**. Model zwykle
pisze poprawny HTML z klasami i kończy; wynik ma ładne odstępy, zmierzony kontrast i żadnego charakteru.
Poniżej jest metoda, po której wynik ma ideę, hierarchię, kontrast i stany, a na końcu — zrzuty, które
obejrzałeś, i pomiar, który przeszedł.

## Jak myśleć o zadaniu

1. **Najpierw koncepcja, potem klasy.** Rdzeń marki → złoża znaczeń → kilka idei w jednym zdaniu →
   test zamiany nazwy → karta koncepcji (`references/koncepcja.md`). Strona bez idei jest płaska.
2. **Gotowiec przed pustą kartką.** Profesjonalne układy leżą w `bloki-ui`, `danaco-web-katalog`,
   `motyw-shadcn`, `dembrandt` (`references/gotowce.md`). Ty dokładasz koncepcję, tokeny i pomiar.
3. **Tokeny przed klasami.** Wygląd to `@theme` (kolory po roli, skala pisma, odstępy); w HTML są
   nazwy ról, nie wartości (`references/tokeny-theme.md`).
4. **Hierarchia z liczb.** Największy element ≥ 8 × treść na stronie marki (≥ 2,5 × w pozostałych), 1–3
   elementy w kolorze akcentu, trzy tony tekstu (`references/hierarchia-i-kompozycja.md`).
5. **Pętla zamiast pierwszego strzału.** 2–3 warianty → zrzut w 375/768/1280 px i pomiar → obejrzenie
   (Read na PNG) → poprawa → wybór (`references/petla-wariantow.md`).
6. **Stany są połową wyglądu.** Hover, `focus-visible`, disabled, ładowanie, pusty, błąd
   (`references/stany-komponentow.md`).

## Kiedy tailwindcss, a kiedy inny program

| Zadanie | Program |
|---|---|
| strona statyczna, szablony Zoli, Hugo, Django, Jinja, prototypy, wzorce, próby wariantów | **tailwindcss** (CLI) |
| aplikacja JS z `node_modules` (React, Vue, Svelte) | `vite` z `@tailwindcss/vite` (`references/integracje.md`) |
| komponenty React gotowe do użycia | `shadcn`; motyw kolorów: `motyw-shadcn` |
| gotowa sekcja lub blok z kodem | `bloki-ui`; spójny system z motywami: `danaco-web-katalog` |
| tokeny z istniejącej strony | `dembrandt`, `designlang` |
| kontrast tekstu APCA | `apca-kontrast`; audyt strony: `lighthouse`, `pa11y` |
| lint własnego CSS | `stylelint` |

## Przepływ w skrócie

| # | Krok | Plik |
|---|---|---|
| 1 | zlecenie na jedno zdanie: kto, po co, jedno działanie | `references/przeplyw-pracy.md` |
| 2 | karta koncepcji i test zamiany nazwy | `references/koncepcja.md` |
| 3 | gotowce: 2–4 kandydatów, obejrzane zrzuty | `references/gotowce.md` |
| 4 | tokeny, karta stylów | `references/tokeny-theme.md`, `scripts/szkielet-projektu.sh` |
| 5 | struktura HTML z prawdziwą treścią po polsku | `references/typografia-i-rytm.md`, `references/siatka-i-odstepy.md` |
| 6 | pętla wariantów | `references/petla-wariantow.md`, `scripts/porownaj-warianty.sh` |
| 7 | stany, responsywność, tryb ciemny | `references/stany-komponentow.md`, `references/responsywnosc.md`, `references/tryb-ciemny.md` |
| 8 | pomiar i przegląd wzrokiem | `scripts/zrzuty-i-pomiar.mjs`, `references/kryteria-jakosci.md` |
| 9 | oddanie: decyzje, ścieżki, liczby z uruchomienia | — |

## Szybki start

```bash
$SKILL_DIR/scripts/szkielet-projektu.sh projekt         # wejscie.css z tokenami, podstawy.css, karta stylów, style.css
cd projekt
tailwindcss -i wejscie.css -o style.css --minify
node $SKILL_DIR/scripts/zrzuty-i-pomiar.mjs file://$PWD/index.html --katalog zrzuty --nazwa karta
```

Obejrzyj `zrzuty/karta-1280.png` (narzędzie Read). Potem zbuduj stronę i uruchom pomiar na niej:
`buduj-wzorzec.sh KATALOG_Z_WEJSCIE_CSS wyniki --nazwa strona` buduje CSS, kopiuje HTML i mierzy w
375, 768 i 1280 px; kod wyjścia 1 oznacza błędy (poziome przewijanie, kontrast WCAG, cele dotyku,
brak fokusu, nazwy dostępne, `h1`, animacje przy `prefers-reduced-motion`). Strony z modułami ES i
`fetch` serwuj przez HTTP (`python3 -m http.server PORT --bind 127.0.0.1` na wolnym porcie, potem
zakończ proces).

## Przepisy

Budowa z motywem marki: tylko użyte klasy, wariant `md:`, zmienna motywu:

```bash przepis
mkdir -p css templates
printf '@import "tailwindcss";\n@theme {\n  --color-marka: #0b5fff;\n}\n' > css/wejscie.css
printf '<div class="bg-marka text-white p-4 md:p-8">Oferta</div>\n' > templates/index.html
tailwindcss -i css/wejscie.css -o styl.css 2>/dev/null
grep -o '\.bg-marka\|\.md\\:p-8\|--color-marka: #0b5fff' styl.css | sort -u
grep -c '\.text-9xl' styl.css || echo "nieużyta klasa pominięta"
# oczekiwane: .bg-marka
# oczekiwane: .md\:p-8
# oczekiwane: --color-marka: #0b5fff
# oczekiwane: nieużyta klasa pominięta
```

Jawne źródła i klasy składane w kodzie (`@source inline`), pliki z `.gitignore` pominięte:

```bash przepis
mkdir -p css szablony ukryte
printf '<p class="p-4">x</p>\n' > szablony/a.html
printf '<p class="text-9xl">x</p>\n' > ukryte/b.html
printf 'ukryte/\n' > .gitignore
printf '@import "tailwindcss" source(none);\n@source "../szablony";\n@source inline("grid-cols-3");\n' > css/wejscie.css
tailwindcss -i css/wejscie.css -o styl.css 2>/dev/null
grep -o '\.grid-cols-3\|\.p-4\|\.text-9xl' styl.css | sort -u
# oczekiwane: .grid-cols-3
# oczekiwane: .p-4
```

Minifikacja i porządkowanie zapisów klas przed przeglądem kodu:

```bash przepis
mkdir -p css && printf '@import "tailwindcss";\n' > css/wejscie.css
printf '<a class="mt-4 px-6 rounded-lg">x</a>\n' > index.html
tailwindcss -i css/wejscie.css -o pelny.css 2>/dev/null
tailwindcss -i css/wejscie.css -o min.css --minify 2>/dev/null
test "$(wc -c < min.css)" -lt "$(wc -c < pelny.css)" && echo "minifikacja zmniejszyła arkusz"
tailwindcss canonicalize 'mt-[0.5rem]' '[color:red]' '!font-bold'
# oczekiwane: minifikacja zmniejszyła arkusz
# oczekiwane: mt-2
# oczekiwane: text-[red]
# oczekiwane: font-bold!
```

Kontrola wizualna wzorca: budowa, zrzuty w trzech szerokościach i pomiar (formularz ze stanem błędu
przechodzi bez błędów; obejrzyj zrzuty z `wyniki/`):

```bash przepis
# limit: 300
$SKILL_DIR/scripts/buduj-wzorzec.sh $SKILL_DIR/assets/wzorce/formularz wyniki --nazwa formularz > pomiar.txt
tail -n 1 pomiar.txt
ls wyniki | grep -c png
# oczekiwane: Razem błędów: 0
# oczekiwane: 3
```

Porównanie wariantów tej samej sekcji: wariant o niskim kontraście odpada z błędami, poprawny przechodzi:

```bash przepis
# limit: 300
$SKILL_DIR/scripts/porownaj-warianty.sh --wynik porownanie $SKILL_DIR/assets/warianty-probne/dobry.html $SKILL_DIR/assets/warianty-probne/slaby.html > tabela.txt
awk '$1 == "wariant-1" { print "dobry: błędy " $2 }' tabela.txt
awk '$1 == "wariant-2" { print (($2 > 0) ? "słaby: odpada" : "słaby: przeszedł") }' tabela.txt
# oczekiwane: dobry: błędy 0
# oczekiwane: słaby: odpada
```

Płynny rozmiar nagłówka i szkielet projektu z tokenami:

```bash przepis
# limit: 300
python3 $SKILL_DIR/scripts/plynny-rozmiar.py 2.25 4.25
$SKILL_DIR/scripts/szkielet-projektu.sh projekt > /dev/null
ls projekt | tr '\n' ' '
grep -c -- '--color-marka-600' projekt/wejscie.css
# oczekiwane: clamp(2.25rem, 1.467rem + 3.478vw, 4.25rem)
# oczekiwane: index.html podstawy.css style.css wejscie.css
# oczekiwane: 1
```

## Opcje CLI używane na co dzień

| Opcja | Działanie |
|---|---|
| `-i PLIK`, `-o PLIK` | wejście CSS i wynik (bez `-o` — stdout) |
| `-m`, `--minify` | minifikacja wyniku |
| `--optimize` | optymalizacja bez minifikacji |
| `-w`, `--watch[=always]` | przebudowa po zmianach; `always` działa także bez stdin |
| `--cwd KATALOG` | katalog, od którego zaczyna się skanowanie |
| `--map` | mapa źródeł |
| `canonicalize KLASY` | kanoniczny zapis klas (`--format json`, `--stream`) |

Podgląd z przebudową (proces w tle, zakończ go sam): `tailwindcss -i css/wejscie.css -o static/css/style.css
--watch=always > tw.log 2>&1 &` i `kill $!` po pracy. Dyrektywy, migracja z v3 i generatory stron:
`references/dyrektywy-i-integracje.md`.

## Najważniejsze progi (pełne w `references/kryteria-jakosci.md`)

| Cecha | Próg |
|---|---|
| kontrast tekstu | WCAG 2 ≥ 4,5:1 (błąd poniżej); APCA \|Lc\| ≥ 75 dla treści, ≥ 90 dla akapitu |
| skala | `h1` ≥ 2,5 × treść; marka ≥ 8 ×; 5–9 rozmiarów na ekran |
| długość wiersza | 45–75 znaków |
| cele dotyku | ≥ 44 px główne, ≥ 24 px absolutne minimum |
| pole formularza | 48 px, obrys ≥ 3:1, font ≥ 16 px na telefonie |
| akcent | 1–3 elementy na ekranie, < 5% powierzchni |
| odstępy | skala 4 px; odstęp między grupami ≥ 2 × wewnątrz grupy |
| animacje | 100–150 ms kontrolki, ≤ 500 ms wejścia; nieskończone tylko pod `motion-safe:` |
| zrzuty | 375, 768, 1280 px, obejrzane, 0 błędów pomiaru |

## Pułapki serwera i Tailwinda 4

- Skanowanie zaczyna się od katalogu roboczego (`--cwd`); z katalogu nadrzędnego wciąga cudze pliki.
  Pliki z `.gitignore` są pomijane, także bez repozytorium Git. Jawnie: `source(none)` + `@source`.
- Klas składanych w kodzie skaner nie widzi: `@source inline("bg-red-500")`.
- `tailwind.config.js` z v3 jest ignorowany bez `@config`; kolory znikają bez błędu.
- Skala cieni i zaokrągleń przesunięta o stopień (`shadow-sm` v4 = `shadow` v3), `ring` ma 1 px,
  `border` ma `currentcolor`, `outline-none` zabiera też fokus w trybie wysokiego kontrastu
  (`outline-hidden` + własny).
- Preflight nie ustawia `cursor: pointer`; `assets/podstawy.css` to robi.
- `@theme` z `var(--…)` wymaga `inline`, żeby klasy reagowały na `.dark`.
- `sr-only` (pozycja `absolute`) w kontenerze `overflow-x-auto` bez `relative` poszerza stronę.
- Strony z modułami ES, `fetch` i `<use href="plik.svg#id">` nie działają z `file://`.
- Komunikaty (`Done in 40ms`) idą na stderr; o sukcesie świadczy kod 0, klasy w wyniku i zrzut.
- Serwery podglądu uruchamiaj na wolnym porcie z zakresu 20000–40000 i zawsze kończ po pracy.

## Weryfikacja wyniku

Kod 0 budowy; klucze klasy i zmienne motywu w wyniku; rozmiar po `--minify` (typowa strona 10–30 KB);
`zrzuty-i-pomiar.mjs` = 0 błędów w 375, 768 i 1280 px (i w ciemnym motywie, jeśli jest w zakresie);
zrzuty **obejrzane** narzędziem Read (osiem pytań z `kryteria-jakosci.md`); dla strony oddawanej:
`lighthouse` (dostępność ≥ 0,95), `vnu`, `lychee`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/przeplyw-pracy.md` | na początku zlecenia: kolejność kroków, kontrole, czego unikać |
| `references/koncepcja.md` | przed pierwszą klasą: rdzeń, złoża, idee, test zamiany nazwy, karta koncepcji; błąd „poprawne, ale płaskie” |
| `references/wzorce-referencyjne.md` | gdy trzeba wiedzieć, co daje jakość: Nexus Home, marka Nexus, e-kancelaria, reguły z progami |
| `references/gotowce.md` | gdy szukasz sekcji, bloku, motywu lub systemu ze strony wzorcowej zamiast pisać od zera |
| `references/petla-wariantow.md` | gdy wybierasz między wariantami albo poprawiasz wynik: rubryka, progi, skrypt porównujący |
| `references/kryteria-jakosci.md` | przed oddaniem: progi pomiaru, osiem pytań wzrokowych, lista kontrolna |
| `references/bledy-typowe-agenta.md` | przed pisaniem HTML i po pierwszym zrzucie: znaki szablonu AI, błędy v3 → v4 |
| `references/typografia-i-rytm.md` | skala pisma, interlinia, tracking, kroje, polska typografia, rytm pionowy |
| `references/siatka-i-odstepy.md` | siatka, skala odstępów, grupowanie, gęstość, zagnieżdżone promienie |
| `references/hierarchia-i-kompozycja.md` | gdy ekran jest nijaki: trzy poziomy, ruch oka, obrazy, ikony, treść |
| `references/kolor-i-kontrast.md` | paleta w OKLCH, neutralne, akcent, kontrast WCAG i APCA, naprawa kontrastu |
| `references/tryb-ciemny.md` | ciemny motyw: tokeny ról, przełącznik, zasady jasności, kontrast |
| `references/stany-komponentow.md` | każdy przycisk, pole, wiersz, widok: hover, fokus, disabled, ładowanie, pusty, błąd |
| `references/responsywnosc.md` | układ w 375/768/1280, kontenery, przepełnienia, cele dotyku |
| `references/tokeny-theme.md` | `@theme`, przestrzenie nazw, `@theme inline`, `@utility`, migracja, narzędzia |
| `references/ruch.md` | animacje, czasy, krzywe, `starting:`, `prefers-reduced-motion` |
| `references/przyklady-strona-uslugowa.md` | wzorzec strony usługowej: karta koncepcji, decyzje, pomiar |
| `references/przyklady-panel-aplikacji.md` | wzorzec panelu: tokeny ról, tryb ciemny, stany widoków |
| `references/przyklady-formularz.md` | wzorzec formularza: błąd, wybór, ładowanie, podsumowanie |
| `references/przyklady-cennik.md` | wzorzec cennika: przełącznik w CSS, plan polecany, tabela |
| `references/przyklady-produkt.md` | wzorzec strony produktu: ekstremalna skala, motyw przewodni, winieta |
| `references/diagnoza.md` | gdy klasy nie działają, wygląd się psuje albo pomiar zgłasza błąd |
| `references/integracje.md` | wersje, CLI vs Vite vs PostCSS, shadcn, playwright, apca-kontrast, lighthouse, dembrandt, kroje |
| `references/dyrektywy-i-integracje.md` | dyrektywy v4, migracja z v3, budowa CSS dla Zoli, Hugo, Django |
| `scripts/zrzuty-i-pomiar.mjs` | zrzuty w 3 szerokościach i pomiary (kontrast WCAG i APCA, przepełnienia, fokus, cele dotyku, ruch) |
| `scripts/buduj-wzorzec.sh` | budowa CSS katalogu ze stroną i kontrola wizualna jednym poleceniem |
| `scripts/porownaj-warianty.sh` | tabela porównawcza wariantów sekcji (pomiar, zrzuty, opcjonalnie Lighthouse) |
| `scripts/szkielet-projektu.sh` | nowy projekt: tokeny startowe, podstawy, karta stylów |
| `scripts/fonty-na-strone.sh` | krój na stronę: polski podzbiór WOFF2 i `@font-face` |
| `scripts/plynny-rozmiar.py` | wyrażenie `clamp()` dla rozmiaru lub odstępu płynnego między szerokościami |
| `assets/podstawy.css` | warstwa bazowa: kursory, fokus, `text-wrap`, ograniczenie ruchu, cyfry tabelaryczne |
| `assets/tokeny-startowe.css` | punkt wyjścia: skala marki w OKLCH, neutralne, role jasne i ciemne, skala pisma, ruch |
| `assets/karta-stylow.html` | strona kontrolna tokenów: typografia, kolory, przyciski i pola w stanach |
| `assets/warianty-probne/dobry.html` | wariant sekcji o poprawnym kontraście, do prób skryptu porównującego |
| `assets/warianty-probne/slaby.html` | wariant sekcji ze słabym kontrastem i brakiem fokusu, do prób skryptu porównującego |
| `assets/wzorce/stolarnia/index.html` | wzorzec strony usługowej: papier, szeryf, rysunek z wymiarami, lista oferty jak kosztorys |
| `assets/wzorce/stolarnia/wejscie.css` | tokeny wzorca stolarni: kolory po roli, skala pisma z `--text-*--line-height`, `--spacing-sekcja` |
| `assets/wzorce/panel/index.html` | wzorzec panelu: menu, wskaźniki, tabela, plakietki statusu, stany pusty, ładowanie i błąd |
| `assets/wzorce/panel/wejscie.css` | tokeny ról w `:root` i `.dark` z `@theme inline` (tryb ciemny bez `dark:` na klasach) |
| `assets/wzorce/formularz/index.html` | wzorzec formularza: karty wyboru, godziny, błędy pól, podsumowanie rezerwacji |
| `assets/wzorce/formularz/wejscie.css` | tokeny formularza: pola, obrys fokusu i błędu, kroje ludzkie |
| `assets/wzorce/cennik/index.html` | wzorzec cennika: przełącznik okresu w CSS, plan polecany, tabela porównawcza, FAQ |
| `assets/wzorce/cennik/wejscie.css` | tokeny cennika: ceny 64 px, granat i żółty znacznik |
| `assets/wzorce/produkt/index.html` | wzorzec strony produktu: godzina 256 px, winieta dziennika, ciemna sekcja z cyframi-widmami |
| `assets/wzorce/produkt/wejscie.css` | tokeny strony produktu: ekstremalna skala, cień winiety, beton i znacznik |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `SKILL.md`
