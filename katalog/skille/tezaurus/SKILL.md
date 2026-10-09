---
name: tezaurus
description: "tezaurus (mythes-pl 1.5): synonimy polskich słów z tezaurusa OpenOffice.org, pogrupowane według znaczeń, z pojęciami nadrzędnymi i podrzędnymi oraz kwalifikatorami rejestru; działa offline, bez sieci i modeli, wynik tekstowy albo JSON (opcja json). OBOWIĄZKOWO użyj do znalezienia zamiennika powtarzanego słowa, wariantów przymiotników w haśle lub tekście reklamowym i do urozmaicenia tekstu. Przyjmuje wyłącznie formę podstawową pojedynczego słowa: odmienione słowo daje brak w tezaurusie, a synonimy wymagają odmiany do formy ze zdania. Synonimy z hierarchią znaczeń i definicjami daje python-tekst-pl (Słowosieć 4.2)."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program tezaurus: narzędzie wewnętrzne Danaco; dane tezaurusa OpenOffice.org (mythes-pl): LGPL"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0458
  program: tezaurus
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "mythes-pl 1.5"
---

# tezaurus

Skill opisuje polecenie `tezaurus` (Python 3.12, dane `mythes-pl` 1.5), które podaje polskie synonimy słowa z tezaurusa OpenOffice.org. Działa w pełni
offline, w milisekundach.

## Do czego służy

`tezaurus` odpowiada na pytanie "jakimi słowami można zastąpić to słowo". Zwraca grupy znaczeniowe synonimów, a nie płaską listę: to samo
słowo ma różne zamienniki w różnych sensach, na przykład "dobry" jako odpowiedni i "dobry" jako smaczny to dwie osobne grupy. Wynik zawiera także relacje
pojęć nadrzędnych i podrzędnych oraz kwalifikatory rejestru (potoczne, przestarzałe, książkowe).

Najważniejsze cechy:

- offline: dane z pliku systemowego `/usr/share/mythes/th_pl_PL_v2.dat` (pakiet Debian `mythes-pl`),
- wynik tekstowy lub, z opcją `--json`, tablica obiektów do przetwarzania,
- wielkość liter nie ma znaczenia (`Oferta` działa),
- deterministyczny: to samo słowo zawsze daje ten sam wynik,
- bez sieci, bez modeli AI, praktycznie bez obciążenia serwera.

Pomiar z 01.10.2026: `tezaurus szybki` zwrócił między innymi "prędki", "błyskawiczny" i "żwawy"; `tezaurus szybkiego` zwrócił "brak w tezaurusie", bo
program wymaga formy podstawowej.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| zamiennik powtarzanego słowa | `tezaurus` | forma podstawowa |
| warianty przymiotników w haśle | `tezaurus` | sprawdź rejestr |
| lista synonimów bez kwalifikatorów | `scripts/lista-synonimow.sh` | gotowa lista |
| synonimy z hierarchią znaczeń i definicjami | `python-tekst-pl` | Słowosieć 4.2 |
| rankowane synonimy z częstością | `synonimy` (skill `copy-slowo`) | bogatszy wynik |
| lematyzacja słowa odmienionego | `python-tekst-pl`, `python-nlp-pl` | przed `tezaurus` |
| odmiana zamiennika | `odmiana` (skill `copy-slowo`) | po wyborze |
| naturalne połączenia wyrazów | `kolokacje` (skill `copy-slowo`) | po wyborze |
| podobieństwo znaczeniowe zdań | `sentence-transformers` | miary, nie słownik |
| korekta pisowni | `copy-sprawdz`, `hunspell` | po podmianie |

Zasada rozstrzygania: `tezaurus` pomaga wybrać słowo, a nie zastępuje redaktora. Jeśli potrzebna jest analiza znaczeń lub odmiana, użyj narzędzi z
tabeli.

### Czego tezaurus nie robi

- Nie lematyzuje ani nie odmienia słowa wejściowego.
- Nie obsługuje fraz wielowyrazowych.
- Nie odmienia zwracanych synonimów do formy ze zdania.
- Nie nazywa znaczeń (pole `znaczenie` w JSON to zawsze `-`).
- Nie ocenia, który synonim jest naturalny w danym połączeniu.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `tezaurus` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/tezaurus` |
| Dane | `/usr/share/mythes/th_pl_PL_v2.dat` i `.idx` (pakiet `mythes-pl`) |
| Wersja | mythes-pl 1.5, Python 3.12 |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `tezaurus 'piękny'` |

Program niczego nie zapisuje na dysku i nie wymaga sieci. Wynik kieruj do pliku w katalogu projektu lub `$TMPDIR`, jeśli ma służyć dalszej pracy.

## Zasady uruchamiania

1. **Forma podstawowa.** Mianownik liczby pojedynczej dla rzeczowników, bezokolicznik dla czasowników, mianownik rodzaju męskiego dla przymiotników.
2. **Jedno słowo.** Frazy wielowyrazowe nie są obsługiwane.
3. **Wszystkie grupy.** Przejrzyj wszystkie grupy znaczeniowe, nie tylko pierwszą.
4. **Rejestr.** Do tekstu firmowego bierz słowa bez kwalifikatorów.
5. **Pojęcia podrzędne to nie zamienniki.** Są węższe znaczeniowo.
6. **Odmiana po stronie użytkownika.** Zamiennik odmień do formy ze zdania.
7. **Treść zamiast kodu wyjścia.** Kod wyjścia dla "brak w tezaurusie" bywa różny; sprawdzaj treść odpowiedzi.

## Wywołania

```
tezaurus SŁOWO
tezaurus --json SŁOWO
```

| Element | Znaczenie |
|---|---|
| `SŁOWO` | słowo w formie podstawowej |
| `--json` | wynik jako tablica obiektów `{"znaczenie": "-", "synonimy": [...]}` |

Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź je w pomocy polecenia. Odczyt wyniku: `references/odczyt-wyniku.md`.

## Przepisy

Przepisy uruchamiane nie wymagają plików ani sieci. Korzystają z danych systemowego tezaurusa.

### Przepis 1: kod wyjścia dla słowa w tezaurusie

```bash przepis
tezaurus 'piękny' > /dev/null
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 2: synonim słowa "szybki"

```bash przepis
tezaurus szybki | grep -o 'prędki' | sort -u
# oczekiwane: prędki
```

### Przepis 3: pojęcie podrzędne w wyniku

```bash przepis
tezaurus szybki | grep -o 'błyskawiczny' | sort -u
# oczekiwane: błyskawiczny
```

### Przepis 4: etykieta pojęcia podrzędnego

```bash przepis
tezaurus szybki | grep -o 'pojęcie podrzędne' | sort -u
# oczekiwane: pojęcie podrzędne
```

### Przepis 5: forma odmieniona nie jest znajdowana

```bash przepis
tezaurus domu 2>&1 | grep -o 'brak w tezaurusie' | sort -u
# oczekiwane: brak w tezaurusie
```

### Przepis 6: forma podstawowa działa

```bash przepis
tezaurus dom 2>&1 | grep -c 'brak w tezaurusie' || true
# oczekiwane: 0
```

### Przepis 7: wielkość liter nie ma znaczenia

```bash przepis
tezaurus Oferta 2>&1 | grep -c 'brak w tezaurusie' || true
# oczekiwane: 0
```

### Przepis 8: słowo nieistniejące

```bash przepis
tezaurus xyzzynieistniejeslowo 2>&1 | grep -o 'brak w tezaurusie' | sort -u
# oczekiwane: brak w tezaurusie
```

### Przepis 9: kilka znaczeń słowa w formacie JSON

Słowo "dobry" ma co najmniej trzy grupy znaczeniowe.

```bash przepis
tezaurus --json dobry | jq -e 'length >= 3' > /dev/null && echo trzy-znaczenia
# oczekiwane: trzy-znaczenia
```

### Przepis 10: pole znaczenia ma wartość stałą

```bash przepis
tezaurus --json dobry | jq -r '.[0].znaczenie'
# oczekiwane: -
```

### Przepis 11: zamienniki słowa "innowacyjny"

```bash przepis
tezaurus innowacyjny | grep -o 'nowatorski' | sort -u
# oczekiwane: nowatorski
```

### Przepis 12: dwie grupy dla słowa "nowoczesny"

```bash przepis
tezaurus nowoczesny | grep -o 'nowomodny' | sort -u
# oczekiwane: nowomodny
```

### Przepis 13: lista bez kwalifikatorów skryptem z paczki

```bash przepis
sh "$SKILL_DIR/scripts/lista-synonimow.sh" szybki | grep -c 'przestarz' || true
# oczekiwane: 0
```

### Przepis 14: skrypt dla słowa spoza tezaurusa

```bash przepis
sh "$SKILL_DIR/scripts/lista-synonimow.sh" domu || true
# oczekiwane: brak-w-tezaurusie
```

### Przepis 15: synonimy wszystkich powtarzanych słów tekstu

```bash przepis-bez-uruchomienia
# powód: wymaga lematyzacji tekstu klienta lematyzatorem (python-tekst-pl) i listy słów w pliku powtorzenia.txt
while read -r lemat; do
  echo "== $lemat"
  sh "$SKILL_DIR/scripts/lista-synonimow.sh" "$lemat"
done < powtorzenia.txt
```

## Scenariusze zleceń

### A. Zamiennik powtarzanego słowa

1. Ustal formę podstawową słowa.
2. Wywołaj `tezaurus SŁOWO` i przejrzyj wszystkie grupy.
3. Odrzuć wpisy z kwalifikatorami rejestru dla tekstu firmowego.
4. Wybierz zamiennik, odmień go i sprawdź łączliwość.
5. Przeczytaj zdanie na głos.

### B. Warianty przymiotników w haśle

1. Dla każdego przymiotnika wywołaj `scripts/lista-synonimow.sh`.
2. Zbierz kandydatów i wybierz 2–3 do testu nagłówków.
3. Oceń warianty (`copy-naglowki`, `rytm`) i test 4U z `copy-szablon`.

### C. Przegląd powtórzeń w dłuższym tekście

1. Zlematyzuj tekst i policz lematy.
2. Dla powtarzających się lematów pobierz synonimy.
3. Podmień ręcznie, zachowując odmianę.
4. Uruchom `copy-analiza` i `copy-sprawdz`.

### D. Wynik zwrócił "brak w tezaurusie"

1. Sprawdź, czy podano formę podstawową.
2. Sprawdź, czy to pojedyncze słowo, a nie fraza.
3. Zlematyzuj słowo (`python-tekst-pl`) i powtórz.
4. Jeśli słowa nie ma w słowniku, użyj Słowosieci lub opisz ograniczenie w raporcie.

### E. Ton tekstu

1. Przejrzyj kwalifikatory rejestru wyniku.
2. Dla tonu swobodnego dopuść słowa potoczne, dla formalnego odrzuć.
3. Opisz wybór w raporcie dla zamawiającego.

## Zastosowania w pracy nad tekstem

| Sytuacja | Jak użyć tezaurusa | Dalszy krok |
|---|---|---|
| to samo słowo w sąsiednich zdaniach | synonimy wybranej grupy | podmiana z odmianą |
| nadużywany przymiotnik ("innowacyjny") | lista zamienników bez kwalifikatorów | zamień na fakt, jeśli to możliwe |
| nagłówek wymaga wariantów | synonimy kluczowych słów | ocena wariantów i test 4U |
| hasło reklamowe | pojęcia podrzędne jako inspiracja do konkretu | napisanie konkretu |
| ton zbyt oficjalny lub zbyt swobodny | wpisy z kwalifikatorami rejestru | dobór słowa do tonu marki |
| redakcja cudzego tekstu | lista powtórzeń z lematyzacji | ręczny wybór zamienników |

## Ilustracja: synonimy dla listy słów

Poniższy blok jest ilustracją i nie jest uruchamiany przez test paczki. Dla listy słów w formie podstawowej wypisuje synonimy bez kwalifikatorów:

```bash
for slowo in szybki nowoczesny innowacyjny; do
  echo "== $slowo"
  sh "$SKILL_DIR/scripts/lista-synonimow.sh" "$slowo"
done
```

Wynik zapisz do pliku w katalogu projektu i przejrzyj ręcznie. Skrypt kończy się kodem 1 i komunikatem `brak-w-tezaurusie` dla słów spoza słownika,
więc w pętli z `set -e` przechwyć ten kod.

## Odczyt wyniku JSON

Wynik `--json` to tablica obiektów, po jednym na grupę znaczeniową. Przykłady odczytu przez `jq`:

| Cel | Filtr |
|---|---|
| liczba grup znaczeniowych | `jq 'length'` |
| wszystkie synonimy w jednej liście | `jq -r '.[].synonimy[]'` |
| synonimy pierwszej grupy | `jq -r '.[0].synonimy[]'` |
| synonimy bez kwalifikatorów | `jq -r '.[].synonimy[]' \| grep -v '('` |
| liczba synonimów w każdej grupie | `jq '[.[] \| (.synonimy \| length)]'` |

Przed napisaniem filtru obejrzyj kształt wyniku poleceniem `jq 'keys'` na własnym słowie, bo szczegóły struktury mogą się zmienić między wersjami danych.

## Wskazówki dla skryptów

- Przekazuj słowo w formie podstawowej i bez cudzysłowów wewnątrz słowa.
- Odczytuj treść odpowiedzi, a nie wyłącznie kod wyjścia.
- Wyniki zapisuj w katalogu projektu lub `$TMPDIR`.
- Dla wielu słów używaj pętli i jednego pliku wyników; polecenie jest szybkie, więc nie potrzeba równoległości.
- Nie wstawiaj wyniku do tekstu automatycznie bez odmiany i przeglądu.

## Dane i prywatność

Program działa lokalnie i nie wysyła słów na zewnątrz. Teksty klientów zapisuj w katalogu projektu lub w `$TMPDIR`, a pliki pośrednie usuwaj poleceniem
`rm`, gdy przestaną być potrzebne. W raportach podawaj słowa i wybrane zamienniki, a nie całe teksty klientów.

## Kolejność działań w skrócie

1. Wskaż powtarzane lub nadużywane słowa w tekście.
2. Zlematyzuj je (forma podstawowa).
3. Pobierz synonimy (`tezaurus` lub `scripts/lista-synonimow.sh`).
4. Wybierz zamiennik zgodny z sensem i rejestrem.
5. Odmień zamiennik i wstaw do zdania.
6. Uruchom `copy-analiza` i `copy-sprawdz`, przeczytaj tekst na głos.

## Najczęstsze pułapki

1. **Forma odmieniona.** `domu` daje "brak w tezaurusie".
2. **Fraza wielowyrazowa.** Nieobsługiwana.
3. **Tylko pierwsza grupa.** Przeoczone sensy, na przykład "dobry" jako smaczny.
4. **Pojęcie podrzędne jako zamiennik.** Zmienia sens zdania.
5. **Rejestr pominięty.** Potoczne lub przestarzałe słowo w formalnym tekście.
6. **Zamiennik w formie podstawowej.** Brak odmiany do kontekstu.
7. **Pustosłowie zamiast faktu.** Synonim "innowacyjnego" nie zastąpi dowodu.
8. **Kod wyjścia jako kryterium.** Sprawdzaj treść odpowiedzi.
9. **Pole `znaczenie`.** Zawsze `-`, nie ma w nim opisu sensu.
10. **Brak kontroli po podmianie.** Uruchom `copy-sprawdz`.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `brak w tezaurusie` | forma odmieniona lub fraza | forma podstawowa, pojedyncze słowo |
| synonim nie pasuje do zdania | inna grupa znaczeniowa | wybierz grupę zgodną z sensem |
| ton tekstu się zmienił | kwalifikator rejestru | odrzuć wpisy z nawiasami |
| zdanie zmieniło sens | pojęcie podrzędne lub nadrzędne | wybierz synonim, nie hiponim |
| zamiennik niegramatyczny | forma podstawowa w zdaniu | odmień zamiennik |
| błąd filtra `jq` | zmieniony kształt JSON | obejrzyj `jq 'keys'` |
| mało wyników | rzadkie słowo | `python-tekst-pl` (Słowosieć) |

## Weryfikacja wyniku

1. Słowo podano w formie podstawowej, a wynik nie zawiera "brak w tezaurusie".
2. Przejrzano wszystkie grupy znaczeniowe.
3. Wybrany zamiennik pasuje do sensu i do rejestru tekstu.
4. Zamiennik odmieniony do formy ze zdania i sprawdzony pod kątem łączliwości.
5. Po podmianie wykonano `copy-sprawdz`.

## Łączenie z innymi programami

1. `python-tekst-pl` i `python-nlp-pl` lematyzują słowa i zapewniają odmianę.
2. `copy-slowo` (`synonimy`, `kolokacje`, `odmiana`) uzupełnia wybór zamiennika.
3. `copy-analiza` wykrywa wypełniacze, a `copy-sprawdz` kontroluje poprawność.
4. `dziel-wyrazy` jest ostatnim krokiem przed składem.
5. `jq` przetwarza wynik w formacie JSON.
6. `hunspell` i `languagetool` kontrolują pisownię.

## Listy kontrolne

### Przed wywołaniem

- [ ] Słowo w formie podstawowej.
- [ ] Pojedyncze słowo, nie fraza.
- [ ] Wiadomo, jaki ton ma tekst (formalny, swobodny).

### Po wyborze zamiennika

- [ ] Wybrana właściwa grupa znaczeniowa.
- [ ] Brak kwalifikatora niepasującego do tonu.
- [ ] Zamiennik odmieniony do formy ze zdania.
- [ ] Zdanie przeczytane na głos.
- [ ] Korekta językowa wykonana.

## Wzór raportu

| Pole | Treść |
|---|---|
| Słowo | forma podstawowa i wystąpienia w tekście |
| Grupy | liczba grup znaczeniowych, wybrana grupa |
| Zamienniki | kandydaci i decyzja z uzasadnieniem |
| Rejestr | odrzucone wpisy z kwalifikatorami |
| Uwagi | pojęcia podrzędne, słowa spoza słownika |

## Rozstrzyganie niejasności w zleceniu

- „Znajdź synonim”: ustal formę podstawową i kontekst zdania.
- „Urozmaić tekst”: wskaż powtarzane słowa i zaproponuj zamienniki z uzasadnieniem rejestru.
- „Podmień automatycznie”: automat nie odmieni zamiennika; opisz ręczny krok odmiany.
- „Znajdź lepsze słowo niż innowacyjny”: zaproponuj konkret (fakt, liczba) obok synonimów.
- „Słownik nie zna słowa”: użyj Słowosieci albo opisz ograniczenie.

## Najczęstsze pytania

**Dlaczego dostaję "brak w tezaurusie"?**
Słowo nie jest w formie podstawowej albo jest frazą.

**Czy tezaurus działa bez sieci?**
Tak, korzysta z lokalnego pliku danych.

**Czy mogę wstawić zwrócony synonim wprost do zdania?**
Najczęściej nie; trzeba go odmienić i sprawdzić łączliwość.

**Co znaczą nawiasy w wyniku?**
Pojęcie podrzędne lub nadrzędne albo rejestr słowa (potoczny, przestarzały, książkowy).

**Czy wynik jest zawsze taki sam?**
Tak, słownik jest stały i program deterministyczny.

**Czy tezaurus zna słownictwo branżowe?**
Tylko to, co zawiera słownik OpenOffice.org; terminy specjalistyczne i nowe słowa często są poza nim. Wtedy zgłoś brak i zaproponuj Słowosieć albo
konsultację z ekspertem branżowym.

**Czy mogę użyć kilku synonimów w jednym tekście?**
Tak, ale każdy sprawdź pod kątem rejestru i łączliwości; zbyt wiele różnych słów dla tego samego pojęcia może zaburzyć spójność terminologii.

**Czy synonimy rozwiązują problem pustych sloganów?**
Nie. Puste słowo należy zastąpić faktem lub liczbą; synonim zachowuje pustkę w innej formie.

**Gdzie szukać odmiany zamiennika?**
W narzędziach `python-tekst-pl` i `odmiana` ze skilla `copy-slowo`.

## Słownik pojęć

- **Tezaurus:** słownik synonimów i pojęć pokrewnych.
- **Hiperonim:** pojęcie nadrzędne ("człowiek" dla "dziecko").
- **Hiponim:** pojęcie podrzędne ("bobas" dla "dziecko").
- **Rejestr:** poziom stylistyczny słowa (potoczny, książkowy).
- **Lemat:** forma podstawowa słowa.
- **Kolokacja:** naturalne połączenie wyrazów.

## Granice zastosowania

`tezaurus` jest słownikiem, a nie redaktorem. Podaje kandydatów, ale nie ocenia, który pasuje do konkretnego zdania, tonu marki i odbiorcy. Wybór i
odmianę zamiennika wykonuje człowiek lub dalsze narzędzia. Jeżeli zlecenie wymaga pełnej automatyzacji podmiany synonimów w tekście, zgłoś
zamawiającemu, że potrzebny jest dodatkowy krok lematyzacji, odmiany i kontroli łączliwości oraz przegląd redaktora.

## Pliki paczki

- `references/odczyt-wyniku.md`: sięgnij po nią, gdy czytasz wynik tezaurusa (grupy, pojęcia podrzędne i nadrzędne, kwalifikatory), `tezaurus` odpowiada "brak w
  tezaurusie" albo przetwarzasz wynik w formacie JSON.
- `references/dobor-synonimow.md`: sięgnij po nią, gdy usuwasz powtórzenia, dobierasz zamiennik w tekście reklamowym, automatyzujesz przegląd dłuższego tekstu
  albo ustalasz rejestr i odmianę zamiennika.
- `scripts/lista-synonimow.sh`: uruchom go z formą podstawową słowa, żeby dostać posortowaną listę synonimów bez wpisów z kwalifikatorami lub komunikat
  `brak-w-tezaurusie`.

## Licencja programu

`tezaurus` jest narzędziem wewnętrznym Danaco. Dane słownikowe pochodzą z tezaurusa OpenOffice.org (`mythes-pl`) na licencji LGPL; użycie komercyjne jest
dozwolone, a przy redystrybucji samych danych słownikowych trzeba zachować notę licencyjną pakietu. Wyniki pojedynczych zapytań wstawione do tekstu nie
niosą dodatkowych zobowiązań licencyjnych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tezaurus` · danaco-id-0458 · plik `SKILL.md`
