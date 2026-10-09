---
name: dziel-wyrazy
description: "dziel-wyrazy (hyphenopoly 6.1): wstawia miękkie dzielenie polskich wyrazów (U+00AD) w tekście i HTML z pominięciem kodu i atrybutów, żeby wyjustowane akapity nie miały dziur, a wąskie kolumny i widoki mobilne łamały się poprawnie. OBOWIĄZKOWO użyj do wyjustowanego tekstu strony lub PDF składanego w przeglądarce oraz do wąskich kolumn na telefonie. Nie używaj przy składzie PDF w typst lub weasyprint, które dzielą same z hyphens auto i lang pl. Dzieli także adresy, e-maile i marki, więc po dzieleniu uruchom scripts/popraw-dzielenie.py. Obsługuje tylko język polski; opcja widoczne służy wyłącznie do podglądu."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program dziel-wyrazy: narzędzie wewnętrzne Danaco oparte na bibliotece Hyphenopoly 6.1 i polskich wzorcach dzielenia"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0396
  program: dziel-wyrazy
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "hyphenopoly 6.1"
---

# dziel-wyrazy

Skill opisuje polecenie `dziel-wyrazy` (skrypt Node uruchamiany przez `/danaco-nexus/danaco-programs/bin/dziel-wyrazy`, oparty na Hyphenopoly 6.1), które
wstawia w polskim tekście miękkie łączniki umożliwiające dzielenie wyrazów na końcu wiersza.

## Do czego służy

`dziel-wyrazy` wstawia miękkie łączniki (Unicode U+00AD, soft hyphen) w tekście polskim, z uwzględnieniem polskich reguł dzielenia sylabowego. Łącznik
jest niewidoczny w normalnym renderowaniu i wskazuje przeglądarce lub silnikowi składu dopuszczalne miejsce podziału. Dzięki temu wyjustowane akapity
nie mają dziur, a wąskie kolumny (układ gazetowy, karty produktowe, widoki mobilne z dużą czcionką) łamią się poprawnie.

Najważniejsze cechy:

- wejście: plik tekstowy, plik HTML albo standardowe wejście (`-`),
- dzieli wyłącznie węzły tekstowe HTML, pomijając `script`, `style`, `pre`, `code`, `textarea` i atrybuty znaczników,
- opcja `--min N` ogranicza dzielenie do wyrazów od N znaków (domyślnie 6, próg włącznie),
- opcja `--widoczne` wstawia zwykły dywiz do podglądu,
- działa lokalnie, bez sieci, w milisekundach, deterministycznie.

Pomiar z 01.10.2026: `echo '<p lang="pl">Przedsiębiorstwo zrealizowało…</p>' | dziel-wyrazy -` wstawił U+00AD (`Przed-się-bior-stwo`), a treść `<script>`, `<code>` i atrybut
`title` zostawił bez zmian.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| wyjustowany tekst strony lub PDF z przeglądarki | `dziel-wyrazy` | łączniki w HTML |
| wąskie kolumny na telefonie | `dziel-wyrazy` | ostatni krok przed publikacją |
| skład PDF w `typst` lub `weasyprint` | `hyphens: auto` z `lang="pl"` | nie wstawiaj U+00AD |
| poprawa adresów i marek po dzieleniu | `scripts/popraw-dzielenie.py` | po `dziel-wyrazy` |
| korekta pisowni | `copy-sprawdz` | przed dzieleniem |
| typografia polska (spacje, cudzysłowy) | `typograf`, `typografia-pl` | przed dzieleniem |
| synonimy | `tezaurus` | przed dzieleniem |
| skład HTML do PDF | `vivliostyle`, `pagedjs-cli` | Chromium nie dzieli polskich wyrazów samo |

Zasada rozstrzygania: `dziel-wyrazy` jest ostatnim krokiem redakcji tekstu przeznaczonego do wyświetlenia w przeglądarce. Jeśli tekst ma
trafić do `typst` lub `weasyprint`, tam dzielenie zrobi silnik składu.

### Czego dziel-wyrazy nie robi

- Nie rozpoznaje adresów WWW, e-maili ani nazw własnych w zwykłym tekście i potrafi je podzielić.
- Nie uwzględnia atrybutu `lang` w HTML; cały plik dzieli regułami z opcji `--jezyk`.
- Nie obsługuje innych języków niż polski na tym serwerze.
- Nie zastępuje korekty pisowni ani typografii.
- Nie zapisuje wyniku do pliku; wynik idzie na standardowe wyjście.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `dziel-wyrazy` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/dziel-wyrazy` |
| Silnik | skrypt Node (`dziel-wyrazy.mjs`) z Hyphenopoly 6.1, wzorzec polski (`pl.wasm`) |
| Wersja | hyphenopoly 6.1 |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `echo test \| dziel-wyrazy -` |

Program nie wymaga sieci ani przeglądarki; w przeciwieństwie do narzędzi z przeglądarką bezgłową startuje szybko. Wynik zapisuj w katalogu projektu
lub w `$TMPDIR`.

## Zasady uruchamiania

1. **Wynik do osobnego pliku.** `dziel-wyrazy strona.html > strona-dz.html`; przekierowanie do pliku wejściowego skasuje go przed odczytem.
2. **Tylko język polski.** Inna wartość `--jezyk` kończy się nieobsłużonym wyjątkiem.
3. **`--widoczne` tylko do podglądu.** W tekście produkcyjnym widoczne dywizy psują wygląd.
4. **Dzielenie na końcu.** Dalsza edycja tekstu unieważnia łączniki w zmienionych miejscach.
5. **Poprawka adresów i marek.** Po dzieleniu uruchom `scripts/popraw-dzielenie.py`.
6. **Wersja bez dzielenia zachowana.** Niewidoczne U+00AD psują wyszukiwanie i porównywanie (`grep`, `diff`).
7. **Nie dziel nagłówków i krótkich wierszy.** Użyj `hyphens: manual` i nie wstawiaj łączników w tych elementach.

## Wywołanie i opcje

```
dziel-wyrazy plik.html|plik.txt|- [--jezyk pl] [--min 6] [--widoczne]
```

| Element | Znaczenie |
|---|---|
| plik lub `-` | tekst, HTML albo standardowe wejście |
| `--jezyk pl` | język wzorców; na serwerze tylko `pl` |
| `--min N` | minimalna długość wyrazu do podziału (domyślnie 6) |
| `--widoczne` | zwykły dywiz zamiast U+00AD |

Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź je w pomocy polecenia. Szczegóły i pomiary: `references/opcje-i-pulapki.md`.

## Przepisy

Przepisy uruchamiane nie wymagają plików ani sieci. Pokazują podział sylabowy w trybie widocznym, próg `--min`, zachowanie liczb i HTML oraz poprawianie
adresów i marek.

### Przepis 1: kod wyjścia dla krótkiego wejścia

```bash przepis
echo test | dziel-wyrazy - > /dev/null
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 2: podział sylabowy w trybie widocznym

```bash przepis
echo "Nieprzewidywalny rezultat eksperymentu zaskoczył wszystkich." | dziel-wyrazy - --widoczne
# oczekiwane: Nie-prze-wi-dy-wal-ny re-zul-tat eks-pe-ry-men-tu za-sko-czył wszyst-kich.
```

### Przepis 3: krótkie słowa bez zmian

```bash przepis
echo "Ala ma kota i psa." | dziel-wyrazy - --widoczne
# oczekiwane: Ala ma kota i psa.
```

### Przepis 4: próg minimalnej długości

Wyrazy krótsze niż 12 znaków (`przyjechała`, `konferencję`) zostają nietknięte.

```bash przepis
echo "Konstantynopolitańczykowianeczka przyjechała na nadzwyczajną konferencję." | dziel-wyrazy - --min 12 --widoczne
# oczekiwane: Kon-stan-ty-no-po-li-tań-czy-ko-wia-necz-ka przyjechała
```

### Przepis 5: liczby i interpunkcja bez zmian

```bash przepis
echo "Cena: 1234567,89 zl za sztuke - promocja!!!" | dziel-wyrazy - --widoczne --min 8
# oczekiwane: Cena: 1234567,89 zl za sztuke - pro-mo-cja!!!
```

### Przepis 6: tryb produkcyjny wstawia niewidoczny łącznik

Bajty `C2 AD` w wyniku oznaczają obecność miękkiego łącznika U+00AD.

```bash przepis
echo "Nieprzewidywalny rezultat eksperymentu." | dziel-wyrazy - | grep -c "$(printf '\302\255')"
# oczekiwane: 1
```

### Przepis 7: struktura HTML i atrybuty bez zmian

```bash przepis
echo '<p lang="pl" title="Przedsiębiorstwo">Przedsiębiorstwo zrealizowało zamówienie.</p>' | dziel-wyrazy - --widoczne
# oczekiwane: Przed-się-bior-stwo
# oczekiwane: title="Przedsiębiorstwo"
```

### Przepis 8: puste wejście

```bash przepis
printf '' | dziel-wyrazy - --widoczne
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 9: inny język kończy się błędem

```bash przepis
echo tekst | dziel-wyrazy - --jezyk en --widoczne > /dev/null 2>&1 || echo blad-jezyka
# oczekiwane: blad-jezyka
```

### Przepis 10: poprawa adresu i e-maila po dzieleniu

Adres i e-mail z wstawionymi łącznikami wracają do ciągłej postaci.

```bash przepis
printf 'Zobacz https://da\302\255na\302\255co.pl/oferta-\342\200\213specjalna lub biuro@da\302\255na\302\255co.pl\n' > tekst.txt
python3 "$SKILL_DIR/scripts/popraw-dzielenie.py" tekst.txt 2>/dev/null
# oczekiwane: https://danaco.pl/oferta-specjalna
# oczekiwane: biuro@danaco.pl
```

### Przepis 11: poprawa nazwy marki po dzieleniu

```bash przepis
printf 'Da\302\255na\302\255co Nexus\n' > marka.txt
python3 "$SKILL_DIR/scripts/popraw-dzielenie.py" marka.txt 2>/dev/null
# oczekiwane: Danaco Nexus
```

### Przepis 12: dzielenie strony HTML klienta

```bash przepis-bez-uruchomienia
# powód: wymaga pliku strona.html klienta w katalogu projektu
dziel-wyrazy strona.html > strona-dz.html
python3 "$SKILL_DIR/scripts/popraw-dzielenie.py" strona-dz.html Danaco Nexus > strona-gotowa.html
```

## Scenariusze zleceń

### A. Wyjustowany tekst strony

1. Zredaguj i zatwierdź treść (korekta, typografia).
2. Uruchom `dziel-wyrazy strona.html > strona-dz.html`.
3. Uruchom `scripts/popraw-dzielenie.py` z markami klienta jako argumentami.
4. Sprawdź w przeglądarce przy wąskiej kolumnie, czy dzielenie poprawiło skład.
5. Zachowaj wersję bez dzielenia do dalszej edycji.

### B. Wąskie kolumny na telefonie

1. Dobierz `--min` do szerokości kolumny (na przykład 8 lub 10).
2. Wstaw łączniki w treści akapitów, nie w nagłówkach.
3. Sprawdź na urządzeniu lub w emulacji szerokości.

### C. Kontrola podziału

1. Uruchom `dziel-wyrazy plik --widoczne` i przejrzyj podział sylabowy.
2. Sprawdź obecność `C2 AD` w wersji produkcyjnej.
3. Zgłoś marki i adresy podzielone niepoprawnie do skryptu poprawiającego.

### D. Skład PDF

1. Dla `typst` i `weasyprint` nie wstawiaj łączników; użyj `hyphens: auto` z `lang="pl"`.
2. Dla PDF składanego w przeglądarce (`vivliostyle`, `pagedjs-cli`) użyj `dziel-wyrazy`.

### E. Tekst z adresami i markami

1. Uruchom `dziel-wyrazy`, potem `scripts/popraw-dzielenie.py`.
2. Sprawdź, że adresy są ciągłe i marki niedzielone.
3. Dopisz nowe marki jako argumenty skryptu.

## Ustawienia CSS współpracujące z miękkimi łącznikami

Miękkie łączniki działają w przeglądarce, gdy tekst jest łamany w kolumnie o ograniczonej szerokości. Kilka ustawień CSS wpływa na efekt:

| Ustawienie | Działanie |
|---|---|
| `text-align: justify` | wyjustowanie akapitu; tu dzielenie daje największą poprawę |
| `hyphens: manual` | przeglądarka dzieli tylko w miejscach z miękkimi łącznikami; domyślne dla większości elementów |
| `hyphens: auto` | przeglądarka dzieli sama według słownika języka z atrybutu `lang`; dla polskiego zależy od wsparcia przeglądarki |
| `hyphens: none` | wyłącza dzielenie w elemencie, także na miękkich łącznikach; użyj w nagłówkach |
| `overflow-wrap: break-word` | zapobiega wychodzeniu bardzo długich ciągów poza kolumnę (adresy) |
| `lang="pl"` na elemencie `html` | informuje silnik o języku tekstu |

Przykład arkusza stylów dla akapitów i nagłówków:

```css
p {
  text-align: justify;
  hyphens: manual;
}
h1, h2, h3 {
  hyphens: none;
}
a {
  overflow-wrap: anywhere;
}
```

Zalecany wzorzec: łączniki w treści akapitów, `hyphens: none` w nagłówkach, a adresy zabezpieczone `overflow-wrap`, bo dzielenie adresów
programem jest niepożądane.

## Dobór progu --min do szerokości kolumny

Poniższa tabela jest punktem wyjścia; progi dopracuj na rzeczywistym układzie:

| Szerokość kolumny | Przybliżona liczba znaków w wierszu | Sugerowany `--min` |
|---|---|---|
| szeroka (ponad 70 znaków) | ponad 70 | 8 lub więcej, dzielenie rzadko potrzebne |
| średnia (45–70 znaków) | 45–70 | 6 (domyślny) |
| wąska (30–45 znaków) | 30–45 | 6 |
| bardzo wąska (poniżej 30 znaków, telefon) | poniżej 30 | 5 lub 6 |

Przy bardzo wąskich kolumnach dzielenie najkrótszych wyrazów daje więcej podziałów w akapicie, co poprawia justowanie, ale zbyt gęste
łączniki obniżają czytelność. Sprawdź wynik wizualnie.

## Ilustracja: hurtowe dzielenie plików HTML

Poniższy blok jest ilustracją i nie jest uruchamiany przez test paczki. Pokazuje przetworzenie katalogu stron z poprawką adresów i marek:

```bash
mkdir -p dzielone
for plik in strony/*.html; do
  nazwa=$(basename "$plik")
  dziel-wyrazy "$plik" > "dzielone/$nazwa.tmp"
  python3 "$SKILL_DIR/scripts/popraw-dzielenie.py" "dzielone/$nazwa.tmp" Danaco Nexus > "dzielone/$nazwa" 2> /dev/null
  rm "dzielone/$nazwa.tmp"
done
```

Katalogi `strony` i `dzielone` dostosuj do projektu. Pliki pośrednie usuwa polecenie `rm` (do kosza), a oryginały zostają nietknięte.

## Wskazówki dla skryptów

- Wynik zawsze do osobnego pliku, nigdy do pliku wejściowego.
- Plik wejściowy w UTF-8; inne kodowanie zniekształci polskie znaki.
- Kod wyjścia 0 przy pustym wejściu; skrypt może bezpiecznie przetwarzać pliki puste.
- Skrypt poprawiający wypisuje na stderr liczbę usuniętych łączników, więc w potokach kieruj stderr osobno.
- Wersję z łącznikami traktuj jako artefakt publikacji; źródłem zostaje wersja bez dzielenia.

## Dane i prywatność

Program działa lokalnie i nie wysyła tekstu na zewnątrz. Pliki HTML klientów przechowuj w katalogu projektu lub w `$TMPDIR` i usuwaj
poleceniem `rm`, gdy przestaną być potrzebne.

## Kolejność działań w skrócie

1. Zatwierdź treść po korekcie i redakcji.
2. Dobierz `--min` do szerokości kolumny.
3. Uruchom `dziel-wyrazy` do osobnego pliku.
4. Uruchom `scripts/popraw-dzielenie.py` z markami klienta.
5. Ustaw CSS (`hyphens: none` w nagłówkach, `overflow-wrap` dla adresów).
6. Sprawdź efekt w przeglądarce i zachowaj wersję bez dzielenia.

## Najczęstsze pułapki

1. **Tryb `--widoczne` w produkcji.** Dywizy są widoczne w środku słów.
2. **Wynik do pliku wejściowego.** Przekierowanie kasuje plik przed odczytem.
3. **Adresy i e-maile.** Zostają podzielone; skopiowany adres przestaje działać.
4. **Marki.** `Danaco` zostaje podzielone na `Da-na-co`.
5. **Inny język niż polski.** Wyjątek `en.wasm not found`.
6. **Ignorowany atrybut `lang`.** Fragmenty angielskie też są dzielone regułami polskimi.
7. **Wyszukiwanie i porównywanie.** Niewidoczne łączniki psują `grep` i `diff`.
8. **Dzielenie w nagłówkach.** Brzydkie podziały; wyłącz.
9. **Dzielenie przed zakończeniem redakcji.** Dalsza edycja unieważnia łączniki.
10. **Dzielenie w PDF z `typst` lub `weasyprint`.** Zbędne, silnik dzieli sam.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| widoczne dywizy w tekście | użyto `--widoczne` | uruchom bez tej opcji |
| plik wejściowy pusty po wywołaniu | przekierowanie do pliku wejściowego | zapisz do innego pliku |
| adres nie działa po skopiowaniu | adres podzielony | `scripts/popraw-dzielenie.py` |
| marka rozdzielona | brak na liście nazw | dopisz markę jako argument skryptu |
| błąd `en.wasm not found` | inny język niż `pl` | użyj `--jezyk pl` |
| brak podziałów | wyrazy krótsze niż próg | obniż `--min` |
| za dużo łączników | zbyt niski `--min` | podnieś `--min` |
| `grep` nie znajduje słowa | niewidoczny U+00AD w środku | szukaj w wersji bez dzielenia |

## Weryfikacja wyniku

1. Podgląd podziału: `dziel-wyrazy plik --widoczne` pokazuje sylaby zgodne z regułami polskimi.
2. Obecność łączników: bajty `C2 AD` w wersji produkcyjnej (`cat -A`, `hexdump -C`).
3. Adresy, e-maile i marki ciągłe po skrypcie poprawiającym.
4. Efekt wizualny sprawdzony w przeglądarce przy docelowej szerokości kolumny.
5. Wersja bez dzielenia zachowana.

## Łączenie z innymi programami

1. `copy-sprawdz`, `tezaurus`, `typograf` przygotowują tekst przed dzieleniem.
2. `dziel-wyrazy` jest ostatnim krokiem redakcji.
3. `scripts/popraw-dzielenie.py` naprawia adresy, e-maile i marki.
4. `vivliostyle`, `pagedjs-cli` składają HTML w PDF, honorując U+00AD.
5. `typst` i `weasyprint` dzielą same z `hyphens: auto`.

## Listy kontrolne

### Przed dzieleniem

- [ ] Treść zatwierdzona i po korekcie.
- [ ] Wiadomo, że wynik trafia do przeglądarki lub składu HTML, a nie do `typst` lub `weasyprint`.
- [ ] Ustalony próg `--min` i lista marek.
- [ ] Wynik zapisywany do innego pliku niż wejście.

### Po dzieleniu

- [ ] Skrypt poprawiający uruchomiony.
- [ ] Adresy, e-maile i marki ciągłe.
- [ ] Łączniki obecne w akapitach, nieobecne w nagłówkach.
- [ ] Efekt sprawdzony w przeglądarce.

## Wzór raportu

| Pole | Treść |
|---|---|
| Plik | nazwa, format (tekst, HTML) |
| Opcje | wartość `--min`, tryb |
| Poprawki | marki i adresy objęte skryptem poprawiającym |
| Weryfikacja | podgląd widoczny, obecność łączników, efekt w przeglądarce |
| Uwagi | wyrazy dzielone niepoprawnie, elementy bez dzielenia |

## Rozstrzyganie niejasności w zleceniu

- „Popraw wyjustowane akapity”: miękkie dzielenie w treści akapitów, potem kontrola w przeglądarce.
- „Dodaj dzielenie do PDF”: sprawdź, czym PDF jest składany; `typst` i `weasyprint` dzielą same.
- „Wąskie kolumny na telefonie”: niższy próg `--min`, bez dzielenia nagłówków.
- „Dzielenie psuje adresy”: skrypt poprawiający.
- „Tekst po angielsku”: program obsługuje tylko polski; nie używaj.

## Najczęstsze pytania

**Czy miękkie łączniki są widoczne?**
Nie, chyba że wyraz faktycznie trzeba podzielić na końcu wiersza.

**Czy mogę dzielić tekst po angielsku?**
Nie na tym serwerze; zainstalowany jest tylko wzorzec polski.

**Dlaczego grep nie znajduje słowa?**
W środku słowa jest niewidoczny U+00AD; szukaj w wersji bez dzielenia.

**Czy dzielenie wpływa na SEO?**
Niewidoczne łączniki w tekście mogą utrudniać wyszukiwanie dokładnych fraz, więc sprawdź to dla stron zależnych od ruchu z wyszukiwarek.

**Jaki próg `--min` wybrać?**
Dobierz empirycznie do szerokości kolumny; domyślnie 6.

**Czy dzielenie programem jest lepsze niż `hyphens: auto` w przeglądarce?**
Program działa niezależnie od przeglądarki i daje przewidywalne podziały według polskich wzorców, a `hyphens: auto` zależy od
wsparcia języka polskiego w danej przeglądarce. Dlatego do składu, w którym wynik ma być identyczny, wstawia się łączniki programem.

**Czy mogę dzielić tekst w pliku Markdown?**
Program obsługuje tekst i HTML; dla Markdown wstaw łączniki do wygenerowanego HTML, a nie do źródła, żeby nie psuć edycji.

**Czy łączniki zostaną w tekście kopiowanym przez czytelnika?**
Niewidoczne łączniki mogą trafić do schowka razem z tekstem, co bywa kłopotliwe przy kopiowaniu adresów i kodów; dlatego adresy są
poprawiane skryptem, a kod i bloki preformatowane są pomijane.

## Słownik pojęć

- **Miękki łącznik (U+00AD):** niewidoczny znak wskazujący dopuszczalne miejsce podziału wyrazu.
- **Wyjustowany tekst:** tekst wyrównany do obu marginesów.
- **Dziura w akapicie:** nadmierna przerwa między wyrazami w tekście wyjustowanym.
- **Dzielenie sylabowe:** podział wyrazu według sylab.
- **Hyphenopoly:** biblioteka dzielenia wyrazów na podstawie wzorców.

## Granice zastosowania

`dziel-wyrazy` poprawia skład tekstu, ale nie ocenia jego treści i nie gwarantuje estetycznego wyniku we wszystkich przeglądarkach i szerokościach
kolumn. Podział sylabowy opiera się na wzorcach i bywa nietrafiony dla nazw własnych oraz jednoliterowych cząstek (`zmar-z-nąć`). Jeżeli
zlecenie wymaga pełnej kontroli nad podziałami, zgłoś zamawiającemu, że potrzebna jest ręczna korekta wybranych wyrazów.

## Pliki paczki

- `references/opcje-i-pulapki.md`: sięgnij po nią, gdy dobierasz opcje (`--min`, `--widoczne`), program kończy się błędem po zmianie języka albo chcesz
  zweryfikować, że łączniki zostały wstawione.
- `references/sklad-i-poprawki.md`: sięgnij po nią, gdy dzielisz tekst do przeglądarki lub PDF, adresy i marki psują się po dzieleniu albo ustalasz
  kolejność kroków przed publikacją.
- `scripts/popraw-dzielenie.py`: uruchom go po `dziel-wyrazy`, żeby usunąć miękkie dywizy z adresów WWW, e-maili i nazw marek.

## Licencja programu

`dziel-wyrazy` jest narzędziem wewnętrznym Danaco opartym na bibliotece Hyphenopoly 6.1 i polskich wzorcach dzielenia; sam skrypt nie ma formalnej
licencji redystrybucyjnej. Wyniki dzielenia nie niosą zobowiązań licencyjnych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dziel-wyrazy` · danaco-id-0396 · plik `SKILL.md`
