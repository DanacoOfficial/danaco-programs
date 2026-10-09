---
name: copy-analiza
description: "copy-analiza: analiza polskiego tekstu marketingowego: czytelność FOG-PL i indeks Pisarka, długość zdań, strona bierna, wypełniacze i puste slogany, anglicyzmy, wezwania do działania (CTA), perspektywa Ty i my, frazy SEO z gęstością oraz długość title i meta description. OBOWIĄZKOWO użyj do oceny czytelności opisu produktu lub strony WWW, do kontroli gęstości fraz SEO i długości title i meta, do przeglądu tekstu reklamowego przed oddaniem klientowi oraz do porównania wersji tekstu. Raport tekstowy jest bez polskich znaków, więc do przetwarzania użyj opcji json. Program nie sprawdza pisowni ani gramatyki: do tego służy copy-sprawdz."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program copy-analiza: narzędzie wewnętrzne Danaco"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0379
  program: copy-analiza
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0"
---

# copy-analiza

Skill opisuje polecenie `copy-analiza` w wersji 1.0 (Python, biblioteka standardowa). Program ocenia polski tekst marketingowy i
zwraca raport z uwagami o czytelności, stylu i SEO. Należy do zestawu narzędzi copywriterskich Danaco razem z `copy-szablon` i
`copy-sprawdz`.

## Do czego służy

`copy-analiza` czyta tekst (plik UTF-8 albo standardowe wejście) i mierzy cechy, które wpływają na odbiór tekstu reklamowego:

- czytelność: wskaźnik FOG-PL, indeks Pisarka, średnia długość zdania i lista zdań zbyt długich,
- styl: strona bierna, wypełniacze i puste slogany, anglicyzmy, perspektywa Ty i my,
- skuteczność: wykryte wezwania do działania (CTA),
- SEO: wystąpienia i gęstość fraz, obecność frazy w pierwszym akapicie, długość title i meta description.

Wynik to raport tekstowy albo, z opcją `--json`, obiekt JSON do porównywania wersji tekstu. Program działa lokalnie i nie wysyła tekstu
na zewnątrz.

Pomiar z 01.10.2026: dla tekstu "Nasz innowacyjny produkt jest absolutnie najlepszy. Zamów teraz." program wskazał FOG-PL 10,0, wypełniacze
"innowacyjny" i "absolutnie", CTA "zamów" oraz przewagę perspektywy "my".

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| ocena czytelności opisu produktu lub strony | `copy-analiza` | FOG-PL i długość zdań |
| kontrola gęstości fraz SEO i długości title i meta | `copy-analiza` | z opcjami `--frazy`, `--title`, `--meta` |
| przegląd tekstu reklamowego przed oddaniem | `copy-analiza` | uwagi o stylu i CTA |
| porównanie wersji tekstu | `copy-analiza --json` | te same wskaźniki dla każdej wersji |
| pisownia, gramatyka, interpunkcja | `copy-sprawdz` | LanguageTool |
| szkielet nowego tekstu i limity znaków | `copy-szablon` | przed pisaniem |
| redakcja stylu na lematach | `copy-styl` | |
| ton tekstu i emocje | `copy-ton` | |
| czytelność mierzona innymi wskaźnikami | `czytelnosc`, `fog-pl` | polecenia pokrewne |

Zasada rozstrzygania: `copy-analiza` odpowiada na pytanie "jak ten tekst się czyta i czy sprzedaje". Pytanie "czy jest poprawnie napisany"
należy do `copy-sprawdz`.

### Czego copy-analiza nie robi

- Nie sprawdza pisowni ani gramatyki; literówki przepuszcza bez uwag.
- Nie ocenia merytorycznej prawdziwości faktów w tekście.
- Nie ocenia fraz SEO, title ani meta, jeśli nie podasz ich jawnie.
- Nie wypisuje raportu tekstowego z polskimi znakami.
- Nie zastępuje czytania na głos i oceny redaktora.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `copy-analiza` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/copy-analiza` |
| Program | `/danaco-nexus/danaco-programs/tresci/copywriting/copy.py` (Python, biblioteka standardowa) |
| Wersja | 1.0 |
| Zależności | `python3` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `echo 'Zamów teraz.' \| copy-analiza -` |

Polecenie nie zapisuje niczego na dysku i nie wymaga sieci.

## Zasady uruchamiania

1. **Wejście z pliku UTF-8 albo `-`.** Plik w innym kodowaniu zniekształci polskie znaki.
2. **`--json` do przetwarzania.** Raport tekstowy jest bez polskich znaków i nie nadaje się do porównań.
3. **SEO tylko jawnie.** Frazy, title i meta ocenia tylko po podaniu `--frazy`, `--title`, `--meta`.
4. **Ten sam kanał, ten sam cel.** Cele wskaźników zależą od typu tekstu (sprzedaż, technika, B2B).
5. **Potwierdzaj stronę bierną ręcznie.** To heurystyka.
6. **Nie poprawiaj pod wskaźnik.** Poprawa jednej miary kosztem innych nie jest poprawą tekstu.
7. **Po analizie korekta.** Uruchom `copy-sprawdz`.

## Wywołania

```
copy-analiza tekst.txt
copy-analiza tekst.txt --frazy "ekspres do kawy,espresso" --title "Tytuł" --meta "Opis"
copy-analiza tekst.txt --json > wersja1.json
echo "Tekst do oceny." | copy-analiza -
```

| Element | Znaczenie |
|---|---|
| plik lub `-` | tekst UTF-8 lub standardowe wejście |
| `--frazy` | frazy kluczowe SEO rozdzielone przecinkami |
| `--title` | tytuł strony do oceny długości |
| `--meta` | meta description do oceny długości |
| `--json` | wynik w formacie JSON |

Opcji spoza tej tabeli nie dopisuj z pamięci. Odczyt wskaźników: `references/odczyt-wyniku.md`.

## Przepisy

Przepisy uruchamiane używają krótkich tekstów podawanych ze standardowego wejścia i nie wymagają plików ani sieci.

### Przepis 1: kod wyjścia analizy

```bash przepis
echo 'Zamów teraz.' | copy-analiza - > /dev/null
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 2: raport zawiera wskaźnik FOG-PL

```bash przepis
printf 'Nasz innowacyjny produkt jest absolutnie najlepszy. Zamów teraz.\n' | copy-analiza - | grep -o 'FOG-PL' | sort -u
# oczekiwane: FOG-PL
```

### Przepis 3: wykrycie wypełniacza

```bash przepis
printf 'Nasz innowacyjny produkt jest absolutnie najlepszy. Zamów teraz.\n' | copy-analiza - | grep -io 'innowacyjny' | sort -u
# oczekiwane: innowacyjny
```

### Przepis 4: wykrycie drugiego wypełniacza

```bash przepis
printf 'Nasz innowacyjny produkt jest absolutnie najlepszy. Zamów teraz.\n' | copy-analiza - | grep -io 'absolutnie' | sort -u
# oczekiwane: absolutnie
```

### Przepis 5: wynik JSON jest poprawny

```bash przepis
printf 'Nasz innowacyjny produkt jest absolutnie najlepszy. Zamów teraz.\n' | copy-analiza - --json | jq -e . > /dev/null && echo json-poprawny
# oczekiwane: json-poprawny
```

### Przepis 6: fraza SEO w raporcie

```bash przepis
printf 'Ekspres do kawy dla biura. Nasz ekspres do kawy parzy espresso w 25 sekund. Zamów ekspres do kawy.\n' | copy-analiza - --frazy 'ekspres do kawy' | grep -io 'ekspres do kawy' | sort -u
# oczekiwane: ekspres do kawy
```

### Przepis 7: title i meta w jednym wywołaniu

```bash przepis
printf 'Ekspres do kawy dla biura. Zamów teraz.\n' | copy-analiza - --frazy 'ekspres do kawy' --title 'Ekspres do kawy Aroma 3000' --meta 'Ekspres do kawy do biura. Wysyłka w 24 h. Sprawdź cenę!' > /dev/null
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 8: powtarzalność wyniku

Dwie analizy tego samego tekstu w formacie JSON dają identyczny wynik, co pozwala porównywać wersje.

```bash przepis
printf 'Nasz innowacyjny produkt jest absolutnie najlepszy. Zamów teraz.\n' > tekst.txt
copy-analiza tekst.txt --json | md5sum > pierwszy.sum
copy-analiza tekst.txt --json | md5sum > drugi.sum
if cmp -s pierwszy.sum drugi.sum; then echo identyczne; fi
# oczekiwane: identyczne
```

### Przepis 9: analiza dłuższego tekstu z pliku

```bash przepis-bez-uruchomienia
# powód: wymaga pliku opis.txt z tekstem zamawiającego w katalogu projektu
copy-analiza opis.txt --frazy "ekspres do kawy,espresso" --title "Tytuł strony" --meta "Opis strony" --json > opis-analiza.json
```

## Scenariusze zleceń

### A. Ocena opisu produktu

1. Zapisz tekst w pliku UTF-8 i uruchom `copy-analiza opis.txt`.
2. Przeczytaj uwagi: długie zdania, wypełniacze, strona bierna, CTA, perspektywa.
3. Popraw zgodnie z `references/poprawianie-tekstu.md`.
4. Powtórz analizę i `copy-sprawdz`.

### B. Kontrola SEO strony

1. Ustal frazę główną i frazy poboczne.
2. Uruchom analizę z `--frazy`, `--title` i `--meta`.
3. Sprawdź gęstość (do 2,5%, ostrzeżenie od 3%), obecność frazy w pierwszym akapicie, długość title i meta.
4. Popraw teksty i powtórz.

### C. Porównanie dwóch wersji

1. Uruchom `copy-analiza wersja1.txt --json > wersja1.json` i to samo dla wersji 2.
2. Porównaj FOG-PL, średnią długość zdania, liczbę wypełniaczy i CTA.
3. Wskaż, co się poprawiło i czy nie pogorszono innych wskaźników.

### D. Przegląd przed oddaniem klientowi

1. Uruchom analizę i korektę językową.
2. Przejdź listę kontrolną z `references/poprawianie-tekstu.md`.
3. W raporcie wskaż wskaźniki przed i po oraz rzeczy do decyzji klienta (anglicyzmy, ton).

### E. Tekst bez CTA

1. Komunikat "BRAK" przy CTA w tekście sprzedażowym traktuj jako błąd.
2. Dodaj jedno wezwanie: czasownik i efekt, z usunięciem ryzyka.
3. Powtórz analizę i sprawdź wykrycie CTA.

## Cele wskaźników według typu tekstu

| Typ tekstu | Średnia długość zdania | FOG-PL | Gęstość frazy | Uwagi |
|---|---|---|---|---|
| reklama i landing dla szerokiego odbiorcy | 10–15 słów | do 9 | 0,5–2,5% | jedno CTA, brak wypełniaczy |
| opis produktu w sklepie | 10–15 słów | do 9 | 0,5–2,5% | lead 250–400 znaków |
| opis techniczny | do 20 słów | do 12 | 0,5–2,5% | parametry w tabeli |
| strona usługi B2B | 12–18 słów | do 12 | 0,5–2,5% | liczby i dowody |
| e-mail | 8–14 słów | do 9 | nie dotyczy | temat 30–50 znaków |
| post w mediach społecznościowych | 6–12 słów | do 9 | nie dotyczy | pierwsze zdanie jako haczyk |

Tabela jest punktem wyjścia; cele uzgodnij z zamawiającym, bo zależą od odbiorcy i tonu marki.

## Przegląd wielu tekstów hurtem

Przy setkach opisów produktów analizę wykonuje się w pętli, zapisując wyniki w formacie JSON do osobnych plików. Poniższy blok jest
ilustracją i nie jest uruchamiany przez test paczki:

```bash
mkdir -p analizy
for plik in opisy/*.txt; do
  nazwa=$(basename "$plik" .txt)
  copy-analiza "$plik" --json > "analizy/$nazwa.json"
done
```

Zestawienie wyników (na przykład listę opisów bez CTA) przygotuj poleceniem `jq` na plikach JSON. Przed użyciem filtru obejrzyj kształt
wyniku poleceniem `jq 'keys'` na jednym pliku, bo nazwy pól mogą się różnić między wersjami programu.

## Przykłady poprawek wynikających z raportu

| Uwaga w raporcie | Przykład przed | Przykład po |
|---|---|---|
| wypełniacz | "produkt najwyższej jakości" | "szwy podwójne, 2 lata gwarancji" |
| strona bierna | "zamówienie zostanie zrealizowane" | "zrealizujemy zamówienie w 24 h" |
| zdanie powyżej 25 słów | jedno długie zdanie o firmie | dwa zdania z liczbami |
| brak CTA | tekst kończy się opisem | "Dodaj do koszyka. Zwrot przez 30 dni." |
| przewaga "my" | "Oferujemy szeroki wybór" | "Wybierzesz spośród 240 modeli od 199 zł" |
| anglicyzm | "benefity dla klienta" | "korzyści dla klienta" |

## Anglicyzmy i polskie odpowiedniki

| Anglicyzm | Odpowiednik | Uwagi |
|---|---|---|
| event | wydarzenie | |
| feedback | opinia, informacja zwrotna | |
| benefit | korzyść | |
| deadline | termin | |
| content | treść | |
| insight | spostrzeżenie | |
| target | grupa docelowa | |
| newsletter | (dopuszczalne) | zapożyczenie utrwalone |
| premium | (dopuszczalne) | zależy od tonu marki |
| bestseller | (dopuszczalne) | zapożyczenie utrwalone |

Lista w programie jest dłuższa. Decyzję o zamianie podejmuje redaktor z uwzględnieniem tonu marki i grupy docelowej.

## Różnice między miarami czytelności

| Miara | Podstawa | Zastosowanie |
|---|---|---|
| FOG-PL | długość zdania i odsetek słów czterosylabowych i dłuższych | ocena czytelności względem celu dla odbiorcy |
| indeks Pisarka | długość zdania i odsetek trudnych słów | porównanie wersji tego samego tekstu |
| średnia długość zdania | liczba słów na zdanie | szybka ocena rytmu |

Żadna z miar nie ocenia sensu ani przekonywania; wskazują tylko, jak trudno się czyta. Tekst o niskim FOG-PL może być pusty, a tekst o
wysokim FOG-PL treściwy; dlatego wskaźników używa się razem z oceną redaktora.

## Procedura przeglądu dla klienta

1. Zbierz od klienta brief: odbiorca, cel, kanał, ton, frazy SEO.
2. Zapisz tekst klienta w UTF-8 i uruchom analizę (raport tekstowy do czytania, JSON do archiwum).
3. Przygotuj listę uwag w trzech grupach: błędy do poprawy (brak CTA, wypełniacze), sygnały do decyzji klienta (anglicyzmy, ton), uwagi SEO.
4. Zaproponuj poprawki z przykładami przed i po (patrz `references/poprawianie-tekstu.md`).
5. Po akceptacji wprowadź zmiany, powtórz analizę i korektę.
6. Oddaj wskaźniki przed i po oraz tekst końcowy.

## Typowe uwagi klienta i odpowiedzi

| Uwaga klienta | Odpowiedź |
|---|---|
| "Ten wskaźnik jest za niski" | wskaźniki są przybliżeniami; liczy się odbiór odbiorców, a cele zależą od typu tekstu |
| "Chcę zostawić słowo innowacyjny" | dopuszczalne, jeśli towarzyszy mu konkret (co nowego i co zyskuje czytelnik) |
| "Nie chcę skracać zdań" | zdania powyżej 25 słów obniżają czytelność; zaproponuj podział z zachowaniem dowodów |
| "Dlaczego nie ma ocen pisowni" | to zadanie `copy-sprawdz`, wykonane osobno |
| "Czy tekst będzie wysoko w wyszukiwarce" | program ocenia gęstość i długość; pozycja zależy od wielu innych czynników |

## Wskazówki dla skryptów

- Zapisuj wyniki JSON w katalogu projektu lub `$TMPDIR`, razem z nazwą pliku źródłowego.
- Nie parsuj raportu tekstowego, bo ma stałą postać bez polskich znaków, ale nie jest przeznaczony do przetwarzania.
- Przy porównywaniu wersji stosuj te same opcje wywołania dla każdej wersji.
- Kod wyjścia 0 oznacza poprawne wykonanie analizy, a nie dobry tekst.
- Przy tekstach z pliku sprawdź kodowanie UTF-8 (`file`), zanim uruchomisz analizę.

## Dane i prywatność

Teksty klientów mogą zawierać dane osobowe i informacje poufne (nazwiska, ceny przed premierą, plany kampanii). Analiza odbywa się lokalnie na
serwerze i nie wysyła tekstu na zewnątrz, ale pliki z tekstami i wynikami przechowuj w katalogu projektu klienta lub w `$TMPDIR` i usuń
je poleceniem `rm`, gdy przestaną być potrzebne. W raportach podawaj wskaźniki i krótkie cytaty, nie całe teksty.

## Kolejność działań w skrócie

1. Zbierz tekst w UTF-8 i ustal typ tekstu oraz cele wskaźników.
2. Dla SEO przygotuj frazy, title i meta.
3. Uruchom `copy-analiza` (raport tekstowy do czytania, JSON do porównań).
4. Popraw błędy i uwagi według `references/poprawianie-tekstu.md`.
5. Powtórz analizę, uruchom `copy-sprawdz`.
6. Zapisz wskaźniki przed i po w raporcie.

## Najczęstsze pułapki

1. **Raport bez polskich znaków.** Do przetwarzania używaj `--json`.
2. **Brak oceny SEO.** Frazy, title i meta ocenia tylko po jawnym podaniu.
3. **Brak kontroli pisowni.** Program przepuszcza literówki; uruchom `copy-sprawdz`.
4. **Strona bierna fałszywie wykryta.** Część przymiotników wygląda jak imiesłów.
5. **Anglicyzmy zawsze do usunięcia?** Zależy od odbiorcy; w tekstach dla IT żargon bywa naturalny.
6. **Optymalizacja pod wskaźnik.** Skracanie zdań kosztem dowodów pogarsza tekst.
7. **Upychanie fraz.** Gęstość powyżej 3% to ryzyko.
8. **Plik w złym kodowaniu.** Zniekształcone polskie znaki dają błędne wyniki.
9. **Jeden wskaźnik jako ocena całości.** FOG-PL nie mówi o przekonywaniu.
10. **Tekst techniczny oceniany celami reklamowymi.** Cele zależą od typu tekstu.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak ocen SEO w raporcie | nie podano `--frazy`, `--title`, `--meta` | dodaj opcje |
| znaki zapytania zamiast polskich liter | plik nie jest w UTF-8 | zapisz plik w UTF-8 |
| FOG-PL wysoki | długie zdania i długie słowa | podziel zdania, upraszczaj słownictwo |
| "BRAK" przy CTA | tekst bez wezwania | dodaj CTA |
| wiele wypełniaczy | puste slogany | zastąp faktami i liczbami |
| ostrzeżenie o gęstości frazy | powyżej 3% | zredukuj powtórzenia, użyj odmiany i synonimów |
| trudno porównać wersje | raport tekstowy | użyj `--json` |
| literówki nie zgłoszone | program ich nie sprawdza | `copy-sprawdz` |

## Weryfikacja wyniku

1. Kod wyjścia analizy równy 0 i niepusty raport.
2. Wskaźniki mieszczą się w celach dla typu tekstu (sprzedaż FOG-PL do 9, B2B do 12).
3. CTA wykryte, wypełniacze usunięte lub uzasadnione.
4. Dla SEO: gęstość poniżej 2,5%, fraza w pierwszym akapicie, title 50–60 znaków, meta 120–160 znaków.
5. Po poprawkach powtórzono analizę i korektę.
6. W raporcie zapisano wskaźniki przed i po.

## Łączenie z innymi programami

1. `copy-szablon` daje szkielet przed pisaniem.
2. `copy-sprawdz` wykonuje korektę językową po analizie.
3. `copy-styl`, `copy-ton` i `typografia-pl` redagują styl, ton i typografię.
4. `jq` czyta wyniki w formacie JSON i porównuje wersje.
5. `copy-naglowki` ocenia warianty nagłówków, `copy-claimy` obietnice pod kątem prawa reklamy.

## Listy kontrolne

### Przed analizą

- [ ] Tekst zapisany w UTF-8.
- [ ] Ustalony typ tekstu i cele wskaźników.
- [ ] Dla SEO przygotowane frazy, title i meta.
- [ ] Wiadomo, gdzie zapisać wynik JSON.

### Po analizie

- [ ] Uwagi przeczytane w całości.
- [ ] Błędy (brak CTA, wypełniacze, długie zdania) poprawione.
- [ ] Strona bierna potwierdzona ręcznie.
- [ ] Analiza powtórzona po poprawkach.
- [ ] Korekta językowa wykonana.

## Wzór raportu

| Pole | Treść |
|---|---|
| Tekst | nazwa, typ, odbiorca |
| Wskaźniki przed | FOG-PL, średnia długość zdania, liczba wypełniaczy, CTA |
| Wskaźniki po | te same miary po poprawkach |
| SEO | gęstość fraz, obecność w pierwszym akapicie, długość title i meta |
| Uwagi | decyzje dotyczące anglicyzmów i tonu |
| Ograniczenia | brak kontroli pisowni i faktów |

## Rozstrzyganie niejasności w zleceniu

- „Sprawdź tekst”: ustal, czy chodzi o język (`copy-sprawdz`) czy o styl i czytelność (`copy-analiza`); zwykle oba po kolei.
- „Czy tekst jest dobry”: wskaż wskaźniki, ale zaznacz, że ocena sprzedażowa wymaga testów A/B.
- „Zoptymalizuj pod SEO”: podaj frazy i ustaw `--frazy`, `--title`, `--meta`; unikaj upychania.
- „Uprość tekst”: celuj w FOG-PL do 9 dla szerokiego odbiorcy, ale zachowaj dowody.
- „Porównaj wersje”: używaj `--json` i tych samych wskaźników.

## Najczęstsze pytania

**Czy program sprawdza literówki?**
Nie. Do pisowni, gramatyki i interpunkcji służy `copy-sprawdz`.

**Dlaczego raport nie ma polskich znaków?**
Taki jest format raportu tekstowego. Do przetwarzania użyj `--json`.

**Jaki FOG-PL jest dobry?**
Do 9 dla szerokiego odbiorcy, do 12 dla B2B i usług specjalistycznych.

**Czy mogę analizować tekst z pliku Worda?**
Najpierw zapisz go jako zwykły tekst UTF-8.

**Czy tekst jest wysyłany na zewnątrz?**
Nie. Analiza odbywa się lokalnie.

**Czy mogę analizować tekst w innym języku?**
Program jest przygotowany dla polszczyzny; wskaźniki i listy (wypełniacze, anglicyzmy) są polskie, więc wyniki dla innych języków są
niewiarygodne.

**Jak długi może być tekst?**
Program działa na tekstach od jednego zdania do całych stron; dla bardzo długich dokumentów analizuj sekcje osobno, żeby wskaźniki
dotyczyły jednego rodzaju treści.

**Czy powtórna analiza po poprawkach jest konieczna?**
Tak. Poprawki jednego wskaźnika potrafią pogorszyć inny, więc zawsze powtórz analizę i zapisz wyniki przed i po.

## Słownik pojęć

- **FOG-PL:** wskaźnik czytelności polskiego tekstu oparty na długości zdań i słów.
- **Indeks Pisarka:** druga miara czytelności do porównywania wersji.
- **CTA:** wezwanie do działania.
- **Wypełniacz:** puste słowo lub slogan bez dowodu.
- **Gęstość frazy:** odsetek słów frazy w całym tekście.
- **Title i meta description:** tytuł strony i opis w wynikach wyszukiwania.

## Granice zastosowania

`copy-analiza` mierzy cechy tekstu, ale nie ocenia, czy tekst przekona odbiorców, czy jest prawdziwy ani czy spełnia wymagania prawa
reklamy. Wskaźniki są przybliżeniami (strona bierna i anglicyzmy to heurystyki), więc wymagają oceny redaktora. Jeżeli zlecenie wymaga
oceny skuteczności sprzedażowej, zgłoś zamawiającemu, że potrzebny jest test A/B na prawdziwym ruchu.

## Pliki paczki

- `references/odczyt-wyniku.md`: sięgnij po nią, gdy czytasz raport, odróżniasz błąd od sygnału, interpretujesz FOG-PL lub porównujesz wersje.
- `references/seo-i-title-meta.md`: sięgnij po nią, gdy oceniasz frazy SEO, gęstość, długość title i meta lub strukturę treści pod SEO.
- `references/poprawianie-tekstu.md`: sięgnij po nią, gdy zamieniasz uwagi programu na poprawki tekstu i przechodzisz listę kontrolną przed oddaniem.

## Licencja programu

`copy-analiza` jest narzędziem wewnętrznym Danaco napisanym w Pythonie i korzystającym wyłącznie z biblioteki standardowej. Analizowane teksty
należą do zamawiającego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-analiza` · danaco-id-0379 · plik `SKILL.md`
