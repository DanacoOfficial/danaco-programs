# tlumaczenia-i-i18n — katalog konwerterów translate-toolkit i format plików PO

## Pełna lista konwerterów potwierdzona bezpośrednio (`translate-toolkit` bez argumentów)

Fragment rzeczywistej listy z testu na ns341156 (dziesiątki pozycji, wzorzec `FORMAT2po`/`po2FORMAT`):
```
csv2po      csv2rdf     csv2tbx     dtd2po      flatxml2po  html2po
ical2po     idml2po     ini2po      json2po     junitmsgfmt md2po
moz2po      odf2po      odf2xliff   php2po      po2asciidoc po2csv
po2dtd      po2flatxml  po2html     po2ical     po2idml     po2ini
po2json     po2md       po2mdx      po2moz      po2mozlang  po2odf
```
Wzorzec nazewnictwa jest w pełni przewidywalny: `ŹRÓDŁO2po` konwertuje DO formatu PO (do wygodnego
tłumaczenia w standardowym narzędziu), `po2CEL` konwertuje Z PO z powrotem do formatu docelowego po
zakończeniu tłumaczenia. Dla formatu nieobecnego na tej liście warto sprawdzić `translate-toolkit`
bez argumentów na żywej instalacji — lista jest znacznie dłuższa niż powyższy fragment (obejmuje też
m.in. formaty specyficzne dla Mozilli, OpenOffice/LibreOffice, napisów).

## Typowy cykl pracy: dokumentacja/aplikacja w obcym formacie → tłumaczenie w PO → z powrotem

```bash
# 1. Konwersja zrodla (np. plik JSON aplikacji) do PO dla tlumacza
translate-toolkit json2po -i zrodlo.json -o do-tlumaczenia.po -t szablon.json

# 2. Tlumacz pracuje w do-tlumaczenia.po dowolnym edytorem PO (Poedit, Lokalize, albo tekstowo)

# 3. Kontrola jakosci PRZED zwrotem do formatu docelowego
translate-toolkit pofilter -i do-tlumaczenia.po -o sprawdzony.po

# 4. Konwersja z powrotem do formatu docelowego aplikacji
translate-toolkit po2json -i sprawdzony.po -o wynik.json -t szablon.json
```
**Ważna, potwierdzona w tej sesji pułapka:** krok 4 (`po2json`) w prostej formie (bez `-t`/
`--template`) zwrócił błąd `don't know what to do with input format .po, no template file` — wiele
konwerterów `po2FORMAT` wymaga PLIKU SZABLONU (oryginalnej struktury formatu docelowego), bo sam PO
niesie tylko pary klucz-tłumaczenie, nie pełną strukturę formatu wyjściowego (np. zagnieżdżenie
obiektów JSON, kolejność pól). Zawsze sprawdź `translate-toolkit po2FORMAT --help` pod kątem
wymaganego szablonu przed założeniem prostej konwersji 1:1.

## Struktura pliku PO — pola warte znajomości

```po
msgid ""
msgstr ""
"Content-Type: text/plain; charset=UTF-8\n"
"X-Generator: Translate Toolkit 3.20.0\n"

#: src/app.js:12
#. Komentarz dla tlumacza od dewelopera
msgid "Witaj swiecie"
msgstr "Witaj swiecie po polsku"

#, fuzzy
msgid "Zapisz zmiany"
msgstr "Zapisz"
```
- `msgid` — oryginalny tekst źródłowy (klucz, zwykle w języku angielskim).
- `msgstr` — tłumaczenie; PUSTE `msgstr ""` oznacza brak tłumaczenia (wykrywane przez `pofilter`,
  przepis 4.6 głównego pliku).
- `#:` — komentarz referencyjny (plik:linia źródła, gdzie tekst występuje) — generowany
  automatycznie przez narzędzia ekstrakcji, nie edytuj ręcznie.
- `#.` — komentarz DLA TŁUMACZA od dewelopera (kontekst, ograniczenia długości).
- `#, fuzzy` — flaga oznaczająca tłumaczenie NIEPEWNE (np. automatycznie dopasowane do podobnego,
  starszego klucza po zmianie tekstu źródłowego) — wymaga ręcznej weryfikacji przez tłumacza przed
  uznaniem za gotowe; `pocount` (przepis 4.5 głównego pliku) liczy takie wpisy osobno od w pełni
  przetłumaczonych.

## Pełny katalog testów `pofilter`

`pofilter` uruchamia domyślnie CAŁY zestaw sprawdzeń lingwistycznych naraz (potwierdzone: wykrył
`untranslated` w tej sesji) — pełny katalog obejmuje też m.in.: `doublespacing` (podwójne spacje),
`endpunc`/`startpunc` (niespójna interpunkcja na końcu/początku między źródłem a tłumaczeniem),
`variables` (zmienne w stylu `%s`/`{nazwa}` obecne w źródle, ale brakujące w tłumaczeniu — częsty,
poważny błąd powodujący awarię aplikacji przy podstawianiu wartości), `long`/`short` (tłumaczenie
znacząco dłuższe/krótsze niż źródło — możliwy sygnał błędu), `sentencecount` (różna liczba zdań).
Pojedyncze testy można ograniczyć flagą `-t nazwa_testu`, gdy interesuje tylko wąski aspekt (np. tylko
`variables` — najbardziej krytyczny dla poprawności technicznej, nie tylko stylistycznej).

## `pomerge` i `posplit` — praca zespołowa nad tłumaczeniami

```bash
translate-toolkit posplit -i duzy.po -o czesci/ -n 5    # podziel na 5 czesci dla 5 tlumaczy
# ... kazdy tlumacz pracuje nad swoja czescia ...
translate-toolkit pomerge -t oryginal.po -i czesc1.po czesc2.po czesc3.po -o scalony.po
```
Wzorzec (nie testowany bezpośrednio w tej sesji, ale zgodny z potwierdzonym wzorcem nazewnictwa
narzędzi translate-toolkit) do równoległej pracy wielu tłumaczy nad tym samym, dużym plikiem `.po`
bez konfliktów — podziel, rozdaj, scal z powrotem.

## Kiedy `i18next-cli` a kiedy `translate-toolkit` dla tego samego projektu JS

Jeśli projekt JS/React używa i18next Z plikami JSON jako formatem zasobów (typowa, domyślna
konfiguracja) — `i18next-cli` jest właściwym, natywnym narzędziem (rozumie strukturę zagnieżdżonych
kluczy i pluralizacji specyficzną dla i18next, przepis 4.2 głównego pliku). `translate-toolkit`
wchodzi do gry, gdy trzeba: wymienić się tłumaczeniami z tłumaczem pracującym w klasycznym
narzędziu PO (konwersja `json2po`/`po2json` jako pomost), albo gdy ten sam tekst istnieje RÓWNOLEGLE
w innym formacie (dokumentacja, e-maile) zarządzanym przez inny zespół pracujący w gettext.

## Pełna struktura pliku konfiguracyjnego i18next-cli (opcje poza minimalnym przykładem)

```typescript
// i18next.config.ts
export default {
  locales: ["en", "pl", "de"],
  extract: {
    input: ["src/**/*.{js,jsx,ts,tsx}"],
    output: "public/locales/{{language}}/{{namespace}}.json",
    defaultNamespace: "translation",
    keySeparator: ".",
    nsSeparator: ":",
    defaultValue: (locale, namespace, key) => key,
    functions: ["t", "i18next.t"],
    sort: true,
  },
  types: {
    input: ["public/locales/en/*.json"],
    output: "src/types/i18next.d.ts",
  }
};
```
`keySeparator`/`nsSeparator` dostosowują parsowanie kluczy zagnieżdżonych (`powitanie.tytul` z
domyślnym separatorem `.`) do konwencji konkretnego projektu, jeśli różni się od domyślnej.
`functions` rozszerza rozpoznawane WYWOŁANIA poza samo `t()` — przydatne, gdy projekt opakowuje
`t()` we własną funkcję pomocniczą (`trans()`, `translate()`) i `extract` ma ją też rozpoznawać.
`sort: true` porządkuje klucze alfabetycznie w plikach wynikowych — czytelniejsze diffy w
repozytorium git przy przeglądzie zmian tłumaczeń.

## Wzorzec: bramka CI łącząca `extract` i `status`

```bash
#!/bin/bash
set -e
i18next-cli extract
git diff --exit-code locales/ || {
  echo "BŁĄD: kod źródłowy zawiera klucze nieobecne w plikach zasobów (extract je dopisał)."
  echo "Uruchom 'i18next-cli extract' lokalnie i zacommituj wynik."
  exit 1
}
i18next-cli status
```
Pierwsza część (`extract` + `git diff --exit-code`) wykrywa sytuację, gdy deweloper dodał nowe
wywołanie `t('nowyKlucz')` w kodzie, ale ZAPOMNIAŁ uruchomić `extract` i zacommitować zaktualizowane
pliki zasobów — bez tej bramki plik zasobów pozostałby cicho niekompletny aż do zgłoszenia przez
użytkownika końcowego brakującego tłumaczenia w produkcji. Druga część (`status`) to już znana
bramka kompletności tłumaczeń (SKILL.md przepis 4.3).

## Migracja z legacy `i18next-parser` do `i18next-cli`

```bash
i18next-cli migrate-config i18next-parser.config.js
```
Dla projektów klienta z istniejącą, starszą konfiguracją narzędzia-poprzednika (`i18next-parser`,
osobny, wcześniejszy pakiet CLI) — `migrate-config` automatycznie tłumaczy stary format
konfiguracji na nowy, zunifikowany format `i18next-cli` (potwierdzone jako dedykowana podkomenda w
`--help`, SKILL.md sekcja 3; sama migracja nie była osobno wykonana w tej sesji, ale jej istnienie i
przeznaczenie są jednoznacznie udokumentowane w opisie podkomendy). To właściwy pierwszy krok przy
przejęciu projektu klienta z widoczną, starszą konfiguracją `i18next-parser.config.js` zamiast
ręcznego przepisywania jej od zera wg wzorca z sekcji wyżej.

## Wykrywanie tekstu "na sztywno" zamiast wywołań t() (`i18next-cli lint`)

```bash
i18next-cli lint
```
Skanuje kod pod kątem literałów tekstowych (stringów w JSX/atrybutach) niewywołanych przez `t()` —
typowy problem przy rozwoju projektu, gdzie deweloper dodaje nowy komponent UI z tekstem "na
szybko" wpisanym bezpośrednio, zapominając o internacjonalizacji. Nie testowane bezpośrednio w tej
sesji (wymaga większego przykładu kodu z mieszanką tekstu zinternacjonalizowanego i nie), ale
udokumentowane w `--help` jako pełnoprawna podkomenda — wartościowy krok audytu przed uznaniem
projektu za "w pełni gotowy do wielojęzyczności".
