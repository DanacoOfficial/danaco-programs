---
name: bloki-ui
description: "Start strony i interfejsu od profesjonalnych gotowców zamiast od zera: wyszukuje, pokazuje na arkuszach miniatur i kopiuje bloki (hero, cennik, FAQ, stopka, logowanie, panel) z 12,8 tys. pozycji w 45 aktualnych bibliotekach (HTML z Tailwind 4, React z shadcn, Vue, Svelte, Astro), a paczka uczy doboru bloku do koncepcji marki, przerabiania gotowca na tokeny marki, pętli wzroku ze zrzutami w trzech szerokościach i progów jakości. Używaj zawsze, gdy zadanie dotyczy sekcji strony, cennika, hero, stopki, szablonu albo komponentu z gotowego kodu, także gdy użytkownik nie wymienia bloki-ui."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1063
  program: bloki-ui
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "indeks 2026-10-10"
---

# bloki-ui — gotowce zamiast pustej kartki

`bloki-ui` przeszukuje indeks `zasoby/web/bloki-ui/indeks.tsv` (12 814 bloków i komponentów w 45 bibliotekach, w tym 15 bloków HTML
Danaco; miniatury jasne i ciemne ma każdy blok z własnym wyglądem (bez miniatury jest tylko 29 opakowań bez własnego wyglądu), liczby podaje `bloki-ui biblioteki`) i kopiuje wybrany plik do projektu. Ta paczka uczy więcej niż obsługi: **jak z gotowca zrobić
stronę z ideą**. Model zwykle kopiuje pierwszy wynik, zostawia angielski tekst i cudze kolory, a efekt ogłasza gotowym. Gotowiec jest
półproduktem: daje rytm odstępów, proporcje i stany; koncepcję, treść, tokeny marki i pomiar dokładasz Ty.

## Jak myśleć o zadaniu

1. **Koncepcja przed blokiem.** Rdzeń marki, trzy kierunki, wybór, pole „Dowód” (`references/dobor-blokow.md`). Blok pasuje, gdy
   jego układ niesie przekaz z karty, a nie dlatego, że jest ładny.
2. **Obejrzyj, zanim skopiujesz.** `bloki-ui arkusz hero --limit 12` składa miniatury z różnych bibliotek; Read na arkuszu.
   Wybieraj 3 kandydatów na sekcję i oceniaj rubryką 0–2.
3. **Tokeny przed klasami.** Blok czyta role (`paper`, `ink`, `accent`), nie kolory. Przeróbka na markę to zmiana tokenów, treści
   i jednego motywu przewodniego, nie podmiana barw (`references/adaptacja-na-marke.md`).
4. **Pętla zamiast pierwszego strzału.** 2–3 warianty, zrzuty w 375, 768 i 1280 px, pomiar, oglądanie, poprawa
   (`references/petla-wzroku.md`).
5. **Progi, nie przymiotniki.** Skala ≥ 2,5 × treść, kontrast ≥ 4,5:1 i Lc ≥ 75, akcent < 5% powierzchni, 3 promienie na stronie,
   cele dotyku ≥ 44 px (`references/kryteria-jakosci.md`).
6. **Ślad źródła.** Przy oddaniu wypisz id bloków, z których powstała każda sekcja.

## Kiedy bloki-ui, a kiedy inny program

| Zadanie | Program |
|---|---|
| pojedyncza sekcja albo komponent z gotowego kodu | **bloki-ui** |
| arkusz CSS z klas Tailwind i szkoła wyglądu | `tailwindcss` |
| komponenty React z rejestru, projekt z shadcn | `shadcn` (motywy: `motyw-shadcn`) |
| całe sekcje i motywy Danaco Web Kit, szablony stron | `danaco-web-katalog` |
| szablony wiadomości e-mail | `email-szablon` |
| przegląd poziomu wykonania przed pracą wizualną | `wzorce-przegladaj` |

## Przepływ w skrócie

| # | Krok | Plik |
|---|---|---|
| 1 | karta koncepcji, archetyp sekcji, macierz doboru | `references/dobor-blokow.md` |
| 2 | plan sekcji, kandydaci z arkuszy, wybór formatu | `references/przeplyw-pracy.md` |
| 3 | biblioteki, framework, zależności, usunięte i ich powody | `references/katalog-bibliotek.md` |
| 4 | tokeny, treść po polsku, motyw przewodni, React do HTML | `references/adaptacja-na-marke.md` |
| 5 | zrzuty, pomiar, osiem pytań, kryterium zatrzymania | `references/petla-wzroku.md` |
| 6 | progi i lista kontrolna przed oddaniem | `references/kryteria-jakosci.md` |

Przed wyborem bloku obejrzyj drzewo kategorii (`bloki-ui drzewo [kategoria]`), potem zawęź szukanie do kategorii i podkategorii (`--kategoria`, `--podkategoria`, np. framework) i dopiero wtedy oglądaj arkusz miniatur.

## Polecenia

| Polecenie | Działanie |
|---|---|
| `szukaj <kategoria\|fraza> [opcje]` | lista: id, framework, rodzaj, nazwa, ścieżka; kod 1 przy braku wyników |
| `arkusz <kategoria\|fraza> [opcje]` | arkusz miniatur PNG z numerami i legendą id (`--motyw ciemny`: miniatury ciemne); obejrzyj narzędziem Read |
| `miniatura <id> [--motyw jasny\|ciemny\|oba]` | ścieżka miniatury bloku w motywie; kod 1 z powodem na stderr, gdy bloku w tym motywie nie ma (`brak: blok bez ciemnego motywu`, `blad: …`) |
| `pokaz <id>` | kod bloku z nagłówkiem |
| `kopiuj <id> <katalog>` | plik bloku do projektu (nazwa z id) |
| `kategorie [--framework F]`, `biblioteki` | liczby; w `biblioteki` ostatnia kolumna to liczba miniatur |
| `indeksuj` | przebudowa indeksu po dodaniu biblioteki (zapis w katalogu programów: administrator) |

Opcje `szukaj` i `arkusz`: `--framework html\|react\|vue\|svelte\|astro`, `--biblioteka NAZWA`, `--ciemny`, `--z-miniatura`,
`--miniatury` (dopisuje ścieżkę miniatury), `--limit N`, `--kolumny N`, `--losowo`, `--sciezki`, `--wycofane`, `--motyw jasny|ciemny` (tylko `arkusz`).
Arkusze po kategorii w obu motywach obok siebie: `danaco-zasoby arkusz bloki <kategoria>` (plik `.webp` i `.json` w `zasoby/kategorie/arkusze/bloki/`).
Kategorie po polsku albo angielsku (`cennik` i `pricing` to jedno). Przestarzałe biblioteki usunięto z kolekcji 10.10.2026
(`references/katalog-bibliotek.md`).

## Przepisy

Arkusz miniatur dla cenników HTML: plik PNG istnieje, a w legendzie jest pięć bloków:

```bash przepis
bloki-ui arkusz cennik --framework html --limit 5 > arkusz.txt 2> komunikat.txt
test -s "$(head -n 1 arkusz.txt)" && echo "arkusz-istnieje"
grep -c '^[0-9]' arkusz.txt
bloki-ui miniatura bloki-html-tailwind-4/pricing/pricing-progi > miniatura.txt
grep -c 'pricing-progi.webp' miniatura.txt
# oczekiwane: arkusz-istnieje
# oczekiwane: 5
# oczekiwane: 1
```

Blok z miniaturą, kopia do projektu, arkusz stylów z tokenów i pomiar w trzech szerokościach (0 błędów):

```bash przepis
# limit: 240
# opcja-spoza-pomocy: --tokeny — scripts/podglad-bloku.sh
# opcja-spoza-pomocy: --katalog — scripts/podglad-bloku.sh
bloki-ui kopiuj bloki-html-tailwind-4/pricing/pricing-lista-pakietow sekcje > kopia.txt 2>&1
bash "$SKILL_DIR/scripts/podglad-bloku.sh" sekcje/bloki-html-tailwind-4-pricing-pricing-lista-pakietow.html --katalog wynik > pomiar.txt
tail -n 1 pomiar.txt
ls wynik | grep -c 'png$'
# oczekiwane: Razem błędów: 0
# oczekiwane: 3
```

Kontrola gotowca wskazuje tekst zastępczy, `lang="en"`, składnię Tailwind 3 i obraz bez `alt` (kod 1 przy błędach):

```bash przepis
A=Lorem; B=ipsum
printf '<html lang="en"><body><h1>%s</h1><div class="bg-gradient-to-r from-indigo-500 to-purple-600">Get started</div><img src="x.png"></body></html>\n' "$(printf '%s %s dolor sit amet' "$A" "$B")" > zly.html
python3 "$SKILL_DIR/scripts/kontrola-gotowca.py" zly.html > kontrola.txt || echo "kod=$?"
grep -o 'img-bez-alt\|lang-en\|tailwind-3\|tekst-zastepczy' kontrola.txt | sort -u
# oczekiwane: img-bez-alt
# oczekiwane: lang-en
# oczekiwane: tailwind-3
# oczekiwane: tekst-zastepczy
# oczekiwane: kod=1
```

Zamiana klas z palety na role marki i lista zależności bloku React:

```bash przepis
printf '<a class="bg-blue-600 hover:bg-blue-700 text-white border border-gray-200 text-red-500" href="#">Kup</a>\n' > a.html
python3 "$SKILL_DIR/scripts/zamien-na-tokeny.py" a.html > b.html 2> raport.txt
cat b.html
grep -c 'zostaje 1 × text-red-500' raport.txt
bloki-ui kopiuj shadcn-ui-blocks/pricing/pricing-01 . > /dev/null 2>&1
python3 "$SKILL_DIR/scripts/zaleznosci-bloku.py" shadcn-ui-blocks-pricing-pricing-01.tsx > zaleznosci.txt
grep -c 'shadcn add button' zaleznosci.txt
# oczekiwane: bg-accent hover:bg-accent-2 text-paper border border-line text-red-500
# oczekiwane: 1
```

Blok HTML w projekcie: tokeny marki, `@source`, budowa arkusza jedną binarką:

```bash przepis
mkdir -p css sekcje
cp "$SKILL_DIR/assets/tokeny.css" css/wejscie.css
bloki-ui kopiuj bloki-html-tailwind-4/hero/hero-typograficzny sekcje > /dev/null 2>&1
printf '@source "../sekcje";\n' >> css/wejscie.css
tailwindcss -i css/wejscie.css -o css/style.css 2> /dev/null
grep -c 'text-display' css/style.css
grep -o -- '--color-accent: oklch' css/style.css | sort -u
# oczekiwane: --color-accent: oklch
```

Szukanie po kategorii: drzewo z liczbami, potem blok z jednej podkategorii:

```bash przepis
bloki-ui drzewo 404 | head -n 1 | cut -f1
bloki-ui szukaj --kategoria 404 --podkategoria React --limit 1 2> /dev/null | cut -f2
# oczekiwane: 404
# oczekiwane: React
```

Podgląd w obu motywach: indeks podaje miniaturę jasną i ciemną; blok bez wariantu ciemnego ma ciemną miniaturę równą jasnej, a skrypt `podglad-motywow.sh`
robi zrzuty własnej sekcji w obu motywach i składa je obok siebie (`references/podglad-motywow.md`):

```bash przepis
# limit: 300
bloki-ui miniatura bloki-html-tailwind-4/footer/footer-wielki-znak --motyw oba > motywy.txt
cut -f1 motywy.txt | paste -sd' '
bloki-ui miniatura bloki-html-tailwind-4/pricing/pricing-trzy-plany --motyw oba > pricing.txt
cmp -s "$(sed -n 1p pricing.txt | cut -f2)" "$(sed -n 2p pricing.txt | cut -f2)" && echo ciemny-rowny-jasnemu
bloki-ui kopiuj bloki-html-tailwind-4/footer/footer-wielki-znak sekcje > /dev/null
bash "$SKILL_DIR/scripts/podglad-motywow.sh" sekcje/bloki-html-tailwind-4-footer-footer-wielki-znak.html --katalog wynik > podglad.txt
grep -c '^ciemny: .*-ciemny.png$' podglad.txt
test -s wynik/bloki-html-tailwind-4-footer-footer-wielki-znak-motywy.png && echo arkusz-motywow
# oczekiwane: jasny ciemny
# oczekiwane: ciemny-rowny-jasnemu
# oczekiwane: 1
# oczekiwane: arkusz-motywow
```

## Najważniejsze progi (pełne w `references/kryteria-jakosci.md`)

| Cecha | Próg |
|---|---|
| skala | największy element ≥ 2,5 × treść; strona marki ≥ 8 × |
| kontrast | WCAG ≥ 4,5:1, APCA \|Lc\| ≥ 75 dla treści |
| akcent | 1–3 elementy na ekran, < 5% powierzchni |
| promienie, cienie | 3 i 2 na całej stronie |
| cena w cenniku | ≥ 48 px, jednostka w drugim wierszu, jeden plan wyróżniony |
| stopka | linki ≥ 40 px, dane prawne w ostatnim wierszu |
| pomiar | 0 błędów w 375, 768 i 1280 px; zrzuty obejrzane |
| treść | po polsku, bez lorem, `lang="pl"`, `&nbsp;` przy kwotach |

## Pułapki

- Biblioteki z pamięci (daisyUI, Flowbite, HyperUI, Meraki UI, Tailblocks, Pines, Mamba UI) są usunięte z kolekcji: wynik pusty, kod 1.
  Zastępstwa: `references/katalog-bibliotek.md`.
- Bloki HTML wymagają arkusza z `tailwindcss` (tokeny + `@source` katalogu z blokiem); skopiowany fragment bez arkusza to surowy tekst.
- Bloki React wymagają komponentów, pakietów i funkcji projektu: `scripts/zaleznosci-bloku.py` policzy je przed wyborem.
- Od 13.10.2026 miniaturę jasną i ciemną ma każdy blok z własnym wyglądem (`bloki-ui biblioteki`, ostatnia kolumna); bloki, których nie dało się
  wyrenderować, usunięto z indeksu, a 29 opakowań bez własnego wyglądu ma w polach `podglad` i `podglad_ciemny` wartość `brak: nie-dotyczy, …`. Podglądy
  mają także bloki Astro, Qwik, Solid, React Native i przykłady Nuxt UI; komponent bez własnej treści pokazuje miniaturę swojego przykładu użycia.
- Miniatura ciemna to nie dowód kontrastu: 35 bloków bez wariantu ciemnego (kolory na sztywno) ma ciemną miniaturę równą jasnej, a pomiar robi `podglad-bloku.sh --ciemny`.
- Skanowanie `tailwindcss` zaczyna się od katalogu roboczego; uruchamiaj je w katalogu projektu, nie wyżej.
- Zapis w katalogu programów (`indeksuj`, nowe biblioteki) wykonuje administrator.

## Weryfikacja wyniku

Zrzuty w 375, 768 i 1280 px obejrzane narzędziem Read; `podglad-bloku.sh` z kodem 0; `kontrola-gotowca.py` bez błędów; osiem pytań
wzrokowych odpowiedzianych; id bloków źródłowych w raporcie; dla całej strony `pa11y` i `lighthouse`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/przeplyw-pracy.md` | na początku zlecenia: kolejność kroków, kontrole, format bloku, domyślne zestawy sekcji |
| `references/dobor-blokow.md` | przed wyborem bloku: karta koncepcji, archetypy hero, cennika i stopki, macierz doboru, rubryka 0–2 |
| `references/katalog-bibliotek.md` | gdy wybierasz bibliotekę, framework albo szukasz zastępstwa usuniętego kitu; jak rozpoznać blok przestarzały |
| `references/adaptacja-na-marke.md` | po wyborze bloku: pięć dźwigni, tokeny, polska treść, obce zasoby, React do HTML |
| `references/petla-wzroku.md` | gdy oceniasz warianty: zrzuty, pomiar, osiem pytań, progi, kryterium zatrzymania |
| `references/kryteria-jakosci.md` | przed oddaniem: progi dla hero, cennika i stopki, lista kontrolna |
| `references/bledy-typowe-agenta.md` | przed wyborem i po pierwszym zrzucie: piętnaście błędów z naprawami |
| `references/anatomia-hero.md` | gdy robisz hero: elementy, skala, pięć archetypów, usterki |
| `references/anatomia-cennika.md` | gdy robisz cennik: elementy, pięć archetypów, przełącznik okresu, zasady ceny |
| `references/anatomia-stopki.md` | gdy robisz stopkę: elementy, dane prawne, pięć archetypów, cele dotyku |
| `references/bloki-html-tailwind-4.md` | gdy projekt jest statyczny: wykaz 15 bloków HTML, użycie, zmiana tokenów, dodawanie własnych |
| `references/przyklad-ceramika.md` | gdy chcesz zobaczyć pełną przeróbkę z liczbami: biuro rachunkowe na pracownię ceramiczną |
| `references/podglad-react.md` | gdy blok React nie ma miniatury albo ma trafić do projektu: zależności, podmiany Next, błędy budowy |
| `references/podglad-motywow.md` | gdy blok ma zagrać w motywie jasnym i ciemnym: pola indeksu, arkusze par, jak powstały miniatury, blok bez ciemnego motywu |
| `references/diagnoza.md` | gdy wyszukiwanie, blok, pomiar albo skrypt zgłasza problem: objaw, przyczyna, naprawa |
| `references/integracje.md` | gdy blok trafia do potoku z tailwindcss, shadcn, motywem, Web Kit, audytem |
| `scripts/podglad-bloku.sh` | budowa arkusza z tokenów, zrzuty w 375, 768, 1280 px i pomiar bloku HTML |
| `scripts/podglad-motywow.sh` | zrzuty bloku HTML w motywie jasnym i ciemnym, arkusz obok siebie i ocena, czy blok ma ciemny motyw |
| `scripts/porownaj-bloki.sh` | porównanie 2–3 wariantów sekcji: tabela błędów i arkusze obok siebie |
| `scripts/pomiar-strony.mjs` | pomiar strony pod adresem: kontrast WCAG i APCA, przepełnienia, cele dotyku, fokus (używa go `podglad-bloku.sh`) |
| `scripts/kontrola-gotowca.py` | kontrola kodu bloku: tekst zastępczy, angielski, Tailwind 3, zasoby zewnętrzne, kolory, dostępność |
| `scripts/zamien-na-tokeny.py` | zamiana klas z palety na role marki według mapy |
| `scripts/zaleznosci-bloku.py` | lista komponentów, pakietów i plików, których potrzebuje blok React, Vue albo Svelte |
| `scripts/kolumny.py` | zrzuty obok siebie w jednym arkuszu (używa go `porownaj-bloki.sh`; także test mrużenia) |
| `assets/tokeny.css` | punkt wyjścia tokenów dla bloków HTML: role, kroje, trzy rozmiary wyświetlne |
| `assets/mapa-tokenow.json` | mapa klas palety Tailwind na role tokenów dla `zamien-na-tokeny.py` |
| `assets/przyklad-ceramika/przed.html` | blok wyjściowy przeróbki z przykładu |
| `assets/przyklad-ceramika/po.html` | blok po przeróbce na markę pracowni ceramicznej |
| `assets/przyklad-ceramika/tokeny-ceramika.css` | tokeny marki z przykładu: kość słoniowa, tlenek kobaltu, terakota |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `SKILL.md`
