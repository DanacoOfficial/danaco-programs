---
name: copy-prawo-reklamy
description: "Zgodność prawna treści reklamowych, promocyjnych i produktowych w Polsce i UE — kompetencja copywritera, nie porada prawna. Narzędzie `copy-claimy` (25 reguł: superlatywy i „nr 1”, obniżki cen i najniższa cena z 30 dni (Omnibus), „gratis/darmowy”, presja czasu, gwarancje i prawa ustawowe, właściwości lecznicze, oświadczenia żywieniowe i zdrowotne, tempo utraty wagi, autorytety i badania, kosmetyki, greenwashing (dyrektywa 2024/825; polska ustawa wdrażająca wchodzi w życie dopiero 27.09.2027, ale twierdzenia środowiskowe ocenia już dziś art. 5 UPNPR), reklama porównawcza, alkohol, kredyt i raty (RRSO), loterie, dzieci, opinie, influencerzy, zgody marketingowe, pochodzenie, „nowość”, ceny netto) z podstawą prawną, poprawką i listami kontrolnymi kanałów i branż. Sięgaj po ten skill przy „czy ta reklama jest legalna”, „czy mogę napisać najlepszy/nr 1”, „promocja i przekreślona cena”, „Black Friday”, „gratis”, „opis suplementu”, „claimy kosmetyczne”, „eko i neutralny klimatycznie”, „post influencera”, „reklama rat 0%”, „konkurs na Instagramie”, „zgoda na newsletter i SMS”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# copy-prawo-reklamy — tekst, który sprzedaje i nie ściąga kary

Reklama w Polsce podlega przede wszystkim zakazowi nieuczciwych praktyk rynkowych (UOKiK nakłada kary do
10% obrotu, konkurenci pozywają z UZNK) oraz przepisom sektorowym (ceny, żywność, kosmetyki, leki,
alkohol, kredyt). Copywriter nie musi być prawnikiem, ale musi rozpoznawać sformułowania ryzykowne,
wiedzieć, jakiego dowodu lub informacji wymagają, i umieć je przepisać tak, żeby nadal sprzedawały.
Ten skill daje narzędzie wykrywające i przepisy poprawnych sformułowań.

**Zastrzeżenie**: `copy-claimy` i ten skill to wstępna kontrola redakcyjna (stan prawny: październik 2026;
weryfikacja wstępna 01.10.2026, część przepisów sprawdzona w źródłach publicznych, nie przez prawnika),
nie porada prawna. Przepisy zmieniają się (ECGT, kredyt konsumencki, AI Act) — przy każdej kampanii sprawdź
aktualne brzmienie w źródłach z punktu 9. Kampanie wysokiego ryzyka (leki, suplementy, finanse, alkohol, hazard, kampanie
z dużym budżetem) — zawsze z prawnikiem.

## 1. Narzędzie `copy-claimy`

```bash
copy-claimy tekst.txt                              # trafienia: waga, kontekst, podstawa, co zrobić
copy-claimy --tekst "Najlepsza kawa! -50% tylko dziś, dostawa gratis."
copy-claimy post.txt --kanal social                # + lista kontrolna kanału
copy-claimy opis.txt --branza suplementy           # + lista kontrolna branży
copy-claimy opis.txt --json                        # do raportu
```

- Kanały (`--kanal`): `social`, `email`, `sms`, `www`, `druk`.
- Branże (`--branza`): `zywnosc`, `suplementy`, `kosmetyki`, `alkohol`, `finanse`, `leki`, `dzieci`, `eko`.
- Wagi: **wysoka** (czarna lista, zakaz ustawowy, obowiązek informacyjny), **srednia** (wymaga dowodu lub
  warunków), **niska** (dobra praktyka). Kod wyjścia: 2 — jest waga wysoka, 1 — średnia/niska, 0 — brak.
- Reguły: `/danaco-nexus/danaco-programs/tresci/warsztat-copy/dane/reguly/claimy-pl.json` (wzorzec, kategoria, waga,
  podstawa, co_zrobic) — rozszerzalne; program `…/program/claimy.py`.
- Dopasowanie słownikowe: wskaże też poprawne użycia („gratis” z prawdziwym brakiem opłat) — oceniasz kontekst.

**Kiedy NIE ten skill:** redakcja stylu i frazesów → `copy-redakcja`; samo pisanie → `copywriting`;
ochrona danych w systemach (RODO techniczne) → nie dotyczy tekstów; umowy i regulaminy → prawnik.

## 2. Mapa przepisów (co reguluje reklamę)

| Akt | Co reguluje w praktyce copywritera |
|---|---|
| **Ustawa o przeciwdziałaniu nieuczciwym praktykom rynkowym (UPNPR)** | art. 4 klauzula generalna; art. 5 działania wprowadzające w błąd (fałszywe lub mylące informacje o cechach, cenie, korzyściach, pochodzeniu); art. 6 zaniechania wprowadzające w błąd (pominięcie istotnych informacji, np. warunków, informacji o weryfikacji opinii); **art. 7 — czarna lista** praktyk zawsze zakazanych (m.in. pkt 7 fałszywe „tylko dziś”, pkt 10 prawa ustawowe jako wyróżnik, pkt 11 kryptoreklama, pkt 15 fałszywa likwidacja, pkt 17 fałszywe leczenie, pkt 20 fałszywe „gratis”, pkt 25–26 fałszywe opinie i twierdzenie o opiniach prawdziwych klientów bez weryfikacji; do tego art. 6 ust. 4 pkt 7 — informacja, czy i jak opinie są weryfikowane); art. 8–9 praktyki agresywne (art. 9 pkt 5 wezwanie dzieci do zakupu) |
| **Ustawa o zwalczaniu nieuczciwej konkurencji (UZNK)** | art. 16 nieuczciwa reklama (sprzeczna z prawem i dobrymi obyczajami, wprowadzająca w błąd, odwołująca się do uczuć przez wywoływanie lęku, ukryta), art. 16 ust. 3 warunki reklamy porównawczej |
| **Ustawa o ochronie konkurencji i konsumentów** | art. 24 praktyki naruszające zbiorowe interesy konsumentów — postępowania i kary UOKiK |
| **Ustawa o informowaniu o cenach towarów i usług** | cena brutto i cena jednostkowa (art. 3–4); **art. 6a — najniższa cena z 30 dni** przy każdej informacji o obniżce (Omnibus) |
| **Ustawa o prawach konsumenta** | 14 dni na odstąpienie od umowy zawartej na odległość, odpowiedzialność za niezgodność towaru z umową (2 lata) — prawa ustawowe |
| **Kodeks cywilny** | art. 577–577¹ gwarancja (oświadczenie gwarancyjne: gwarant, zakres, czas, sposób zgłoszenia); art. 919–921 przyrzeczenie publiczne (konkursy) |
| **Prawo prasowe, art. 36** | reklama i ogłoszenie oznaczone tak, by nie budziły wątpliwości, że nie są materiałem redakcyjnym |
| **Ustawa o języku polskim** | oferty, warunki, ostrzeżenia i informacje dla konsumentów w Polsce — po polsku (slogan obcojęzyczny dopuszczalny, istotne informacje po polsku) |
| **Rozporządzenie (UE) 1169/2011** | informacja o żywności (także reklama): nie wprowadza w błąd, nie przypisuje właściwości zapobiegania i leczenia chorób (art. 7) |
| **Rozporządzenie (WE) 1924/2006** + **432/2012** | oświadczenia żywieniowe i zdrowotne tylko z wykazu UE i przy spełnieniu warunków; art. 12 lit. c — bez odwołań do zaleceń lekarzy |
| **Rozporządzenie (WE) 1223/2009** art. 20 + **655/2013** | oświadczenia kosmetyczne: zgodność z prawem, prawdziwość, dowody, uczciwość, rzetelność, świadome decyzje |
| **Rozporządzenie (UE) 2018/848** | „eko”, „bio”, „ekologiczny” przy żywności tylko z certyfikacją rolnictwa ekologicznego |
| **Dyrektywa (UE) 2024/825 (ECGT)** — państwa mają stosować przepisy od **27.09.2026**; polska ustawa (zmiana UPNPR i ustawy o prawach konsumenta) uchwalona we wrześniu 2026 (Sejm 4.09, Senat 24.09), wejście w życie **27.09.2027** — sprawdź publikację w Dzienniku Ustaw | do wejścia ustawy ocena z art. 5 UPNPR (UOKiK ściga greenwashing już dziś); kierunek czarnej listy: zakaz ogólnych twierdzeń środowiskowych bez uznanej doskonałej efektywności środowiskowej, zakaz „neutralny klimatycznie” opartego na kompensacji, zakaz etykiet zrównoważenia spoza systemów certyfikacji/organów publicznych, przyszłe cele tylko z planem i niezależną weryfikacją |
| **Prawo farmaceutyczne** (art. 52 ust. 1 — definicja reklamy, art. 55 — ograniczenia reklamy publicznej) | reklama leków: tylko OTC do publicznej wiadomości, z obowiązkową formułą ostrzegawczą, Rx — zakaz reklamy publicznej; zakaz wykorzystywania osób z wykształceniem medycznym/farmaceutycznym w reklamie publicznej |
| **Ustawa o wychowaniu w trzeźwości**, art. 13¹ | zakaz reklamy i promocji alkoholu poza piwem; piwo z ograniczeniami treści i pory (TV, radio, kino, teatr — nie w godz. 6:00–20:00), a na słupach, tablicach i innych powierzchniach reklamowych 20% powierzchni zajmuje ostrzeżenie |
| **Ustawa o ochronie zdrowia przed następstwami używania tytoniu** | zakaz reklamy wyrobów tytoniowych, e-papierosów i pojemników zapasowych |
| **Ustawa o kredycie konsumenckim**, art. 7 (od 20.11.2026 stosuje się dyrektywa 2023/2225 — CCD2; sprawdź, czy polska ustawa wdrażająca już obowiązuje) | reklama z danymi o koszcie kredytu → przykład reprezentatywny z RRSO |
| **Ustawa o prawach konsumenta**, art. 17 ust. 3 | przycisk składania zamówienia z obowiązkiem zapłaty oznaczony czytelnie („Zamawiam i płacę”, „Zamówienie z obowiązkiem zapłaty”) — mikrotekst CTA w koszyku; „Sfinalizuj rezerwację” może nie wystarczyć (TSUE C-400/22) |
| **Ustawa o grach hazardowych** | loteria promocyjna (wygrana losowa) wymaga zezwolenia; reklama gier hazardowych ograniczona |
| **Prawo komunikacji elektronicznej**, art. 398 (od 10.11.2024) + **RODO** | zgoda na marketing bezpośredni e-mailem, SMS-em, telefonem |
| **Akt o usługach cyfrowych (DSA)**, art. 25 | zakaz „dark patterns” w interfejsach platform online (zmanipulowane przyciski, fałszywe liczniki) |
| **Akt w sprawie AI**, art. 50 (od 2.08.2026; sprawdź ewentualne przesunięcia terminów w pakiecie „Digital Omnibus”) | oznaczanie treści syntetycznych typu deepfake (obraz, dźwięk, wideo) i tekstów AI publikowanych w sprawach interesu publicznego bez redakcji człowieka |
| **Ustawa o zapewnianiu dostępności niektórych produktów i usług** (od 28.06.2025) | e-sklepy i usługi cyfrowe: informacje zrozumiałe i dostępne (alternatywy tekstowe, czytelna struktura) |
| **Prawo autorskie** art. 81 + RODO | wizerunek osoby (testimonial, zdjęcie klienta) — zgoda; cytaty opinii — zgoda autora/regulamin |
| **Kodeks Etyki Reklamy** (Rada Reklamy) | samoregulacja branży: skargi rozpatruje Komisja Etyki Reklamy |

## 3. Przepisy: od ryzykownego sformułowania do bezpiecznego, które sprzedaje

### Przepis 1. Reklama promocji: obniżka, „tylko dziś”, „gratis” (sprawdzone 01.10.2026)

```bash
copy-claimy --tekst "Najlepsza kawa w Polsce! -50% tylko dziś, dostawa gratis przy zamówieniu od 99 zł. Ekologiczne opakowanie, neutralne klimatycznie. Wzmacnia odporność. Tylko u nas 14 dni na zwrot!" --branza zywnosc
```

Wynik (kod 2): **4 × WYSOKA** — obniżki (Omnibus: „-50%”), „gratis”, presja czasu („tylko dziś”), oświadczenia
zdrowotne („Wzmacnia odporność”); **3 × ŚREDNIA** — superlatyw („Najlepsza”), prawa ustawowe jako wyróżnik
(„14 dni na zwrot”), twierdzenia środowiskowe („Ekologiczne”, „neutralne klimatycznie”); lista kontrolna branży żywność.

Wersja poprawiona (ta sama energia, bez ryzyka):

> **Aroma Brazylia 1 kg: 49,99 zł** (najniższa cena z 30 dni przed obniżką: 89,99 zł; obniżka o 44%).
> Promocja do niedzieli 12.10 do 23:59. Dostawa 0 zł od 99 zł. Opakowanie z 80% papieru z recyklingu
> (certyfikat FSC Recycled). 30 dni na zwrot — dwa razy dłużej niż wymaga prawo.

Co się zmieniło i dlaczego:
- obniżka liczona i pokazana względem **najniższej ceny z 30 dni** (art. 6a) — uwaga: 49,99 zł wobec
  89,99 zł to −44%, nie −50%: procent rabatu licz od ceny z 30 dni, a nie od „starej” ceny katalogowej
  (nie pisz „zamiast 99,99 zł”, gdy najniższa cena z 30 dni była niższa);
- „tylko dziś” → **prawdziwy termin** (data i godzina) — fałszywa presja czasu jest na czarnej liście;
- „dostawa gratis przy zamówieniu od 99 zł” → **„dostawa 0 zł od 99 zł”** — warunek przy obietnicy, a nie
  ukryty („gratis”, który wymaga zakupu za 99 zł, bywa uznawany za wprowadzający w błąd, gdy warunek
  jest niewidoczny);
- „ekologiczne, neutralne klimatycznie” → **konkretne, sprawdzalne twierdzenie z certyfikatem**; neutralność
  klimatyczna z kompensacji trafi na czarną listę wraz z ustawą wdrażającą ECGT (w PL 27.09.2027), a już dziś jest
  ryzykownym wprowadzaniem w błąd;
- „wzmacnia odporność” — usunięte (kawa nie ma dopuszczonego oświadczenia o odporności);
- „najlepsza kawa w Polsce” → konkret (pochodzenie, palenie) albo opinia z dowodem;
- „14 dni na zwrot” jako wyróżnik → **„30 dni na zwrot — dwa razy dłużej niż wymaga prawo”** (wyróżnik to to,
  co ponad ustawę).

### Przepis 2. Black Friday i przekreślone ceny (sprawdzone)

```bash
copy-claimy --tekst "BLACK FRIDAY: wszystko do -70%! Ceny przekreślone: 299 zł → 149 zł. Tylko dziś, ostatnie sztuki!"
```

Wynik: WYSOKA — obniżki (Omnibus: „-70%”, „BLACK FRIDAY”), presja czasu („ostatnie sztuki”, „Tylko dziś”);
ŚREDNIA — „do -70%”. Zasady:
- cena przekreślona = **najniższa z 30 dni** (nie „cena katalogowa”, nie cena sprzed 3 miesięcy);
- „wszystko do -70%” — „wszystko” i „do” razem sugerują, że duża część oferty ma −70%; jeśli −70% ma 3 produkty,
  to wprowadzanie w błąd → „Do -70% na wybrane modele (lista)” albo „-20% na wszystko, do -70% na 12 modeli”;
- „ostatnie sztuki” tylko przy rzeczywistym niskim stanie magazynu (najlepiej: „zostały 3 sztuki” z systemu);
- licznik czasu musi odliczać do prawdziwego końca promocji (licznik resetujący się = dark pattern).

### Przepis 3. Suplement diety (sprawdzone)

```bash
copy-claimy --tekst "Suplement ImmunoMax wzmacnia odporność i chroni przed przeziębieniem. Polecany przez lekarzy. Klinicznie potwierdzona skuteczność!" --branza suplementy
```

Wynik: WYSOKA — właściwości lecznicze („chroni przed przeziębieniem”), oświadczenie zdrowotne („wzmacnia
odporność”), autorytety i badania („Polecany przez lekarzy”, „Klinicznie potwierdzona”).

Bezpieczny kierunek:
> **ImmunoMax z witaminą C i cynkiem.** Witamina C pomaga w prawidłowym funkcjonowaniu układu
> odpornościowego*. 1 kapsułka dziennie. *Oświadczenie zdrowotne dozwolone dla witaminy C przy zawartości
> co najmniej 15% referencyjnej wartości spożycia w porcji.

Zasady: oświadczenie zdrowotne **dosłownie (lub równoważnie) z wykazu UE** dla składnika, w dawce
spełniającej warunki; brzmienie „pomaga w prawidłowym funkcjonowaniu…” zamiast „wzmacnia”, „chroni”,
„leczy”; bez lekarzy, „polecany przez farmaceutów”, „klinicznie potwierdzone” (żywność nie jest lekiem);
obowiązkowe oznaczenia suplementu (nazwa kategorii „suplement diety”, porcja, ostrzeżenia) na opakowaniu
i w karcie produktu.

### Przepis 4. Kosmetyk (sprawdzone)

```bash
copy-claimy --tekst "Krem bez parabenów i bez chemii, hipoalergiczny. Redukuje zmarszczki o 50% w 7 dni. Dermatologicznie testowany." --branza kosmetyki
```

Wynik: WYSOKA — „Dermatologicznie testowany” (dowód badania); ŚREDNIA — „bez chemii”, „bez parabenów”,
„hipoalergiczny”, „Redukuje zmarszczki”.

Bezpieczny kierunek:
> Krem z 5% niacynamidu. **W teście na 32 osobach po 28 dniach 81% uczestniczek oceniło skórę jako
> wygładzoną** (badanie aplikacyjne, laboratorium X, 2026). Przebadany pod nadzorem dermatologa na skórze
> wrażliwej. Formuła bez dodatku substancji zapachowych.

Zasady: „bez chemii” — usuń (wprowadza w błąd); „bez X” tylko, gdy X jest dozwolone, a jego brak ma
znaczenie dla odbiorcy (np. „bez dodatku substancji zapachowych” dla skóry wrażliwej) i nie oczernia
dozwolonych składników; efekt liczbowy — **z badania** (kto, ile osób, ile dni, metoda) obok claimu;
„hipoalergiczny” tylko z dowodem minimalizowania potencjału alergizującego; kosmetyk nie „leczy”
(trądziku, AZS) — wtedy byłby lekiem/wyrobem medycznym.

### Przepis 5. Twierdzenia środowiskowe — ECGT i polska ustawa (sprawdzone)

```bash
copy-claimy --tekst "Nasze opakowania są ekologiczne i w 100% przyjazne dla środowiska, a firma jest neutralna klimatycznie dzięki sadzeniu drzew." --branza eko
```

Wynik: ŚREDNIA (kod 1) — „ekologiczne”, „przyjazne dla środowiska”, „neutralna klimatycznie”. Waga średnia, nie wysoka:
czarna lista ECGT zacznie obowiązywać w Polsce z ustawą wdrażającą (27.09.2027), ale zakaz wprowadzania w błąd
(art. 5 UPNPR) działa już dziś i UOKiK stosuje go do twierdzeń ekologicznych — traktuj trafienie jak blokadę do wyjaśnienia.

| Zamiast (zakazane/ryzykowne) | Pisz (konkretnie, sprawdzalnie) |
|---|---|
| „ekologiczne opakowanie” | „opakowanie w 80% z tektury z recyklingu (FSC Recycled, nr certyfikatu …)” |
| „przyjazny dla środowiska” | „zużywa 30% mniej energii niż nasz poprzedni model (pomiar wg normy …)” |
| „neutralni klimatycznie dzięki sadzeniu drzew” | „Od 2024 r. ograniczyliśmy emisje zakresu 1–2 o 40% (raport ESG 2025, s. 12). Wspieramy też projekt zalesiania X.” (wsparcie ≠ neutralność) |
| „biodegradowalny” | „kompostowalny w warunkach przemysłowych (EN 13432); nie wyrzucaj do kompostownika domowego” |
| „zielona energia” | „100% energii z umowy PPA z farmą wiatrową X (gwarancje pochodzenia)” |
| „neutralni do 2030” | cel tylko ze szczegółowym, realistycznym planem i niezależnym monitoringiem — albo nie pisz |

Przy żywności „eko”, „bio”, „organiczny” zarezerwowane dla certyfikowanego rolnictwa ekologicznego (2018/848).

### Przepis 6. Post influencera (sprawdzone)

```bash
copy-claimy --tekst "Uwielbiam ten krem 😍 Kod ANIA20 da Wam -20%! Link w bio #kosmetyki #pielegnacja #wspolpraca" --kanal social
```

Wynik: WYSOKA — obniżka „-20%” (ostrożnie: najniższa cena z 30 dni przy obniżkach komunikowanych przez
influencera w imieniu sklepu — kody rabatowe bywają traktowane jak obniżka; do uzgodnienia ze sklepem); ŚREDNIA — marketing influencerski („#wspolpraca”, „Kod ANIA20”); lista
kontrolna kanału social.

Bezpieczny kierunek (rekomendacje UOKiK dla influencerów):
> **[REKLAMA] Współpraca reklamowa z marką Lumi.** Testuję ich krem od 3 tygodni — skóra mniej się
> przesusza po kąpieli. Z kodem ANIA20 masz −20% (do 31.10; najniższa cena z 30 dni: 59,99 zł).
> Link afiliacyjny w bio.

Zasady: oznaczenie **na początku**, po polsku, jednoznaczne („reklama”, „materiał reklamowy”, „współpraca
reklamowa z marką X”) — nie sam hasztag na końcu i nie „#collab”/„#sp”; oznaczenie także przy produktach
otrzymanych za darmo, linkach afiliacyjnych i kodach rabatowych; opinia musi być prawdziwa (influencer
naprawdę używał produktu).

### Przepis 7. Raty, kredyt, finansowanie (sprawdzone)

```bash
copy-claimy --tekst "Nowy iPhone w ratach 0%! Tylko 99 zł miesięcznie, bez BIK i bez zaświadczeń." --branza finanse
```

Wynik: WYSOKA — usługi finansowe i raty („w ratach”, „bez BIK”, „bez zaświadczeń”).

Zasady: jeśli reklama podaje jakąkolwiek liczbę dotyczącą kosztu kredytu (rata, „0%”, oprocentowanie), musi
zawierać **przykład reprezentatywny**: stopa oprocentowania, całkowita kwota kredytu, RRSO, czas trwania
umowy, całkowita kwota do zapłaty, rata — jednoznacznie, zrozumiale i wyraźnie (nie mikroskopijnym drukiem
na końcu spotu); nazwa kredytodawcy/pośrednika; „bez BIK” — zwykle nieprawdziwe (kredytodawca bada
zdolność) i ryzykowne; „0%” — tylko gdy RRSO naprawdę wynosi 0% (brak prowizji, ubezpieczeń itd.).

### Przepis 8. Superlatywy i porównania

| Ryzykowne | Bezpieczniejsze |
|---|---|
| „Najlepszy ekspres na rynku” | „Zwycięzca testu Konsument 2026 w kategorii ekspresów automatycznych (link do testu)” |
| „Nr 1 w Polsce” | „Nr 1 pod względem sprzedaży w kategorii X w 2025 r. wg raportu Y” (źródło, zakres, okres) |
| „Najtańsze ubezpieczenie” | „O 23% taniej niż średnia składka w porównywarce X (stan na 01.10.2026, profil kierowcy …)” |
| „Lepszy niż [konkurent]” | porównanie konkretnych, sprawdzalnych cech (art. 16 ust. 3 UZNK), bez dyskredytowania |
| „Lider rynku” | fakt: udział, liczba klientów, lata — ze źródłem |

Subiektywna przesada oczywista dla odbiorcy („najsmaczniejszy poranek”) bywa dopuszczalna, ale gdy
odbiorca może ją odczytać jako fakt sprawdzalny — potrzebny dowód.

### Przepis 9. Opinie, oceny, dowody społeczne

- przy opiniach na stronie: **informacja, czy i jak sprawdzasz, że opinie pochodzą od kupujących**
  (np. „Opinie mogą wystawić tylko osoby, które kupiły produkt w naszym sklepie”);
- zakazane: kupowanie opinii, pisanie ich samemu, usuwanie negatywnych przy deklaracji „wszystkie opinie”,
  przedstawianie wyselekcjonowanych jako reprezentatywne;
- „10 000 zadowolonych klientów” — liczba klientów z systemu, a „zadowolonych” — z badania satysfakcji;
  inaczej „10 000 klientów od 2019 r.”;
- testimonial z imieniem i zdjęciem — zgoda osoby (wizerunek) i prawdziwa opinia.

### Przepis 10. Konkursy i loterie w social media

- **konkurs**: zadanie (np. „napisz, z kim wypijesz kawę”), nagrody przyznaje komisja według kryteriów
  z regulaminu — dozwolony bez zezwolenia; regulamin dostępny, organizator wskazany;
- **loteria promocyjna**: wygrana zależy od losu („wylosujemy spośród komentujących”) — wymaga zezwolenia
  Dyrektora Izby Administracji Skarbowej, gwarancji, regulaminu zatwierdzonego; bez tego to nielegalna gra;
- platformy mają własne zasady (np. zakaz wymogu oznaczania znajomych) — sprawdź regulamin platformy.

### Przepis 11. Zgody na e-mail i SMS w formularzach

> ☐ Chcę otrzymywać e-mailem informacje o promocjach Kawa i Spółka sp. z o.o. Zgodę mogę wycofać
> w każdej chwili (link w każdej wiadomości). Więcej: Polityka prywatności.

Zasady: osobna, niezaznaczona domyślnie zgoda dla każdego kanału (e-mail, SMS, telefon), niewiązana
z wysłaniem zapytania („wysyłając formularz, zgadzasz się na marketing” — niedopuszczalne), łatwa
rezygnacja, rozliczalność (data, treść zgody). `copy-claimy --kanal email` dołącza listę kontrolną.

### Przepis 12. Alkohol, tytoń, hazard, leki — kiedy w ogóle nie pisać reklamy

- wino, wódka, whisky, likiery: **zakaz reklamy i promocji** (także post marki, konkurs z nagrodą-alkoholem,
  „brand sharing”); piwo — dozwolone z ograniczeniami (bez małoletnich, bez związku z sukcesem, sportem,
  prowadzeniem pojazdów, zdrowiem; ostrzeżenie zajmujące 20% powierzchni słupów i tablic reklamowych; w TV, radiu, kinie i teatrze nie w godz. 6:00–20:00);
- wyroby tytoniowe i e-papierosy — zakaz reklamy;
- leki na receptę — zakaz reklamy publicznej; OTC — formuła „Przed użyciem zapoznaj się z ulotką, która
  zawiera wskazania, przeciwwskazania, dane dotyczące działań niepożądanych i dawkowanie oraz informacje
  dotyczące stosowania produktu leczniczego, bądź skonsultuj się z lekarzem lub farmaceutą, gdyż każdy lek
  niewłaściwie stosowany zagraża Twojemu życiu lub zdrowiu.”; bez lekarzy i farmaceutów w reklamie publicznej;
- gry hazardowe — ograniczenia ustawy; konsultacja prawna przed każdą kampanią.

### Przepis 13. Ceny w ofercie dla konsumenta

- cena **brutto** (z VAT), wyraźnie; „netto” tylko w ofercie B2B, oznaczone;
- **cena jednostkowa** (za kg, l, m, szt.) przy towarach, dla których jest wymagana (paczkowane, na wagę);
- „od X zł” — X musi być realnie dostępne (podstawowy wariant, nie wyczerpany);
- koszty dodatkowe (dostawa, opłaty obowiązkowe) ujawnione przed zamówieniem;
- abonament: łączny koszt i okres umowy, a nie tylko „pierwszy miesiąc za 1 zł”.

### Przepis 14. Treści tworzone z pomocą AI

Tekst reklamowy wygenerowany z pomocą modelu i zredagowany przez człowieka nie wymaga oznaczenia jako AI;
obowiązek przejrzystości (AI Act, art. 50, od 2.08.2026) dotyczy m.in. deepfake'ów (realistyczny obraz,
dźwięk, wideo osoby lub zdarzenia) i tekstów AI publikowanych w sprawach interesu publicznego bez redakcji
człowieka. Wizerunek lub głos realnej osoby wygenerowany przez AI — zgoda tej osoby i oznaczenie.
Odpowiedzialność za prawdziwość claimów wygenerowanych przez model ponosi reklamodawca — każdy fakt
z tekstu AI sprawdź jak z każdego innego źródła.

## 4. Przepis główny: przegląd zgodności przed publikacją

```bash
# 1. wykrycie
copy-claimy tekst.txt --kanal www --branza kosmetyki --json > claimy.json; echo "kod=$?"
# 2. dla każdego trafienia: dowód jest? (badanie, raport, certyfikat, regulamin, cena z 30 dni)
#    — jest: dopisz źródło/warunek obok claimu; nie ma: przeformułuj (przepisy 1–14)
# 3. ponowna kontrola
copy-claimy tekst-v2.txt --kanal www --branza kosmetyki
# 4. dokumentacja: zapisz claimy.json + listę dowodów do teczki kampanii
```

Teczka dowodów (dla każdego claimu): treść claimu → dowód (dokument, data, źródło) → kto zatwierdził.
Przy kontroli UOKiK albo sporze z konkurentem ciężar wykazania prawdziwości twierdzenia reklamowego spoczywa
w praktyce na reklamodawcy.

## 5. Wzorce bezpiecznych sformułowań (ściąga)

| Potrzeba | Wzorzec |
|---|---|
| obniżka | „49,99 zł (najniższa cena z 30 dni: 89,99 zł)” |
| termin | „do niedzieli 12.10, 23:59” |
| darmowa dostawa z warunkiem | „Dostawa 0 zł od 99 zł” |
| dowód skuteczności | „81% z 32 badanych po 28 dniach (badanie X, 2026)” |
| ranking | „Zwycięzca testu X 2026 w kategorii Y” |
| ekologia | „opakowanie w 80% z recyklingu (certyfikat …)” |
| zwrot ponad ustawę | „30 dni na zwrot — dwa razy dłużej niż wymaga prawo” |
| gwarancja | „Gwarancja producenta 3 lata — warunki: [link]” |
| influencer | „[REKLAMA] Współpraca reklamowa z marką X.” na początku |
| opinie | „Opinie wystawiają wyłącznie klienci po zakupie (weryfikacja zamówienia).” |
| raty | „Rata 99 zł × 12; RRSO …%, całkowita kwota do zapłaty … zł; kredytodawca: …” |

## 6. Integracja z innymi programami serwera

- `copy-styl`, `copy-analiza` — frazesy często są też claimami („lider rynku”, „najwyższa jakość”).
- `copy-naglowki` — ostrzega o claimach w nagłówkach („claim do sprawdzenia prawnie”).
- `copy-konkurencja` — jakie claimy i dowody stosuje kategoria (benchmark dowodów).
- `copy-limity` — teksty z wymaganymi informacjami (RRSO, cena z 30 dni) muszą się zmieścić w kanale —
  gdy nie mieszczą się w reklamie, kieruj do strony z pełną informacją (tylko tam, gdzie prawo to dopuszcza).
- `typografia-pl` — czytelność przypisów (twarde spacje, liczby).

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| trafienie przy poprawnym użyciu („gratis” bez warunków) | reguła słownikowa | oceń kontekst; zostaw z czystym sumieniem |
| brak trafień, a claim ryzykowny | sformułowanie spoza wzorców (np. „cudowny eliksir”) | czytaj całość z tą ściągą; dopisz regułę w `claimy-pl.json` |
| „Link w bio” jako „bio” | wcześniejsza wersja reguły | poprawione: „w bio” pomijane |
| kod 2 w potoku CI | waga wysoka | traktuj jako blokadę publikacji do decyzji człowieka |
| nowe prawo / wyrok | reguły to stan na 10.2026 | aktualizuj `claimy-pl.json` (pole podstawa) |

## 8. Checklista zgodności

- [ ] Każdy superlatyw, liczba i „nr 1” ma dowód i źródło obok.
- [ ] Obniżki: najniższa cena z 30 dni, procent liczony od niej; „do X%” uczciwe.
- [ ] Terminy i dostępność prawdziwe; brak fałszywych liczników.
- [ ] „Gratis/darmowy” bez ukrytych warunków; warunki przy obietnicy.
- [ ] Prawa ustawowe nie jako wyróżnik; gwarancja z warunkami.
- [ ] Żywność/suplementy: tylko dozwolone oświadczenia, bez leczenia i lekarzy.
- [ ] Kosmetyki: claimy z badaniami; bez „bez chemii”.
- [ ] Środowisko: konkret + certyfikat; bez „neutralny klimatycznie” z kompensacji.
- [ ] Alkohol/tytoń/leki/hazard — czy reklama w ogóle jest dozwolona.
- [ ] Kredyt/raty: przykład reprezentatywny z RRSO.
- [ ] Influencer: „reklama/współpraca reklamowa” na początku.
- [ ] Opinie: informacja o weryfikacji; testimoniale za zgodą.
- [ ] Zgody marketingowe osobne i niezaznaczone; ceny brutto; informacje po polsku.

## 9. Źródła do weryfikacji (aktualny stan prawa)

Teksty aktów: isap.sejm.gov.pl (ustawy), eur-lex.europa.eu (rozporządzenia i dyrektywy UE); wykaz
oświadczeń żywieniowych i zdrowotnych UE (EU Register of nutrition and health claims, food.ec.europa.eu);
decyzje i wytyczne UOKiK (uokik.gov.pl: rekomendacje dla influencerów, wyjaśnienia dot. Omnibus i cen);
Kodeks Etyki Reklamy i orzeczenia Komisji Etyki Reklamy (radareklamy.pl). Narzędzie działa offline — przy
wątpliwości sprawdź aktualne brzmienie przepisu w tych źródłach.
