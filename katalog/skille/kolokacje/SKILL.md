---
name: kolokacje
description: "kolokacje pokazuje, z czym łączy się polskie słowo: przymiotniki, czasowniki, dopełnienia i przysłówki z korpusu FineWeb-2 liczącego miliard słów, z miarą logDice, a także kolokacje i frazeologię z Wikisłownika oraz zdania-przykłady (konkordancje z wyrażeniami regularnymi). Pomaga pisać naturalnie brzmiące teksty i wychwytywać kalki. Sięgaj po ten skill, gdy zlecenie brzmi: jakie przymiotniki pasują do produktu, naturalne połączenia czasownik z rzeczownikiem w wezwaniu do działania, frazeologizmy i związki do hasła, jak ludzie piszą o produkcie, czy to połączenie jest po polsku. Synonimy daje synonimy, odmianę fraz odmiana, a rymy do sloganów rymy."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program kolokacje: warsztat-copy Danaco; dane: FineWeb-2 ODC-BY 1.0, Wikisłownik CC BY-SA 3.0, Morfeusz 2 BSD-2-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie kolokacje; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0408
  program: kolokacje
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# kolokacje — słowa, które do siebie pasują

## 1. Do czego służy i kiedy go użyć

`kolokacje` odpowiada na pytanie „z czym łączy się to słowo?”. Wyszukuje w bazie 3,22 mln kolokacji z korpusu
FineWeb-2 (około 1,06 mld słów polskiego internetu) przymiotniki, czasowniki, dopełnienia i przysłówki, ocenia siłę
związku miarą logDice, dodaje kolokacje i związki frazeologiczne z Wikisłownika oraz pokazuje prawdziwe zdania
(konkordancje). Dzięki temu tekst brzmi tak, jak piszą Polacy, a nie jak kalka.

Użyj `kolokacje`, gdy:

- trzeba dobrać przymiotniki do produktu (aromatyczna kawa, wygodne buty);
- trzeba znaleźć naturalne połączenia czasownik z rzeczownikiem, na przykład w wezwaniu do działania;
- hasło ma opierać się na frazeologizmie albo grze słów;
- trzeba sprawdzić, jak ludzie piszą o produkcie (konkordancje, metafory klientów);
- trzeba ocenić, czy połączenie wyrazowe w tekście jest naturalne, czy jest kalką.

Wejście: słowo w dowolnej formie albo wyrażenie do konkordancji. Wyjście: listy kolokacji albo JSON. Program działa
lokalnie, więc tekst klienta nie wychodzi z serwera.

## 2. Kiedy innego programu

| Pytanie | Program |
|---|---|
| jakim słowem zastąpić | `synonimy` |
| odmiana fraz, liczebniki, wołacz | `odmiana` |
| rymy, rytm, slogany | skill `copy-slogany-naglowki` |
| redakcja całego tekstu | skill `copy-redakcja` |
| pisownia i interpunkcja | `languagetool` |
| frazy, o które pytają klienci w Google | skill `copy-seo-badanie` |
| metodyka całego tekstu (brief, AIDA, PAS) | skill `copywriting` |
| analiza morfologiczna słów | `python-tekst-pl` |

## 3. Instalacja, ścieżki i wersja

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/kolokacje` |
| wersja | 1.0 (warsztat-copy z 1 października 2026) |
| program | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/` (`kolokacje.py`, biblioteka `copylib/`) |
| dane | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/dane` (tylko do odczytu) |
| test działania | `kolokacje kawa -w przym --limit 3 >/dev/null` |
| czas zapytania | około 0,1 s |

Zależności: FineWeb-2 pol_Latn (ODC-BY), Wikisłownik (CC BY-SA), Morfeusz 2. Dane, miara logDice i licencje:
`references/dane-logdice-i-baza.md`.

## 4. Opcje

| Opcja | Działanie |
|---|---|
| `SŁOWO` | słowo w dowolnej formie; wynik dotyczy jego lematu |
| `-w przym` | przymiotniki przed i po rzeczowniku: cechy produktu, opisy sensoryczne |
| `-w czas` | czasowniki, z którymi słowo łączy się jako dopełnienie: wezwania do działania, korzyści |
| `-w dop` | rzeczownik z dopełniaczem w obie strony: nazwy i frazy |
| `-w przysł` | przysłówki z przymiotnikiem lub czasownikiem: intensyfikacja |
| `-w rzecz` | dla przymiotnika lub czasownika: rzeczowniki, z którymi się łączy |
| `--limit N` | liczba wyników na grupę |
| `--frazeologia` | związki frazeologiczne i kolokacje z Wikisłownika |
| `--konkordancja N` | N zdań z korpusu zawierających wyrażenie (także wyrażenie regularne) |

Przykłady z rejestru programu: `kolokacje kawy -w przym`, `kolokacje oferta -w czas`, `kolokacje okazja --frazeologia`,
`kolokacje "świeżo palon" --konkordancja 15`.

## 5. Jak czytać wynik

Wiersz ma postać `wyraz (logDice; n)`. **logDice** (0–14) mierzy siłę związku niezależnie od częstości: powyżej 7 to silna
kolokacja (typowe połączenie), 5–7 typowe, poniżej 4 luźne. **n** to liczba wystąpień w korpusie. Pod listą stoi „np.:”
z najczęstszą formą połączenia. Szczegóły i tabele bazy: `references/dane-logdice-i-baza.md`.

### 5.1. Progi logDice i decyzje

| logDice | Ocena | Decyzja w tekście |
|---|---|---|
| powyżej 7 | silna kolokacja, typowe połączenie | bezpieczny wybór, brzmi naturalnie |
| 5 do 7 | typowe połączenie | dobry wybór, mniej oczywisty |
| 4 do 5 | umiarkowane | używaj świadomie, sprawdź konkordancję |
| poniżej 4 | luźne | zwykle kalka albo świeżość; sprawdź, czy to decyzja |

Przy równych wartościach logDice wybierz połączenie o większym n: jest lepiej udokumentowane w korpusie. Przy ocenie listy
patrz też na „np.:” pod wynikiem, bo pokazuje najczęstszą formę połączenia, a więc szyk i końcówki, których używają piszący.

### 5.2. Różnica między `kolokacje`, `synonimy` i `odmiana`

| Program | Co sprawdza | Kiedy |
|---|---|---|
| `synonimy` | znaczenie i siłę słowa | zamiana słowa, które się powtarza lub jest zbyt ogólne |
| `kolokacje` | czy słowo pasuje do sąsiadów | wybór przymiotnika, czasownika, frazeologizmu, kontrola kalki |
| `odmiana` | poprawność formy gramatycznej | szablony, liczebniki, wołacz |

Typowa kolejność: najpierw `synonimy` (znaczenie), potem `kolokacje` (połączenie), na końcu `odmiana` (forma).

Wszystkie trzy programy działają lokalnie, bez kluczy API, na tych samych danych warsztatu copy, więc można je wywoływać
w jednym skrypcie. Czas pojedynczego zapytania to ułamek sekundy: około 0,1 s dla `kolokacje`, około 0,3 s dla
`synonimy` i `odmiana`.

## 6. Przepisy

Wszystkie przepisy uruchamiane używają programu `kolokacje` na danych serwera. Oczekiwane wartości pochodzą z wyników
sprawdzonych 1 października 2026.

**Przepis 1. Test działania programu**

```bash przepis
kolokacje kawa -w przym --limit 3 >/dev/null && echo dziala
# oczekiwane: dziala
```

**Przepis 2. Opis sensoryczny produktu: przymiotniki do słowa „kawa”**

```bash przepis
kolokacje kawy -w przym --limit 12
# oczekiwane: poranny
# oczekiwane: aromatyczny
# oczekiwane: ziarnisty
```

Przymiotniki z pozycji „przed” opisują doświadczenie (poranna, aromatyczna, mocna) i są materiałem na nagłówek i lead.
Przymiotniki z pozycji „po” to kategorie (kawa ziarnista, rozpuszczalna) i są materiałem na nazwy kategorii, filtry sklepu
i frazy SEO: „kawa ziarnista” jest kategorią, a „ziarnista kawa” brzmi jak opis.

**Przepis 3. Kosmetyki: przymiotniki do słowa „krem”**

```bash przepis
kolokacje krem -w przym
# oczekiwane: nawilżający
```

Wynik zawiera między innymi regenerujący, odżywczy, przeciwzmarszczkowy, lekki, gęsty i delikatny, a po rzeczowniku
ochronny, przeciwsłoneczny i pielęgnacyjny. Wikisłownik dodaje „krem na noc” i „z kwasem hialuronowym”.

**Przepis 4. Obuwie: przymiotnik najsilniej oceniający**

```bash przepis
kolokacje buty -w przym
# oczekiwane: wygodne
```

Wniosek copywriterski: „wygodne” to najsilniejszy przymiotnik oceniający przed rzeczownikiem, bo klienci piszą o wygodzie.
Nagłówek kategorii, który mówi o wygodzie konkretem („wkładka 8 mm z pianki memory”), trafia w język klientów.

**Przepis 5. Czasowniki do wezwania do działania**

```bash przepis
kolokacje oferta -w czas --limit 10
# oczekiwane: sprawdzić
# oczekiwane: skorzystać
```

Wezwanie brzmi naturalnie, gdy używa czasownika, który naprawdę łączy się z rzeczownikiem: „Sprawdź ofertę” (logDice 8,2)
i „Skorzystaj z oferty” (7,3) są naturalne, a „Odkryj ofertę” jest rzadsze. Rzadsze może być świeższe, ale niech to będzie
decyzja, nie przypadek.

**Przepis 6. Czasowniki korzyści czasowej**

```bash przepis
kolokacje czas -w czas --limit 10
# oczekiwane: zaoszczędzić
```

„Zaoszczędź czas” (6,1) jest typowe; „odzyskaj czas” mniej, więc w nagłówku bywa lepsze (zaskoczenie przy zachowaniu sensu).

**Przepis 7. Język bólu klienta**

```bash przepis
kolokacje problem -w czas --limit 8
# oczekiwane: rozwiązać
```

„Rozwiązać problem” (8,3) to język klienta: w tekście w schemacie PAS opisz problem jego słowami.

**Przepis 8. Jak ludzie piszą o produkcie: konkordancja**

```bash przepis
kolokacje "pachnie jak" --konkordancja 10
# oczekiwane: pachnie jak
```

Wynik to zdania z polskiego internetu, na przykład „kanapa wygląda i pachnie jak nowa” albo „koperek pachnie jak lato”.
Szukasz w nich metafor klientów (gotowy kierunek dla hasła), słów oceny w opiniach i naturalnego szyku wyrazów.

**Przepis 9. Naturalny szyk przysłówka**

```bash przepis
kolokacje "świeżo palon" --konkordancja 15
# oczekiwane: świeżo palon
```

Zdania pokazują, że szyk „świeżo palona kawa” jest naturalny, a „kawa palona świeżo” nie.

**Przepis 10. Konkordancja z wyrażeniem regularnym**

```bash przepis
kolokacje "\bwygodn\w+ but" --konkordancja 10
# oczekiwane: wygodn
```

Wzorzec `\bwygodn\w+ but` znajduje wszystkie formy przymiotnika „wygodny” bezpośrednio przed słowem „but”.

**Przepis 11. Kontrola kalki: „adresować potrzeby”**

```bash przepis
kolokacje potrzeba -w czas --limit 15
# oczekiwane: zaspokoić
```

W wyniku są „zaspokoić” (8,1), „zaspokajać”, „odpowiadać” (6,6) i „spełniać” (6,2), a „adresować” brak. Jeśli połączenia
nie ma albo ma niski logDice, a słownik podaje inne, to kalka: zastąp połączeniem z listy.

**Przepis 12. Brak kalki potwierdzony**

```bash przepis
kolokacje potrzeba -w czas --limit 15 | grep -q "adresować" || echo brak-adresowac
# oczekiwane: brak-adresowac
```

**Przepis 13. Rzeczowniki do przymiotnika: co jest „bezpłatne”**

```bash przepis
kolokacje bezpłatny -w rzecz --limit 10
# oczekiwane: parking
# oczekiwane: konsultacja
# oczekiwane: wycena
```

„Bezpłatna wycena” i „bezpłatna konsultacja” to oczekiwane frazy w usługach. „Bezpłatny” i „gratis” mają twarde zasady
prawne (skill `copy-prawo-reklamy`).

**Przepis 14. Frazeologia z Wikisłownika**

```bash przepis
kolokacje okazja --frazeologia | grep -c . | awk '{ print ($1 > 0) ? "frazeologia-niepusta" : "pusta" }'
# oczekiwane: frazeologia-niepusta
```

Frazeologizmy dają grę słów do hasła; sprawdź, czy związek jest pozytywny i zrozumiały dla odbiorcy.

**Przepis 15. Paleta przymiotników smaku z bazy SQLite**

```bash przepis
sqlite3 -readonly /danaco-nexus/danaco-programs/tresci/warsztat-copy/dane/kolokacje.sqlite \
  "SELECT w1, n, logdice FROM kolokacja WHERE w2='smak' AND wzorzec='przym+rzecz' AND n>=200 ORDER BY logdice DESC LIMIT 15"
# oczekiwane: słodki
# oczekiwane: niepowtarzalny
# oczekiwane: wyrazisty
```

Wynik porządkuje przymiotniki smaku od najsilniej związanych: słodki (2192; 8,24), niepowtarzalny (7,83), gorzki, wyrazisty
(7,63), wyjątkowy, intensywny, delikatny, kwaśny.

**Przepis 16. Wzorce zapisane w bazie**

```bash przepis
sqlite3 -readonly /danaco-nexus/danaco-programs/tresci/warsztat-copy/dane/kolokacje.sqlite "SELECT DISTINCT wzorzec FROM kolokacja ORDER BY wzorzec"
# oczekiwane: przym+rzecz
# oczekiwane: czas+rzecz
```

**Przepis 17. Tabele bazy kolokacji**

```bash przepis
sqlite3 -readonly /danaco-nexus/danaco-programs/tresci/warsztat-copy/dane/kolokacje.sqlite ".tables"
# oczekiwane: kolokacja
# oczekiwane: lemat
# oczekiwane: forma
```

**Przepis 18. Kolumny tabeli kolokacji**

```bash przepis
sqlite3 -readonly /danaco-nexus/danaco-programs/tresci/warsztat-copy/dane/kolokacje.sqlite "PRAGMA table_info(kolokacja)"
# oczekiwane: logdice
# oczekiwane: wzorzec
```

Kolumny: `w1`, `w2`, `wzorzec`, `n`, `logdice`, `forma`. Dzięki nim można przygotować własne zestawienie, na przykład
tylko połączenia z `n` co najmniej 200.

**Przepis 19. Popularność dwóch bliskich słów w polskim internecie**

```bash przepis
sqlite3 -readonly /danaco-nexus/danaco-programs/tresci/warsztat-copy/dane/kolokacje.sqlite "SELECT lemat, n FROM lemat WHERE lemat IN ('wygodny','komfortowy') ORDER BY n DESC"
# oczekiwane: wygodny
# oczekiwane: komfortowy
```

Częstość lematu pozwala porównać, które z dwóch bliskoznacznych słów klient częściej widzi i pisze.

## 7. Jak użyć wyników w tekście

1. **Przymiotniki z pozycji „przed”** opisują doświadczenie (poranna, aromatyczna, mocna). To materiał na nagłówek i lead:
   „Twoja poranna, mocna kawa, w 30 sekund”.
2. **Przymiotniki z pozycji „po”** to kategorie. To materiał na nazwy kategorii, filtry sklepu i frazy SEO.
3. **Frazeologia** daje grę słów do hasła: „Wykładamy kawę na ławę: 100% arabiki, palona w czwartek”. Sprawdź, czy
   frazeologizm jest pozytywny i zrozumiały.
4. **Czasowniki** z `-w czas` zasilają wezwania do działania i opis korzyści.
5. **Konkordancje** dają metafory klientów, słowa oceny z opinii i naturalny szyk. Nie kopiuj zdań: to materiał badawczy.

### 7.1. Metoda doboru słowa w trzech krokach

1. **Znaczenie** (`synonimy`): czy słowo znaczy dokładnie to, co obiecujesz?
2. **Połączenie** (`kolokacje`): czy polszczyzna łączy je z resztą zdania? Silna kolokacja daje płynny tekst, brak kolokacji
   to kalka albo celowa świeżość (niech będzie decyzją).
3. **Forma** (`odmiana`): czy odmiana i liczba są poprawne?

### 7.2. Kalki, które warto sprawdzać

| Połączenie w tekście | Sprawdzenie |
|---|---|
| dedykowany opiekun | `kolokacje opiekun -w przym` |
| adresować potrzeby | `kolokacje potrzeba -w czas` (przepis 11) |
| robić różnicę | `kolokacje różnica -w czas` |
| kompleksowe rozwiązanie | `kolokacje rozwiązanie -w przym` |

Jeśli połączenia nie ma albo ma niski logDice, a lista podaje inne, zastąp je połączeniem z listy.

### 7.3. Przykłady przejścia od kolokacji do tekstu

| Z kolokacji | Do tekstu |
|---|---|
| poranna, aromatyczna, mocna (przymiotniki przed „kawa”) | „Twoja poranna, mocna kawa, w 30 sekund” |
| kawa ziarnista, rozpuszczalna (przymiotniki po „kawa”) | nazwy kategorii i filtrów w sklepie: „Kawa ziarnista” |
| wyłożyć kawę na ławę (frazeologia) | „Wykładamy kawę na ławę: 100% arabiki, palona w czwartek” |
| sprawdzić ofertę, skorzystać z oferty | przycisk „Sprawdź ofertę” |
| zaoszczędzić czas | korzyść w nagłówku: „Zaoszczędź czas na zamówieniach” |
| wygodne buty (najsilniejszy przymiotnik) | kategoria: „Wygodne buty, wkładka 8 mm z pianki memory” |
| nawilżający krem | opis produktu: „Nawilżający krem na noc z kwasem hialuronowym” |

### 7.4. Procedura: opis kategorii w sklepie

1. Dla nazwy kategorii (na przykład „kawa”) uruchom `kolokacje kawa -w przym --limit 12` i zapisz przymiotniki przed i po.
2. Z przymiotników „po” zbuduj podkategorie i filtry (kawa ziarnista, rozpuszczalna, mielona).
3. Z przymiotników „przed” wybierz dwa lub trzy opisujące doświadczenie i użyj ich w leadzie.
4. Uruchom `kolokacje kawa -w czas`, żeby dobrać czasowniki do przycisków i korzyści.
5. Uruchom `kolokacje "fraza z leadu" --konkordancja 10`, żeby sprawdzić szyk i metafory klientów.
6. Sprawdź kalki w gotowym tekście (sekcja 7.2) i zamień je połączeniami z listy.
7. Przepuść frazy przez `odmiana`, jeśli stoją w szablonie w różnych przypadkach.
8. Zapisz w raporcie użyte kolokacje wraz z logDice, żeby wybór dało się uzasadnić.

## 8. Scenariusze zleceń

| Zlecenie | Polecenie |
|---|---|
| „jakie przymiotniki do kawy” | `kolokacje kawa -w przym --limit 12` |
| „jak pisać CTA dla oferty” | `kolokacje oferta -w czas --limit 10` |
| „co klienci robią z problemem” | `kolokacje problem -w czas` |
| „frazeologizm do hasła” | `kolokacje SŁOWO --frazeologia` |
| „jak ludzie piszą o produkcie” | `kolokacje "fraza" --konkordancja 15` |
| „czy to połączenie jest po polsku” | `kolokacje RZECZOWNIK -w czas` albo `-w przym` |
| „własne zestawienie” | `sqlite3 -readonly …kolokacje.sqlite "SELECT …"` |

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| miesza znaczenia („rabaty kwiatowe”) | ta sama forma dwóch słów (rabat i rabata) | podaj formę podstawową (`kolokacje rabat`) |
| dziwne czasowniki w kolokacjach | homonimia form w korpusie | ignoruj wyrazy z małym n |
| brak trafień w konkordancji | rzadka fraza w próbce 350 tys. akapitów | krótszy wzorzec |
| wysokie n, niski logDice | oba słowa po prostu częste | wybieraj połączenia z wysokim logDice |
| `brak danych: …sqlite` | brak dostępu do katalogu danych | uprawnienia i ścieżka; zmienna `WARSZTAT_COPY` |
| zdanie z konkordancji w tekście klienta | prawa autorskie | nie kopiuj; użyj jako inspiracji |
| claim prawny w frazie | „bezpłatny”, „najlepszy” | skill `copy-prawo-reklamy` |

### 9.1. Czego nie robić

- Nie traktuj n jako miary jakości połączenia: liczy się logDice, a n pokazuje wiarygodność.
- Nie kopiuj zdań z konkordancji do tekstów klienta.
- Nie wybieraj połączenia tylko dlatego, że jest pierwsze na liście: sprawdź, czy pasuje do tonu marki.
- Nie wstawiaj frazeologizmu bez sprawdzenia, że jest zrozumiały i pozytywny dla odbiorcy.
- Nie zakładaj, że brak kolokacji oznacza błąd: może to być świadoma świeżość, ale niech będzie decyzją.
- Nie otwieraj bazy SQLite w trybie do zapisu: katalog danych jest tylko do odczytu.
- Nie publikuj fragmentów Wikisłownika bez atrybucji (CC BY-SA 3.0).

### 9.2. Dodatkowe pytania

**Dlaczego dla „kawy” dostaję przymiotniki, a dla „oferta” czasowniki?**
Wybierasz grupę opcją `-w`: `przym` daje przymiotniki, `czas` czasowniki. Bez opcji program podaje kilka grup.

**Jak znaleźć przymiotniki, których klienci używają o smaku?**
Zapytaniem do bazy (przepis 15) albo `kolokacje smak -w przym`.

**Co zrobić, gdy lista jest za długa?**
Użyj `--limit N` i sortuj według logDice: najsilniejsze połączenia są na górze.

**Czy program rozumie liczbę mnogą na wejściu?**
Tak, bo wynik dotyczy lematu. Dla pojęć o homonimicznych formach podaj formę podstawową.

**Jak sprawdzić kalkę z języka angielskiego?**
Uruchom `kolokacje RZECZOWNIK -w czas` dla rzeczownika z kalki i porównaj z oryginalnym czasownikiem.

## 10. Weryfikacja wyniku

1. Przymiotniki i czasowniki z wysokim logDice (powyżej 7 to silny związek) i dostatecznym n.
2. Połączenie sprawdzone w obu kierunkach (rzeczownik z czasownikiem, rzeczownik z przymiotnikiem).
3. Kalki zastąpione połączeniami z listy.
4. Konkordancje użyte jako inspiracja, bez kopiowania zdań.
5. Frazeologizm zrozumiały i pozytywny dla odbiorcy.
6. Mocne słowa przeszły kontrolę claimów.
7. Ostateczny tekst sprawdzony pod kątem pisowni (`languagetool`).

## 11. Pytania, które padają najczęściej

**Co znaczy logDice?**
Miara siły związku dwóch słów, niezależna od ich częstości; skala 0–14, powyżej 7 związek silny.

**Czy wynik dotyczy tylko podanej formy?**
Nie, dotyczy lematu. Podaj słowo w dowolnej formie.

**Skąd program wie, że połączenie jest naturalne?**
Z częstości w korpusie 1 mld słów: silne połączenia występują tysiące razy, kalki prawie wcale.

**Czy mogę użyć zdań z konkordancji w tekście?**
Nie. To materiał badawczy; prawa należą do autorów zdań.

**Czy tekst klienta wychodzi z serwera?**
Nie. Program działa lokalnie.

## 12. Łączenie z innymi programami

- `synonimy`: zamiennik słowa, gdy kolokacje wskazały kalkę.
- `odmiana`: odmiana fraz i liczebników po wyborze połączenia.
- `sqlite3`: własne zestawienia z bazy kolokacji (tryb tylko do odczytu).
- `rymy`, `rytm`: slogany na bazie frazeologii (skill `copy-slogany-naglowki`).
- `copy-podpowiedzi`: frazy klientów, które `kolokacje` pomaga wpleść naturalnie.
- `languagetool`: pisownia gotowego tekstu.

## 13. Licencja programu

Dane: FineWeb-2 na ODC-BY 1.0 (baza zawiera statystyki i próbkę akapitów do analizy; akapitów nie przenosi się do tekstów),
Wikisłownik na CC BY-SA 3.0 (przy publikacji fragmentów podaj źródło), Morfeusz 2 i SGJP na BSD-2-Clause. W samych tekstach
reklamowych korzystasz z wiedzy o języku, a nie z utworu.

## 14. Pliki paczki

- `references/dane-logdice-i-baza.md` — sięgnij, gdy trzeba zrozumieć pochodzenie kolokacji, miarę logDice, wzorce, tabele bazy SQLite, próbkę do konkordancji, licencje albo zdiagnozować brak danych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kolokacje` · danaco-id-0408 · plik `SKILL.md`
