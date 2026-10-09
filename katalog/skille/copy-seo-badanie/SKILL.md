---
name: copy-seo-badanie
description: "Research i SEO copywritera na serwerze Danaco — zanim powstanie tekst i zanim trafi do Google: `copy-podpowiedzi` (o co klienci naprawdę pytają: podpowiedzi Google, Bing, YouTube i DuckDuckGo rozwinięte pytaniami, modyfikatorami i alfabetem, z podziałem na intencje i listą pytań do FAQ, bez kluczy API), `copy-konkurencja` (rozbiór i porównanie stron konkurencji: title, meta, H1, hasło hero, H2/H3, CTA, liczby, claimy, ceny, dowody społeczne, JSON-LD, wspólne słownictwo kategorii i wyróżniki), `copy-serp` (title i meta description w pikselach jak w Google, miejsce obcięcia na komputerze i telefonie, fraza, podgląd wyniku HTML, audyt CSV). Sięgaj po ten skill przy „o co pytają klienci”, „frazy do artykułu”, „pytania do FAQ”, „intencja wyszukiwania”, „analiza konkurencji”, „jak piszą konkurenci”, „czym się wyróżnić”, „title i meta description”, „czy title się utnie”, „podgląd w Google”, „brief SEO”."
---

# copy-seo-badanie — język klientów, mapa konkurencji, wynik w Google

Dobry tekst sprzedażowy zaczyna się od badania, nie od pisania: **jakimi słowami klient opisuje problem**
(podpowiedzi wyszukiwarek), **co już obiecuje konkurencja** (żeby nie powtarzać „stołu” kategorii, tylko
zająć wolne miejsce) i **jak tekst zobaczy klient w Google** (title i opis w pikselach). Ten skill prowadzi
te trzy etapy i kończy się briefem SEO-copy.

## 1. Narzędzia

| Polecenie | Pytanie | Przykład |
|---|---|---|
| `copy-podpowiedzi` | o co i jak pytają ludzie? jaka intencja? jakie pytania do FAQ? | `copy-podpowiedzi "ekspres do kawy" --modyfikatory --abc` |
| `copy-konkurencja` | co mówią konkurenci, jak budują stronę, co jest wspólne, co unikalne? | `copy-konkurencja URL1 URL2 URL3` |
| `copy-serp` | czy title i opis zmieszczą się w wyniku? jak wygląda snippet? | `copy-serp --title "…" --meta "…" --fraza "…" --html podglad.html` |

Programy: `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/{podpowiedzi.py,konkurencja.py,serp.py}`, nakładki
w `/danaco-nexus/danaco-programs/bin`, Python 3.12 (`warsztat-copy/srodowisko`: trafilatura 2.2.0, lxml, fonttools 4.66).
`copy-podpowiedzi` i `copy-konkurencja` (adresy) wymagają sieci; `copy-serp` i `copy-konkurencja --html` działają offline.

**Kiedy NIE ten skill:**
- liczby wyszukiwań, trudność fraz, pozycje — brak darmowych źródeł; dane własnej witryny: `searchconsole`
  (skill `seo-tresc`/Search Console), crawl serwisu: `advertools`, audyt techniczny: `unlighthouse`, `lighthouse`;
- frazy kluczowe z gotowego tekstu: `slowa-kluczowe`, `yake`; grupowanie fraz: `osadzenia-pl` (skill `seo-tresc`);
- pisanie i redakcja tekstu → `copywriting`, `copy-redakcja`; nagłówki → `copy-slogany-naglowki`.

## 2. `copy-podpowiedzi` — słowa i pytania klientów

### Opcje

| Opcja | Działanie |
|---|---|
| `"FRAZA"` | fraza bazowa (zapytania: fraza, „fraza ”, pytania „jak/czy/co/gdzie/ile/dlaczego/kiedy/jaki/który/po co + fraza”) |
| `--modyfikatory` | + cena, opinie, najlepszy, ranking, tani, dla, do, z, bez, na, vs, czy warto, promocja, sklep, allegro, forum, test, jaki wybrać, w pobliżu, 2026 |
| `--abc` | + „fraza a”, „fraza b”… (alfabet: długi ogon) |
| `--bez-pytan` | bez prefiksów pytających |
| `--zrodla google,bing,youtube,duckduckgo` | źródła (domyślnie google); fraza z kilku źródeł ma gwiazdkę |
| `--jezyk en` | rynek angielski (en-US) |
| `--csv plik.csv`, `--json` | zapis (fraza, intencje, źródła, czy pytanie) |

Zapytania idą co 0,3 s; wyniki trzymane 7 dni w `$XDG_CACHE_HOME/copy-warsztat/podpowiedzi` (ponowne
uruchomienie nie pyta sieci). Intencje (reguły słownikowe): **transakcyjna** (kup, cena, sklep, promocja,
tani, allegro, ceneo), **komercyjna** (najlepszy, ranking, opinie, test, porównanie, vs, czy warto, jaki wybrać,
forum), **informacyjna** (jak, co, czy, dlaczego, ile, instrukcja, poradnik), **lokalna** (miasta, w pobliżu),
**nawigacyjna** (marki sklepów, logowanie), **ogólna** (reszta: zwykle cechy i warianty produktu).

### Przepis 1. Mapa zapytań kategorii (sprawdzone 01.10.2026)

```bash
copy-podpowiedzi "ekspres do kawy" --zrodla google,bing --modyfikatory --csv ekspresy.csv
```

Wynik: **374 frazy z 32 zapytań w 24 s**: transakcyjne 67 (ekspres do kawy allegro, cena, promocja, tani
i dobry, tani w eksploatacji…), komercyjne 105 (jaki wybrać do domu, najlepszy, opinie baristów, ranking
2026, ranking do 2000, delonghi vs philips, kolbowy vs automatyczny, czy warto…), informacyjne 99 (dlaczego
ekspres do kawy nie spienia mleka, czy ekspres do kawy można odkamienić octem, ile prądu zużywa, czy
można wrzucić w koszty, gdzie postawić w małej kuchni…), lokalne 1, nawigacyjne 11 (media expert, lidl,
biedronka), ogólne 114 (bez mleka, z młynkiem i spieniaczem, dla jednej osoby, do biura, do zabudowy…),
pytania do FAQ: 98.

Jak to czyta copywriter:
- **ogólne** = cechy i segmenty, których szukają ludzie („dla jednej osoby”, „do biura”, „bez spieniacza”,
  „cichy”) → nazwy kategorii, filtry, sekcje korzyści, nagłówki H2;
- **komercyjne** = moment wyboru („jaki wybrać”, „vs”, „czy warto”) → poradnik zakupowy, tabela porównań,
  argumenty „dlaczego my”;
- **informacyjne „dlaczego…nie…”** = **bóle** klientów („nie spienia mleka”, „cieknie”, „głośno pracuje”)
  → nagłówki PAS, sekcja „koniec z…”, FAQ i treści posprzedażowe;
- **transakcyjne** = słowa ceny i miejsca („tani w eksploatacji”, „raty”) → argumenty ekonomiczne,
  ale `copy-claimy` przy „tani”, „najlepszy”.

### Przepis 2. Pytania do FAQ i danych strukturalnych

```bash
copy-podpowiedzi "biuro rachunkowe" --zrodla google,bing --json > pytania.json
python3 -c "import json; [print(f['fraza']+'?') for f in json.load(open('pytania.json'))['frazy'] if f['pytanie']]"
```

Wybierz 6–10 pytań, które realnie zadają klienci przed zakupem, i odpowiedz na każde w 2–4 zdaniach
(odpowiedź zaczyna się od sedna: „Tak — …”, „Od 250 zł miesięcznie…”). Sekcja FAQ zmniejsza obawy
(koszt, czas, ryzyko) i bywa pokazywana przez wyszukiwarki i asystentów AI.

### Przepis 3. Długi ogon i słownictwo do opisu produktu

```bash
copy-podpowiedzi "krem nawilżający" --bez-pytan --modyfikatory
```

Wynik (sprawdzone): 134 frazy z 22 zapytań; komercyjne: „najlepszy krem nawilżający do cery dojrzałej”,
„pod makijaż”, „przy izoteku”, „krem nawilżający vs serum”, „ranking wizaz”; transakcyjne: „tani krem
nawilżający z dobrym składem”, „z apteki”, „rossmann”. Do opisu produktu bierzesz **potrzeby**
(pod makijaż, cera dojrzała, przy kuracji izotretynoiną — tu ostrożnie: zdrowie, skill `copy-prawo-reklamy`)
i **kryteria wyboru** („z dobrym składem” → pokaż skład INCI i kluczowe składniki).

### Przepis 4. Grupowanie fraz w tematy (z innym narzędziem serwera)

```bash
copy-podpowiedzi "ekspres do kawy" --abc --modyfikatory --csv frazy.csv
cut -d, -f1 frazy.csv | tail -n +2 > frazy.txt
osadzenia-pl --help      # grupowanie semantyczne fraz (skill seo-tresc), np. klastry → podstrony/sekcje
```

Klaster = jedna strona albo sekcja; frazy z klastra to słownictwo nagłówków i akapitów tej strony.

## 3. `copy-konkurencja` — mapa komunikacji kategorii

### Co wyciąga z każdej strony

title, meta description, og:title, **H1** i pierwszy akapit pod nim (hasło hero), H2/H3 (architektura
argumentów), **CTA** (przyciski i linki-przyciski), liczba słów i FOG-PL treści głównej (trafilatura),
perspektywa „my”/„Ty”, **obietnice z liczbami** (%, zł, lata, klienci, godziny), **claimy** (najlepszy,
gwarancja, darmowy, certyfikat, eko…), **ceny**, **dowody społeczne** (liczba opinii, oceny, klienci),
typy JSON-LD (Product, FAQPage, Organization…), najczęstsze frazy 2–3-wyrazowe.
Dla ≥ 2 stron: **wspólne słownictwo** (frazy u ≥ 2 konkurentów — „stół” kategorii) i **unikalne** frazy każdego.

Opcje: adresy jako argumenty, `--plik adresy.txt`, `--html plik.html …` (zapisane strony), `--json`
(`--z-trescia` dołącza pełną treść główną).

### Przepis 5. Porównanie dwóch konkurentów (sprawdzone 01.10.2026, 1,2 s)

```bash
copy-konkurencja https://www.ifirma.pl https://www.infakt.pl
```

Wynik (skrót):
- ifirma.pl — H1: „Postaw na mistrzowski zespół księgowych”; pod H1: „Załóż firmę, wystawiaj i odbieraj
  faktury z KSeF, rozwijaj biznes, a księgowość zostaw nam.”; CTA: Darmowe konto, Sprawdź, Załóż konto;
  treść 2413 słów, FOG-PL 13,0, „my” 9 : „Ty” 16; liczby: „Od 25 lat pomagamy przedsiębiorcom”, „Testuj
  30 dni za darmo”, ceny 41,50–211 zł; dowody: „900+ opinii z Google i Trustpilot”; JSON-LD: Organization,
  VideoObject, WebSite;
- infakt.pl — H1: „Księgowy, konto firmowe i faktury w jednym”; pod H1: „Wszystko, co potrzebne do
  prowadzenia i rozwoju firmy. W jednym miejscu.”; H2: „97% klientów poleca Księgowego inFaktu”,
  „Przetestuj pełną wersję aplikacji za darmo przez 30 dni”; treść 444 słowa, FOG-PL 10,0, „my” 1 : „Ty” 16;
  JSON-LD: Product, Corporation;
- **wspólne**: osobisty księgowy, jednej aplikacji, jednym kliknięciem, firma w jednej, dni za darmo;
- **tylko ifirma**: opłata miesięczna, dokumentów kosztowych, rozliczenia delegacji (język cennika);
- **tylko infakt**: konto firmowe, darmowe konto, klientów poleca, odbierasz faktury, stały podgląd.

Wnioski do briefu (tak pracuje copywriter):
1. „Stół” kategorii = **wszystko w jednej aplikacji + osobisty księgowy + 30 dni za darmo**. Powtórzenie
   tego nie wyróżni — to minimum, które trzeba mieć (krótko), a nie hasło.
2. Wyróżniki konkurentów: staż (25 lat), skala opinii (900+), rekomendacja (97% poleca), konto firmowe.
3. **Wolne miejsce** (czego nikt nie mówi): np. czas odpowiedzi opiekuna, lokalność, specjalizacja branżowa,
   gwarancja terminów — jeśli klient to ma, to kandydat na obietnicę główną i H1.
4. Poziom języka: FOG-PL 10–13 — tekst o FOG-PL ≤ 9 będzie łatwiejszy od konkurencji (skill `copy-redakcja`).
5. Claimy konkurencji („97% poleca”) pokazują, jakie dowody są w kategorii normą — przygotuj własne z danymi.

### Przepis 6. Strony renderowane JavaScriptem albo za zgodą cookies

Gdy wynik ma mało treści (kilkadziesiąt słów, brak H2), zapisz stronę po wyrenderowaniu i analizuj plik:

```bash
single-file https://konkurent.pl/oferta "$TMPDIR/konkurent.html"   # skill automatyzacja-przegladarki-i-pulpitu
copy-konkurencja --html "$TMPDIR/konkurent.html"
```

Test offline (sprawdzone): `copy-konkurencja --html /danaco-nexus/danaco-programs/tresci/warsztat-copy/testy/strona.html`
→ H1 „Espresso jak z kawiarni w 30 sekund”, pod H1 „Aroma 3000 mieli ziarna tuż przed parzeniem – Ty tylko
naciskasz jeden przycisk.”, CTA „Dodaj do koszyka”, liczby „Cena 1 299 zł, -20% tylko dziś”, claimy „Darmowa”,
„Najlepszy”, dowody „Ponad 12 000 zadowolonych klientów, ocena 4,8”.

### Przepis 7. Tabela porównawcza do briefu (JSON → CSV)

```bash
copy-konkurencja --plik konkurenci.txt --json > konk.json
python3 - <<'EOF'
import json, csv
d = json.load(open("konk.json"))
with open("konkurencja.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["url", "H1", "pod H1", "CTA", "słów", "FOG-PL", "claimy", "dowody"])
    for s in d["strony"]:
        if "blad" in s: continue
        w.writerow([s["url"], " | ".join(s["h1"]), s["hero_podtytul"], " | ".join(s["cta"][:5]),
                    s["slow_tresci_glownej"], s["fog_pl"], ", ".join(s["claimy"]), " · ".join(s["dowody_spoleczne"][:3])])
EOF
```

**Etyka i prawo**: teksty konkurencji to materiał do analizy. Nie kopiuj sformułowań, hasłem ani strukturą
nie naśladuj konkurenta tak, by wprowadzić w błąd co do pochodzenia (UZNK); porównania z konkurentem —
tylko zgodnie z zasadami reklamy porównawczej (skill `copy-prawo-reklamy`).

## 4. `copy-serp` — title i opis w wyniku wyszukiwania

### Miara i limity

Szerokość liczona metrykami Liberation Sans (metrycznie zgodny z Arialem, którego używa Google):
title 20 px — **600 px** komputer, **580 px** telefon (1 wiersz); opis 14 px — **920 px** komputer (2 wiersze),
**680 px** telefon. To przybliżenia narzędzi SEO — Google nie publikuje limitów i może przepisać title albo
dobrać własny fragment strony (częściej, gdy opis jest krótki, nie pasuje do zapytania albo powiela title).

Opcje: `--title`, `--meta`, `--fraza`, `--url-strony` (okruszki w podglądzie), `--html podglad.html`,
`--url https://…` (pobiera title i meta ze strony), `--csv strony.csv` (kolumny url,title,description; wykrywa
duplikaty title), `--warianty tytuly.txt`, `--json`.

### Przepis 8. Title, który się nie utnie (sprawdzone 01.10.2026)

```bash
printf 'Ekspres do kawy Aroma 3000 – espresso w 30 s | Kawa i Spółka\nEkspres do kawy Aroma 3000: cichy, 15 barów, młynek | Kawa i Spółka\nCichy ekspres do kawy z młynkiem – Aroma 3000\n' > tytuly.txt
copy-serp --warianty tytuly.txt --fraza "ekspres do kawy"
```

Wynik: wariant 1 — 60 znaków, **575 px**: mieści się (+25 px komputer, +5 px telefon); wariant 2 — 67 znaków,
**633 px**: ucięty („…młynek | Kawa i ...”); wariant 3 — 45 znaków, 441 px, zapas 159 px. Znaki mają różną
szerokość (m, w, W szerokie; i, l, t wąskie) — dlatego 60 znaków może się zmieścić, a 58 nie.

Zasady title:
- fraza na początku (narzędzie ostrzega, gdy dalej niż 30. znak), potem wyróżnik/korzyść, marka na końcu
  po „|” albo „–”;
- 50–60 znaków / ≤ 600 px; każdy title w serwisie inny (`--csv` wykrywa duplikaty);
- konkret zamiast przymiotników (15 barów, 30 s), bez upychania fraz („ekspres do kawy, ekspresy, ekspres
  ciśnieniowy…”).

### Przepis 9. Meta description z CTA przed obcięciem

```bash
copy-serp --title "Ekspres do kawy Aroma 3000 – espresso w 30 s | Kawa i Spółka" \
  --meta "Aroma 3000 parzy espresso w 30 s i spienia mleko jednym przyciskiem. Ciśnienie 15 barów, zbiornik 1,8 l, 2 lata gwarancji. Sprawdź cenę i zamów z darmową dostawą jutro." \
  --fraza "ekspres do kawy" --url-strony https://kawa.pl/ekspresy/aroma-3000 --html podglad.html
```

Wynik: opis 168 znaków, **1075 px** — ucięty na komputerze po „…Sprawdź cenę i ...”, na telefonie już po
„…zbiornik 1,8 l, ...”; uwaga: brak frazy „ekspres do kawy” w opisie (pogrubienie w wynikach dotyczy słów
z zapytania). Poprawka: fraza w pierwszym zdaniu, CTA przed ~680 px:

„Ekspres do kawy Aroma 3000: espresso w 30 s, spienianie jednym przyciskiem. Sprawdź cenę — dostawa jutro.
15 barów, 2 lata gwarancji.” → `copy-serp` (sprawdzone): 133 znaki, **868 px** — mieści się na komputerze
(+52 px), na telefonie ucięty dopiero po „…Sprawdź cenę — dostawa ...”: fraza i CTA są widoczne
wszędzie. Podgląd HTML (`podglad.html`) pokazuje wynik
komputer/telefon — wyślij klientowi do akceptacji. „Darmową dostawą” → warunki (`copy-claimy`).

### Przepis 10. Audyt title i opisów całego serwisu

```bash
advertools crawl https://klient.pl crawl.jl -l 1 -d klient.pl     # skill seo-tresc (pająk Scrapy)
/danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python -c "
import pandas as pd; d = pd.read_json('crawl.jl', lines=True)
d[['url','title','meta_desc']].rename(columns={'meta_desc':'description'}).to_csv('strony.csv', index=False)"
copy-serp --csv strony.csv --fraza "biuro rachunkowe" --json > serp-audyt.json
```

Python środowiska SEO ma pandas 3.0 (systemowy `python3` go nie ma). Priorytety poprawek: duplikaty title →
ucięte title stron z ruchem → brakujące opisy → opisy bez CTA → opisy bez frazy.

### Przepis 11. Podgląd jednej strony z sieci

```bash
copy-serp --url https://www.python.org
# title: 21 zn., 208 px … uwaga: title krótszy niż 30 znaków; opis 52 zn., 347 px; brak CTA
```

## 5. Przepis główny: brief SEO-copy w 30 minut

1. **Frazy i intencja**: `copy-podpowiedzi "FRAZA" --modyfikatory --zrodla google,bing --csv frazy.csv` →
   wybierz frazę główną (intencja zgodna z typem strony: produkt = transakcyjna/komercyjna, poradnik = informacyjna)
   i 5–10 fraz pobocznych; zbierz 6–10 pytań do FAQ.
2. **Konkurencja**: 3–5 stron z TOP wyników dla frazy głównej → `copy-konkurencja … --json`; zanotuj
   „stół” kategorii, wyróżniki, poziom FOG-PL, typy dowodów, długość treści.
3. **Pozycjonowanie**: obietnica główna = wolne miejsce + to, co klient naprawdę ma (dowód!).
4. **Struktura**: H1 (fraza + obietnica, skill `copy-slogany-naglowki`), H2 = kryteria wyboru i bóle z podpowiedzi,
   FAQ = pytania z podpowiedzi, CTA = czasowniki z `kolokacje oferta -w czas`.
5. **Title i opis**: `copy-serp --warianty …` → wariant mieszczący się w 600/920 px z frazą na początku i CTA.
6. **Kontrola po napisaniu**: skill `copy-redakcja` (styl, czytelność ≤ poziomu konkurencji, ton), `copy-claimy`,
   `copy-analiza --frazy "…" --title "…" --meta "…"` (gęstość fraz, obecność w 1. akapicie).

Szablon briefu (wypełnij):

```
Strona: …            Odbiorca: …            Intencja: …
Fraza główna: …      Frazy poboczne: …
Stół kategorii (nie wyróżnia): …
Wyróżniki konkurentów: …
Nasza obietnica (wolne miejsce + dowód): …
Bóle i pytania klientów (z podpowiedzi): …
H1: …   Title (≤ 600 px): …   Meta (CTA przed 680 px): …
Dowody: liczby, opinie, certyfikaty (źródła!): …
CTA: …               Ton (copy-ton --cel): …       Cel czytelności (FOG-PL): …
```

## 5a. Ściąga: intencja → typ strony → co napisać

| Intencja (z `copy-podpowiedzi`) | Typ strony | Co musi być w tekście | Nagłówek (przykład kierunku) |
|---|---|---|---|
| transakcyjna („cena”, „kup”, „promocja”) | karta produktu, cennik, landing promocji | cena brutto, dostępność, dostawa, CTA, dowody, najniższa cena z 30 dni przy obniżce | „Ekspres do kawy Aroma 3000 — dostawa jutro” |
| komercyjna („najlepszy”, „opinie”, „vs”, „jaki wybrać”) | poradnik zakupowy, porównanie, strona kategorii | kryteria wyboru, tabela porównań, rekomendacja dla segmentów, opinie | „Jaki ekspres do kawy wybrać do domu? 5 pytań przed zakupem” |
| informacyjna („jak”, „dlaczego”, „czy”) | artykuł, FAQ, baza wiedzy | odpowiedź w 1. akapicie, kroki, ilustracje, miękkie CTA do produktu | „Dlaczego ekspres nie spienia mleka? 4 przyczyny i naprawa” |
| lokalna („w pobliżu”, miasto) | strona usługi lokalnej, wizytówka | miasto w H1/title, adres, godziny, dojazd, opinie lokalne | „Biuro rachunkowe Kraków-Podgórze — 15 min od ronda Matecznego” |
| nawigacyjna (marka, sklep) | strona marki/sklepu | nazwa marki w title, szybka ścieżka do celu | „Kawa i Spółka — sklep z ekspresami i kawą” |

Zasada: **jedna strona — jedna intencja**. Strona produktu nie wygra frazy „jak odkamienić ekspres”, a artykuł
nie wygra frazy „ekspres do kawy cena” — rozdziel treści i połącz je linkami.

## 6. Integracja z innymi programami serwera

- `advertools`, `trafilatura`, `osadzenia-pl` (skill `seo-tresc`) — crawl, treść główna, grupowanie fraz.
- `slowa-kluczowe`, `yake` — frazy z gotowego tekstu (czy tekst pokrywa frazy z briefu).
- `searchconsole` — prawdziwe zapytania i pozycje witryny klienta (gdy jest dostęp).
- `single-file`, Playwright — zapis stron dynamicznych do `copy-konkurencja --html`.
- `copy-analiza` (skill `copywriting`) — gęstość fraz w gotowym tekście, title/meta w znakach.
- `kolokacje`, `synonimy` (skill `copy-slowo`) — naturalne wplecenie fraz w tekst.
- `copy-claimy` (skill `copy-prawo-reklamy`) — claimy z opisów i title.

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `copy-podpowiedzi`: komunikaty „błąd” na stderr | limit zapytań źródła, brak sieci | odczekaj, mniej opcji (`--bez-pytan`), inne źródło; pamięć podręczna 7 dni |
| mało fraz | fraza zbyt długa/niszowa | skróć frazę bazową, dodaj `--abc` |
| frazy z literówkami/bez ogonków | tak piszą użytkownicy | zachowaj jako sygnał języka; w tekście pisz poprawnie |
| intencja „ogólna” dla oczywistej frazy | reguły słownikowe | klasyfikuj ręcznie przy briefie |
| `copy-konkurencja`: mało treści | strona renderowana JavaScriptem, ściana zgód | `single-file` / Playwright → `--html` |
| błąd 403/429 | ochrona antybotowa | zapisz stronę w przeglądarce; nie obchodź zabezpieczeń |
| `copy-serp` title 0 px przy `--url` | strona bez `<title>` w HTML przed JS | sprawdź źródło strony; podaj `--title` ręcznie |
| title mieści się, a Google i tak go zmienia | Google przepisuje title niepasujące do treści/zapytania | title zgodny z H1 i treścią, bez upychania fraz |

## 8. Checklista badania

- [ ] Fraza główna i intencja zgodne z typem strony; 5–10 fraz pobocznych.
- [ ] 6–10 pytań klientów do FAQ (z podpowiedzi).
- [ ] 3–5 konkurentów przeanalizowanych: stół kategorii, wyróżniki, dowody, poziom FOG-PL.
- [ ] Obietnica główna zajmuje wolne miejsce i ma dowód.
- [ ] Title ≤ 600 px z frazą na początku; opis z CTA przed 680 px, bez duplikatów.
- [ ] Podgląd SERP zaakceptowany (HTML).

## 9. Licencje i zasady korzystania z danych

- Podpowiedzi wyszukiwarek pobierane z publicznych końcówek autouzupełniania (bez kont i kluczy), z opóźnieniem
  między zapytaniami i pamięcią podręczną — do badań, nie do masowego scrapingu.
- trafilatura (Apache-2.0), lxml (BSD), fonttools (MIT), Liberation Sans (SIL OFL 1.1).
- Treści stron konkurencji: prawa autorskie właścicieli — analiza, bez kopiowania.
