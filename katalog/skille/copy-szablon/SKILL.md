---
name: copy-szablon
description: "copy-szablon: szkielety polskich tekstów reklamowych według modeli AIDA, PAS, FAB, 4U i BAB, a także opis produktu, hero strony, e-mail, Google Ads i Meta Ads, wraz z limitami znaków platform; wynik na standardowym wyjściu, z polami w nawiasach kwadratowych do uzupełnienia. OBOWIĄZKOWO użyj na początku pisania tekstu sprzedażowego według formuły, przy nowym opisie produktu, landingu lub reklamie oraz do sprawdzenia limitów znaków reklam i meta tagów. Narzędzie daje tylko szkielet, a nie gotową treść; do oceny gotowego tekstu służy copy-analiza, a do poprawności językowej copy-sprawdz."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program copy-szablon: narzędzie wewnętrzne Danaco"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0385
  program: copy-szablon
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0"
---

# copy-szablon

Skill opisuje polecenie `copy-szablon` w wersji 1.0 (Python, biblioteka standardowa), które wypisuje szkielety polskich
tekstów reklamowych oraz limity znaków platform. Należy do zestawu narzędzi copywriterskich Danaco razem z `copy-analiza` i
`copy-sprawdz`.

## Do czego służy

`copy-szablon` pomaga zacząć pisanie od sprawdzonej struktury. Dla wybranego modelu lub formatu wypisuje szkielet tekstu z polami
w nawiasach kwadratowych do uzupełnienia, z wpisanym produktem i odbiorcą oraz z limitami znaków właściwymi dla elementu.

Dostępne szkielety:

| Nazwa | Zastosowanie |
|---|---|
| `aida` | Attention, Interest, Desire, Action: strony produktowe, ulotki, dłuższe reklamy |
| `pas` | Problem, Agitate, Solution: usługi, oprogramowanie, e-maile |
| `fab` | Features, Advantages, Benefits: opisy techniczne i B2B |
| `4u` | test nagłówka: Useful, Urgent, Unique, Ultra-specific |
| `bab` | Before, After, Bridge: posty, reklamy wideo, e-maile powitalne |
| `opis-produktu` | struktura opisu produktu w sklepie |
| `landing-hero` | sekcja hero strony głównej lub landingu |
| `email` | wiadomość e-mail: temat, preheader, treść, PS |
| `google-ads` | nagłówki i opisy reklamy RSA |
| `meta-ads` | tekst reklamy na Facebooku i Instagramie |

Najważniejsze cechy:

- wynik na standardowym wyjściu, bez zapisu plików,
- opcje `--produkt` i `--odbiorca` wpisują dane do szkieletu,
- `--lista` wypisuje dostępne szkielety, a `--limity` limity znaków platform,
- działa lokalnie, bez sieci.

Pomiar z 01.10.2026: `copy-szablon aida --produkt 'ekspres' --odbiorca 'kawiarnie'` wypisał szkielet AIDA z limitem nagłówka 60
znaków i polami do uzupełnienia.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| start pisania tekstu sprzedażowego według formuły | `copy-szablon` | szkielet, nie gotowa treść |
| sprawdzenie limitów znaków reklam i meta tagów | `copy-szablon --limity` | |
| szkielet opisu produktu, hero, e-maila, reklam | `copy-szablon` | |
| ocena czytelności, wypełniaczy, CTA, SEO gotowego tekstu | `copy-analiza` | po napisaniu |
| pisownia, gramatyka, interpunkcja | `copy-sprawdz` | po napisaniu |
| limity dla 47 kanałów | `copy-limity` | szerszy zestaw niż `--limity` |
| ocena nagłówków i rytm | `copy-naglowki`, `rytm` | warianty nagłówków |
| ton tekstu | `copy-ton` | |
| redakcja stylu | `copy-styl` | |

Zasada rozstrzygania: `copy-szablon` jest pierwszym krokiem pisania, a `copy-analiza` i `copy-sprawdz` ostatnimi. Nie traktuj szkieletu
jako gotowego tekstu.

### Czego copy-szablon nie robi

- Nie pisze gotowej treści. Wypisuje pola do uzupełnienia.
- Nie sprawdza gotowego tekstu. Do tego służą `copy-analiza` i `copy-sprawdz`.
- Nie używa polskich znaków w szkieletach (na przykład "Pozadanie", "Dzialanie"); nagłówki trzeba przed publikacją przepisać poprawną
  polszczyzną.
- Nie rozpoznaje nazw z literówką lub wielkimi literami: `AIDA` zamiast `aida` kończy się błędem.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `copy-szablon` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/copy-szablon` |
| Program | `/danaco-nexus/danaco-programs/tresci/copywriting/copy.py` (Python, biblioteka standardowa) |
| Wersja | 1.0 |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `copy-szablon --lista` |

Polecenie nie zapisuje niczego na dysku i nie wymaga sieci. Wynik kieruj do pliku w katalogu projektu lub `$TMPDIR`, jeśli ma służyć
dalszej pracy.

## Zasady uruchamiania

1. **Nazwa szkieletu małymi literami** zgodnie z `copy-szablon --lista`.
2. **Dane wejściowe bez polskich znaków w parametrach?** Parametry mogą mieć polskie znaki; szkielet sam jest bez nich.
3. **Pola w nawiasach kwadratowych uzupełnij.** Nie publikuj szkieletu z pustymi polami.
4. **Nagłówki przepisz poprawną polszczyzną** przed publikacją.
5. **Limity sprawdzaj poleceniem `--limity`** i porównuj z długością gotowego tekstu.
6. **Po napisaniu uruchom `copy-analiza` i `copy-sprawdz`.**
7. **Nie wymyślaj faktów.** W miejscu brakującego faktu zostaw wyraźne pole do uzupełnienia, a nie liczbę zmyśloną.

## Wywołania

```
copy-szablon --lista
copy-szablon aida --produkt 'ekspres do kawy' --odbiorca 'właściciele kawiarni'
copy-szablon opis-produktu --produkt 'Aroma 3000' --odbiorca 'biuro 10-osobowe'
copy-szablon --limity
```

| Element | Znaczenie |
|---|---|
| `NAZWA` | nazwa szkieletu z listy |
| `--produkt` | nazwa produktu lub usługi wpisywana do szkieletu |
| `--odbiorca` | grupa docelowa wpisywana do szkieletu |
| `--lista` | wypisuje dostępne szkielety |
| `--limity` | wypisuje limity znaków platform |

Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź je w pomocy polecenia.

## Przepisy

Przepisy uruchamiane nie wymagają plików ani sieci. Sprawdzają listę szkieletów, zawartość szkieletu AIDA, limity oraz
współpracę z `copy-analiza`.

### Przepis 1: lista zawiera szkielet AIDA

```bash przepis
copy-szablon --lista | grep -o 'aida' | sort -u
# oczekiwane: aida
```

### Przepis 2: lista zawiera szkielet Google Ads

```bash przepis
copy-szablon --lista | grep -o 'google-ads' | sort -u
# oczekiwane: google-ads
```

### Przepis 3: produkt wpisany do szkieletu

```bash przepis
copy-szablon aida --produkt 'ekspres do kawy' --odbiorca 'wlasciciele kawiarni' | grep -o 'ekspres do kawy' | sort -u
# oczekiwane: ekspres do kawy
```

### Przepis 4: limit nagłówka w szkielecie AIDA

```bash przepis
copy-szablon aida --produkt 'ekspres' --odbiorca 'kawiarnie' | grep -o '60' | sort -u
# oczekiwane: 60
```

### Przepis 5: pola do uzupełnienia w nawiasach kwadratowych

```bash przepis
copy-szablon aida --produkt 'ekspres' --odbiorca 'kawiarnie' | grep -q '\[' && echo pola-do-uzupelnienia
# oczekiwane: pola-do-uzupelnienia
```

### Przepis 6: szkielet nie zawiera polskich znaków

```bash przepis
copy-szablon aida --produkt 'ekspres' --odbiorca 'kawiarnie' | grep -c '[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]' || true
# oczekiwane: 0
```

### Przepis 7: błąd dla nazwy wielkimi literami

```bash przepis
copy-szablon AIDA --produkt 'ekspres' --odbiorca 'kawiarnie' > /dev/null 2>&1 || echo blad-nazwy
# oczekiwane: blad-nazwy
```

### Przepis 8: limity znaków obejmują Google

```bash przepis
if [ "$(copy-szablon --limity | grep -ci google)" -ge 1 ]; then echo limity-google; fi
# oczekiwane: limity-google
```

### Przepis 9: szkielet przechodzi przez analizę

```bash przepis
copy-szablon pas --produkt 'fakturownik' --odbiorca 'biura' | copy-analiza - > /dev/null
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 10: szkielet, uzupełnienie i korekta

```bash przepis-bez-uruchomienia
# powód: korekta językowa wymaga działającej usługi LanguageTool (copy-sprawdz) i uzupełnionego tekstu zamawiającego
copy-szablon opis-produktu --produkt 'Aroma 3000' --odbiorca 'biuro 10-osobowe' > opis.txt
copy-sprawdz opis.txt
```

## Scenariusze zleceń

### A. Nowy opis produktu

1. Zbierz brief: cel, odbiorca, cechy, dowody, wyróżnik, kanał (patrz `references/formuly-copywriterskie.md`).
2. Wypisz szkielet `copy-szablon opis-produktu --produkt ... --odbiorca ...`.
3. Uzupełnij pola faktami z briefu; brakujące fakty oznacz jako braki, nie wymyślaj.
4. Zamień cechy na korzyści i dodaj konkret zamiast przymiotników.
5. Uruchom `copy-analiza` i `copy-sprawdz`, popraw uwagi.

### B. Reklama Google Ads

1. Sprawdź limity: `copy-szablon --limity` (nagłówek 30 znaków, opis 90 znaków).
2. Wypisz szkielet `google-ads`.
3. Napisz 15 nagłówków o różnych rolach (fraza, korzyść, oferta, CTA, dowód), każdy samodzielny.
4. Zmierz długości i usuń przekroczenia.
5. Sprawdź zakazane elementy (wersaliki, wykrzykniki, superlatywy bez dowodu).

### C. Sekcja hero strony

1. Wypisz szkielet `landing-hero`.
2. Napisz nagłówek z rezultatem (6–12 słów), podtytuł, jedno CTA i dowód społeczny.
3. Wykonaj test pięciu sekund.

### D. Wybór formuły

1. Produkt rozwiązujący dotkliwy problem: `pas`.
2. Strona produktowa lub ulotka: `aida`.
3. Opis techniczny i B2B: `fab`.
4. Ocena nagłówka: `4u`.
5. Historia w trzech zdaniach: `bab`.

### E. E-mail promocyjny

1. Wypisz szkielet `email`.
2. Temat 30–50 znaków, preheader dopowiada temat, jedno CTA.
3. Warunki promocji jasno, najniższa cena z 30 dni przy obniżce.
4. Stopka z danymi nadawcy i linkiem do wypisania.

## Przykłady przed i po

Poniższe przykłady pokazują, jak z ogólnika zrobić tekst oparty na konkrecie. Szkielet z `copy-szablon` wypełnia się właśnie
takimi faktami.

### Opis produktu

**Przed:** "Nasz innowacyjny plecak to produkt najwyższej jakości, który został wykonany z wysokiej jakości materiałów. Jest to
idealne rozwiązanie dla każdego, kto ceni sobie komfort i funkcjonalność. Posiada wiele kieszeni i jest bardzo pojemny!!!"

Problemy: wypełniacze ("innowacyjny", "najwyższej jakości"), strona bierna ("został wykonany"), "posiada" zamiast "ma", trzy
wykrzykniki, brak konkretu i CTA, perspektywa firmy.

**Po:**
> **Plecak miejski 22 l: laptop 15,6" i zakupy w jednym.**
> Osobna, wyściełana komora chroni laptopa, a z przodu mieścisz lunch, bidon i zakupy na wieczór. Tkanina z recyklingu
> (Cordura 500D) nie przemaka w deszczu, a zamek YKK nie zacina się po roku.
> - Waży 780 g, mniej niż pełna butelka wody.
> - Kieszeń antykradzieżowa na plecach: na telefon i klucze.
> - Szelki z pianką 3D nie wrzynają się w ramiona po godzinie marszu.
>
> **Dodaj do koszyka. Wysyłka w 24 h, zwrot przez 30 dni.**

### Strona usługi B2B

**Przed:** "Jesteśmy dynamicznie rozwijającą się firmą, która od wielu lat świadczy kompleksowe usługi w zakresie obsługi
informatycznej przedsiębiorstw."

**Po:**
> **Informatyk na etacie za ułamek etatu.**
> Odpowiadamy na zgłoszenia w 15 minut, a 8 na 10 problemów rozwiązujemy zdalnie. Obsługujemy 140 firm od 5 do 200 stanowisk.
> **Umów bezpłatny audyt sieci. Pokażemy, co może się zepsuć w tym roku.**

### Reklama Meta

**Przed:** "NAJLEPSZE BUTY NA RYNKU!!! Sprawdź naszą nową kolekcję, która została stworzona z myślą o Tobie!"
**Po:** "Przeszliśmy w nich 400 km po Beskidach. Podeszwa Vibram, 890 g para, wodoodporne. Do niedzieli -25%."

### Temat e-maila

**Przed:** "Newsletter nr 34 – nowości w naszym sklepie" (nic nie obiecuje)
**Po:** "Tomku, Twój rozmiar wrócił, tylko do czwartku" (personalizacja w wołaczu, konkret, pilność prawdziwa)

### Nagłówek landing page

**Przed:** "Innowacyjna platforma do zarządzania projektami"
**Po:** "Projekty oddawane w terminie, bez cotygodniowych zebrań statusowych"

## Praca z modelem AI i treścią klienta

- Zanim napiszesz, zbierz fakty (brief, strona klienta, specyfikacje, opinie). Nie wymyślaj liczb, certyfikatów, nagród ani opinii.
  W miejscu brakującego faktu umieść oznaczenie `[DO UZUPEŁNIENIA: ...]`.
- Dawaj 2–3 warianty nagłówków i CTA do testów A/B i opisz, czym się różnią (korzyść, ciekawość, pilność).
- Po wygenerowaniu zawsze uruchom `copy-analiza` i `copy-sprawdz`. Typowe ślady tekstu maszynowego: "w dzisiejszym dynamicznym
  świecie", "odkryj", "przenieś na wyższy poziom", "nie tylko..., ale także..." w co drugim zdaniu, trójki przymiotników,
  przesadne myślniki, puste zakończenia ("Podsumowując...").
- Przy branżach regulowanych (suplementy, żywność, kosmetyki, leki, finanse) sprawdź dopuszczalne oświadczenia.

## Kolejność działań w skrócie

1. Zbierz brief i wybierz formułę lub format.
2. Wypisz szkielet `copy-szablon NAZWA --produkt ... --odbiorca ...`.
3. Uzupełnij pola faktami; braki zgłoś.
4. Zmierz długości względem limitów (`--limity`).
5. Uruchom `copy-analiza` i popraw uwagi.
6. Uruchom `copy-sprawdz` i popraw błędy językowe.
7. Przeczytaj tekst na głos i przejdź listę kontrolną.

## Dobór formatu do kanału

| Kanał | Format | Kluczowe ograniczenie |
|---|---|---|
| wyszukiwarka Google | `google-ads` | nagłówek 30 znaków, opis 90 znaków, nagłówki samodzielne |
| Facebook i Instagram | `meta-ads` | pierwsze zdanie jako haczyk, zakaz cech osobistych odbiorcy |
| sklep internetowy | `opis-produktu` | unikalny opis, korzyści z dowodami |
| strona główna lub landing | `landing-hero` | jedno CTA, test pięciu sekund |
| poczta elektroniczna | `email` | temat 30–50 znaków, jedno CTA |
| długa strona sprzedażowa | `aida` lub `pas` | obietnica, dowód, działanie |
| post w mediach społecznościowych | `bab` | opowieść w trzech zdaniach |

Jeśli kanału nie ma w tabeli, zacznij od `aida`, a limity i zasady platformy sprawdź w `references/limity-i-formaty.md` lub
poleceniem `copy-szablon --limity`.

## Najczęstsze pułapki

1. **Publikacja szkieletu.** Pola w nawiasach kwadratowych trzeba uzupełnić.
2. **Szkielet bez polskich znaków.** Nagłówki wymagają przepisania poprawną polszczyzną.
3. **Nazwa z literówką lub wielkimi literami.** Kończy się błędem; sprawdź `--lista`.
4. **Zmyślone liczby i opinie.** W miejscu faktu zostaw pole do uzupełnienia.
5. **Ogólniki zamiast konkretów.** Każdy przymiotnik oceniający wymaga dowodu.
6. **Przekroczone limity znaków.** Mierz długości po uzupełnieniu.
7. **Mieszanie form zwracania się.** Wybierz "Ty" albo "Państwo" i trzymaj się jednej.
8. **Jeden tekst, wiele CTA.** Tekst ma mieć jedno główne wezwanie.
9. **Pominięcie analizy i korekty.** Po napisaniu uruchom `copy-analiza` i `copy-sprawdz`.
10. **Obietnica niezgodna ze stroną docelową.** Reklama musi zgadzać się z tym, co jest na stronie.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd po nazwie szkieletu | literówka lub wielkie litery | `copy-szablon --lista` |
| brak produktu w szkielecie | pominięto `--produkt` | dodaj opcję |
| szkielet bez polskich znaków | takie są szkielety | przepisz nagłówki poprawnie |
| tekst ponad limit | brak pomiaru długości | zmierz i skróć |
| tekst ogólnikowy | brak konkretów w briefie | uzupełnij brief, dodaj liczby |
| reklama odrzucona | wersaliki, wykrzykniki, superlatywy | usuń elementy zakazane |
| nagłówek słaby | brak "U" w teście 4U | przepisz, aby spełniał co najmniej trzy "U" |

## Weryfikacja wyniku

1. Wszystkie pola w nawiasach kwadratowych zostały uzupełnione.
2. Długości elementów mieszczą się w limitach z `--limity`.
3. `copy-analiza` nie zgłasza błędów krytycznych (brak CTA, wypełniacze, strona bierna).
4. `copy-sprawdz` nie zgłasza błędów poza nazwami własnymi.
5. Obietnica zgadza się ze stroną docelową i briefem.
6. Fakty, liczby i terminy sprawdzono z briefem.

## Łączenie z innymi programami

1. `copy-szablon` wypisuje szkielet, a `copy-analiza` ocenia gotowy tekst.
2. `copy-sprawdz` wykonuje korektę językową w LanguageTool.
3. `copy-limity` podaje limity dla 47 kanałów, `copy-naglowki` ocenia nagłówki, `copy-ton` ton tekstu.
4. `copy-styl` redaguje styl na lematach, `typografia-pl` poprawia typografię.
5. `copy-claimy` sprawdza obietnice pod kątem prawa reklamy.

Przebieg pracy: szkielet, pierwsza wersja, `copy-analiza`, `copy-sprawdz`, czytanie na głos, lista kontrolna, a dla SEO i reklam ponowna
analiza z `--title` i `--meta` oraz sprawdzenie limitów.

## Listy kontrolne

### Przed pisaniem

- [ ] Brief: cel, odbiorca, produkt, wyróżnik, kanał, ton.
- [ ] Wybrana formuła zgodna z typem tekstu.
- [ ] Znane limity znaków kanału.

### Przed oddaniem

- [ ] Jeden cel tekstu i jedno główne CTA.
- [ ] Nagłówek spełnia co najmniej trzy z czterech "U".
- [ ] Pierwsze zdanie mówi o czytelniku, nie o firmie.
- [ ] Każdy przymiotnik oceniający ma dowód albo został usunięty.
- [ ] Jedna forma zwracania się w całym tekście.
- [ ] Wykrzykniki 0–1, brak wersalików.
- [ ] Analiza i korekta wykonane, tekst przeczytany na głos.

## Wzór odpowiedzi dla zamawiającego

| Pole | Treść |
|---|---|
| Brief | cel, odbiorca, wyróżnik, kanał (z założeniami) |
| Formuła | nazwa i uzasadnienie wyboru |
| Szkielet | wypełniony tekst lub warianty (2–3 nagłówki i CTA do testów) |
| Limity | długości elementów względem limitów |
| Weryfikacja | wynik `copy-analiza` i `copy-sprawdz` |
| Braki | fakty do uzupełnienia przez zamawiającego |

## Rozstrzyganie niejasności w zleceniu

- „Napisz opis produktu”: brief i szkielet `opis-produktu`; brakujące fakty zgłoś.
- „Zrób reklamę”: ustal platformę, bo od niej zależą limity i zasady.
- „Napisz coś chwytliwego”: ustal odbiorcę i obietnicę; sam chwytliwy nagłówek bez konkretu nie sprzeda.
- „Tekst ma być jak u konkurencji”: nie kopiuj; wskaż wyróżnik i konkret.
- „Potrzebuję kilku wersji”: dostarcz 2–3 warianty nagłówków i CTA wraz z opisem różnic (korzyść, ciekawość, pilność).

## Najczęstsze pytania

**Czy copy-szablon pisze gotowy tekst?**
Nie. Wypisuje szkielet z polami do uzupełnienia.

**Skąd wziąć listę szkieletów?**
`copy-szablon --lista`.

**Dlaczego szkielet nie ma polskich znaków?**
Tak jest zaprojektowany; nagłówki przepisz poprawnie przed publikacją.

**Gdzie są aktualne limity znaków?**
`copy-szablon --limity` oraz `references/limity-i-formaty.md`; w razie rozbieżności rozstrzyga wynik polecenia.

**Czy szkielet zastępuje brief?**
Nie. Bez briefu tekst będzie ogólnikowy.

**Ile wariantów nagłówka przygotować?**
Dwa lub trzy do testu A/B, z opisem różnic: korzyść, ciekawość albo pilność.

**Czy mogę użyć szkieletu do tekstu po angielsku?**
Szkielety są przygotowane dla polskich tekstów; struktura formuł jest uniwersalna, ale limity i zasady platform sprawdź osobno.

**Czy wynik można zapisać do pliku?**
Tak, przekieruj standardowe wyjście do pliku w katalogu projektu lub `$TMPDIR`.

## Słownik pojęć

- **CTA:** wezwanie do działania (przycisk, zdanie z poleceniem).
- **USP:** wyróżnik oferty.
- **Preheader:** krótki tekst podglądu obok tematu e-maila.
- **RSA:** responsywna reklama w wyszukiwarce Google.
- **Hero:** górna sekcja strony z nagłówkiem i głównym wezwaniem.
- **FOG-PL:** wskaźnik czytelności polskiego tekstu (liczy go `copy-analiza`).

## Granice zastosowania

`copy-szablon` daje strukturę, a nie treść, i nie ocenia jej jakości. Odpowiedzialność za prawdziwość faktów, zgodność z prawem
reklamy (Omnibus, oświadczenia zdrowotne, claimy) i zgodność obietnicy ze stroną docelową leży po stronie autora tekstu. Przy
branżach regulowanych zgłoś zamawiającemu potrzebę przeglądu prawnego, bo narzędzie go nie zastępuje.

## Pliki paczki

- `references/formuly-copywriterskie.md`: sięgnij po nią, gdy wybierasz formułę, przygotowujesz brief, zamieniasz cechy na korzyści,
  oceniasz nagłówek testem 4U albo ustalasz ton marki.
- `references/limity-i-formaty.md`: sięgnij po nią, gdy piszesz na konkretną platformę, musisz zmieścić się w limicie znaków albo układasz
  opis produktu, hero, stronę usługi, reklamę Google lub Meta, e-mail.

## Licencja programu

`copy-szablon` jest narzędziem wewnętrznym Danaco napisanym w Pythonie i korzystającym wyłącznie z biblioteki standardowej. Teksty
napisane z użyciem szkieletów należą do zamawiającego; odpowiedzialność za ich zgodność z prawem ponosi autor.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-szablon` · danaco-id-0385 · plik `SKILL.md`
