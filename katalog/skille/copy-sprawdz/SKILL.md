---
name: copy-sprawdz
description: "copy-sprawdz: sprawdza pisownię, gramatykę i interpunkcję polskiego tekstu w lokalnym LanguageTool (port 8010, wersja 6.6, język pl-PL) i wypisuje uwagi z propozycjami poprawek; tekst nie wychodzi poza serwer. OBOWIĄZKOWO użyj do korekty językowej tekstu copywriterskiego przed publikacją, do hurtowego sprawdzenia opisów produktowych oraz do kontroli tekstu reklamowego, opisu produktu i strony WWW. Kończy się kodem 1, gdy są uwagi, i 3, gdy usługa nie odpowiada, więc w skryptach z set -e przechwyć kod. Ocenę stylu i czytelności robi copy-analiza, a szkielety tekstów daje copy-szablon."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program copy-sprawdz: narzędzie wewnętrzne Danaco; LanguageTool: LGPL-2.1-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga usługi danaco-nexus-languagetool na 127.0.0.1:8010; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0383
  program: copy-sprawdz
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0"
---

# copy-sprawdz

Skill opisuje polecenie `copy-sprawdz` w wersji 1.0 (Python, biblioteka standardowa), które wysyła tekst do lokalnej usługi LanguageTool i
wypisuje uwagi o pisowni, gramatyce i interpunkcji. Należy do zestawu narzędzi copywriterskich Danaco razem z `copy-szablon` i
`copy-analiza`.

## Do czego służy

`copy-sprawdz` wykonuje korektę językową polskiego tekstu bez wysyłania go na zewnątrz. Dla każdego znalezionego problemu podaje
identyfikator reguły, fragment tekstu i propozycje poprawek.

Najważniejsze cechy:

- korzysta z lokalnej usługi LanguageTool 6.6 (`danaco-nexus-languagetool`, adres `127.0.0.1:8010`, język pl-PL),
- wejście to plik UTF-8 albo `-` (standardowe wejście),
- opcja `--json` daje wynik maszynowy,
- kod wyjścia mówi o wyniku: 0 brak uwag, 1 są uwagi, 3 brak usługi,
- przy wielu tekstach w pętli działa szybciej niż start JVM przy każdym pliku.

Pomiar z 01.10.2026: `echo 'Poszłem do sklepu wczoraj.' | copy-sprawdz -` zgłosił jedną uwagę `PL_SIMPLE_REPLACE` z poprawką "Poszedłem" i
zakończył się kodem 1.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| korekta językowa tekstu przed publikacją | `copy-sprawdz` | po napisaniu i analizie stylu |
| sprawdzenie opisów produktowych hurtem | `copy-sprawdz` | `scripts/sprawdz-katalog.sh` |
| korekta tekstu reklamowego, opisu produktu, strony WWW | `copy-sprawdz` | |
| ocena stylu, czytelności, CTA, SEO | `copy-analiza` | nie sprawdza pisowni |
| szkielet nowego tekstu i limity znaków | `copy-szablon` | przed pisaniem |
| redakcja stylu na lematach | `copy-styl` | |
| typografia polska | `typografia-pl` | |
| usługa LanguageTool nie działa | `languagetool -l pl-PL` | osobna JVM, wolniej |
| sama pisownia ze słownikiem | `hunspell -d pl_PL`, `aspell` | bez gramatyki |

Zasada rozstrzygania: `copy-sprawdz` odpowiada na pytanie "czy tekst jest poprawnie napisany". Pytanie "czy tekst dobrze się czyta i sprzedaje"
należy do `copy-analiza`.

### Czego copy-sprawdz nie robi

- Nie ocenia stylu, czytelności ani skuteczności sprzedażowej.
- Nie sprawdza faktów w tekście.
- Nie wykryje wszystkich błędów; część wymaga czytania przez redaktora.
- Nie zgłosi poprawnie nazw własnych (marka, model); zgłasza je jako literówki i trzeba je pominąć.
- Nie działa, gdy usługa LanguageTool nie odpowiada (kod 3).

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `copy-sprawdz` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/copy-sprawdz` |
| Program | `/danaco-nexus/danaco-programs/tresci/copywriting/copy.py` (Python, biblioteka standardowa) |
| Usługa | `danaco-nexus-languagetool`, `127.0.0.1:8010` |
| Wersja | 1.0, LanguageTool 6.6 |
| Zależności | `python3`, usługa LanguageTool |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `echo 'To jest test.' \| copy-sprawdz -` |

Polecenie niczego nie zapisuje na dysku. Wyniki kieruj do pliku w katalogu projektu lub `$TMPDIR`.

## Zasady uruchamiania

1. **Wejście w UTF-8.** Plik w innym kodowaniu zniekształci polskie znaki i da fałszywe uwagi.
2. **Kod 1 to nie awaria.** Oznacza uwagi; w skryptach z `set -e` przechwyć kod.
3. **Kod 3 to brak usługi.** Sprawdź stan usługi i zgłoś awarię; nie restartuj usług bez polecenia.
4. **Nazwy własne pomijaj.** Uwagi o marce i modelu nie są błędami tekstu.
5. **Korekta po analizie stylu.** Najpierw `copy-analiza`, potem `copy-sprawdz`, bo poprawki stylu zmieniają tekst.
6. **Powtarzaj do czysta.** Po poprawkach uruchom korektę ponownie.
7. **Tekst nie wychodzi poza serwer.** Nie używaj zewnętrznych usług do korekty tekstów klientów.

## Wywołania

```
copy-sprawdz tekst.txt
copy-sprawdz tekst.txt --jezyk pl-PL --json
echo "Tekst do sprawdzenia." | copy-sprawdz -
```

| Element | Znaczenie |
|---|---|
| plik lub `-` | tekst UTF-8 lub standardowe wejście |
| `--jezyk` | język sprawdzania, domyślnie pl-PL |
| `--json` | wynik w formacie JSON |
| `--adres` | adres usługi LanguageTool |
| `COPY_LT_ADRES` | zmienna środowiskowa z adresem usługi |

Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź je w pomocy polecenia. Obsługa usługi i kody wyjścia:
`references/languagetool-i-kody-wyjscia.md`.

## Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | brak uwag |
| 1 | usługa zgłosiła uwagi |
| 3 | usługa nie odpowiada |

## Przepisy

Przepisy uruchamiane korzystają z działającej usługi LanguageTool na serwerze i ze skryptu `scripts/sprawdz-katalog.sh`.

### Przepis 1: tekst bez uwag

```bash przepis
echo 'To jest test.' | copy-sprawdz - > /dev/null
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 2: poprawka proponowana dla błędu

```bash przepis
echo 'Poszłem do sklepu wczoraj.' | copy-sprawdz - | grep -o 'Poszedłem' | sort -u
# oczekiwane: Poszedłem
```

### Przepis 3: identyfikator reguły

```bash przepis
echo 'Poszłem do sklepu wczoraj.' | copy-sprawdz - | grep -o 'PL_SIMPLE_REPLACE' | sort -u
# oczekiwane: PL_SIMPLE_REPLACE
```

### Przepis 4: kod wyjścia przy uwagach

```bash przepis
echo 'Poszłem do sklepu wczoraj.' | copy-sprawdz - > /dev/null
echo "kod=$?"
# oczekiwane: kod=1
```

### Przepis 5: wynik JSON

```bash przepis
echo 'Poszłem do sklepu wczoraj.' | copy-sprawdz - --json | jq -e . > /dev/null && echo json-poprawny
# oczekiwane: json-poprawny
```

### Przepis 6: jawny język

```bash przepis
echo 'To jest test.' | copy-sprawdz - --jezyk pl-PL > /dev/null
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 7: brak usługi daje kod 3

```bash przepis
echo 'Test.' | copy-sprawdz - --adres http://127.0.0.1:9 > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=3
```

### Przepis 8: adres usługi ze zmiennej środowiskowej

```bash przepis
echo 'Test.' | COPY_LT_ADRES=http://127.0.0.1:9 copy-sprawdz - > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=3
```

### Przepis 9: sprawdzenie katalogu hurtem

```bash przepis
mkdir -p teksty
echo 'To jest test.' > teksty/dobry.txt
echo 'Poszłem do sklepu wczoraj.' > teksty/zly.txt
sh "$SKILL_DIR/scripts/sprawdz-katalog.sh" teksty
echo "koniec=$?"
# oczekiwane: dobry.txt: OK
# oczekiwane: zly.txt: UWAGI
# oczekiwane: koniec=1
```

### Przepis 10: korekta tekstu klienta

```bash przepis-bez-uruchomienia
# powód: wymaga pliku opis.txt z tekstem zamawiającego w katalogu projektu
copy-sprawdz opis.txt --jezyk pl-PL --json > opis-korekta.json
```

## Scenariusze zleceń

### A. Korekta tekstu przed publikacją

1. Uruchom `copy-analiza` i popraw uwagi o stylu.
2. Uruchom `copy-sprawdz tekst.txt`.
3. Popraw błędy pisowni, gramatyki i interpunkcji; uwagi o nazwach własnych pomiń.
4. Powtórz korektę do czystego wyniku (kod 0) albo do uzasadnionych wyjątków.
5. Zapisz w raporcie liczbę uwag przed i po oraz pominięte.

### B. Hurtowe sprawdzenie opisów produktowych

1. Umieść opisy w plikach `.txt` w jednym katalogu (UTF-8).
2. Uruchom `scripts/sprawdz-katalog.sh KATALOG` i zbierz pliki z werdyktem `UWAGI`.
3. Dla tych plików uruchom `copy-sprawdz` i popraw uwagi.
4. Powtórz do czystego wyniku.

### C. Usługa nie odpowiada

1. Kod 3 oznacza brak usługi na `127.0.0.1:8010`.
2. Sprawdź stan usługi (`systemctl status danaco-nexus-languagetool`) i zgłoś awarię właścicielowi serwera.
3. Użyj zamiennika (`languagetool -l pl-PL` lub `hunspell -d pl_PL`) i zaznacz to w raporcie.

### D. Korekta w potoku

1. Wynik `--json` zapisuj do pliku i porównuj liczbę uwag przed i po poprawkach.
2. W skrypcie z `set -e` przechwyć kod 1.
3. Przerwij potok tylko przy kodzie 3.

### E. Wyjaśnienie klientowi uwagi

1. Odczytaj identyfikator reguły i proponowaną poprawkę.
2. Znajdź zasadę w `references/bledy-jezykowe.md`.
3. Wyjaśnij zamawiającemu w jednym zdaniu i podaj poprawny zapis.

## Decyzje w sprawie typowych uwag

| Uwaga narzędzia | Decyzja | Uzasadnienie |
|---|---|---|
| literówka w zwykłym słowie | popraw | błąd pisowni |
| propozycja zmiany formy gramatycznej (na przykład "poszłem") | popraw | błąd gramatyczny |
| brak przecinka przed "że" lub "który" | popraw | reguła interpunkcji |
| nieznane słowo będące nazwą marki | pomiń | nazwa własna zgodna z oficjalnym zapisem |
| nieznane słowo będące terminem branżowym | pomiń lub zgłoś właścicielowi usługi do słownika | żargon poprawny w kontekście |
| uwaga o stylu (powtórzenie, zdanie zbyt długie) | rozważ | decyzja redakcyjna, nie błąd |
| uwaga o wielkiej literze w nagłówku | rozważ | zależy od przyjętego stylu nagłówków |
| uwaga o spacji lub cudzysłowie | popraw lub rozważ | typografia, sprawdź `typografia-pl` |
| propozycja zmieniająca sens zdania | odrzuć | narzędzie nie rozumie kontekstu |

Każdą pominiętą uwagę zapisz w raporcie z krótkim uzasadnieniem, żeby zamawiający widział, że została rozpatrzona.

## Procedura korekty od początku do końca

1. Zapisz tekst w pliku UTF-8 w katalogu projektu lub `$TMPDIR`.
2. Wykonaj `copy-analiza` i popraw uwagi o stylu, aby korekta językowa dotyczyła ostatecznej wersji.
3. Uruchom `copy-sprawdz tekst.txt` i zapisz wynik (`> uwagi.txt`).
4. Przejdź uwagi po kolei, rozstrzygając według tabeli decyzji.
5. Nanieś poprawki w tekście.
6. Uruchom `copy-sprawdz` ponownie i porównaj liczbę uwag.
7. Powtarzaj kroki 4–6, aż pozostaną tylko uzasadnione wyjątki.
8. Przeczytaj tekst na głos i sprawdź typografię (cudzysłowy, półpauzy, twarde spacje).
9. Sprawdź liczby, ceny, terminy i nazwy z briefem.
10. Zapisz raport z liczbą uwag przed i po oraz listą pominiętych.

## Ilustracja: korekta w skrypcie z przechwyceniem kodu

Poniższy blok jest ilustracją i nie jest uruchamiany przez test paczki. Pokazuje obsługę kodów wyjścia w skrypcie:

```bash
copy-sprawdz tekst.txt > uwagi.txt
kod=$?
case "$kod" in
  0) echo "brak uwag" ;;
  1) echo "są uwagi, patrz uwagi.txt" ;;
  3) echo "usługa LanguageTool nie odpowiada" >&2; exit 3 ;;
  *) echo "nieoczekiwany kod $kod" >&2; exit "$kod" ;;
esac
```

Skrypt traktuje kod 1 jako informację, a kod 3 jako awarię. Nieoczekiwane kody zgłaszaj w raporcie.

## Co sprawdzić ręcznie po korekcie automatycznej

- zgodność liczb, cen, terminów i nazw z briefem,
- spójność formy zwracania się ("Ty" albo "Państwo") w całym tekście,
- poprawność odmiany nazw marek i wołacza w personalizacji,
- typografię: cudzysłowy polskie, półpauzę zamiast dywizu, twarde spacje po jednoliterowych spójnikach,
- zapis jednostek i liczb (spacja przed jednostką, separator tysięcy, przecinek dziesiętny),
- brak pozostałości po szkielecie (pola w nawiasach kwadratowych, oznaczenia do uzupełnienia),
- zgodność tekstu ze stroną docelową i zasadami platformy.

## Przykładowa sesja korekty

Poniższa sesja pokazuje typowy przebieg dla krótkiego tekstu; wartości są poglądowe, a rzeczywiste wyniki zależą od tekstu.

1. Tekst wejściowy: "Poszłem do sklepu wczoraj." Wynik pierwszej korekty: kod 1, jedna uwaga `PL_SIMPLE_REPLACE`, poprawka "Poszedłem".
2. Autor wprowadza poprawkę: "Poszedłem do sklepu wczoraj."
3. Wynik drugiej korekty: kod 0, brak uwag.
4. W raporcie: uwagi przed 1, po 0, pominięte brak.

Przy tekstach dłuższych liczba uwag bywa większa, a część z nich dotyczy nazw własnych. Wtedy w raporcie wypisz pominięte nazwy z uzasadnieniem
("zgodne z oficjalnym zapisem marki").

## Dane i prywatność

Teksty klientów mogą zawierać dane osobowe i informacje poufne. Korekta odbywa się lokalnie, a tekst nie opuszcza serwera, dlatego nie
używaj zewnętrznych usług do sprawdzania pisowni. Pliki z tekstami i uwagami przechowuj w katalogu projektu klienta lub w `$TMPDIR` i usuń
je poleceniem `rm`, gdy przestaną być potrzebne. W raportach cytuj tylko fragmenty niezbędne do wyjaśnienia uwagi.

## Kolejność działań w skrócie

1. Napisz tekst według szkieletu (`copy-szablon`).
2. Oceń styl (`copy-analiza`) i popraw.
3. Wykonaj korektę językową (`copy-sprawdz`), rozstrzygnij uwagi.
4. Powtórz korektę po poprawkach.
5. Sprawdź ręcznie typografię, liczby i nazwy.
6. Zapisz raport i przekaż tekst.

## Najczęstsze pułapki

1. **Kod 1 traktowany jako awaria.** Oznacza uwagi, nie błąd programu.
2. **Kod 3 pominięty.** Skrypt uznaje brak usługi za brak uwag.
3. **Nazwy własne jako literówki.** Pomijaj uwagi o markach i modelach.
4. **Plik w złym kodowaniu.** Zniekształcone znaki dają fałszywe uwagi.
5. **Korekta przed analizą stylu.** Poprawki stylu zmieniają tekst i unieważniają korektę.
6. **Zbyt ufne przyjmowanie poprawek.** Propozycja narzędzia bywa zła; oceń ją.
7. **Brak ponownej korekty po poprawkach.** Poprawka może wprowadzić nowy błąd.
8. **Zewnętrzne usługi korekty.** Tekst klienta nie powinien wychodzić poza serwer.
9. **Pominięta typografia.** Cudzysłowy, półpauzy i twarde spacje wymagają osobnej kontroli.
10. **Wiele plików uruchamianych osobno.** Użyj skryptu hurtowego.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 3 | usługa LanguageTool nie odpowiada | sprawdź usługę, użyj zamiennika |
| kod 1 w skrypcie przerywa pracę | `set -e` | przechwyć kod |
| uwagi o polskich znakach w dobrym tekście | plik nie jest w UTF-8 | zapisz plik w UTF-8 |
| uwagi o marce | nazwa własna | pomiń |
| brak uwag mimo błędów stylistycznych | program sprawdza język, nie styl | `copy-analiza` |
| wynik JSON trudny do filtrowania | zmienne pola | obejrzyj `jq 'keys'` |
| korekta bardzo wolna | start JVM zamiast usługi | użyj usługi `copy-sprawdz` |

## Weryfikacja wyniku

1. Kod wyjścia 0, albo kod 1 z listą uwag do rozpatrzenia, albo kod 3 zgłoszony jako awaria.
2. Wszystkie uwagi rozpatrzone: poprawione lub pominięte z uzasadnieniem.
3. Po poprawkach powtórzono korektę.
4. Poprawki nie zmieniły sensu ani faktów w tekście.
5. W raporcie zapisano liczbę uwag przed i po.

## Łączenie z innymi programami

1. `copy-szablon` daje szkielet, `copy-analiza` ocenia styl, `copy-sprawdz` kontroluje język.
2. `copy-styl`, `copy-ton` i `typografia-pl` redagują styl, ton i typografię.
3. `languagetool`, `hunspell` i `aspell` są zamiennikami, gdy usługi nie ma.
4. `jq` czyta wyniki w formacie JSON.
5. `vale` stosuje przewodnik stylu.

## Listy kontrolne

### Przed korektą

- [ ] Tekst w UTF-8.
- [ ] Analiza stylu wykonana i poprawki naniesione.
- [ ] Usługa LanguageTool działa (kod 3 wykluczony).
- [ ] Wiadomo, które nazwy własne pominąć.

### Po korekcie

- [ ] Uwagi poprawione lub pominięte z uzasadnieniem.
- [ ] Korekta powtórzona po poprawkach.
- [ ] Sens i fakty niezmienione.
- [ ] Wynik zapisany w katalogu projektu, raport gotowy.

## Wzór raportu

| Pole | Treść |
|---|---|
| Tekst | nazwa, język, odbiorca |
| Narzędzie | `copy-sprawdz` (LanguageTool 6.6) lub zamiennik |
| Uwagi przed | liczba i najczęstsze reguły |
| Uwagi po | liczba po poprawkach |
| Pominięte | nazwy własne i wyjątki z uzasadnieniem |
| Uwagi redaktora | rzeczy do decyzji (styl, typografia, anglicyzmy) |

## Rozstrzyganie niejasności w zleceniu

- „Sprawdź tekst”: korekta językowa (`copy-sprawdz`); styl i czytelność to `copy-analiza`.
- „Popraw błędy”: popraw uwagi zasadne, nazwy własne pomiń i zaznacz to w raporcie.
- „Sprawdź wszystkie opisy”: skrypt hurtowy na katalogu, potem poprawki plik po pliku.
- „Usługa nie działa”: zgłoś awarię, użyj zamiennika i opisz ograniczenia.
- „Zrób korektę i redakcję”: najpierw redakcja stylu, potem korekta językowa, na końcu typografia.

## Najczęstsze pytania

**Czy tekst wychodzi poza serwer?**
Nie. Korekta odbywa się w lokalnej usłudze.

**Dlaczego kod 1?**
Usługa zgłosiła uwagi; przeczytaj listę.

**Dlaczego kod 3?**
Usługa na `127.0.0.1:8010` nie odpowiada.

**Czy można sprawdzić tekst po angielsku?**
Program jest przygotowany dla polszczyzny; inny język wskaż opcją `--jezyk`, o ile usługa go obsługuje, i sprawdź to w pomocy polecenia.

**Czy copy-sprawdz wykryje wszystkie błędy?**
Nie. Część błędów wymaga redaktora.

**Czy mogę sprawdzić tekst bezpośrednio z wiersza poleceń?**
Tak, przez standardowe wejście: `echo "Tekst." | copy-sprawdz -`.

**Czy wynik zależy od kolejności zdań?**
Nie. Usługa sprawdza każde zdanie, choć część reguł uwzględnia kontekst sąsiednich zdań.

**Co zrobić z bardzo długim tekstem?**
Podziel go na sekcje i sprawdzaj osobno, żeby uwagi łatwiej przypisać do fragmentów.

**Czy korekta zmienia plik?**
Nie. Program tylko wypisuje uwagi; poprawki wprowadza człowiek.

## Słownik pojęć

- **LanguageTool:** program do sprawdzania pisowni i gramatyki z regułami dla wielu języków.
- **Reguła:** wzorzec błędu z identyfikatorem (na przykład `PL_SIMPLE_REPLACE`).
- **Pleonazm:** nadmiarowe powtórzenie znaczenia ("cofać się do tyłu").
- **Kalka:** konstrukcja przeniesiona z innego języka.
- **Kod wyjścia:** liczba zwracana przez program, z której skrypt odczytuje wynik (0, 1 albo 3).

## Granice zastosowania

`copy-sprawdz` korzysta z reguł LanguageTool i nie zastępuje redaktora. Narzędzie może zgłosić poprawny zapis jako błąd (nazwy własne, żargon
branżowy) albo przeoczyć błąd, który wymaga zrozumienia kontekstu. Jeżeli zlecenie wymaga publikacji bez udziału człowieka, zgłoś zamawiającemu,
że automatyczna korekta jest pierwszym, a nie ostatnim krokiem kontroli.

## Pliki paczki

- `references/bledy-jezykowe.md`: sięgnij po nią, gdy oceniasz uwagi narzędzia, sprawdzasz tekst ręcznie albo tłumaczysz zamawiającemu, dlaczego zapis jest
  błędny (leksyka, interpunkcja, wielkie litery, liczby, typografia).
- `references/languagetool-i-kody-wyjscia.md`: sięgnij po nią, gdy `copy-sprawdz` kończy się kodem 3, skrypt przerywa po kodzie 1, zmieniasz adres usługi,
  sprawdzasz pliki hurtem albo potrzebujesz zamiennika.
- `scripts/sprawdz-katalog.sh`: uruchom go na katalogu z plikami `.txt`, żeby dostać werdykt na plik (OK, UWAGI, USLUGA-NIEDOSTEPNA) i kod wyjścia dla całości.

## Licencja programu

`copy-sprawdz` jest narzędziem wewnętrznym Danaco napisanym w Pythonie i korzystającym wyłącznie z biblioteki standardowej. LanguageTool jest wydawany na
licencji LGPL-2.1 lub nowszej. Teksty sprawdzane przez narzędzie należą do zamawiającego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-sprawdz` · danaco-id-0383 · plik `SKILL.md`
