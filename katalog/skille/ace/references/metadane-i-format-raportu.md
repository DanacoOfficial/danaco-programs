# Metadane dostępności EPUB i format raportu EARL — pogłębienie

Uzupełnienie do `ace/SKILL.md`. Treść oparta na rzeczywistym `report.json` wygenerowanym w
przepisach 2 i 4 głównego skilla (plik testowy `test.epub` z celowo niekompletnymi metadanymi).

## Pole `a11y-metadata` — najszybsza ścieżka do listy braków

Poza pełną listą `assertions` (przepis 4 głównego skilla), `report.json` zawiera też zwięzłe,
**gotowe podsumowanie** pod kluczem `a11y-metadata`, potwierdzone bezpośrednim odczytem:

```json
{
  "missing": [
    "schema:accessibilitySummary",
    "a11y:certifiedBy",
    "a11y:certifierCredential",
    "a11y:certifierReport",
    "dcterms:conformsTo"
  ],
  "empty": [],
  "present": [
    "schema:accessMode",
    "schema:accessibilityFeature",
    "schema:accessibilityHazard",
    "schema:accessModeSufficient"
  ]
}
```

To pole odpowiada na pytanie „czego brakuje w metadanych" **bez** przechodzenia po zagnieżdżonej
liście `assertions` — najkrótsza droga do listy braków w skrypcie automatyzującym:

```python
import json
d = json.load(open('report.json'))
brakujace = d.get('a11y-metadata', {}).get('missing', [])
if brakujace:
    print('Brakujace metadane dostepnosci:', ', '.join(brakujace))
```

Zwróć uwagę na trzy grupy:
- **`present`** — potwierdzone obecne i niepuste (na testowym pliku: cztery pola `schema:accessMode`,
  `accessibilityFeature`, `accessibilityHazard`, `accessModeSufficient` — dokładnie te, które
  `pandoc` wpisał automatycznie przy generowaniu EPUB-a z Markdown).
- **`missing`** — całkowicie nieobecne w `content.opf`. `schema:accessibilitySummary` (naprawione w
  przepisie 5 głównego skilla) to jedyne pole z tej listy, które Ace **traktuje jako naruszenie**
  (`fail`, waga `moderate`). Pozostałe cztery (`a11y:certifiedBy`, `a11y:certifierCredential`,
  `a11y:certifierReport`, `dcterms:conformsTo`) dotyczą **formalnej certyfikacji zgodności** —
  potwierdzone testem: ich brak **nie** generuje osobnego wpisu `fail` w `assertions` na tym pliku
  testowym — to pola opcjonalne, istotne głównie przy oficjalnym oznaczeniu publikacji jako w pełni
  certyfikowanej zgodnej z EPUB Accessibility 1.1, nie przy zwykłej kontroli wewnętrznej.
- **`empty`** — obecne w pliku, ale bez wartości (pusty łańcuch/lista); na pliku testowym brak takich
  przypadków, ale w praktyce to częsty błąd przy automatycznym generowaniu metadanych przez
  narzędzia inne niż `pandoc` (pole wstawione przez szablon, nigdy nie wypełnione realną treścią).

## Znaczenie kluczowych pól `schema:*` (potwierdzone rzeczywistymi wartościami)

| Pole | Wartość na pliku testowym | Znaczenie |
|---|---|---|
| `schema:accessMode` | `textual` | jakim zmysłem/kanałem odbierana jest treść (tu: wyłącznie tekst — brak np. `visual` dla obrazów bez opisu, bo jedyny obraz ma `alt`) |
| `schema:accessModeSufficient` | `textual` | które combo trybów **samo wystarcza** do pełnego odbioru treści |
| `schema:accessibilityFeature` | `alternativeText`, `readingOrder`, `structuralNavigation`, `tableOfContents` | konkretne funkcje ułatwień dostępu **obecne** w tej publikacji — wpisywane automatycznie przez `pandoc` na podstawie wykrytej struktury (nagłówki → spis treści, obraz z `alt` → `alternativeText`) |
| `schema:accessibilityHazard` | `none` | zagrożenia dla osób wrażliwych (np. `flashing` przy migających elementach) — `none` deklaruje brak jakichkolwiek |
| `schema:accessibilitySummary` | **brak** (naprawione w przepisie 5) | opis słowny w języku naturalnym, czytelny dla człowieka, podsumowujący stan dostępności — jedyne pole z tej grupy niewypełniane automatycznie przez `pandoc`, wymaga ręcznego uzupełnienia przez autora/redaktora |

**Wniosek praktyczny potwierdzony testem:** `pandoc` przy konwersji Markdown→EPUB wypełnia
automatycznie **cztery z pięciu** kluczowych pól `schema:accessibility*` na podstawie wykrytej
struktury dokumentu, ale **nigdy** `accessibilitySummary` (wymaga języka naturalnego, opisowego —
nie da się go wywnioskować algorytmicznie z samej struktury) — to pole zawsze wymaga ręcznej
interwencji redakcyjnej, niezależnie od narzędzia generującego EPUB.

## Poziomy `earl:impact` w assertions

Format EARL (W3C Evaluation and Report Language) opisuje wagę każdego naruszenia polem
`earl:impact`. Na pliku testowym potwierdzone wystąpienie poziomu `moderate` (naruszenie
`metadata-accessibilitysummary`). Skala pełna (zgodna ze standardem aXe-core, na którym Ace się
opiera, choć nie wszystkie poziomy wystąpiły na tym konkretnym, minimalnym pliku testowym):

- `minor` — drobne odstępstwo, zwykle kosmetyczne.
- `moderate` — realny problem użytkowy, ale nieblokujący całkowicie (potwierdzony przypadek: brak
  opisowego podsumowania dostępności).
- `serious` — istotna bariera dla części użytkowników (np. niewystarczający kontrast, zła kolejność
  nagłówków).
- `critical` — całkowicie blokuje dostęp dla grupy użytkowników (np. brak `alt` na obrazie
  niosącym istotną informację, brak struktury nawigacyjnej w ogóle).

Przy filtrowaniu `report.json` w praktyce warto grupować po `earl:impact`, nie tylko liczyć
wszystkie naruszenia jednakowo — `critical`/`serious` zwykle blokują wydanie, `minor` bywa
akceptowane świadomie z odnotowaniem w `accessibilitySummary`.

## Pełna struktura jednego wpisu `assertions` (adnotowana)

```json
{
  "@type": "earl:assertion",
  "earl:result": { "earl:outcome": "fail" },
  "assertions": [
    {
      "@type": "earl:assertion",
      "earl:result": {
        "earl:outcome": "fail",
        "dct:description": "Publications should declare the 'schema:accessibilitySummary' metadata"
      },
      "earl:assertedBy": "Ace",
      "earl:mode": "automatic",
      "earl:test": {
        "earl:impact": "moderate",
        "dct:title": "metadata-accessibilitysummary",
        "dct:description": "Ensures a 'schema:accessibilitySummary' metadata is present",
        "help": { "url": "..." }
      }
    }
  ],
  "earl:testSubject": { "url": "/EPUB/nav.xhtml" }
}
```

Klucz `dct:title` (`metadata-accessibilitysummary` powyżej) to **stabilny identyfikator reguły** —
ten sam identyfikator, po jakim warto filtrować/grupować naruszenia w dashboardzie zbiorczym po
wielu tytułach (przepis 11 głównego skilla), zamiast polegać na opisowym, potencjalnie zmiennym
między wersjami `dct:description`.

## Kategorie kontroli wykonywanych przez Ace (poza polem metadanych)

Ace łączy trzy niezależne źródła diagnostyki w jednym przebiegu (potwierdzone strukturą realnego
`report.json` i logiem `-V` z przepisu 7 głównego skilla):

1. **Kontrola pakietu** (`Checking package...`) — metadane `content.opf`, deklaracje języka,
   poprawność manifestu wobec zawartości archiwum.
2. **Kontrola dokumentów** (`Checking documents...`) — każdy plik XHTML osobno przez silnik aXe:
   nagłówki, `alt` obrazów, kontrast, struktura list/tabel, ARIA.
3. **Analiza struktury nawigacyjnej** — `nav.xhtml`/spis treści jako osobny obiekt `outlines` w
   `report.json` (klucze `toc`, `headings`, `html`) — potwierdzone obecne niezależnie od wyniku
   `pass`/`fail` samego `nav.xhtml` jako dokumentu XHTML.

## Krótka checklista remediacji EPUB przed publikacją

Wyprowadzona z potwierdzonych testem zachowań Ace, nie z ogólnej teorii WCAG:

1. Uruchom `ace plik.epub -o raport -f -E` — kod wyjścia `2` oznacza konieczność dalszej pracy
   (przepis 9).
2. Odczytaj `a11y-metadata.missing` (ten dokument, wyżej) — najszybszy sposób na listę brakujących
   pól metadanych bez przeglądania HTML.
3. Dla każdego `fail` w `assertions` z `earl:impact` `serious`/`critical` — napraw przed wydaniem;
   `minor`/`moderate` — świadoma decyzja redakcyjna, odnotuj w `accessibilitySummary`.
4. Sprawdź osobno komunikaty `warn:` w logu (zasoby brakujące fizycznie, przepis 2 głównego
   skilla) — **nie** pojawiają się jako `fail` w `assertions`, łatwo je przeoczyć patrząc tylko na
   `report.json`.
5. Po naprawie — ponowny przebieg z `-E` musi zwrócić `0`, nie tylko „mniej" naruszeń niż poprzednio.
