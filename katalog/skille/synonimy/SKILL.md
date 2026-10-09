---
name: synonimy
description: "synonimy podaje synonimy polskie ze Słowosieci 4.2, Wikisłownika i tezaurusa OpenOffice naraz, odmienione do formy słowa z tekstu (szybkiego do błyskawicznego), z częstością w skali Zipfa, rejestrem (potocznie, książkowo) i emocją; ma wyrazy węższe (konkret zamiast ogólnika), szersze i antonimy do kontrastu. Działa lokalnie, w ułamku sekundy. Sięgaj po ten skill, gdy zlecenie brzmi: znajdź synonim, to słowo się powtarza w tekście, mocniejszy przymiotnik, zamiennik ogólnika typu oferta lub rozwiązanie, antonim do hasła kontrastowego, słowo w innym rejestrze. Prosty tezaurus bez odmiany to tezaurus, odmiana fraz to odmiana, połączenia wyrazowe to kolokacje."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program synonimy: warsztat-copy Danaco; dane: plWordNet, Wikisłownik CC BY-SA 3.0, mythes-pl LGPL-2.1, Morfeusz 2 BSD-2-Clause, wordfreq Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie synonimy; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0455
  program: synonimy
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# synonimy — zamiennik, konkret i siła słowa w tekście po polsku

## 1. Do czego służy i kiedy go użyć

Tekst reklamowy wygrywa słowem: konkretnym zamiast ogólnego, częstym zamiast książkowego, poprawnie odmienionym.
`synonimy` odpowiada na pytanie „jakim słowem to zastąpić?”. Łączy trzy słowniki naraz (Słowosieć 4.2, Wikisłownik i
tezaurus OpenOffice), grupuje wynik według znaczeń z definicją i przykładem, odmienia synonimy do formy słowa z tekstu i
podaje przy każdym wyrazie częstość, rejestr i emocję.

Użyj `synonimy`, gdy:

- słowo powtarza się w tekście i potrzebny jest zamiennik w tej samej formie gramatycznej;
- trzeba zamienić ogólnik („oferta”, „produkt”, „rozwiązanie”, „usługa”) na konkret, czyli wyraz węższy;
- potrzebne jest mocniejsze albo częstsze słowo zamiast „bardzo dobry” lub „duży”;
- ton tekstu wymaga innego rejestru (potocznie, neutralnie, książkowo);
- hasło ma opierać się na kontraście, więc potrzebny jest antonim.

Wejściem jest słowo w dowolnej formie albo fraza; wyjściem tekst albo JSON (`--json`). Program działa lokalnie, więc
tekst klienta nie wychodzi z serwera.

## 2. Kiedy innego programu

| Pytanie | Program |
|---|---|
| prosty tezaurus bez odmiany | `tezaurus` |
| odmiana fraz przez przypadki, liczebniki, wołacz | `odmiana` |
| z czym łączy się słowo, czy połączenie jest naturalne | `kolokacje` |
| rymy, rytm, slogany | skill `copy-slogany-naglowki` |
| redakcja całego tekstu, powtórzenia, styl | skill `copy-redakcja` |
| pisownia i interpunkcja | `languagetool` |
| frazy, o które pytają klienci w Google | skill `copy-seo-badanie` |
| relacje Słowosieci, których `synonimy` nie pokazuje (meronimia, role) | `python-tekst-pl` |

## 3. Instalacja, ścieżki i wersja

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/synonimy` |
| wersja | 1.0 (warsztat-copy z 1 października 2026) |
| program | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/` (`synonimy.py`, biblioteka `copylib/`) |
| środowisko | uv, Python 3.12, morfeusz2 1.99.15, wordfreq 3.1.1 |
| dane | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/dane` (tylko do odczytu) |
| test działania | `synonimy szybki --json >/dev/null` |
| czas zapytania | około 0,3 s |

Zależności: Morfeusz 2, Słowosieć 4.2, Wikisłownik, mythes-pl, wordfreq. Źródła, rozmiary danych, skala Zipfa i licencje:
`references/zrodla-dane-i-licencje.md`.

## 4. Opcje

| Opcja | Działanie |
|---|---|
| `SŁOWO` | dowolna forma; gdy nie jest formą podstawową, synonimy wracają w tej samej formie |
| `--forma F` | wymusza formę wzorcową (podajesz lemat, a chcesz formę z tekstu) |
| `--pos rzecz\|czas\|przym\|przysł` | tylko jedna część mowy (słowa wieloznaczne: „dobry”, „lekko”) |
| `--min-zipf N` | odrzuca wyrazy rzadsze niż N (domyślnie 2,0; dla tekstów B2C ustaw 3) |
| `--bez-rejestru "książk.,specj.,daw."` | odrzuca wyrazy z podanymi kwalifikatorami |
| `--wezsze` | wyrazy węższe (hiponimy): konkret zamiast ogólnika |
| `--szersze` | wyrazy szersze (hiperonimy) |
| `--limit N` | długość list |
| `--json` | wynik maszynowy |

Przykłady z rejestru programu: `synonimy szybkiego --limit 8` (synonimy w formie dopełniacza), `synonimy oferta --wezsze`,
`synonimy tani --bez-rejestru "książk.,daw."`.

## 5. Jak czytać wynik

Wynik jest pogrupowany znaczeniami Słowosieci, z definicją i przykładem. To najważniejsza cecha: synonim pasuje do
znaczenia, a nie do słowa. Przy każdym wyrazie stoją znaczniki:

| Znacznik | Znaczenie |
|---|---|
| `[pot.]`, `[książk.]` i inne kwalifikatory | rejestr występujący w co najmniej 60% znaczeń słowa |
| `[+0.5]` | emocja od −1 do +1 z plWordNet-emo |
| `[rzadkie]` | słowo rzadsze niż Zipf 3 |
| nawias po wyrazie, na przykład `błyskawicznej (błyskawiczny)` | forma z tekstu i lemat, z którego ją odmieniono |

Grupy w wyniku: synonimy, wyrazy bliskoznaczne, silniejsze i słabsze, antonimy, węższe i szersze, a pod spodem
synonimy z Wikisłownika i z tezaurusa. Skala Zipfa: 7 to „i, w”, 6 to „dom, czas”, 5 to „kawa, oferta”, 4 to „ekspres,
rabat”, 3 to „aromatyczny”. W tekstach dla szerokiego odbiorcy celuj w słowa z Zipf co najmniej 3,5.

## 6. Metoda wyboru zamiennika

Kryteria w tej kolejności:

1. **Znaczenie.** Czytaj definicję przy znaczeniu Słowosieci. Synonim z innego znaczenia zepsuje zdanie.
2. **Siła i emocja.** Błyskawiczny jest silniejszy niż szybki, a ten niż sprawny; znacznik emocji pomaga wybrać ciepłe słowo
   w ciepłym tonie.
3. **Częstość.** Klient musi znać słowo (Zipf co najmniej 3,5 dla B2C).
4. **Rejestr.** Potoczne w B2B jest ryzykowne, książkowe w B2C bywa sztywne.
5. **Połączenie.** Sprawdź, czy polszczyzna tak mówi: `kolokacje RZECZOWNIK -w przym`.

Przykład: w zdaniu „Szybki serwis to podstawa. Dzięki szybkiej diagnozie…” powtarza się „szybki”. `synonimy szybkiej` zwraca
dla znaczenia „taki, który trwa krótko” między innymi „prędkiej” (rzadkie i archaiczne w reklamie), „sprawnej [+0.68]” i
„błyskawicznej [+0.5]”. Wybór: „Dzięki błyskawicznej diagnozie…”. „Żywej” odpada, bo oznacza coś innego.

## 7. Przepisy

Wszystkie przepisy uruchamiane używają programu `synonimy` na danych serwera. Oczekiwane wartości pochodzą z wyników
sprawdzonych 1 października 2026.

**Przepis 1. Test działania programu**

```bash przepis
synonimy szybki --json >/dev/null && echo dziala
# oczekiwane: dziala
```

**Przepis 2. Zamiennik powtórzonego słowa w formie z tekstu**

```bash przepis
synonimy szybkiej --limit 8
# oczekiwane: błyskawicznej (błyskawiczny)
```

Program sam odmienił synonimy do formy „szybkiej” (dopełniacz, celownik i miejscownik liczby pojedynczej rodzaju
żeńskiego).

**Przepis 3. Konkret zamiast ogólnika: wyrazy węższe**

```bash przepis
synonimy oferta --wezsze --limit 8
# oczekiwane: okazja
```

Zasada: nazwij rzecz, którą klient może zobaczyć. „Nasza oferta” zamień na „Menu degustacyjne na 6 dań”, a „produkty do
pielęgnacji” na „krem nawilżający, serum z witaminą C, tonik”. Liczby i nazwy dopisujesz z briefu.

**Przepis 4. Mocniejsze słowo zamiast „bardzo”**

```bash przepis
synonimy "bardzo dobry"
# oczekiwane: świetny
# oczekiwane: idealny
```

Słowa „idealny”, „perfekcyjny” i „najlepszy” to claimy: sprawdź je w skillu `copy-prawo-reklamy`. Mocne słowo musi mieć
pokrycie w produkcie.

**Przepis 5. Zamiennik przymiotnika „duży”**

```bash przepis
synonimy duży --limit 10
# oczekiwane: ogromny
```

**Przepis 6. Ton: potoczne i pospolite synonimy słowa „pieniądz”**

```bash przepis
synonimy pieniądz --limit 10
# oczekiwane: kasa
# oczekiwane: forsa
```

Wikisłownik podaje „kasa”, „forsa [pot.]” i „hajs [posp.]”, a tezaurus „kapitał”, „finanse”, „środek płatniczy”.

**Przepis 7. Odrzucenie rejestru potocznego**

```bash przepis
synonimy kupić --bez-rejestru "pot.,posp."
# oczekiwane: nabyć
```

Mapa decyzji: B2C swobodnie dopuszcza potoczne, B2B i finanse wymagają słów neutralnych, luksus używa wyrazów rzadszych,
ale nie urzędowych („nabyć” tak, „dokonać zakupu” nigdy).

**Przepis 8. Jedna część mowy dla słowa wieloznacznego**

```bash przepis
synonimy tani --pos przym --limit 10
# oczekiwane: niedrogi
```

„Tani” w reklamie bywa odbierany jako „kiepski”: słownik wskazuje dwa znaczenia (niska cena i niska wartość).
Bezpieczniej: „niedrogi”, „w dobrej cenie” albo konkretna kwota.

**Przepis 9. Antonim do hasła kontrastowego**

```bash przepis
synonimy skomplikowany --limit 6
# oczekiwane: nieskomplikowany
```

**Przepis 10. Antonim przymiotnika „hałaśliwy”**

```bash przepis
synonimy hałaśliwy --limit 6
# oczekiwane: cichy
```

Nagłówki kontrastowe działają, bo pokazują przejście z bólu do korzyści: „Zamiast hałaśliwego kompresora, cichy szept:
39 dB”. Antonim podpowiada oś kontrastu, a konkret robi resztę.

**Przepis 11. Wynik maszynowy w formacie JSON**

```bash przepis
synonimy szybki --json | python3 -c "import json,sys; json.load(sys.stdin); print('json-poprawny')"
# oczekiwane: json-poprawny
```

**Przepis 12. Słowo, którego program nie zna**

```bash przepis
synonimy qwertyuiop 2>&1 | head -n 2
# oczekiwane: brak synonimów
```

Przyczyny takiego komunikatu: forma nieznana, nazwa własna albo literówka. Podaj formę podstawową albo ustaw
`--min-zipf 0`.

**Przepis 13. Czas zapytania**

```bash przepis
czas_start=$(date +%s)
synonimy szybki --limit 5 >/dev/null
czas_koniec=$(date +%s)
[ $((czas_koniec - czas_start)) -lt 5 ] && echo szybko
# oczekiwane: szybko
```

Zapytanie trwa około 0,3 s, więc nadaje się do użycia w pętli po liście słów.

**Przepis 14. Kilka zamienników dla tej samej formy**

```bash przepis
synonimy szybkiej --limit 8
# oczekiwane: sprawnej (sprawny)
# oczekiwane: prędkiej (prędki)
```

Pierwszy wynik z listy nie musi być najlepszy. „Prędkiej” jest rzadkie i archaiczne w reklamie, „sprawnej” ma ciepłą
emocję, ale znaczy trochę coś innego (sprawność wykonania).

**Przepis 15. Mocne przymiotniki w wymiarze wielkości**

```bash przepis
synonimy duży --limit 10
# oczekiwane: potężny
# oczekiwane: gigantyczny
```

Tezaurus daje stopniowanie: wielki, ogromny, spory, znaczący, potężny, znaczny, gigantyczny, kolosalny. W tekstach o
produkcie wybieraj stopień zgodny z faktem; „gigantyczny” przy zwykłej wielkości jest przesadą.

**Przepis 16. Drugie znaczenie słowa „tani”**

```bash przepis
synonimy tani --pos przym --limit 10
# oczekiwane: komplementy
```

Wynik zawiera definicję znaczenia o niskiej wartości z przykładem „tanie komplementy”. To ostrzeżenie: w reklamie „tani” bywa
odbierany jako „kiepski”.

**Przepis 17. Liczba mnoga na wejściu daje liczbę mnogą w wyniku**

```bash przepis
synonimy pieniądze --limit 10
# oczekiwane: kasy
```

Przy rzeczownikach niepoliczalnych podawaj formę podstawową („pieniądz”), bo inaczej synonimy wrócą w liczbie mnogiej.

**Przepis 18. Wyrazy węższe dla napoju i obuwia**

```bash przepis
[ "$(synonimy napój --wezsze --limit 15 | grep -c .)" -gt 0 ] && echo napoj-niepusty
[ "$(synonimy obuwie --wezsze | grep -c .)" -gt 0 ] && echo obuwie-niepuste
# oczekiwane: napoj-niepusty
# oczekiwane: obuwie-niepuste
```

Wyrazy węższe pokazują, na jakie konkrety rozpisać ogólnik. Liczby i nazwy dopisujesz z briefu.

**Przepis 19. Wynik JSON zawiera te same słowa co tekst**

```bash przepis
synonimy pieniądz --json | grep -c "kasa" | awk '{ print ($1 > 0) ? "kasa-w-json" : "brak" }'
# oczekiwane: kasa-w-json
```

## 8. Zastosowania w tekście

### 8.0. Przykłady przekształceń zdań

| Przed | Po | Użyte rozstrzygnięcie |
|---|---|---|
| Szybki serwis to podstawa. Dzięki szybkiej diagnozie… | Szybki serwis to podstawa. Dzięki błyskawicznej diagnozie… | zamiennik w tej samej formie z `synonimy szybkiej` |
| Nasza oferta jest bardzo dobra. | Menu degustacyjne na 6 dań. | wyraz węższy zamiast ogólnika, liczba z briefu |
| Produkty do pielęgnacji skóry. | Krem nawilżający, serum z witaminą C, tonik. | `synonimy produkt --wezsze` i konkrety z briefu |
| Hałaśliwy kompresor. | Zamiast hałaśliwego kompresora, cichy szept: 39 dB. | antonim z `synonimy hałaśliwy` plus liczba |
| bardzo dobry wynik | świetny wynik | `synonimy "bardzo dobry"`, po kontroli claimu |

### 8.0.1. Procedura: zamiana powtórzeń w całym tekście

1. Zapisz tekst do pliku i wskaż powtórzenia programem `copy-styl` (skill `copy-redakcja`).
2. Dla każdego powtarzającego się słowa zapisz jego formę w poszczególnych miejscach (inna forma wymaga innego wywołania).
3. Dla każdej formy uruchom `synonimy FORMA --limit 8` i wybierz zamiennik według kryteriów z sekcji 6.
4. Zamień tylko część powtórzeń: pierwsze zostaw, kolejne zróżnicuj. Powtórzenie świadome (fraza SEO, marka) zostaje.
5. Przeczytaj zdania na głos: zamiennik ma brzmieć naturalnie, nie jak słownikowy.
6. Uruchom `copy-styl` ponownie i porównaj ocenę.
7. Zapisz w raporcie zamienione słowa i uzasadnienie wyboru (znaczenie, siła, częstość, rejestr).

### 8.0.2. Czego nie robić

- Nie wstawiaj pierwszego synonimu z listy bez czytania definicji znaczenia.
- Nie używaj wyrazów oznaczonych `[rzadkie]` w tekstach dla szerokiego odbiorcy bez świadomej decyzji.
- Nie podmieniaj słów z claimów prawnych (na przykład „bezpłatny”, „gratis”) bez sprawdzenia przepisów.
- Nie mieszaj rejestrów w jednym akapicie (potoczne obok urzędowego).
- Nie zamieniaj nazw własnych ani marek: program ich nie zna.
- Nie zakładaj, że synonim ma tę samą siłę emocji: sprawdź znacznik `[+…]`.
- Nie kopiuj definicji i przykładów z Wikisłownika do publikacji bez atrybucji (CC BY-SA 3.0).

### 8.0.3. Dodatkowe pytania

**Dlaczego dla „szybkiej” program zwraca „prędkiej”?**
Słowosieć zawiera archaiczne wyrazy. Dlatego wybór należy do copywritera: znacznik `[rzadkie]` i Zipf pomagają go ocenić.

**Co zrobić, gdy potrzebny jest synonim frazy?**
Podaj frazę w cudzysłowie, na przykład `synonimy "bardzo dobry"`. Dla fraz rzeczownikowych, które trzeba odmienić, użyj `odmiana`.

**Jak połączyć wyniki z kilku słów?**
Uruchom program w pętli po liście i zapisz wyniki jako JSON (`--json`); następnie połącz je skryptem.

**Jak ograniczyć wynik do słów, które klient zna?**
`--min-zipf 3.5` odrzuca rzadkie wyrazy.

### 8.0.4. Dalsze zastosowania

Poniższe podsekcje opisują typowe czynności redakcyjne, w których `synonimy` jest narzędziem pomocniczym:

- zamiana powtórzeń w oknie kilkudziesięciu słów (sekcja 8.1);
- zamiana ogólników na konkrety (sekcja 8.2);
- usuwanie słów zużytych w reklamie (sekcja 8.3);
- dobór zamiennika według zlecenia (sekcja 8.4).

### 8.1. Powtórzenie w oknie kilkudziesięciu słów

1. Znajdź powtarzające się słowo (program `copy-styl` z skilla `copy-redakcja` wskazuje je z lematem).
2. Uruchom `synonimy LEMAT --forma FORMA_Z_TEKSTU`, żeby dostać zamienniki w tej samej formie.
3. Wybierz według kryteriów z sekcji 6, nie pierwszy z listy.
4. Zamień w tekście i uruchom `copy-styl` ponownie: ocena powinna wzrosnąć.

### 8.2. Ogólnik na konkret

Ogólniki to najczęstsza wada tekstów sprzedażowych. Dla każdego ogólnika uruchom `synonimy OGÓLNIK --wezsze` i rozpisz go na
rodzaje, które klient widzi: „oferta” na menu, kartę, okazję; „napój” na konkretne napoje (`synonimy napój --wezsze --limit 15`);
„obuwie” na rodzaje obuwia (`synonimy obuwie --wezsze`).

### 8.3. Słowa zużyte w polskiej reklamie

| Zużyte | Co zrobić |
|---|---|
| kompleksowy, kompleksowo | wymień trzy elementy zakresu (`synonimy usługa --wezsze`) |
| innowacyjny, nowoczesny | podaj fakt: rok, patent, pierwszy w Polsce (z dowodem) |
| profesjonalny, wysokiej jakości | podaj dowód: lata, liczbę klientów, normę, materiał |
| szeroki wachlarz, szeroka gama | podaj liczbę pozycji i kategorie |
| wyjątkowy, unikalny | napisz, czym konkretnie się różni |
| rozwiązanie | nazwa produktu albo efekt |
| dedykowany | przeznaczony dla, osobny, własny |

### 8.4. Scenariusze zleceń

| Zlecenie | Polecenie |
|---|---|
| „zamiennik słowa w tej samej formie” | `synonimy SŁOWO_Z_TEKSTU --limit 8` |
| „zamiast oferty konkret” | `synonimy oferta --wezsze` |
| „mocniejszy przymiotnik” | `synonimy "bardzo PRZYMIOTNIK"` |
| „bez potocznych” | `synonimy SŁOWO --bez-rejestru "pot.,posp."` |
| „tylko słowa, które klient zna” | `synonimy SŁOWO --min-zipf 3.5` |
| „przeciwieństwo do hasła” | `synonimy SŁOWO`, grupa antonimów |
| „wynik do skryptu” | `synonimy SŁOWO --json` |

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `brak synonimów dla „…”` | forma nieznana, nazwa własna, literówka | forma podstawowa; `--min-zipf 0` |
| synonim „nie pasuje” | inne znaczenie | czytaj definicję znaczenia; użyj `--pos` |
| synonim bez formy w nawiasie | wyraz wielowyrazowy z tezaurusa albo brak formy w SGJP | odmień ręcznie: `odmiana "…" -p …` |
| liczba mnoga zamiast pojedynczej | wejście w liczbie mnogiej (`pieniądze`) | przy rzeczownikach niepoliczalnych podaj formę podstawową |
| słowo zbyt rzadkie w tekście dla klienta | pierwszy wynik z tezaurusa | `--min-zipf 3` lub `3.5` |
| zbyt sztywny ton | wyraz książkowy | `--bez-rejestru "książk.,urz."` |
| claim prawny w zamienniku | „idealny”, „najlepszy” | sprawdź w skillu `copy-prawo-reklamy` |
| `brak danych: …sqlite` | brak dostępu do katalogu danych | uprawnienia i ścieżka; zmienna `WARSZTAT_COPY` |

## 10. Weryfikacja wyniku

1. Zamiennik pasuje do znaczenia w zdaniu (definicja ze Słowosieci).
2. Forma gramatyczna zgadza się z formą oryginału.
3. Zipf wyrazu co najmniej 3 (3,5 dla B2C), chyba że rzadkość jest świadomą decyzją.
4. Rejestr zgodny z tonem marki.
5. Połączenie z sąsiednimi słowami jest naturalne (`kolokacje`).
6. Mocne słowa (idealny, najlepszy) mają pokrycie w produkcie i przeszły kontrolę claimów.
7. Po zamianie tekst został ponownie sprawdzony (`copy-styl`).

## 11. Pytania, które padają najczęściej

**Czy muszę podawać formę podstawową?**
Nie. Podaj słowo w formie z tekstu, a synonimy wrócą w tej samej formie.

**Skąd program wie, które znaczenie wybrać?**
Nie wie: grupuje wynik według znaczeń i podaje definicje. Wybór należy do Ciebie.

**Czym różni się od `tezaurus`?**
`tezaurus` daje sam słownik mythes bez odmiany. `synonimy` łączy trzy słowniki, odmienia wynik i dodaje częstość, rejestr i
emocję.

**Czy tekst klienta wychodzi z serwera?**
Nie. Program działa lokalnie, bez kluczy API.

**Jak sprawdzić, czy synonim jest w polszczyźnie naturalny?**
`kolokacje RZECZOWNIK -w przym`: silna kolokacja oznacza typowe połączenie, brak oznacza kalkę.

## 12. Łączenie z innymi programami

- `odmiana`: odmiana fraz, gdy synonim jest wielowyrazowy albo bez formy w nawiasie.
- `kolokacje`: kontrola, czy połączenie jest naturalne, oraz przymiotniki do rzeczowników.
- `tezaurus`: sam słownik mythes.
- `czytelnosc`: słowa trudne i rzadkie, które `synonimy` zastępuje przy `--min-zipf 3.5`.
- `copy-styl`: wskazuje powtórzenia i słowa zużyte, a stąd trafia się tutaj po zamiennik.
- `bielik`: warianty tekstu lokalnym modelem polskim, które potem sprawdza się tym skillem.

## 13. Licencja programu

Dane: Słowosieć (plWordNet) 4.2 na licencji plWordNet, która dopuszcza użycie komercyjne; Wikisłownik na CC BY-SA 3.0;
tezaurus mythes-pl na LGPL-2.1; Morfeusz 2 i SGJP na BSD-2-Clause; wordfreq na Apache-2.0. Przy publikowaniu fragmentów
danych słownikowych podaj źródło. W samych tekstach reklamowych korzystasz z wiedzy o języku, a nie z utworu.

## 14. Pliki paczki

- `references/zrodla-dane-i-licencje.md` — sięgnij, gdy trzeba ustalić pochodzenie synonimu, interpretować skalę Zipfa i znaczniki rejestru, sprawdzić licencje danych albo zdiagnozować brak danych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `synonimy` · danaco-id-0455 · plik `SKILL.md`
