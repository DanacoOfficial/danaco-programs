---
name: wzorce-przegladaj
description: "Przegląd galerii wzorców wizualnych: arkusze miniatur pięknych, współczesnych wykonań (strony i sekcje, interfejsy aplikacji, logotypy, wizytówki, plakaty, opakowania, wzory_podglad, ilustracje) z opisem, co w każdym jest dobre; wyszukiwanie po kategorii, tagu, branży i kolorze, tryb losowy i „podobne do”. Używaj ZAWSZE przed pierwszym projektem wizualnym w sesji: logo, strona, ekran aplikacji, baner, plakat, wizytówka, prezentacja, ilustracja, ikona; także gdy zadanie nie wspomina o wzorcach, a hook obowiązku przeglądu blokuje zapis pliku. Bez przeglądu agent powtarza przeciętne schematy, z przeglądem odnosi kierunek do poziomu najlepszych prac."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1263
  program: wzorce-przegladaj
  dziedzina: grafika
  plik: SKILL.md
---

# wzorce-przegladaj — przegląd wzorców przed projektem

Galeria `/danaco-nexus/danaco-programs/zasoby/wzorce/` to zbiór wykonań na współczesnym poziomie światowym,
zebranych jako materiał do nauki. Program `wzorce-przegladaj` składa z nich arkusze miniatur (PNG), które
oglądasz narzędziem Read. Cel jest jeden: zanim zaprojektujesz cokolwiek, zobaczyć, jak wygląda dobrze
wykonana praca z tej dziedziny, i odnieść do niej swój kierunek. Wzorca nie kopiujesz — uczysz się z niego
proporcji, rytmu, doboru koloru i typografii, a własną koncepcję budujesz z zadania klienta
(metoda koncepcji: skill `myslenie-koncepcyjne`).

## Kiedy

Przed pierwszym plikiem wizualnym w sesji (strona, styl, komponent, SVG, grafika, druk). Hook obowiązku
przeglądu odrzuca zapis takiego pliku i uruchomienie programu graficznego, dopóki nie obejrzysz w sesji
3 arkuszy (co najmniej 48 różnych wzorców) z grupy właściwej dla pracy. Nie dotyczy plików w `tests/`,
`node_modules`, `*.test.*`, `*.spec.*`, poprawki istniejącego pliku do 3 zmienionych wierszy ani pracy
niewizualnej.

| Grupa | Kategorie | Typowa praca |
|---|---|---|
| `web` | `strony-cale`, `strony-sekcje`, `interfejsy-aplikacji`, `komponenty`, `emaile` | HTML, CSS, TSX, Vue, Svelte, Astro |
| `znak` | `logotypy`, `ikony-aplikacji`, `ksiegi-znaku` | logo, sygnet, ikona aplikacji, SVG |
| `druk` | `wizytowki`, `papier-firmowy`, `druki`, `plakaty`, `banery-social`, `opakowania`, `wzory_podglad` | Scribus, Typst, Inkscape, grafiki do mediów |
| `obraz` | `ilustracje`, `obrazy` | ilustracja, grafika generowana, SVG |

## Przepływ

1. `wzorce-przegladaj kategorie` — co galeria ma i ile.
2. `wzorce-przegladaj arkusz -k <kategoria|grupa> [-b branża] [-t tag] [--kolor #hex]` — domyślnie 3 arkusze po
   24 wzorce (6×4), najlepsze najpierw, przeplatane ze źródeł. Zawęź do branży i nastroju zadania, ale
   pierwszy arkusz weź szeroko.
3. Obejrzyj każdy arkusz narzędziem Read. Hook liczy tylko arkusze z `$TMPDIR/wzorce-arkusze/`.
4. `wzorce-przegladaj losowo -k <grupa>` — przekrój poza oczywistością; `wzorce-przegladaj podobne ID` —
   rodzina wzorca, który trafił w Twój kierunek; `wzorce-przegladaj pokaz ID` — metadane i podgląd 1600 px.
5. Zapisz w odpowiedzi: 3 cechy wspólne najlepszych wzorców i 3 banały, których unikniesz. Sposób czytania:
   `references/czytanie-wzorca.md`.
6. Dopiero teraz koncepcja i wykonanie. Lista przejrzanych wzorców jest w
   `$DANACO_SESSION/robocze/wzorce-przejrzane.tsv` (`wzorce-przegladaj przejrzane`).

## Przepisy

Sprawdzenie galerii i zawartości arkusza:

```bash przepis
wzorce-przegladaj kategorie | grep -c logotypy
wzorce-przegladaj arkusz -k logotypy --arkuszy 1 --kolumny 4 --wiersze 3 --powtorz > wynik.txt
grep -c 'wzorce-arkusze/logotypy' wynik.txt
test -s "$(grep -o '/[^ ]*logotypy-[0-9-]*\.png' wynik.txt | head -1)" && echo arkusz-istnieje
# oczekiwane: 1
# oczekiwane: arkusz-istnieje
```

Opis arkusza zawiera kategorie i identyfikatory, według których hook zalicza przegląd:

```bash przepis
wzorce-przegladaj arkusz -k logotypy --arkuszy 1 --kolumny 3 --wiersze 2 --powtorz > wynik.txt
J=$(grep -o '/[^ ]*logotypy-[0-9-]*\.png' wynik.txt | head -1 | sed 's/\.png$/.json/')
python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(len(d['ids']), sorted(d['kategorie']))" "$J"
# oczekiwane: 6 ['logotypy']
```

Wyszukiwanie po kolorze i szczegóły wzorca:

```bash przepis
wzorce-przegladaj arkusz -k logotypy --kolor '#2563eb' --arkuszy 1 --kolumny 3 --wiersze 2 --powtorz > niebieskie.txt
ID=$(wzorce-przegladaj arkusz -k logotypy --losowo --seed 1 --arkuszy 1 --kolumny 2 --wiersze 1 --powtorz >/dev/null; python3 -c "import json,glob,os; p=sorted(glob.glob(os.environ['TMPDIR']+'/wzorce-arkusze/logotypy-*.json'))[-1]; print(json.load(open(p))['ids'][0])")
wzorce-przegladaj pokaz "$ID" | grep -c '"wzory_poprawne"'
# oczekiwane: 1
```

## Pułapki

- Arkusz bez obejrzenia nie liczy się: samo uruchomienie programu nie odblokowuje zapisu, trzeba Read na PNG.
- Drugi przegląd tej samej kategorii w sesji pomija wzorce już widziane; `--powtorz` przywraca je.
- Wąski filtr (branża + tag + kolor) daje kilka wzorców, a hook wymaga ich 48: zacznij od kategorii, zawężaj
  w kolejnych arkuszach.
- Miniatury ze stron to górna część strony w proporcji 4:3; całość układu oceń na podglądzie z `pokaz`.
- Wzorce zbierano z galerii i stron uznanych marek jako materiał do nauki: nie odtwarzasz ich układu ani
  znaku w wyniku dla klienta.

## Pliki paczki

- `references/czytanie-wzorca.md` — sięgnij po obejrzeniu arkuszy, gdy formułujesz 3 cechy i 3 banały.
- `references/kategorie-i-wyszukiwanie.md` — sięgnij, gdy nie wiesz, której kategorii, tagu albo filtra użyć.
- `references/selekcja-i-dodawanie.md` — sięgnij, gdy dodajesz wzorce do galerii albo oceniasz, czy wzorzec
  zasługuje na miejsce.
- `scripts/przeglad-grupy.sh` — jedno wywołanie: wymagany przegląd grupy (3 arkusze) z listą plików do obejrzenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wzorce-przegladaj` · danaco-id-1263 · plik `SKILL.md`
