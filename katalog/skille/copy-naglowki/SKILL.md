---
name: copy-naglowki
description: "copy-naglowki: ocena i ranking wariantów nagłówków, haseł hero, tematów e-maili, nagłówków Google Ads i tytułów produktów PL/EN – długość pod kanał, 4U (Useful, Urgent, Unique, Ultra-specific), korzyść, konkret, perspektywa „Ty”, jasność, brzmienie, fraza kluczowa, ostrzeżenia prawne i podobieństwo wariantów. Sięgaj po copy-naglowki przy „wybór najlepszego nagłówka z kilkunastu wariantów”, „tematy e-maili przed testem A/B”, „nagłówki Google Ads i tytuły produktów”, „czy warianty testują różne kąty”. Opcje: --plik, --typ, --fraza, --en, --json. Brzmienie sloganu ocenia rytm, rymy podaje rymy, claimy prawne sprawdza copy-claimy."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program copy-naglowki (warsztat-copy): kod na potrzeby Danaco; dane częstości: wordfreq (Apache-2.0, dane CC BY-SA 4.0)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0382
  program: copy-naglowki
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0"
---

# copy-naglowki — ranking wariantów nagłówków

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Opcje i wzorce wywołań
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

Polecenie `copy-naglowki` ocenia warianty nagłówków i układa je w ranking.
Działa dla polskiego i angielskiego.

Co ocenia:

- długość pod wybrany kanał (hero, SEO, reklamy, e-mail, media społecznościowe, produkt, slogan);
- cechy 4U: Useful, Urgent, Unique, Ultra-specific;
- korzyść, konkret i perspektywę „Ty”;
- jasność (słowa rzadkie, frazesy), brzmienie i frazę kluczową;
- ostrzeżenia prawne (claimy do sprawdzenia);
- podobieństwo wariantów między sobą.

Nagłówek czyta pięć razy więcej osób niż resztę tekstu.
Ranking to filtr, który oszczędza ślepe uliczki; decyzja i test należą do człowieka.

### Kiedy użyć `copy-naglowki`

- wybór najlepszego nagłówka z kilkunastu wariantów;
- tematy e-maili przed testem A/B;
- nagłówki Google Ads i tytuły produktów;
- sprawdzenie, czy warianty testują różne kąty.

### Kiedy nie używać

- Ocena brzmienia sloganu (sylaby, metrum, aliteracje): `rytm`.
- Rymy do hasła: `rymy`.
- Redakcja tekstu ciągłego: `copy-redakcja`.
- Prawna ocena claimu: `copy-claimy`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| brzmienie sloganu | `rytm` | osobny skill |
| rymy i asonanse | `rymy` | osobny skill |
| limity znaków platform | `copy-limity` | po wyborze finalistów |
| statystyka testu A/B | `copy-ab` | próba i wynik testu |
| prawna ocena claimu | `copy-claimy` | każdy finalista |
| ton marki | `copy-ton` | zgodność wariantów |
| dobór słowa, synonimy | `copy-slowo` | do poprawy jasności |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/copy-naglowki` |
| Program | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/naglowki.py` |
| Wersja | 1.0 (warsztat-copy 2026-10-01) |
| Opis w rejestrze | `danaco-id-0382`, dział `dokumenty` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-dokumenty`.
- Wynik pojawia się w czasie krótszym niż sekunda.

## 4. Opcje i wzorce wywołań

```
copy-naglowki "wariant" ["wariant2" …] [--plik PLIK] [--typ TYP] [--fraza "FRAZA"] [--en] [--json]
```

| Opcja | Działanie |
|---|---|
| `"wariant" …` albo `--plik plik.txt` | warianty; w pliku jeden w wierszu, `#` to komentarz |
| `--typ hero\|seo\|ads\|email\|social\|produkt\|slogan` | długość idealna i maksymalna dla kanału |
| `--fraza "…"` | fraza kluczowa: punkty za obecność i miejsce w pierwszych 40% nagłówka |
| `--en` | język angielski |
| `--json` | wynik maszynowy |

Długości pod kanał: hero 25–70 (maksimum 100), seo 40–60 (65), ads 20–30 (30), email 25–50 (70), social 40–90 (150), produkt 40–75 (120), slogan 12–40 (60).

Składniki oceny, 4U i uwagi programu: `references/typy-dlugosci-i-skladniki-oceny.md`.

### Wzorce wywołań

Warianty w wierszu poleceń z frazą kluczową:

```
copy-naglowki "Oszczędź 10 godzin miesięcznie" "Biuro rachunkowe Kraków – rozliczamy VAT i ZUS za Ciebie" --fraza "biuro rachunkowe"
```

Warianty z pliku, typ hero:

```
copy-naglowki --plik warianty.txt --typ hero --fraza "biuro rachunkowe"
```

Tematy e-maili z wynikiem maszynowym:

```
copy-naglowki --plik tematy.txt --typ email --json
```

Nagłówki reklam:

```
copy-naglowki --plik ads.txt --typ ads --fraza "ekspres"
```

### Składniki oceny

- długość 15 punktów, korzyść 15, konkret 15;
- odbiorca („Ty”, tryb rozkazujący) 10, pilność 8, wyjątkowość 8, słowa mocy 8;
- jasność 11, brzmienie 10, fraza 10;
- suma daje od 0 do 100, z karami za clickbait, wersaliki i wielokrotne wykrzykniki.

## 5. Zasady pracy

- **Warianty z różnych kątów.** Testuj korzyść, ból, dowód, ciekawość, a nie drobne przeróbki jednego zdania.
- **Typ i fraza jawnie.** `--typ` ustawia długość pod kanał, `--fraza` nagradza frazę SEO.
- **Połącz zwycięzców.** Zwycięzca z frazą i drugi z mocną liczbą często łączą się w lepszy trzeci.
- **Liczby muszą mieć pokrycie.** „10 godzin” bez danych to claim wprowadzający w błąd.
- **Claimy do sprawdzenia.** Uwaga programu o superlatywie, gratisie lub eko oznacza `copy-claimy`.
- **Ranking nie rozumie oferty.** Wysoka ocena nie zastępuje decyzji i testu.
- **Zapisuj warianty w pliku.** Jeden w wierszu; komentarze po `#`.

### Nagłówek, slogan, hasło: czym się różnią

| Rodzaj | Zadanie | Długość |
|---|---|---|
| nagłówek hero (H1) | co dostaję i dlaczego teraz | 4–12 słów, 25–70 znaków |
| nagłówek sekcji (H2) | korzyść konkretnej sekcji | 3–8 słów |
| temat e-maila | otwarcie wiadomości | 25–50 znaków |
| nagłówek Google Ads | dopasowanie i wyróżnik | najwyżej 30 znaków |
| slogan marki | pozycjonowanie na lata | 2–6 słów, najwyżej 12 sylab |

### Bank kątów do burzy wariantów

| Kąt | Szkielet nagłówka |
|---|---|
| Wynik | „[Efekt liczbowy] w [czas]” |
| Ból | „Koniec z [ból]. [Rozwiązanie]” |
| Łatwość | „[Efekt] jednym [kliknięciem]” |
| Oszczędność | „Oszczędź [kwota lub czas] na [czynność]” |
| Dowód | „[Liczba] [klientów] [robi X] z [marka]” |
| Porównanie | „[Cecha] jak [punkt odniesienia], [przewaga]” |
| Tożsamość | „Dla tych, którzy [wartość]” |
| Ciekawość | „Dlaczego [nieoczywisty fakt]?” |

## 6. Przepisy

Przepisy tworzą potrzebne pliki w bieżącym katalogu.

### 6.1. Próba działania z rejestru

```bash przepis
copy-naglowki "Oszczędź 10 godzin miesięcznie" --json > /dev/null && echo naglowki-dziala
# oczekiwane: naglowki-dziala
```

### 6.2. Ranking nagłówków hero usługi

```bash przepis
copy-naglowki "Księgowość bez stresu dla firm z Krakowa" "Oszczędź 10 godzin miesięcznie na księgowości" "Biuro rachunkowe Kraków – rozliczamy VAT i ZUS za Ciebie" "Kompleksowe usługi księgowe na najwyższym poziomie" --fraza "biuro rachunkowe"
# oczekiwane: Biuro rachunkowe Kraków
# oczekiwane: [66]
```

Wariant z frazą na początku i konkretem VAT i ZUS wygrywa z wariantem bez frazy.

### 6.3. Ranking tematów e-maili

```bash przepis
cat > tematy.txt <<'EOF'
Anna, Twoja kawa czeka – -15% do niedzieli
Ostatni dzień darmowej dostawy!!!
3 sposoby na espresso jak z kawiarni
Czy Twój ekspres potrzebuje odkamieniania?
Nowości w sklepie
NIE UWIERZYSZ, co zrobiliśmy z kawą
EOF
copy-naglowki --plik tematy.txt --typ email
# oczekiwane: Anna, Twoja kawa czeka
# oczekiwane: [62]
```

### 6.4. Ranking nagłówków sekcji hero produktu

```bash przepis
cat > hero.txt <<'EOF'
Cichy ekspres do kawy – 39 dB, czyli ciszej niż rozmowa
Oszczędź 1200 zł rocznie na kawie na mieście
Espresso jak z kawiarni w 30 sekund
Koniec z kolejką po kawę. Ekspres Aroma 3000
Innowacyjny ekspres najwyższej jakości
EOF
copy-naglowki --plik hero.txt --typ hero --fraza "ekspres do kawy"
# oczekiwane: Cichy ekspres do kawy
```

### 6.5. Ostrzeżenie o zbyt podobnych wariantach

```bash przepis
copy-naglowki "Kawa jak z kawiarni" "Kawa jak z kawiarni w domu" "Oszczędź 1200 zł rocznie na kawie"
# oczekiwane: podobne
```

Program wypisuje pary o podobieństwie od 0,6. Testuj kąty, a nie przeróbki jednego zdania.

### 6.5a. Wszystkie typy kanałów

```bash przepis
for typ in hero seo ads email social produkt slogan; do
  copy-naglowki "Oszczędź 10 godzin miesięcznie" --typ "$typ" --json > /dev/null || echo "blad $typ"
done
echo typy-ok
# oczekiwane: typy-ok
```

### 6.6. Wersja angielska

```bash przepis
copy-naglowki "Save 10 hours a month on bookkeeping" "Bookkeeping made easy" --en --typ hero > /dev/null && echo angielski-ok
# oczekiwane: angielski-ok
```

### 6.7. Wynik maszynowy

```bash przepis
copy-naglowki "Oszczędź 10 godzin miesięcznie" --json | head -c 1 | awk '$0 ~ /[\[{]/ {print "json"}'
# oczekiwane: json
```

### 6.8. Zestaw nagłówków reklamowych

```bash przepis-bez-uruchomienia
# powód: wymaga zestawu nagłówków reklamowych klienta i programu copy-limity do sprawdzenia limitów
copy-naglowki --plik ads.txt --typ ads --fraza "ekspres"
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wysoka ocena, ale słaby sens | heurystyka liczy cechy, nie rozumie oferty | ranking to filtr; decyzja i test należą do człowieka |
| „brak frazy” mimo frazy w odmianie | dopasowanie po rdzeniu | zostaw frazę w formie, której ludzie szukają |
| uwaga „claim do sprawdzenia” | superlatyw, gratis, eko | `copy-claimy --tekst "…"` |
| niska ocena długości | zła wartość `--typ` | wybierz typ zgodny z kanałem |
| ostrzeżenie o podobieństwie | warianty różnią się o słowo | zmień kąt komunikacji |
| kary za wersaliki i „!!” | clickbait | usuń wersaliki i nadmiar wykrzykników |
| słowo rzadkie obniża jasność | specjalistyczny termin | zamień na potoczny odpowiednik |

## 8. Weryfikacja wyniku

- Ranking obejrzano razem z uwagami, nie tylko z ocenami.
- Wybrane warianty mieszczą się w limicie kanału (`copy-limity`).
- Claimy z uwag sprawdzono (`copy-claimy`).
- Do testu trafiły 2–4 warianty różnych kątów.
- Liczby w nagłówkach mają pokrycie w danych.
- Brzmienie finalistów oceniono `rytm`.

## 9. Licencja programu

Program `copy-naglowki` powstał na potrzeby Danaco.
Dane częstości słów pochodzą z wordfreq (Apache-2.0, dane CC BY-SA 4.0).

Wygenerowany ranking nie podlega licencjom źródeł danych.

## 10. Procedury krok po kroku

### 10.1. Wybór nagłówka hero

1. Zapisz brief: dla kogo, jaki problem, jaka obietnica, jaki dowód.
2. Napisz 20–40 wariantów z różnych kątów.
3. Zapisz je w pliku i uruchom `copy-naglowki --plik warianty.txt --typ hero --fraza "…"`.
4. Odrzuć dolną połowę, popraw warianty z uwagami.
5. Połącz zwycięzcę z mocną liczbą z drugiego miejsca i oceń ponownie.
6. Sprawdź claimy i brzmienie finalistów.

### 10.2. Temat e-maila przed testem A/B

1. Napisz 6–10 tematów z różnych kątów.
2. Uruchom `copy-naglowki --plik tematy.txt --typ email`.
3. Sprawdź, czy kluczowa treść mieści się w pierwszych około 35 znakach.
4. Usuń nadmiar wykrzykników, wersaliki i słowa spamowe.
5. Wybierz 2–4 tematy różnych kątów do testu A/B.

### 10.3. Zestaw nagłówków Google Ads

1. Napisz warianty według ról: 3–4 z frazą, 3 korzyści, 2 dowody, 2 oferta, 2 wezwania, 1–2 marka.
2. Uruchom `copy-naglowki --plik ads.txt --typ ads --fraza "…"`.
3. Sprawdź limity: `copy-limity`.
4. Upewnij się, że każdy nagłówek działa samodzielnie.

### 10.4. Sekcja hero produktu

1. Wybierz H1 z rankingu.
2. Zbuduj podtytuł z drugiego kąta i dowodem liczbowym.
3. Wybierz wezwanie do działania (czasownik z kolokacji).
4. Dodaj dowód pod wezwaniem (ocena, liczba opinii).
5. Zaplanuj test A/B dwóch H1 różnych kątów.

### 10.5. Czy warianty testują różne kąty

1. Uruchom ranking i przeczytaj pary „zbyt podobne”.
2. Zastąp jeden z pary wariantem z innego kąta.
3. Powtórz, aż zostaną warianty o niskim podobieństwie.

### 10.6. Ocena nagłówka angielskiego

1. Uruchom `copy-naglowki "…" --en --typ hero`.
2. Sprawdź uwagi o jasności i frazesach.
3. Oceń brzmienie `rytm "…" --en`.

### 10.7. Proces od briefu do zwycięzcy

1. Brief w jednym zdaniu: dla kogo, jaki problem, jaka obietnica, jaki dowód. Bez tego nie pisz.
2. Kąty komunikacji (5–8): korzyść główna, ból, wynik liczbowy, szybkość lub łatwość, status lub emocja, dowód społeczny, nowość, przeciwnik („zamiast…”), ciekawość, oszczędność.
3. Warianty: 3–5 na kąt, razem 20–40, zapisane w pliku jeden w wierszu.
4. Selekcja: `copy-naglowki --plik warianty.txt --typ hero --fraza "…"`; odrzuć dolną połowę, popraw warianty z uwagami (frazes, słowa rzadkie, brak konkretu).
5. Szlif brzmienia: `rytm --plik finalisci.txt --sortuj`, rymy: `rymy`.
6. Kontrole: `copy-claimy` (prawo), `copy-limity` (miejsce), `copy-ton` (ton marki).
7. Test: 2–4 finalistów różnych kątów (program ostrzega, gdy warianty są zbyt podobne), potem `copy-ab`.

### 10.8. Zasady rzemiosła nagłówka

1. Korzyść ważniejsza niż cecha.
2. Liczba ważniejsza niż przymiotnik.
3. „Ty” ważniejsze niż „my”.
4. Konkret ważniejszy niż superlatyw.
5. Najważniejsze słowa na początku, bo nagłówek bywa obcinany w wynikach wyszukiwania i na telefonie.
6. Jedna myśl na nagłówek; podtytuł dopowiada dowód.
7. Nie powtarzaj w H1 tego, co mówi logo.
8. Gra słów tylko wtedy, gdy jest zrozumiała w jednej sekundzie.

### 10.9. Nagłówki produktów

1. Użyj `--typ produkt` (idealnie 40–75 znaków, maksimum 120).
2. Zacznij od nazwy typu produktu i kluczowej cechy.
3. Dodaj jedną liczbę lub parametr.
4. Sprawdź ostrzeżenia o claimach.
5. Porównaj warianty i wybierz ten, który jest jasny bez opisu.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| 4U | Useful, Urgent, Unique, Ultra-specific |
| hero | główna sekcja strony z nagłówkiem H1 |
| fraza kluczowa | fraza, której szukają użytkownicy |
| kąt komunikacji | sposób przedstawienia obietnicy (korzyść, ból, dowód) |
| RSA | responsywna reklama w Google Ads |
| preheader | krótki tekst po temacie wiadomości e-mail |
| clickbait | nagłówek obiecujący więcej, niż daje treść |
| claim | twierdzenie reklamowe wymagające pokrycia |
| frazes | utarty zwrot bez treści |
| test A/B | porównanie dwóch wariantów na odbiorcach |

## 12. Najczęstsze pytania

**Czy ranking wskazuje najlepszy nagłówek?**
Wskazuje najlepszy według cech tekstu. Zwycięzcę potwierdza test A/B.

**Jak ustawić długość pod kanał?**
Opcją `--typ`.

**Do czego służy `--fraza`?**
Daje punkty za obecność frazy i jej miejsce w pierwszych 40% nagłówka.

**Dlaczego dostałem ostrzeżenie o claimie?**
Nagłówek zawiera superlatyw, gratis lub eko; sprawdź `copy-claimy`.

**Dlaczego warianty są „zbyt podobne”?**
Różnią się o słowo; test nic by nie pokazał. Zmień kąt.

**Czy program obsługuje angielski?**
Tak, z opcją `--en`.

**Jak dostać wynik w JSON?**
`--json`.

**Czy mogę ocenić tytuły produktów?**
Tak, z `--typ produkt`.

**Czy program zastępuje test A/B?**
Nie. Filtruje warianty przed testem.

**Ile wariantów warto ocenić?**
20–40, z 5–8 kątów komunikacji.

**Co zrobić z nagłówkiem, który ma wysoką ocenę, ale nie ma frazy?**
Połącz go z wariantem, który ma frazę, i oceń ponownie.

**Dlaczego temat e-maila z wykrzyknikami dostał karę?**
Wielokrotne wykrzykniki i słowa spamowe zwiększają ryzyko filtra.

**Czy mogę ocenić nagłówki bez frazy kluczowej?**
Tak, `--fraza` jest opcjonalne.

**Czy plik wariantów może mieć komentarze?**
Tak, wiersze zaczynające się od `#` są komentarzami.

**Dlaczego kwota w nagłówku wymaga obliczenia?**
Liczba w nagłówku musi mieć pokrycie w danych, inaczej jest claimem wprowadzającym w błąd.

## 13. Lista kontrolna przed oddaniem

- [ ] Wybrano `--typ` zgodny z kanałem.
- [ ] Podano `--fraza`, gdy liczy się SEO lub Ads.
- [ ] Warianty pochodzą z różnych kątów komunikacji.
- [ ] Uwagi programu przeczytane i uwzględnione.
- [ ] Claimy sprawdzone w `copy-claimy`.
- [ ] Liczby w nagłówkach mają pokrycie w danych.
- [ ] Limity znaków sprawdzone w `copy-limity`.
- [ ] 2–4 finalistów różnych kątów wybrano do testu.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/typy-dlugosci-i-skladniki-oceny.md](references/typy-dlugosci-i-skladniki-oceny.md) | gdy wybierasz `--typ`, chcesz zrozumieć ocenę, 4U, kary i uwagi programu |
| [references/rankingi-przyklady-i-proces.md](references/rankingi-przyklady-i-proces.md) | gdy chcesz zobaczyć rankingi z przykładami, zbudować sekcję hero, temat e-maila lub zestaw reklam |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-naglowki` · danaco-id-0382 · plik `SKILL.md`
