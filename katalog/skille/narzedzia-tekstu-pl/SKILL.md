---
name: narzedzia-tekstu-pl
description: "Cztery narzędzia do kontroli i analizy polskiego tekstu przed publikacją — cspell (pisownia PL/EN w plikach projektu ze słownikiem SGJP), typograf (twarde spacje po spójnikach, polskie cudzysłowy „”, wielokropek), fog-pl (wskaźnik mglistości FOG-PL — czy tekst jest zrozumiały) i python-tekst-pl (Morfeusz 2 — lematy i pełna odmiana, Słowosieć 4.2 — synonimy, hiperonimy, antonimy, definicje). Sięgaj po tę paczkę przy redakcji tekstów strony, reklam i treści marketingowych po polsku: korekta literówek, poprawna typografia przed składem, ocena zrozumiałości tekstu dla odbiorcy, odmiana nazwy firmy przez przypadki, dobór synonimów do nagłówka."
---

# narzedzia-tekstu-pl — pisownia, typografia, zrozumiałość i słownictwo polskiego tekstu

| Polecenie | Wersja | Do czego |
|---|---|---|
| `cspell` | 10.3.5 + słownik `pl_PL` (SGJP) | literówki w plikach projektu (md, mdx, astro, tsx, html), PL i EN naraz |
| `typograf` | typograf-cli 6.2.1 | cudzysłowy „”, wielokropek, twarde spacje po krótkich słowach |
| `references/typografia_pl.py` | skrypt tego skilla | półpauzy, twarde spacje po skrótach i przy jednostkach — czego typograf nie robi |
| `fog-pl` | `nlp-pl` | wskaźnik mglistości (zrozumiałość) |
| `python-tekst-pl` | Morfeusz2 1.99.15, plWordNet 4.2 | odmiana, lematy, synonimy, hiperonimy |
| `slugify` | python-slugify 9.1 | adres URL z tytułu |

Gramatykę, interpunkcję i styl zdania sprawdza `languagetool` (osobny skill) — żadne z tych narzędzi.
Wszystko lokalne, bez sieci, milisekundy do 0,7 s. Sprawdzone 02.10.2026 na danaco-nexus.

## 1. Kolejność pracy nad tekstem do publikacji

1. **Treść i zrozumiałość** (`fog-pl`) — upraszczaj, zanim poprawiasz szczegóły.
2. **Pisownia** (`cspell` + słownik projektu) i **gramatyka** (`languagetool`).
3. **Typografia** (`typograf -l pl` → `typografia_pl.py`) — **ostatnia**, bo każda redakcja treści
   po niej wymaga powtórki.
4. Kontrola: `cspell` kod 0, `typografia_pl.py --sprawdz` kod 0, FOG-PL w progu dla odbiorcy.

## 2. Zrozumiałość: fog-pl i zasady prostego języka

```bash
fog-pl tekst.txt                 # FOG-PL 34.1 (bardzo trudny); slow 38, zdan 1, slow/zdanie 38.0, trudnych 47.4%
fog-pl tekst.txt --json          # slowa, zdania, slow_na_zdanie, trudne_slowa_proc, fog_pl, poziom, przyklady_trudnych
fog-pl - --json < tekst.txt      # ze stdin (także z --json)
```
Wzór: 0,4 × (słowa na zdanie + 100 × odsetek słów 4+ sylabowych). Progi w programie: < 10 prosty,
10–12 średni, 13–16 trudny, ≥ 17 bardzo trudny (≈ lata nauki potrzebne do zrozumienia).

**Progi według odbiorcy:** strona dla klientów indywidualnych, reklama, e-mail — ≤ 9; oferta B2B,
artykuł branżowy — ≤ 12; regulamin, umowa — dąż do ≤ 14 (prawnik i tak napisze trudniej, ale każdy
punkt mniej to realnie łatwiejszy tekst).

Sprawdzone na przykładzie urzędowego zdania i jego przeróbki:

| Wersja | FOG-PL | Słów/zdanie | Trudnych |
|---|---|---|---|
| „W związku z koniecznością zapewnienia prawidłowej realizacji zobowiązań… przedsiębiorstwo zastrzega sobie możliwość jednostronnego dostosowania harmonogramu…” | 34,1 | 38 | 47,4% |
| „Chcemy dobrze wykonać umowę. Dlatego możemy zmienić harmonogram usług. Zrobimy to tylko wtedy, gdy wydarzy się coś, na co nie mamy wpływu…” | 5,7 | 7,8 | 6,5% |

Jak upraszczać (zasady prostego języka, stosowane w administracji i bankowości):
- jedno zdanie — jedna myśl; średnio 10–15 słów;
- strona czynna i podmiot, który działa („możemy zmienić”, nie „zastrzega się możliwość dostosowania”);
- czasowniki zamiast rzeczowników odczasownikowych („zapewnić”, nie „zapewnienie realizacji”);
- zwracaj się do odbiorcy („Ty”/„Państwo”), konsekwentnie w całym tekście;
- konkret zamiast ogólnika („awaria serwera”, nie „okoliczności o charakterze technicznym”);
- słowa z `przyklady_trudnych` zamieniaj na krótsze tylko wtedy, gdy krótsze znaczy to samo.

Ograniczenie: FOG-PL mierzy długość, nie sens. Krótkie zdania z żargonem albo bez związku logicznego
dostaną dobry wynik — przeczytaj tekst jako odbiorca.

## 3. Pisownia: cspell

```bash
cspell lint --no-progress "src/**/*.{md,mdx,astro,tsx,html}"   # glob w cudzysłowie — rozwija cspell, nie powłoka
cspell trace usługi           # w którym słowniku słowo jest (albo „No matches found”)
cspell suggestions usugi      # propozycje
```
Kod wyjścia ≠ 0 przy błędach. Bez własnej konfiguracji nakładka używa
`/danaco-nexus/danaco-programs/tresci/cspell-pl/cspell.json` (pl, en, słownik SGJP z odmianą).

**Pułapka:** **jakikolwiek** `cspell.json` w katalogu wyłącza tę konfigurację polską — z
`"language": "en"` ten sam tekst miał 22 zgłoszenia zamiast 3. Konfiguracja projektu musi importować
polską (sprawdzone — zgłoszenia tylko prawdziwych błędów):
```json
{
  "version": "0.2",
  "import": ["/danaco-nexus/danaco-programs/tresci/cspell-pl/cspell.json"],
  "words": ["Danaco", "Kubernetes"]
}
```
Względna ścieżka importu ze wzorca (`./program/node_modules/…`) w projekcie nie działa
(`Failed to resolve configuration file`) — używaj ścieżki bezwzględnej jak wyżej.

Duża liczba zgłoszeń w tekście wklejonym z innego systemu to zwykle **zgubione ogonki** (`uslugi`),
nie literówki — napraw kodowanie źródła, nie dopisuj tych słów do `words`.
`cspell-esm` to CSpell bez nakładki (tylko słowniki angielskie) — do projektów z własną konfiguracją.

## 4. Typografia polska

### Zasady (co odróżnia profesjonalny tekst)

| Element | Poprawnie | Typowy błąd |
|---|---|---|
| cudzysłów | „tekst”, zagnieżdżony „tekst «cytat» tekst” | "tekst", 'tekst', “tekst” |
| myślnik w zdaniu | półpauza ze spacjami: `firma – jak mówi prezes – urosła` | dywiz `-` albo `--` |
| zakres | półpauza bez spacji: `2020–2026`, `s. 12–15` | `2020-2026` |
| dywiz | tylko w wyrazach złożonych: `biało-czerwony`, `PR-owy` | |
| wielokropek | `…` (jeden znak) | `...` |
| twarda spacja | po jednoliterowych (a, i, o, u, w, z), po skrótach przed liczbą lub nazwą (`ul. Polna`, `s. 34`, `nr 12`, `prof. dr hab.`), między liczbą a jednostką (`5 km`, `20 tys. zł`, `2026 r.`) | rozdzielenie na dwa wiersze |
| liczby | grupy tysięcy oddzielone spacją (`1 000 000`), przecinek dziesiętny (`3,14`), procent bez spacji (`50%`) | `1000000`, `3.14`, `1,000,000` |
| daty | `15 października 2026 r.`, `15.10.2026 r.`; ISO `2026-10-15` tylko w danych | `15/10/2026` |
| skróty z kropką | `m.in.`, `np.`, `tzn.`, `ul.`, `godz.`; bez kropki: `nr`, `dr`, `mgr`, `km`, `zł` | `nr.`, `dr.` |

### Co robi typograf, a czego nie (sprawdzone)

```bash
typograf -l pl --no-color -e common/number/digitGrouping tekst.txt > tekst-typ.txt   # wynik na stdout
```
Na zdaniach testowych `typograf -l pl` **zrobił**: „…” zamiast `"…"`, `…`, twarde spacje po słowach
1–2-literowych (`W`, `i`, `o`, `On`, `nr`, `dr`), `50 %` → `50%`; z `-e common/number/digitGrouping`
— `1000000` → `1 000 000` (wąska twarda spacja U+202F). **Nie zrobił:** półpauz (`2020-2026`,
` - `, `--` zostały), cudzysłowu zagnieżdżonego (`'cytat'` został), twardych spacji po `ul.`, `s.`,
`godz.`, `prof.`, `tel.` ani przy jednostkach (`5 km`, `20 tys.`). Uzupełnia to skrypt:

```bash
typograf -l pl --no-color -e common/number/digitGrouping tekst.txt \
  | python3 /danaco-nexus/danaco-programs/katalog/skille/narzedzia-tekstu-pl/references/typografia_pl.py > gotowy.txt
python3 /danaco-nexus/danaco-programs/katalog/skille/narzedzia-tekstu-pl/references/typografia_pl.py --sprawdz < gotowy.txt   # kod 0 = nic do poprawy
```
Wynik (⍽ = twarda spacja): `W⍽latach 2020–2026 firma – jak mówi prezes – urosła o⍽50%.`,
`ul.⍽Polna 5, nr⍽12, s.⍽34`, `„To⍽jest «cytat» w⍽cytacie”…`, `ok.⍽5⍽km, ok.⍽20⍽tys. zł`.
Skrypt pomija bloki ``` i `kod` w Markdown, nie rusza dat ISO (`2026-10-02`) ani telefonów
(`600-100-200`). Zakres liczb wykrywa tylko dla 1–4 cyfr po obu stronach — sprawdź wynik `diff`.

- Nigdy `typograf plik > plik` (powłoka obetnie plik przed odczytem) — zawsze nowy plik.
- Twardej spacji nie widać — kontrola: `sed 's/\xc2\xa0/⍽/g' plik | less` albo `xxd | grep 'c2 a0'`.
- W HTML twarda spacja jako znak U+00A0 jest poprawna; `--html-entity-type name` daje `&nbsp;`.
- Typografię stosuj do tekstu, nie do kodu, nazw plików, adresów URL ani danych (CSV, JSON).

## 5. Słownictwo: Morfeusz i Słowosieć (`python-tekst-pl`)

```python
# python-tekst-pl skrypt.py   albo   python-tekst-pl -c "…"
import morfeusz2, wn
m = morfeusz2.Morfeusz()
m.analyse("kotami")      # wszystkie interpretacje — pierwsza bywa nietypowa: ('kotami','kota','subst:pl:inst:f')
[f[0] for f in m.generate("dom") if f[2].startswith("subst")]   # 12 form: dom, domu, domowi… domach (bez skrótu „d.”)
m.analyse("Danaco")      # tag 'ign' — słowo nieznane, nazwa nieodmienna w słowniku
s = wn.Wordnet("plwn").synsets("dom")
[(x.lemmas(), x.definition()) for x in s]   # znaczenia; synonimy „miejsca zamieszkania”: dach nad głową, własny kąt, lokum…
s[0].hypernyms()                             # budynek, nieruchomość
```
Zastosowania: odmiana nazwy produktu przez przypadki do szablonów („w ofercie Nexusa”), dobór
synonimu do nagłówka (wybierz synset w zamierzonym znaczeniu, nie pierwszy z listy), kategorie
nadrzędne do nawigacji sklepu. Nazwy, których Morfeusz nie zna (`ign`), odmienia się według ogólnych zasad (zakończenie, rodzaj)
— przy nazwach firm ustal z klientem jedną formę (odmienną albo nieodmienną) i trzymaj się jej.

## 6. Adres URL: slugify

```bash
slugify 'Zażółć gęślą jaźń'                                         # zazolc-gesla-jazn
slugify --max-length 40 --word-boundary --stopwords i w z na -- 'Cennik usług 2026 – Kraków i okolice'
# → cennik-uslug-2026-krakow-okolice  (bez `--` lista --stopwords zjada tekst i wynik jest pusty)
```
Dobry slug: krótki (3–6 słów), bez spójników, bez dat, które się zdezaktualizują, unikalny w serwisie.

## 7. Typowe błędy i jak je rozpoznać

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dziesiątki „Unknown word” w poprawnym polskim tekście | `cspell.json` w projekcie bez importu polskiej konfiguracji | import bezwzględny (sekcja 3) |
| dziesiątki zgłoszeń słów bez ogonków | tekst wklejony z utratą kodowania | napraw źródło |
| plik pusty po typografie | `typograf plik > plik` | wynik do nowego pliku |
| `2020-2026`, ` - ` w tekście po typografie | typograf `pl` nie ma reguł półpauz | `typografia_pl.py` |
| typografia zepsuła kod w Markdown | typograf przetwarza wszystko | skrypt pomija kod; typograf uruchamiaj na treści, nie na plikach z kodem |
| FOG-PL niski, a tekst niezrozumiały | metryka liczy tylko długości | lektura jako odbiorca |
| zła forma wyrazu z Morfeusza | wzięto `[0]` z `analyse()` | przejrzyj wszystkie interpretacje |

## 8. Łączenie z innymi programami

- `languagetool` — gramatyka i interpunkcja (krok 2 w sekcji 1).
- `narzedzia-jezykowe-pl` — `aspell`/`hunspell` i przeredagowanie modelem `pllum`.
- `ebooki` — filtr `sierotki.lua` dla pandoc (twarde spacje przy budowie EPUB).
- `pandoc`, `weasyprint`, `typst` — skład po korekcie; w CSS `hyphens: auto` i `lang="pl"`.
- `vale` — przewodnik stylu marki.

## 9. Licencja

cspell, typograf, python-slugify — MIT. Słownik `@cspell/dict-pl_pl` — na licencji słownika
SJP/hunspell (wolny komercyjnie). Morfeusz 2 (SGJP) — licencja BSD-podobna z zachowaniem informacji
o autorach. Słowosieć — licencja plWordNet (CC BY-SA/odrębna) — cytując definicje w materiale,
podaj źródło; dobór słowa bez cytowania nie rodzi obowiązków. fog-pl — skrypt wewnętrzny.
