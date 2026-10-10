---
name: copywriting
description: "Tworzenie i redakcja polskich treści copywriterskich — teksty na strony WWW, opisy produktowe, teksty marketingowe, reklamowe i promocyjne, e-maile, posty i reklamy Google/Meta. Metodyka (brief, odbiorca, obietnica), formuły AIDA, PAS, FAB, 4U, BAB, ton marki, SEO copy, limity znaków platform, checklisty, przykłady przed/po i typowe błędy polszczyzny. Narzędzia serwera — `copy-analiza` (czytelność FOG-PL, strona bierna, wypełniacze, anglicyzmy, CTA, frazy SEO, title/meta), `copy-sprawdz` (lokalny LanguageTool pl-PL) i `copy-szablon` (szkielety i limity). Sięgaj po ten skill przy: „napisz opis produktu\", „tekst na stronę główną\", „reklama na Facebooka\", „nagłówki do Google Ads\", „popraw ten tekst marketingowy\", „meta description\", „newsletter promocyjny\", „landing page\"."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# Copywriting po polsku — metodyka, formuły, narzędzia

Ten skill prowadzi pisanie i redakcję tekstów, które mają coś sprzedać, przekonać albo skłonić do
działania: strony WWW, opisy produktów, reklamy, e-maile, posty. Zasada naczelna: **tekst pisze się
dla jednego konkretnego czytelnika, o jego korzyści, jego językiem, z jednym wezwaniem do działania.**

## 1. Narzędzia na serwerze

| Polecenie | Do czego | Przykład |
|---|---|---|
| `copy-analiza` | czytelność (FOG-PL, indeks Pisarka), długość zdań, strona bierna, wypełniacze i puste slogany, anglicyzmy, wykryte CTA, perspektywa „Ty” kontra „my”, frazy SEO (liczba, gęstość, obecność w 1. akapicie, title i meta), długość title i meta description | `copy-analiza opis.txt --frazy "ekspres do kawy,espresso" --title "…" --meta "…"` |
| `copy-sprawdz` | pisownia, gramatyka, interpunkcja w lokalnym LanguageTool 6.6 (usługa `danaco-nexus-languagetool`, port 8010, język pl-PL) | `copy-sprawdz opis.txt` |
| `copy-szablon` | szkielety: `aida`, `pas`, `fab`, `4u`, `bab`, `opis-produktu`, `landing-hero`, `email`, `google-ads`, `meta-ads`; `--limity` wypisuje limity znaków platform | `copy-szablon opis-produktu --produkt "Aroma 3000" --odbiorca "biuro 10-osobowe"` |

Wspólne cechy:

- wejście: plik UTF-8 albo `-` (standardowe wejście), np. `pbpaste | copy-analiza -`;
- `--json` w `copy-analiza` i `copy-sprawdz` daje wynik maszynowy (do porównywania wersji tekstu);
- `copy-sprawdz` kończy się kodem 1, gdy LanguageTool zgłosił uwagi, 3 — gdy usługa nie odpowiada
  (sprawdź `systemctl status danaco-nexus-languagetool`); adres zmienisz `--adres` albo zmienną
  `COPY_LT_ADRES`;
- program: `/danaco-nexus/danaco-programs/tresci/copywriting/copy.py`, tylko biblioteka standardowa Pythona.

Pozostałe narzędzia tekstowe serwera: `vale` (przewodnik stylu, `/danaco-nexus/danaco-programs/dokumenty/vale`),
`hunspell -d pl_PL` (słownik), `yake` (frazy kluczowe z tekstu), `typos` (literówki w kodzie, nie w
polskiej prozie). Szukanie innych: `grep -i tresci /danaco-nexus/danaco-programs/INDEKS.md`.

### Zalecany przebieg pracy

1. `copy-szablon <formuła>` — szkielet pod typ tekstu.
2. Pierwsza wersja (bez redakcji, szybko).
3. `copy-analiza tekst.txt --frazy "…"` — popraw wszystko z sekcji „Uwagi”.
4. `copy-sprawdz tekst.txt` — popraw błędy językowe; uwagi o nazwach własnych (marka, model) pomiń.
5. Czytanie na głos i lista kontrolna z rozdziału 11.
6. Dla SEO i reklam: ponownie `copy-analiza` z `--title` i `--meta`, sprawdzenie limitów `copy-szablon --limity`.

### Jak czytać wynik `copy-analiza`

- **Średnia długość zdania**: w tekście sprzedażowym celuj w 10–15 słów, w opisie technicznym do 20.
  Zdania powyżej 25 słów narzędzie wypisuje osobno — dziel je.
- **FOG-PL**: 0,4 × (średnia długość zdania + odsetek słów o czterech i więcej sylabach). Przybliża
  skalę Jasnopisu (Jasnopis sam nie ma otwartego algorytmu): do 9 — tekst łatwy (klasa 1–4),
  9–12 — przeciętny (klasa 5), 12–15 — dość trudny (6), powyżej 15 — trudny. Tekst reklamowy dla
  szerokiego odbiorcy: FOG-PL ≤ 9; B2B i usługi specjalistyczne: ≤ 12.
- **Indeks Pisarka (nowy)**: √(ŚDZ² + %trudnych²) / 2 — druga miara do porównań wersji tego samego tekstu.
- **Strona bierna**: heurystyka „został/była/jest + imiesłów”; potwierdź ręcznie, bo część
  przymiotników wygląda jak imiesłów.
- **Wypełniacze**: lista pustych słów i sloganów („kompleksowy”, „innowacyjny”, „lider rynku”,
  „najwyższej jakości”, „szeroki wachlarz”). Każde trafienie zastąp faktem, liczbą albo dowodem.
- **Anglicyzmy**: lista z polskimi odpowiednikami; część oznaczono jako dopuszczalne (newsletter,
  premium), decyzja zależy od tonu marki i grupy docelowej.
- **CTA**: wykryte czasowniki wezwań. „BRAK” w tekście sprzedażowym to błąd.
- **Perspektywa Ty/my**: przybliżone liczenie form 2. i 1. osoby. Gdy „my” przeważa, tekst mówi o
  firmie, nie o kliencie.
- **Frazy SEO**: dopasowanie po rdzeniu (odmiana: „ekspresu do kawy” też się liczy), gęstość w %
  liczona jako słowa frazy / wszystkie słowa. Powyżej 3% — ryzyko upychania.

## 2. Metodyka: zanim napiszesz pierwsze zdanie

### Brief — minimum informacji

Bez odpowiedzi na te pytania tekst będzie ogólnikowy. Jeśli klient ich nie dał, zadaj je albo
zapisz założenia wprost na początku odpowiedzi.

1. **Cel tekstu**: co czytelnik ma zrobić po lekturze (kupić, zapisać się, zadzwonić, zapamiętać markę)?
2. **Odbiorca**: kto konkretnie? Wiek, rola (kupujący czy użytkownik), poziom wiedzy, co go boli,
   czego się boi, jakimi słowami opisuje problem (opinie klientów, fora, pytania do obsługi).
3. **Produkt/usługa**: cechy, parametry, cena, dowody (testy, certyfikaty, liczby, opinie), gwarancja.
4. **Wyróżnik (USP)**: czym różni się od konkurencji — jedno zdanie. Jeśli nie ma wyróżnika, szukaj
   go w obsłudze, gwarancji, szybkości, pochodzeniu, specjalizacji.
5. **Kanał i format**: strona, sklep, reklama, e-mail — to wyznacza długość i limity znaków.
6. **Ton marki**: patrz rozdział 4.
7. **Frazy SEO** (dla stron i sklepów): fraza główna, 2–5 pobocznych, intencja wyszukiwania.
8. **Ograniczenia prawne**: branże regulowane (suplementy, leki, finanse, alkohol, dzieci), promocje
   cenowe (dyrektywa Omnibus — najniższa cena z 30 dni), porównania z konkurencją.

### Hierarchia: obietnica → dowód → działanie

Każdy tekst sprzedażowy, niezależnie od formuły, ma trzy warstwy:

- **Obietnica** — co czytelnik zyska (w nagłówku, w pierwszych słowach).
- **Dowód** — dlaczego ma w to uwierzyć (liczby, opinie, testy, gwarancja, znane marki klientów).
- **Działanie** — jeden jasny krok (CTA) i usunięcie ryzyka (zwrot, darmowa próba, brak zobowiązań).

### Cecha → korzyść

Klient nie kupuje „silnika 1200 W”, kupuje „dywan odkurzony w 10 minut”. Przy każdej cesze zadaj
pytanie „i co z tego?” aż dojdziesz do czegoś, co czytelnik odczuje w życiu. W tekście stawiaj
korzyść pierwszą, cechę jako jej uzasadnienie:

- Cecha: „Bateria 5000 mAh”. Korzyść: „Dwa dni bez ładowarki — bateria 5000 mAh”.
- Cecha: „Tkanina z membraną 20 000 mm”. Korzyść: „Suchy po całym dniu w ulewie dzięki membranie 20 000 mm”.
- Cecha: „Integracja z systemem KSeF”. Korzyść: „Faktury trafiają do KSeF same — bez przepisywania”.

### Konkret zamiast przymiotnika

„Szybka dostawa” → „Wysyłamy w 24 h, kurier dostarcza następnego dnia”.
„Doświadczony zespół” → „12 inżynierów, 340 wdrożeń od 2014 roku”.
„Wysoka jakość” → „Szwy podwójne, 2 lata gwarancji, zwrot bez podania przyczyny w 30 dni”.

## 3. Formuły copywriterskie

Szkielet każdej z nich daje `copy-szablon <nazwa>`. Formuła to rusztowanie, nie gorset — czytelnik
nie może jej zauważyć.

### AIDA (Attention, Interest, Desire, Action)

Najstarsza i najbardziej uniwersalna: strony produktowe, ulotki, dłuższe reklamy.

- **Uwaga**: nagłówek z obietnicą lub liczbą.
- **Zainteresowanie**: sytuacja, którą czytelnik zna.
- **Pożądanie**: korzyści z dowodami.
- **Działanie**: CTA + bodziec.

Przykład (ekspres do biura):
> **Kawa jak z kawiarni dla 20 osób — bez kolejki do ekspresu.**
> Poranna kolejka po kawę zjada w biurze kwadrans dziennie. Aroma 3000 parzy espresso w 25 sekund
> i ma zbiornik na 60 filiżanek, więc napełniasz go raz dziennie. Czyści się sam po każdej zmianie.
> **Zamów do piątku — młynek dorzucimy gratis.**

### PAS (Problem, Agitate, Solution)

Najsilniejsza przy produktach rozwiązujących dotkliwy problem: usługi, oprogramowanie, e-maile.
Pobudzenie ma być konkretne (czas, pieniądze, nerwy), a nie straszące — nie wywołuj lęku, którego
produkt nie usuwa.

> **Znowu przepisujesz faktury z maila do księgowości?**
> Godzina tygodniowo, trzy pomyłki w miesiącu i telefon od księgowej w ostatni dzień rozliczeń.
> **Fakturownik pobiera faktury ze skrzynki sam i wysyła je do biura rachunkowego. Wypróbuj przez 30 dni bez karty.**

### FAB (Features, Advantages, Benefits)

Narzędzie do pracy nad opisem produktu: rozpisz tabelę cecha → zaleta → korzyść, a w tekście użyj
kolumny korzyści. Dobre przy produktach technicznych i B2B.

### 4U (Useful, Urgent, Unique, Ultra-specific)

Test nagłówka: przyznaj 1–4 punkty w każdej kategorii. Nagłówek, który nie ma przynajmniej trzech
„U”, przepisz.

- Słaby: „Nowa kolekcja butów” (0 × U).
- Mocny: „Buty trekkingowe do 900 g — wodoodporne, do niedzieli −25%” (użyteczny, pilny,
  ultrakonkretny; unikalność daje waga).

### BAB (Before, After, Bridge)

Opowieść w trzech zdaniach — dobra do postów, reklam wideo, e-maili powitalnych.

> **Przed:** Każdy poniedziałek zaczynasz od gaszenia pożarów w arkuszu grafików.
> **Po:** Grafik układa się sam, a pracownicy wymieniają się zmianami w aplikacji.
> **Most:** Grafikon — pierwsze 14 dni za darmo.

### Inne przydatne

- **4P (Picture, Promise, Prove, Push)** — obraz, obietnica, dowód, ponaglenie; dobra do landing page.
- **ACCA (Awareness, Comprehension, Conviction, Action)** — dla produktów wymagających wyjaśnienia (B2B, finanse).
- **Wąż (Star–Story–Solution)** — bohater, historia, rozwiązanie; teksty storytellingowe, „O nas”.
- **QUEST** — kwalifikuj (dla kogo), zrozum, edukuj, stymuluj, przejdź do sprzedaży; długie strony sprzedażowe.
- **Odwrócona piramida** — najważniejsze na początku; komunikaty prasowe, e-maile, teksty czytane pobieżnie.

## 4. Ton marki

Ton to sposób mówienia, a nie treść. Zapisz go dla marki w 4 osiach (każda w skali 1–5) i trzymaj
się tego we wszystkich tekstach:

| Oś | 1 | 5 |
|---|---|---|
| formalność | „Szanowni Państwo” | „Hej!” |
| powaga | rzeczowy, ekspercki | żartobliwy |
| entuzjazm | spokojny, stonowany | energiczny |
| szacunek | swobodny, ironiczny | pełen szacunku |

### Forma zwracania się

- **„Ty”** — e-commerce B2C, marki młodsze, aplikacje, fitness, moda. Buduje bliskość. Pisz „Ty”
  wielką literą tylko w listach i e-mailach do konkretnej osoby; na stronach i w reklamach zwykle
  małą („sprawdź, co zyskasz”) — ważne, by w jednej marce było jednolicie.
- **„Pan/Pani”, „Państwo”** — kancelarie, medycyna, finanse, klienci 55+, przetargi, B2B tradycyjne.
- **Forma bezosobowa** („Wystarczy zamówić…”) — gdy nie wiadomo, kto czyta; bezpieczna, ale chłodna.
- **Nie mieszaj form** w jednym tekście (częsty błąd: nagłówek „Ty”, formularz „Państwo”).

### Karta tonu (do umieszczenia w briefie)

```
Marka: …       Mówimy jak: [np. doświadczony sprzedawca w sklepie rowerowym]
Tak: konkretnie, z humorem sytuacyjnym, liczby, krótkie zdania
Nie: żargon korporacyjny, wykrzykniki, wersaliki, „najlepszy na rynku”
Słowa nasze: [lista]   Słowa zakazane: [lista]
Forma: Ty (małą literą)   Emoji: tylko w social media, max 1–2
```

### Przykład tego samego komunikatu w trzech tonach

- Formalny (bank): „Środki zostaną zaksięgowane w ciągu jednego dnia roboczego.” → lepiej czynnie:
  „Zaksięgujemy środki w ciągu jednego dnia roboczego.”
- Neutralny (sklep): „Pieniądze wrócą na Twoje konto w ciągu 24 godzin.”
- Swobodny (aplikacja): „Kasa wraca do Ciebie w dobę. Bez pisania maili.”

## 5. Opisy produktowe

### Struktura opisu w sklepie (szablon `copy-szablon opis-produktu`)

1. **Nazwa/H1**: typ produktu + marka + model + kluczowy wyróżnik; fraza główna na początku.
2. **Lead (250–400 znaków)**: dla kogo, jaki problem rozwiązuje, najważniejsza korzyść.
3. **Korzyści w punktach (3–5)**: każdy punkt = korzyść + cecha, która ją uzasadnia.
4. **Rozwinięcie**: sposób użycia, sytuacje, pielęgnacja, zestawienie z innymi produktami.
5. **Specyfikacja w tabeli**: wymiary, materiał, waga, skład, kompatybilność, gwarancja.
6. **Dowód**: opinie, oceny, certyfikaty, nagrody, liczba sprzedanych sztuk.
7. **Rozwiewanie obaw**: dostawa, zwroty, gwarancja, rozmiarówka.
8. **CTA**.

### Zasady

- **Unikalność**: nie kopiuj opisu producenta — duplikat obniża widoczność i nic nie mówi klientowi.
  Przy setkach wariantów pisz szablon z polami zmiennymi, ale lead i korzyści — ręcznie dla
  każdego modelu lub kategorii.
- **Odpowiadaj na pytania, zanim padną**: przejrzyj pytania klientów i opinie (także u konkurencji) —
  każda powtarzająca się wątpliwość zasługuje na zdanie w opisie.
- **Język zmysłów** w modzie, jedzeniu, kosmetykach: faktura, zapach, dźwięk, temperatura.
- **Liczby zamiast przymiotników**: „lekki” → „waży 240 g — mniej niż smartfon”.
- **Skanowalność**: akapity do 3–4 wierszy, punkty, pogrubienia kluczowych korzyści (oszczędnie).
- **Długość**: produkt prosty i tani 300–600 znaków; produkt droższy lub techniczny 1500–3000;
  kategoria sklepu: 150–300 znaków nad listą produktów + 1000–2000 pod listą (SEO).

### Przed/po — opis produktu

**Przed:**
> Nasz innowacyjny plecak to produkt najwyższej jakości, który został wykonany z wysokiej jakości
> materiałów. Jest to idealne rozwiązanie dla każdego, kto ceni sobie komfort i funkcjonalność.
> Posiada wiele kieszeni i jest bardzo pojemny!!!

Problemy (wynik `copy-analiza`): wypełniacze „innowacyjny”, „najwyższej jakości”, „wysokiej jakości”,
strona bierna „został wykonany”, „posiada” zamiast „ma”, trzy wykrzykniki, brak konkretu i CTA,
perspektywa firmy.

**Po:**
> **Plecak miejski 22 l — laptop 15,6" i zakupy w jednym.**
> Osobna, wyściełana komora chroni laptopa, a z przodu mieścisz lunch, bidon i zakupy na wieczór.
> Tkanina z recyklingu (Cordura 500D) nie przemaka w deszczu, a zamek YKK nie zacina się po roku.
> - Waży 780 g — mniej niż pełna butelka wody.
> - Kieszeń antykradzieżowa na plecach — na telefon i klucze.
> - Szelki z pianką 3D — nie wrzynają się w ramiona po godzinie marszu.
>
> **Dodaj do koszyka — wysyłka w 24 h, zwrot przez 30 dni.**

## 6. Teksty na strony WWW

### Strona główna i landing page

- **Sekcja hero** (`copy-szablon landing-hero`): nagłówek z rezultatem (6–12 słów), podtytuł wyjaśniający
  „jak”, jedno główne CTA, dowód społeczny tuż pod przyciskiem.
- **Test pięciu sekund**: po pięciu sekundach czytelnik ma wiedzieć, co to jest, dla kogo i co ma zrobić.
- **Kolejność sekcji**: hero → problem → rozwiązanie (jak działa w 3 krokach) → korzyści → dowody
  (opinie z imieniem, firmą i zdjęciem, liczby, logotypy) → oferta/cennik → FAQ (obiekcje) → CTA końcowe.
- **Jedna strona = jeden cel**: landing kampanii nie ma menu nawigacyjnego ani konkurencyjnych CTA.
- **Przyciski**: czasownik + efekt („Pobierz cennik”, „Umów bezpłatną wycenę”), nie „Wyślij” czy „Kliknij tutaj”.
  Tekst przycisku z perspektywy klienta działa często lepiej: „Chcę bezpłatną wycenę”.
- **Mikrocopy**: pod formularzem „Nie wysyłamy spamu. Odpowiemy w ciągu 2 godzin roboczych.”;
  komunikaty błędów po ludzku („Numer telefonu ma 9 cyfr”, a nie „Błąd walidacji”).

### Strona „O nas”

Pisz o kliencie, nie o firmie: dlaczego powstaliście (problem, który zauważyliście), dla kogo
pracujecie, w czym jesteście lepsi, liczby, ludzie z imienia i nazwiska. Unikaj „dynamicznie
rozwijającej się firmy z wieloletnim doświadczeniem”.

### Strony usług

Nagłówek = usługa + rezultat + (lokalizacja przy usługach lokalnych), np. „Serwis klimatyzacji
w Krakowie — przegląd w 45 minut, z odgrzybianiem”. Opisz przebieg współpracy krok po kroku, cenę lub
widełki („od 250 zł”), czas realizacji, gwarancję, obszar działania.

## 7. SEO copywriting

### Frazy

- **Fraza główna** jedna na stronę; frazy poboczne i synonimy wplataj naturalnie. Język polski ma
  bogatą odmianę — wyszukiwarki rozpoznają formy fleksyjne, więc pisz „ekspresu do kawy”,
  „ekspresem do kawy”, nie wciskaj mianownika na siłę („Kupując ekspres do kawy ekspres do kawy…”).
- **Miejsca obowiązkowe**: title, H1, pierwsze 100 słów, co najmniej jeden H2, adres URL, opis
  alternatywny głównej grafiki, meta description (nie wpływa na ranking, ale jest pogrubiana
  w wynikach i podnosi klikalność).
- **Gęstość**: nie ma magicznej liczby; w praktyce 0,5–2,5%. `copy-analiza --frazy` ostrzega powyżej 3%.
- **Intencja**: fraza „jak wyczyścić ekspres” wymaga poradnika, „ekspres ciśnieniowy cena” — listy
  produktów, „serwis ekspresów Warszawa” — strony usługi. Tekst niezgodny z intencją nie wyjdzie
  wysoko, niezależnie od liczby fraz.
- **Frazy z długim ogonem** i pytania (sekcja FAQ) — łatwiej je zdobyć i trafiają do odpowiedzi AI.

### Title i meta description

| Element | Długość | Zasada |
|---|---|---|
| title | 50–60 znaków (ok. 580 px) | fraza na początku, wyróżnik, marka na końcu po „|” lub „–” |
| meta description | 120–160 znaków (mobile ok. 120) | korzyść + wyróżnik + CTA; unikalna dla każdej podstrony |
| H1 | do ok. 70 znaków | jeden na stronę, może różnić się od title |
| URL | krótki | małe litery, myślniki, bez polskich znaków: `/ekspresy-do-kawy/aroma-3000` |

Przykład:
- title: `Ekspres do kawy Aroma 3000 – espresso w 25 s | Kawex` (52 zn.)
- meta: `Ekspres do kawy Aroma 3000 do biura: 60 filiżanek z jednego zbiornika, samoczyszczenie. Wysyłka w 24 h, 3 lata gwarancji. Sprawdź cenę!` (137 zn.)

Sprawdzenie: `copy-analiza tekst.txt --frazy "ekspres do kawy" --title "…" --meta "…"`.

### Struktura treści pod SEO

- Nagłówki H2/H3 co 200–300 słów, jako odpowiedzi lub pytania, które zadaje użytkownik.
- Pierwszy akapit odpowiada na pytanie z frazy (zwłaszcza w poradnikach) — szansa na fragment wyróżniony.
- Linkowanie wewnętrzne z opisowym tekstem kotwicy („zobacz ekspresy kolbowe”), nie „kliknij tutaj”.
- E-E-A-T: autor z imieniem i doświadczeniem, daty aktualizacji, źródła danych, własne zdjęcia i testy.
- Treść generowana przez AI bez redakcji, faktów i własnego doświadczenia to ryzyko — każde
  twierdzenie sprawdź i dodaj coś, czego nie ma u konkurencji (dane, test, opinia eksperta).

## 8. Reklamy — limity znaków platform

Aktualne wartości wypisuje `copy-szablon --limity`. Limity liczą spacje i znaki interpunkcyjne.
Polskie znaki liczą się jak zwykłe litery (wyjątek: SMS — patrz niżej).

| Platforma | Element | Limit |
|---|---|---|
| Google Ads (RSA) | nagłówek | 30 znaków, do 15 sztuk (min. 3) |
| Google Ads (RSA) | opis | 90 znaków, do 4 sztuk (min. 2) |
| Google Ads | ścieżka wyświetlanego URL | 2 × 15 znaków |
| Google Ads | link do podstrony | tekst 25, opisy 2 × 35 |
| Google Ads | objaśnienie (callout) | 25 znaków |
| Google Ads Performance Max | nagłówek długi | 90 znaków |
| Meta (Facebook/Instagram) | tekst główny | zalecane do 125 (dłuższy zostanie zwinięty) |
| Meta | nagłówek | zalecane do 40 (ucinany od ok. 27 na mobile) |
| Meta | opis linku | zalecane do 30 |
| LinkedIn Ads | tekst wprowadzający | zalecane 150, maks. 600 |
| LinkedIn Ads | nagłówek | zalecane 70, maks. 200 |
| X (Twitter) | wpis | 280 |
| Instagram | opis posta | 2200 (widoczne ok. 125), bio 150 |
| TikTok | opis | 4000 (widoczne ok. 100) |
| YouTube | tytuł / opis | 100 (widoczne ok. 60) / 5000 |
| E-mail | temat / preheader | 30–50 / 40–100 |
| SMS | wiadomość | 160 znaków GSM-7; z polskimi znakami (UCS-2) tylko 70 |

### Google Ads — zasady RSA

- Nagłówki muszą działać w dowolnej kombinacji po trzy — każdy samodzielny, bez „ciągów dalszych”.
- Mieszanka: 3–4 z frazą kluczową, 3–4 korzyści, 2–3 oferta/cena, 2 CTA, 2 dowody („4,9/5 z 2000 opinii”).
- Przypinaj (pin) tylko wtedy, gdy musisz (np. nazwa marki na pozycji 1) — przypinanie obniża siłę reklamy.
- Zakazane: wersaliki („DARMOWA DOSTAWA”), wielokrotne wykrzykniki, wykrzyknik w nagłówku, emoji,
  numery telefonów w tekście, niezweryfikowane superlatywy („nr 1”) bez dowodu na stronie docelowej.

Przykład nagłówków (limit 30):
```
Ekspres do kawy do biura      (26)
Espresso w 25 sekund          (20)
60 filiżanek bez dolewania    (26)
Samoczyszczenie po zmianie    (26)
Wysyłka w 24 h                (14)
3 lata gwarancji              (16)
Sprawdź cenę i zamów          (20)
```

### Meta Ads

- Pierwsze zdanie tekstu głównego jest haczykiem — reszta jest często zwinięta.
- Pisz do jednej osoby, językiem natywnym dla platformy (mniej reklamowo niż w Google).
- Unikaj sformułowań sugerujących cechy osobiste odbiorcy („Masz depresję?”, „Jesteś po rozwodzie?”)
  — zasady reklamowe Meta tego zabraniają.
- Tekst na grafice oszczędnie; najważniejszy komunikat w tekście, nie na obrazie.

## 9. E-mail marketing i treści promocyjne

- **Temat**: 30–50 znaków, najważniejsze na początku; konkret lub ciekawość, bez clickbaitu i bez
  słów spamowych w nadmiarze („DARMOWE!!!”, „100% gratis”). Personalizacja imieniem pomaga, gdy dane są pewne
  (wołacz! „Cześć Tomku”, nie „Cześć Tomek”; w razie wątpliwości bez imienia).
- **Preheader**: dopowiada temat.
- **Jeden cel = jedno CTA** (może wystąpić dwukrotnie: w środku i na końcu).
- **PS** — czytany często; umieść w nim termin lub bonus.
- **Promocje**: podawaj warunki jasno — okres, kwota minimalna, wykluczenia. Przy obniżce ceny
  pokazuj najniższą cenę z 30 dni przed obniżką (dyrektywa Omnibus, ustawa o informowaniu o cenach).
- **Pilność tylko prawdziwa**: fałszywe liczniki i „ostatnie sztuki”, których nie ma, to nieuczciwa
  praktyka rynkowa (UOKiK).
- **Stopka**: dane nadawcy, informacja o przetwarzaniu danych, link do wypisania.

## 10. Typowe błędy językowe w tekstach marketingowych

`copy-sprawdz` wyłapie część z nich (pisownia, interpunkcja, część składni); resztę sprawdza redaktor.

### Leksyka i styl

| Źle / słabo | Lepiej | Uwagi |
|---|---|---|
| posiadamy w ofercie | mamy, oferujemy | „posiadać” to urzędniczy styl |
| dedykowany dla klientów | przeznaczony dla klientów, specjalny | kalka z angielskiego |
| w oparciu o | na podstawie | kalka |
| w każdym bądź razie | w każdym razie | kontaminacja |
| bynajmniej (w znaczeniu „przynajmniej”) | przynajmniej | „bynajmniej” = wcale nie |
| wziąść | wziąć | |
| poszłem | poszedłem | |
| tą książkę / tą ofertę | tę książkę / tę ofertę | biernik: tę |
| włanczać | włączać | |
| na dzień dzisiejszy | dziś, obecnie | pleonazm |
| cofać się do tyłu, akwen wodny, fakt autentyczny | cofać się, akwen, fakt | pleonazmy |
| aktualnie w chwili obecnej | obecnie | pleonazm |
| szereg (w znaczeniu „wiele”) | wiele, kilka | nadużycie |
| ilość osób | liczba osób | policzalne: liczba |
| opcja do wyboru, darmowy prezent | opcja, prezent | pleonazmy |
| wychodząc naprzeciw oczekiwaniom | (wykreśl, podaj konkret) | pusty frazes |
| celem zapewnienia | aby zapewnić | styl urzędowy |
| przy pomocy (narzędzia) | za pomocą | „przy pomocy” — osoby |
| na bazie | na podstawie, z | kalka |
| rezygnować się | rezygnować | |
| wyłącznie tylko | wyłącznie / tylko | pleonazm |

### Gramatyka i interpunkcja

- **Przecinek przed „że”, „który”, „aby”, „ponieważ”, „gdy”** — zawsze, gdy zaczynają zdanie podrzędne.
- **Brak przecinka przed „i”, „oraz”, „lub”, „albo”** w wyliczeniu (wyjątek: powtórzone „i… i…”
  oraz wtrącenia).
- **Imiesłowy na -ąc, -wszy**: przecinek oddziela; ten sam podmiot! Źle: „Wchodząc do sklepu,
  uwagę przykuwa witryna.” Dobrze: „Wchodząc do sklepu, widzisz witrynę.”
- **Wielka litera**: nazwy własne i marki tak; miesiące, dni tygodnia, nazwy stanowisk, zwykłe
  nazwy produktów („ekspres”, „krem”) — małą. W nagłówkach po polsku piszemy wielką literą tylko
  pierwsze słowo („Nowa kolekcja na wiosnę”, nie „Nowa Kolekcja Na Wiosnę”).
- **Skróty i jednostki**: „zł”, „kg”, „min” bez kropki; „tys.”, „ok.”, „np.” z kropką; spacja
  między liczbą a jednostką („25 zł”, „5 kg”, „20%” — w polskiej normie typograficznej także
  „20 %”, ale w marketingu przyjęła się forma łączna — wybierz jedną i trzymaj się jej).
- **Liczby**: separator tysięcy spacją („12 500 zł”), przecinek dziesiętny („4,9/5”), zakresy
  półpauzą bez spacji („10–15 min”).
- **Myślnik**: półpauza ze spacjami „ – ” albo pauza „—”; nie dywiz „-” w zdaniu.
- **Cudzysłów polski**: „…” (dolny i górny), zagnieżdżony »…« lub ‚…’.
- **Twarda spacja** po jednoliterowych spójnikach i przyimkach (w, z, i, a, o, u) w nagłówkach
  i tekstach na WWW (`&nbsp;`), żeby nie zostawały na końcu wiersza.
- **Wołacz** w personalizacji: „Pani Anno”, „Panie Tomaszu”, „Cześć Kasiu”.
- **Odmiana nazw marek**: odmieniamy („w Allegro” nie, bo nieodmienne; „kupisz w Biedronce”,
  „z iPhone’a”, „do Excela”). Apostrof tylko, gdy wymowa nie zgadza się z pisownią (iPhone’a, Steve’a).
- **„Wszystkie produkty zostały…”** — unikanie strony biernej (patrz rozdział 11).

### Anglicyzmy

W tekstach dla szerokiego odbiorcy stosuj polskie odpowiedniki (lista w `copy-analiza`): event →
wydarzenie, feedback → opinia, benefit → korzyść, deadline → termin, content → treść, insight →
spostrzeżenie, target → grupa docelowa. Zapożyczenia utrwalone (newsletter, e-mail, marketing,
laptop, bestseller) są poprawne. W tekstach dla branż (IT, marketing B2B) żargon bywa naturalny —
decyduje odbiorca, nie autor.

## 11. Checklisty

### Przed oddaniem każdego tekstu

- [ ] Jeden cel tekstu i jedno główne CTA.
- [ ] Nagłówek przechodzi test 4U (min. 3 z 4).
- [ ] Pierwsze zdanie mówi o czytelniku, nie o firmie.
- [ ] Każdy przymiotnik oceniający ma dowód (liczba, fakt, opinia) albo został usunięty.
- [ ] Brak strony biernej tam, gdzie da się napisać, kto działa.
- [ ] Średnia długość zdania ≤ 15 słów (sprzedaż) / ≤ 20 (technika); FOG-PL w docelowym zakresie.
- [ ] Brak wypełniaczy i pustych sloganów z listy `copy-analiza`.
- [ ] Jedna forma zwracania się (Ty / Państwo) w całym tekście.
- [ ] Wykrzykniki: 0–1. Wersaliki: brak.
- [ ] `copy-sprawdz` — zero błędów poza nazwami własnymi.
- [ ] Liczby, ceny, terminy, nazwy — sprawdzone z briefem.
- [ ] Tekst przeczytany na głos (potknięcia = zdania do poprawy).

### SEO

- [ ] Fraza główna w title, H1, pierwszym akapicie, jednym H2, URL, alt grafiki.
- [ ] Title 50–60 zn., meta 120–160 zn., unikalne.
- [ ] Gęstość frazy ≤ 2,5% i naturalna odmiana.
- [ ] Nagłówki co 200–300 słów, FAQ z pytaniami użytkowników.
- [ ] Linki wewnętrzne z opisową kotwicą.

### Reklama

- [ ] Limity znaków (`copy-szablon --limity`) zachowane dla każdego pola.
- [ ] Nagłówki RSA działają w dowolnej kombinacji.
- [ ] Obietnica reklamy = to, co jest na stronie docelowej (zgodność komunikatu).
- [ ] Brak zakazanych elementów (wersaliki, !!!, niezweryfikowane „nr 1”, cechy osobiste w Meta).
- [ ] Warunki promocji i najniższa cena z 30 dni (jeśli obniżka).

### Opis produktu

- [ ] Nazwa z typem, marką, modelem, wyróżnikiem.
- [ ] Lead: dla kogo + problem + korzyść.
- [ ] 3–5 punktów korzyść + cecha.
- [ ] Specyfikacja w tabeli, bez sprzeczności z opisem.
- [ ] Odpowiedzi na najczęstsze pytania i obawy (rozmiar, dostawa, zwrot).
- [ ] Opis unikalny (nie kopia od producenta).

## 12. Przykłady przed/po

### Strona usługi (B2B)

**Przed:**
> Jesteśmy dynamicznie rozwijającą się firmą, która od wielu lat świadczy kompleksowe usługi
> w zakresie obsługi informatycznej przedsiębiorstw. Nasz profesjonalny zespół zapewnia
> indywidualne podejście do każdego klienta oraz rozwiązania na najwyższym poziomie.

**Po:**
> **Informatyk na etacie za ułamek etatu.**
> Odpowiadamy na zgłoszenia w 15 minut, a 8 na 10 problemów rozwiązujemy zdalnie, zanim ktoś
> zdąży zrobić kawę. Obsługujemy 140 firm od 5 do 200 stanowisk — od kancelarii po zakład produkcyjny.
> **Umów bezpłatny audyt sieci — pokażemy, co może się zepsuć w tym roku.**

Co się zmieniło: z „my” na korzyść klienta, zamiast 6 wypełniaczy — 4 liczby, zdanie 36-wyrazowe
podzielone na krótkie, dodane CTA z obniżeniem ryzyka („bezpłatny”).

### Reklama Meta

**Przed:** „NAJLEPSZE BUTY NA RYNKU!!! Sprawdź naszą nową kolekcję, która została stworzona z myślą o Tobie!”
**Po:** „Przeszliśmy w nich 400 km po Beskidach. Podeszwa Vibram, 890 g para, wodoodporne. Do niedzieli −25%.”

### E-mail — temat

**Przed:** „Newsletter nr 34 – nowości w naszym sklepie” (nic nie obiecuje)
**Po:** „Tomku, Twój rozmiar wrócił — tylko do czwartku” (personalizacja w wołaczu, konkret, pilność prawdziwa)

### Nagłówek landing page

**Przed:** „Innowacyjna platforma do zarządzania projektami”
**Po:** „Projekty oddawane w terminie — bez cotygodniowych zebrań statusowych”

### Opis kategorii w sklepie

**Przed:** „Oferujemy szeroki wachlarz butów do biegania wysokiej jakości w atrakcyjnych cenach.”
**Po:** „Buty do biegania po asfalcie, w terenie i na bieżni — 240 modeli od 199 zł. Nie wiesz,
który wybrać? Filtruj po amortyzacji i dropie albo napisz do nas — dobierzemy model w 10 minut.”

## 13. Praca z modelem AI i treścią klienta

- Zanim napiszesz, **zbierz fakty** (brief, strona klienta, specyfikacje, opinie). Nie wymyślaj liczb,
  certyfikatów, nagród ani opinii — w miejscu brakującego faktu wstaw `[DO UZUPEŁNIENIA: …]`.
- Dawaj **2–3 warianty** nagłówków i CTA do testów A/B; opisz, czym się różnią (korzyść, ciekawość, pilność).
- Po wygenerowaniu **zawsze** `copy-analiza` + `copy-sprawdz`; typowe ślady tekstu maszynowego:
  „w dzisiejszym dynamicznym świecie”, „odkryj”, „przenieś na wyższy poziom”, „nie tylko…, ale także…”
  w co drugim zdaniu, trójki przymiotników, przesadne myślniki, puste zakończenia („Podsumowując…”).
- Przy branżach regulowanych (suplementy, żywność, kosmetyki, leki, finanse) sprawdź dopuszczalne
  oświadczenia: np. dla suplementów tylko zatwierdzone oświadczenia zdrowotne UE, dla kosmetyków brak
  obietnic leczniczych, dla kredytów obowiązkowy przykład reprezentatywny z RRSO.

## 14. Szybka ściąga poleceń

```bash
copy-szablon --lista                          # dostępne szkielety
copy-szablon aida --produkt "X" --odbiorca "Y" # szkielet AIDA
copy-szablon --limity                          # limity znaków platform
copy-analiza tekst.txt                         # czytelność i styl
copy-analiza tekst.txt --frazy "a,b" --title "…" --meta "…"   # + SEO
copy-analiza tekst.txt --json > wersja1.json   # do porównania wersji
copy-sprawdz tekst.txt                         # LanguageTool pl-PL
echo "Tekst do sprawdzenia." | copy-sprawdz -  # ze standardowego wejścia
```

## 15. Warsztat rozszerzony (od 2026-10-01) — kolejne skille i polecenia

Ten skill daje metodykę i formuły. Warsztat narzędziowy rozwijają skille (pakiet
`/danaco-nexus/danaco-programs/tresci/warsztat-copy`):

| Skill | Polecenia | Kiedy |
|---|---|---|
| `copy-slowo` | `synonimy`, `kolokacje`, `odmiana`, `python-copy` | dobór słowa: synonim w formie z tekstu, konkret zamiast ogólnika, naturalne połączenia, odmiana nazw i liczebników |
| `copy-slogany-naglowki` | `rymy`, `rytm`, `copy-naglowki` | slogan, hasło kampanii, H1 hero, tematy e-maili, nagłówki Ads — ranking wariantów |
| `copy-redakcja` | `copy-styl`, `czytelnosc`, `copy-ton`, `typografia-pl` | redakcja na lematach, czytelność PL/EN, ton marki i emocje, polska typografia |
| `copy-seo-badanie` | `copy-podpowiedzi`, `copy-konkurencja`, `copy-serp` | pytania klientów i intencje, analiza konkurencji, title/meta w pikselach |
| `copy-kanaly-testy` | `copy-limity`, `copy-ab` | limity 47 kanałów, SMS GSM-7/UCS-2, statystyka testów A/B |
| `copy-prawo-reklamy` | `copy-claimy` | claimy, Omnibus, gratis, zdrowie, kosmetyki, greenwashing, influencerzy, raty |

Przebieg z nowymi narzędziami: research (`copy-podpowiedzi`, `copy-konkurencja`) → szkielet (`copy-szablon`)
→ warianty nagłówków (`copy-naglowki`, `rytm`) → tekst → `copy-styl` → `czytelnosc` → `copy-ton --cel …`
→ `copy-sprawdz` → `copy-claimy` → `copy-limity`/`copy-serp` → `typografia-pl` → test (`copy-ab`).
