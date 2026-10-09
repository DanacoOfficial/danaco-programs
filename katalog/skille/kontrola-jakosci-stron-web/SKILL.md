---
name: kontrola-jakosci-stron-web
description: "Paczka dwóch lekkich narzędzi kontroli jakości strony przed publikacją — apca-kontrast (kontrast tekstu i tła wg nowoczesnego algorytmu APCA, uzupełnienie WCAG 2) i html-validate (walidacja poprawności, dostępności i stylu HTML dla wielu plików naraz, wynik JSON do CI). Sięgaj po ten skill, gdy pada „sprawdź kontrast kolorów tekstu i tła\", „czy ta para kolorów marki jest czytelna\", „zwaliduj HTML przed publikacją\", „sprawdź dostępność strony automatycznie\" — czyli szybkie, statyczne bramki jakości bez renderowania całej strony w przeglądarce (do pełnego audytu wydajności/SEO/a11y żywej strony służy `lhci`)."
license: "apca-kontrast — narzędzie własne Danaco implementujące otwarty algorytm APCA (licencja algorytmu: W3C/Myndex, użycie w projektowaniu bez ograniczeń, formalny status w WCAG 3 wciąż w toku). html-validate — MIT."
---

# Kontrola jakości stron: apca-kontrast, html-validate

## 0. Dlaczego te dwa programy razem

Oba to **szybkie, statyczne bramki jakości** uruchamiane bez pełnego renderowania strony w przeglądarce
(w przeciwieństwie do `lhci`/`shot-scraper`, które faktycznie ładują stronę) — `apca-kontrast` liczy
kontrast **dwóch podanych kolorów** wg nowszego, dokładniejszego algorytmu niż klasyczny WCAG 2,
`html-validate` sprawdza **strukturę HTML** pod kątem poprawności, dostępności i konwencji stylu. Razem:
dwie tanie, szybkie kontrole do wpięcia wcześnie w proces (na etapie doboru palety kolorów i pisania
szablonu HTML), zanim w ogóle powstanie gotowa strona do pełnego audytu.

## 1. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
apca-kontrast --help
html-validate --version
```

`apca-kontrast`: `/danaco-nexus/danaco-programs/bin/apca-kontrast` → `node /danaco-nexus/danaco-programs/web/biblioteki-dodatki/
program/apca.mjs` (ten sam katalog co `dziel-wyrazy`/`anim-klatki` — czysta funkcja matematyczna, bez
przeglądarki, natychmiastowa). `html-validate`: `/danaco-nexus/danaco-programs/bin/html-validate` → pakiet npm
zainstalowany globalnie w `/danaco-nexus/danaco-programs/web/html-validate/program/` (w odróżnieniu od `marp`, opisanego
w skillu `prezentacje-z-markdown`, `html-validate` **nie** wymaga ustawiania `NODE_PATH` przy wywołaniu z
katalogu roboczego agenta — potwierdzone brakiem jakichkolwiek błędów rezolucji modułów we wszystkich
przepisach tej sekcji). Żaden nie łączy się z siecią ani
nie renderuje strony w przeglądarce — oba działają na podanych kolorach/plikach tekstowych bezpośrednio,
stąd brak potrzeby `env -u DISPLAY` (nie dotyczy ich problem współdzielonego ekranu `:99` opisany w innych
skillach tej partii).

**Warunki pracy agenta:** katalog roboczy zadania to jedyne miejsce zapisu; `/danaco-nexus/danaco-programs`, `/usr`,
`/etc` tylko do odczytu — bez znaczenia dla tych dwóch narzędzi; oba działają w pełni lokalnie, bez sieci;
oba narzędzia — pojedyncze milisekundy na wywołanie; limity `run_program` (600 s, 40 plików, 1,5 GB, 6000
znaków ostatniego wyjścia) bez praktycznego znaczenia przy typowej pracy.

## 2. apca-kontrast — kontrast wg APCA

### Do czego i kiedy

Liczy kontrast tekst/tło metodą **APCA** (Accessible Perceptual Contrast Algorithm) — następcą klasycznego
współczynnika WCAG 2.1, dokładniej odzwierciedlającym rzeczywiste postrzeganie kontrastu przez oko
(uwzględnia m.in. że ten sam kontrast liczbowy inaczej „czyta się" dla ciemnego tekstu na jasnym tle niż
odwrotnie — asymetria, której WCAG 2 nie modeluje). Wynik to wartość **Lc** (Lightness Contrast, skala w
przybliżeniu -108 do 106) z gotową klasyfikacją zastosowania (tekst ciągły, nagłówek, placeholder, tekst
niezdatny) zamiast surowej liczby bez kontekstu.

**Kiedy NIE używać:** formalny wymóg zgodności z **WCAG 2.1** konkretnie (nie APCA, który jest częścią
projektowanego WCAG 3, wciąż nie w pełni ustandaryzowanego) → klasyczny współczynnik kontrastu WCAG 2
(4.5:1/3:1) liczą inne narzędzia (np. `pa11y`, jeśli dostępny) — APCA to **uzupełnienie**, dokładniejsze
technicznie, ale bez jeszcze formalnego statusu prawnego tam, gdzie umowa/przepisy wprost wymagają WCAG 2.

### Przepisy (przetestowane)

**1. Para kolorów marki — jasny tekst na ciemnym tle**
```
apca-kontrast '#E8E6F0' '#0B0D14'
```
Wynik próby: `#E8E6F0 na #0B0D14: Lc -92.1 -> tekst ciagly, najlepiej` — wartość **ujemna** Lc oznacza
jasny tekst na ciemnym tle (konwencja znaku APCA); klasyfikacja „tekst ciągły, najlepiej" potwierdza, że
ta para nadaje się nawet do dłuższych akapitów, nie tylko nagłówków.

**2. Wiele par kolorów jednym wywołaniem**
```
apca-kontrast '#E8E6F0' '#0B0D14' '#7C5CFF' '#0B0D14' '#E0662A' '#FFFFFF'
```
Wynik próby: trzy wiersze wyniku — druga para (fiolet marki na ciemnym tle) `Lc -31.8 -> tekst pomocniczy,
placeholder` (za słaby na tekst główny, ale wystarczający na placeholder/tekst pomocniczy), trzecia
(pomarańcz na bieli) `Lc 61.2 -> tekst tresci (min. 16px/700, 24px/400)` (klasyfikacja z **konkretnym
wymogiem minimalnego rozmiaru/wagi fontu** dla tego poziomu kontrastu — APCA łączy kontrast z rozmiarem
tekstu, czego WCAG 2 nie robi wprost). Sprawdzanie **całej palety marki** naraz, nie pojedynczej pary,
naturalny sposób użycia przy audycie systemu projektowego.

**3. Kontrast zbyt słaby — ostrzeżenie jednoznaczne**
```
apca-kontrast '#888888' '#999999'
```
Wynik próby: `Lc 0.0 -> za slaby kontrast (ponizej Lc 15)` — dwa bardzo zbliżone odcienie szarości dają
praktycznie zerowy kontrast; próg „poniżej Lc 15" to dolna granica, poniżej której tekst uznaje się za
praktycznie nieczytelny niezależnie od rozmiaru.

**4. Maksymalny możliwy kontrast**
```
apca-kontrast '#000000' '#FFFFFF'
```
Wynik próby: `Lc 106.0 -> tekst ciagly, najlepiej` — górna granica skali APCA dla czystej czerni na bieli
(nieco niższa niż odwrotność -108 dla bieli na czerni — asymetria wynikająca z modelu percepcji jasności).

**5. Kolejność argumentów ma znaczenie (asymetria APCA potwierdzona testem)**
```
apca-kontrast '#0B0D14' '#E8E6F0'
```
Wynik próby (te same dwa kolory co przepis 1, zamieniona kolejność tekst/tło): `Lc 91.6 -> tekst ciagly,
najlepiej` — wartość **dodatnia** (ciemny tekst na jasnym tle) i **liczbowo różna** od 92.1 z przepisu 1
(nie tylko przeciwny znak) — to nie błąd zaokrąglenia, tylko rzeczywista, zamierzona asymetria modelu APCA:
ciemny tekst na jasnym tle i jasny tekst na ciemnym tle o tych samych barwach **nie dają identycznego
kontrastu percepcyjnego**, zjawisko potwierdzone badaniami leżącymi u podstaw algorytmu. Zawsze podawaj
argumenty w kolejności **tekst, potem tło** (zgodnie ze składnią `--help`), nie odwrotnie — zamiana
kolejności zmienia wynik, nie tylko jego znak.

**6. Audyt całej palety systemu projektowego z pliku tokenów**
```
cat > tokeny.txt << 'TXT'
#E8E6F0 #0B0D14
#7C5CFF #0B0D14
#E0662A #0B0D14
#E8E6F0 #7C5CFF
TXT
while read -r tekst tlo; do apca-kontrast "$tekst" "$tlo"; done < tokeny.txt
```
Wzorzec praktyczny (nie osobny test narzędzia, tylko sposób użycia) — `apca-kontrast` przyjmuje pary jako
argumenty pozycyjne, więc pętla po pliku z wypisanymi parami tekst/tło systemu projektowego (np.
wyeksportowanymi z `designlang`/tokenów DTCG) daje szybki, kompletny audyt **całej** palety marki jednym
skryptem, zamiast ręcznego sprawdzania par po jednej. Wynik każdej linii można dalej parsować (`grep "za
slaby"`) do automatycznego wskazania, które kombinacje wymagają poprawki przed zatwierdzeniem palety.

## 3. html-validate — walidacja HTML offline

### Do czego i kiedy

Waliduje pliki HTML pod kątem poprawności składniowej, **dostępności** (reguły WCAG wbudowane, np.
`wcag/h37` — wymagany atrybut `alt`) i konwencji stylu, z wynikiem czytelnym dla człowieka albo
maszynowym (JSON, checkstyle, JUnit) do wpięcia w CI. Działa na **statycznym** źródle HTML — dobre
uzupełnienie `vnu` (Nu Html Checker, jeśli już używany na serwerze) z naciskiem na reguły dostępności i
możliwością konfiguracji/wyłączania pojedynczych reguł.

**Kiedy NIE używać:** strona renderowana dynamicznie przez JavaScript (treść pojawia się dopiero po
wykonaniu skryptu) → `html-validate` sprawdza **statyczne** źródło, nie wynik renderowania — do tego
`lhci`/`shot-scraper`/`glyphhanger`, które faktycznie ładują stronę w przeglądarce; pełny audyt
wydajności/SEO/najlepszych praktyk, nie tylko struktury HTML → `lhci` (Lighthouse).

### Przepisy (przetestowane)

**1. Plik poprawny — cichy sukces**
```
html-validate dobra.html
```
Wynik próby: **brak wyjścia**, kod wyjścia **0** — plik z `<!DOCTYPE html>`, `lang="pl"`, poprawną
strukturą nagłówków przechodzi bez żadnych zgłoszeń.

**2. Plik z błędami dostępności**
```
html-validate zla.html
```
Wynik próby (plik bez `lang`, `<img>` bez `alt`): dwa błędy — `<html> is missing required "lang"
attribute` (`element-required-attributes`) i `<img> is missing required "alt" attribute` (`wcag/h37`),
**kod wyjścia 1**, z linkami do dokumentacji każdej reguły. **Obserwacja z testu:** ten sam plik zawierał
też **dwa nagłówki `<h1>`** i **inline handler `onclick`** — żadne z nich **nie zostało zgłoszone** w
domyślnym presecie `recommended` — nie zakładaj, że domyślna konfiguracja wychwytuje każdy potencjalny
problem strukturalny; dla pełniejszej kontroli sprawdź `--print-config` (przepis 6) i świadomie dołącz
dodatkowe reguły, jeśli są istotne dla projektu (np. `no-multiple-main`/reguły heading-order dla struktury
nagłówków).

**3. Wynik JSON do integracji z CI**
```
html-validate --formatter=json zla.html
```
Wynik próby: tablica JSON z `filePath`, `messages` (każdy z `ruleId`, `severity`, `message`, `line`/
`column`, `ruleUrl`) — bezpośrednio parsowalne w skrypcie agenta budującym zbiorczy raport jakości wielu
plików, bez parsowania tekstu czytelnego dla człowieka.

**4. Walidacja wielu plików jednym poleceniem**
```
html-validate dobra.html zla.html
```
Wynik próby: `dobra.html` przechodzi cicho, `zla.html` zgłasza te same dwa błędy co w przepisie 2 — jedno
wywołanie zamiast pętli po plikach, naturalny sposób sprawdzenia całego katalogu wyeksportowanych stron
naraz (`html-validate *.html` albo `html-validate katalog/`).

**5. ⚠️ Pułapka potwierdzona testem: pojedyncza flaga `--rule` może wyłączyć więcej niż zamierzone**
```
html-validate --rule "wcag/h37:off" zla.html
```
Wynik próby: **kod wyjścia 0, brak żadnych zgłoszeń** — zamiast oczekiwanego pozostania błędu `lang`
(który nie był dotknięty tą flagą), **oba** błędy zniknęły. Zachowanie sugeruje, że pojedyncza flaga
`--rule` w wierszu poleceń może nie **scalać się** z domyślnym presetem `recommended` tak, jak można by
się intuicyjnie spodziewać, tylko zmieniać efektywny zestaw aktywnych reguł szerzej niż wskazana jedna
reguła. **Praktyczna rekomendacja:** do precyzyjnego, przewidywalnego nadpisywania pojedynczych reguł
używaj **pliku konfiguracyjnego** (`-c plik.json` albo `.htmlvalidate.json` w katalogu projektu) z jawnym
`"extends": ["html-validate:recommended"]` i sekcją `"rules"` z nadpisaniami, zamiast pojedynczych flag
`--rule` w wierszu poleceń, jeśli zależy ci na zachowaniu reszty domyślnego zestawu reguł.

**6. Podgląd pełnej efektywnej konfiguracji**
```
html-validate --print-config dobra.html
```
Wynik próby: pełny JSON z `extends: []`, `plugins: []` i rozbudowaną sekcją `rules` (m.in. `area-alt`,
`aria-hidden-body`, `aria-label-misuse`, `attr-case` — dziesiątki reguł z domyślnego presetu wypisanych
jawnie z ich parametrami) — najpewniejszy sposób sprawdzenia, co **faktycznie** jest aktywne dla danego
pliku, zamiast zgadywać na podstawie samej nazwy presetu.

**7. Wejście ze standardowego wejścia**
```
cat zla.html | html-validate --stdin
```
Wynik próby: identyczne dwa błędy co w przepisie 2, plik zgłoszony jako `/dev/stdin` — przydatne przy
walidacji HTML wygenerowanego „w locie" przez inny program w potoku, bez zapisywania pliku pośredniego.

**8. ✅ Potwierdzenie działającego rozwiązania pułapki z przepisu 5 — plik konfiguracyjny**
```
cat > .htmlvalidate.json << 'JSON'
{
  "extends": ["html-validate:recommended"],
  "rules": {
    "wcag/h37": "off",
    "heading-level": "error"
  }
}
JSON
html-validate zla.html
```
Wynik próby: **dokładnie zgodny z oczekiwaniem** — błąd `wcag/h37` (alt) poprawnie **wyłączony**, błąd
`lang` z domyślnego presetu **pozostał** (bo `extends` go zachowuje), i pojawił się **nowy** błąd `Multiple
<h1> are not allowed` (`heading-level`) — reguła świadomie dodana ponad domyślny zestaw. To bezpośrednie
potwierdzenie, dlaczego plik konfiguracyjny z jawnym `extends` jest bezpieczniejszy niż pojedyncza flaga
`--rule` (przepis 5) — daje dokładnie przewidywalny, addytywny efekt.

**9. `--fix` — zakres automatycznej naprawy**
```
html-validate --fix do_naprawy.html
```
Wynik próby: polecenie zakończyło się z tymi samymi 2 błędami zgłoszonymi na wyjściu, a **plik pozostał
bez zmian** (`diff` przed/po pusty) — błędy w tym teście (brak `lang`, brak `alt`) wymagają decyzji
**semantycznej** (jaka wartość języka/opisu obrazu), której `--fix` nie podejmie automatycznie. `--fix`
naprawia wyłącznie problemy **mechaniczne** (patrz przepis 10 — styl cudzysłowów), nie uzupełnia brakującej
treści.

**10. Styl atrybutów — cudzysłowy wymagane**
```
html-validate styl.html
```
Wynik próby (plik z `lang=pl` i `class=tresc` bez cudzysłowów): dwa błędy `attr-quotes`: `Attribute "lang"
using unquoted value`, `Attribute "class" using unquoted value` — reguła stylu niezwiązana z dostępnością,
ale często ważna dla spójności kodu HTML w zespole; **ten rodzaj błędu jest dobrym kandydatem do
`--fix`** (mechaniczne dodanie cudzysłowów), w odróżnieniu od przepisu 9.

## 3a. Co dokładnie mówią kategorie wyniku APCA

Klasyfikacje zwracane przez `apca-kontrast` odpowiadają w przybliżeniu progom APCA z projektu WCAG 3:

| Zakres |Lc| | Klasyfikacja obserwowana w testach | Zastosowanie praktyczne |
|---|---|---|
| poniżej 15 | „za słaby kontrast" | nieużywalne — nie stosuj w żadnym tekście |
| ok. 15–30 | „tekst pomocniczy, placeholder" | tylko elementy drugorzędne (placeholder, tekst wyłączony) |
| ok. 45–60 | „tekst treści (min. rozmiar/waga)" | tekst główny, ale z wymogiem większego rozmiaru/pogrubienia |
| powyżej ok. 75–90 | „tekst ciągły, najlepiej" | bezpieczne dla dowolnego rozmiaru tekstu, w tym drobnego |

**Ważne zastrzeżenie:** dokładne progi liczbowe i ich nazwy pochodzą z **komunikatów samego narzędzia**
zaobserwowanych w tej sesji testowej (sekcja 2), nie z oficjalnej specyfikacji przepisanej z pamięci —
traktuj tabelę jako przybliżoną mapę orientacyjną potwierdzoną rzeczywistymi wywołaniami, a przy
wątpliwościach co do konkretnej wartości granicznej ufaj bezpośredniemu komunikatowi narzędzia dla danej
pary kolorów, nie tej tabeli — `apca-kontrast` zawsze wypisuje jawną klasyfikację słowną obok liczby Lc,
więc w praktyce nigdy nie trzeba samodzielnie porównywać surowej wartości z progami z pamięci.

## 4. Jakość, wydajność, pułapki całej paczki

- **APCA a WCAG 2 to różne skale liczbowe** — nie przenoś progów bezpośrednio między systemami (Lc 60 w
  APCA nie odpowiada wprost żadnemu konkretnemu współczynnikowi WCAG 2); przy formalnym wymogu zgodności z
  konkretnym standardem sprawdź, którego dokładnie wymaga umowa/przepisy.
- **Asymetria kolejności argumentów w `apca-kontrast`** (sekcja 2, przepis 5) — zawsze tekst pierwszy, tło
  drugie; zamiana kolejności daje inny (nie tylko przeciwnie oznaczony) wynik.
- **Domyślny preset `html-validate` nie łapie wszystkiego** (sekcja 3, przepis 2) — duplikaty `<h1>`,
  inline handlery zdarzeń nie są domyślnie błędem; świadomie rozszerz `rules`, jeśli te przypadki mają
  znaczenie dla projektu.
- **`--rule` w wierszu poleceń może zachowywać się nieintuicyjnie** (sekcja 3, przepis 5) — plik
  konfiguracyjny to bezpieczniejszy, bardziej przewidywalny sposób nadpisywania pojedynczych reguł.
- **Wydajność:** oba narzędzia — pojedyncze milisekundy do niskich dziesiątek milisekund; `html-validate`
  na dużym katalogu (dziesiątki plików) nadal poniżej sekundy w typowych przypadkach.
- **`attr-quotes` i podobne reguły stylu są mechanicznie naprawialne** (sekcja 3, przepis 10), podczas gdy
  reguły treści/semantyki (brakujący `lang`/`alt`) wymagają decyzji człowieka lub logiki generującej
  właściwą treść — planując automatyczną naprawę w skrypcie, rozdziel te dwie kategorie błędów zamiast
  zakładać, że `--fix` rozwiąże wszystko jednym przebiegiem.
- **`--stdin` jako brakujące ogniwo w potokach** (sekcja 3, przepis 7) — przydatne, gdy HTML powstaje
  dynamicznie w tym samym skrypcie (np. wynik szablonu Jinja2/renderowania po stronie serwera) i nie ma
  potrzeby zapisywania pliku pośredniego tylko do jednorazowej walidacji.
- **Brak trybu `--watch` w `html-validate`** (nieobecny w `--help` w odróżnieniu od np. `marp -w`) — do
  ciągłej walidacji przy edycji użyj zewnętrznego `watchexec html-validate plik.html` (skill `watchexec`,
  jeśli dostępny) zamiast szukać wbudowanej opcji.

## 5. Łączenie z innymi programami i weryfikacja wyniku

- **Dobór palety marki przed budową strony:** `apca-kontrast` na wszystkich planowanych parach tekst/tło
  systemu projektowego → dopiero po potwierdzeniu wystarczającego kontrastu wszystkich par przejście do
  budowy komponentów (`designlang`/`ui-ux-pro` w innym pluginie).
- **Bramka jakości przed publikacją strony:** `html-validate --formatter=json katalog/*.html` → parsowanie
  wyniku w skrypcie agenta → jeśli zero błędów, dopiero wtedy `lhci`/`shot-scraper` do pełnego audytu
  żywej, wyrenderowanej strony — tańsza, szybsza bramka wstępna przed droższym, wolniejszym pełnym audytem
  w przeglądarce.
- **Uzupełnienie, nie zamiennik `vnu`:** jeśli serwer ma też `vnu` (Nu Html Checker), traktuj oba jako
  komplementarne — `vnu` skupia się na ścisłej zgodności ze specyfikacją HTML, `html-validate` mocniej na
  regułach dostępności i konfigurowalnym stylu.
- **Weryfikacja wyniku:** kod wyjścia obu narzędzi (0 = OK) jako prosty warunek w skrypcie `&&`/`||`;
  `jq` do wyciągnięcia konkretnych pól z wyniku JSON `html-validate` przy budowaniu zbiorczego raportu
  wielu stron.
- **Integracja z regresją wizualną:** jeśli strona przechodzi `html-validate` (struktura poprawna) i
  `apca-kontrast` (kolory czytelne), dopiero wtedy warto inwestować czas w porównanie zrzutów ekranu
  `reg-cli`/`odiff`/`dssim` (skill `regresja-wizualna-obrazow`) — kolejność od najtańszej, najszybszej
  bramki (statyczna analiza tekstu/kolorów) do najdroższej (renderowanie i porównanie pikseli) oszczędza
  czas przy wczesnym wychwyceniu prostych błędów.
- **Raport zbiorczy dla wielu podstron serwisu:** pętla `for f in strony/*.html; do html-validate
  --formatter=json "$f" >> raport.jsonl; done` → scalenie wielu linii JSON w jeden raport przeglądany przez
  `jq -s` — praktyczny wzorzec przy audycie całej, wielostronicowej witryny klienta jednym przebiegiem
  skryptu agenta.
- **Dokumentacja audytu dla klienta:** wynik tekstowy `html-validate` (czytelny dla człowieka, z liczbą
  linii/kolumn i linkami do wyjaśnień reguł) można wprost wkleić do raportu/dokumentu przekazywanego
  klientowi jako dowód kontroli jakości przed odbiorem strony — czytelniejszy niż surowy JSON w kontekście
  komunikacji nietechnicznej.

## 6. Licencje

- **apca-kontrast**: wewnętrzny skrypt Danaco implementujący algorytm **APCA** — sam algorytm
  opublikowany przez Myndex/grupę roboczą W3C dla przyszłego WCAG 3, dostępny do swobodnego użycia w
  projektowaniu (nie jest opatentowany do celów blokujących zwykłe zastosowanie); status **formalny**
  jako część standardu WCAG 3 wciąż w opracowaniu — traktuj wynik jako wskazówkę projektową wysokiej
  jakości, nie jako automatyczny dowód zgodności z aktualnie obowiązującym prawem/normą, jeśli ta wprost
  wymaga WCAG 2.1.
- **html-validate**: licencja **MIT** — użycie komercyjne bez ograniczeń, dowolna liczba plików i
  wywołań, brak jakichkolwiek limitów licencyjnych.

Żaden z dwóch programów nie zawiera modeli AI ani danych z osobną licencją. Oba generują wyłącznie tekst
diagnostyczny (raporty walidacji, wartości kontrastu) — same wyniki nie są plikami podlegającymi żadnej
dodatkowej licencji, można je swobodnie kopiować do dokumentacji projektu czy raportu dla klienta.
