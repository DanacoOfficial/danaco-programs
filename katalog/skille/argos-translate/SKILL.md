---
name: argos-translate
description: "argos-translate tłumaczy tekst offline między polskim a angielskim (Argos Translate 1.11, CTranslate2, procesor), bez wysyłania go poza serwer: argos-translate --from-lang pl --to-lang en TEKST albo tekst ze standardowego wejścia. Zainstalowane są tylko pary pl→en i en→pl. Sięgaj po ten skill przy zleceniach: przetłumacz na angielski lub polski, tłumaczenie poufnego dokumentu, przekład pliku wiersz po wierszu, kontrola liczb i terminów po tłumaczeniu, pomiar jakości chrF, wybór silnika tłumaczenia. Tekst prawny i marketingowy do publikacji wymaga korekty człowieka; do jakości publikacyjnej PL→EN służy madlad, do szybkiego EN→PL translateLocally, do tłumaczenia w skrypcie Pythona python-tlumacz."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program Argos Translate i CTranslate2: MIT; modele pl-en i en-pl: licencje otwarte, sprawdź metadane pakietu"
compatibility: "danaco-nexus: uruchamianie po nazwie argos-translate; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0374
  program: argos-translate
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.11.0"
---

# argos-translate — tłumaczenie offline polski i angielski

## 1. Do czego służy i kiedy go użyć

`argos-translate` to polecenie wiersza poleceń do maszynowego tłumaczenia tekstu między polskim a angielskim. Silnik
(Argos Translate z CTranslate2) liczy na procesorze serwera i nie wysyła tekstu poza niego. Dlatego sięgasz po niego,
gdy tekst jest poufny, gdy nie wolno korzystać z usług zewnętrznych albo gdy trzeba szybko zrozumieć treść obcego
dokumentu.

Użyj `argos-translate`, gdy zlecenie brzmi:

- przetłumacz zdanie, akapit lub plik z polskiego na angielski albo odwrotnie;
- przetłumacz poufny dokument bez wysyłania go do internetu;
- sprawdź, czy tłumaczenie nie zgubiło liczb, kwot i terminów;
- porównaj jakość silników tłumaczenia miarą chrF;
- zlecenie dotyczy wersji roboczej tekstu, którą obejrzy człowiek.

Wynik jest wersją roboczą. Teksty prawne, regulaminy i materiały do publikacji zawsze przegląda człowiek.

## 2. Kiedy inny program

| Potrzeba | Program |
|---|---|
| tłumaczenie w skrypcie Pythona, wiele tekstów w jednym procesie | `python-tlumacz` |
| szybkie tłumaczenie dużych plików EN→PL | `translateLocally` |
| tekst do publikacji z PL→EN, inne języki niż pl i en | `madlad` |
| pliki lokalizacyjne i słowniki tłumaczeń | `translate-toolkit` |
| konwersja DOCX lub Markdown do tekstu i z powrotem | `pandoc` |
| korekta polskiego tekstu po tłumaczeniu EN→PL | `languagetool`, `hunspell` |

Pełne porównanie silników z liczbami: `references/jakosc-i-wybor-silnika.md`.

## 3. Instalacja, ścieżki i wersje

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/argos-translate` |
| wersja | 1.11.0 |
| środowisko | Python 3.13 w środowisku `python-tlumacz` (Argos Translate, CTranslate2, sentencepiece, stanza) |
| modele | `/danaco-nexus/danaco-programs/modele/dokumenty/argos-translate` |
| pary języków | `pl`→`en` i `en`→`pl` |
| zarządzanie pakietami | polecenie `argospm` (alias w pakiecie) |
| opakowanie ustawia | `ARGOS_PACKAGES_DIR`, `ARGOS_DEVICE_TYPE=cpu`, `ARGOS_CHUNK_TYPE=MINISBD` |

Pierwsze tłumaczenie w procesie trwa około 3 s, bo ładuje model. Wywołuj więc polecenie raz na plik, a nie raz na zdanie.

## 4. Składnia i tryby wywołania

```text
argos-translate [--from-lang OD] [--to-lang DO] [TEKST]
```

Skróty opcji: `-f` dla `--from-lang` i `-t` dla `--to-lang`. Kody są dwuliterowe (ISO 639-1): `pl`, `en`.
Polecenie nie ma opcji `--version`.

| Podane | Co robi program |
|---|---|
| `TEKST` i oba języki | tłumaczy i wypisuje wynik |
| oba języki bez `TEKST` | czyta tekst ze standardowego wejścia |
| `TEKST` bez języków | zwraca tekst bez zmian i bez błędu |
| brak argumentów | wypisuje pomoc, kod 0 |

Trzeci wiersz bywa zaskoczeniem: pominięcie `--to-lang` nie daje błędu, tylko oryginał. Szczegóły i pułapki
(pusty argument, końcowy znak nowej linii, podział na akapity i zdania): `references/dzialanie-cli.md`.

## 5. Pary języków i pakiety

`argospm list` wypisuje zainstalowane pakiety: `translate-pl_en` i `translate-en_pl`. Inny język kończy się błędem
`'de' is not an installed language.` i kodem 2. Instalację nowych par zatwierdza właściciel serwera. Tekst w innym
języku przetłumaczy `madlad`.

## 6. Procedura: od tekstu do użytecznego wyniku

1. Ustal kierunek (`pl`→`en` lub `en`→`pl`) i typ tekstu (do zrozumienia, roboczy, prawny, publikowany).
2. Przygotuj plik UTF-8: jedno zdanie lub akapit w wierszu, bez pustych wierszy na początku.
3. Wypisz nazwy własne, numery i terminy, które muszą przetrwać tłumaczenie (`references/tlumaczenie-dokumentow.md`).
4. Przetłumacz jednym wywołaniem: `sh $SKILL_DIR/scripts/tlumacz-plik.sh pl en zrodlo.txt wynik.txt`.
5. Sprawdź liczbę wierszy (skrypt zgłasza rozbieżność), liczby i daty (`scripts/kontrola-liczb.py`), terminologię
   (`scripts/glosariusz.py`).
6. Dla tekstów prawnych i publikowanych przekaż wynik człowiekowi do przeglądu i oznacz go jako wersję roboczą.
7. W raporcie podaj kierunek, liczbę wierszy, wyniki kontroli i uwagę, że przekład jest maszynowy.

## 7. Przepisy

Przepisy uruchamiane są zapisane na modelu z 1 października 2026. Wyniki tłumaczeń pochodzą z weryfikacji w rejestrze
programu i z prób na serwerze.

**Przepis 1. Zainstalowane pary języków**

```bash przepis
argospm list
# oczekiwane: translate-pl_en
# oczekiwane: translate-en_pl
```

**Przepis 2. Zdanie z polskiego na angielski**

```bash przepis
argos-translate --from-lang pl --to-lang en 'Faktura zostanie wysłana jutro rano.'
# oczekiwane: The invoice will be sent tomorrow morning.
```

**Przepis 3. Skróty opcji `-f`, `-t` i skrócone nazwy długie**

```bash przepis
argos-translate -f pl -t en 'Faktura zostanie wysłana jutro rano.'
argos-translate --from pl --to en 'Faktura zostanie wysłana jutro rano.'
# opcja-spoza-pomocy: --from — jednoznaczny przedrostek opcji --from-lang (argparse), wywołanie z rejestru programu
# opcja-spoza-pomocy: --to — jednoznaczny przedrostek opcji --to-lang (argparse), wywołanie z rejestru programu
# oczekiwane: The invoice will be sent tomorrow morning.
```

Rejestr programu podaje wywołanie ze skróconymi `--from` i `--to`. Działa, bo `argparse` dopuszcza jednoznaczne skrócenia.

**Przepis 4. Tekst z argumentu i ze standardowego wejścia**

```bash przepis
argos-translate --from-lang pl --to-lang en 'Dziekujemy za zlozenie zamowienia.'
echo 'Prosimy o potwierdzenie odbioru przesylki.' | argos-translate --from-lang pl --to-lang en
# oczekiwane: Thank you for ordering.
# oczekiwane: Please confirm receipt.
```

**Przepis 5. Język, którego nie ma, kończy się błędem**

```bash przepis
argos-translate --from-lang pl --to-lang de 'Dzien dobry' 2>&1; echo kod=$?
# oczekiwane: 'de' is not an installed language.
# oczekiwane: kod=2
```

**Przepis 6. Bez par języków tekst wraca bez zmian**

```bash przepis
argos-translate 'Dzień dobry.'
argos-translate --from-lang pl --to-lang pl 'Dzień dobry.'
# oczekiwane: Dzień dobry.
```

Jeżeli wynik jest identyczny ze źródłem, sprawdź, czy podano oba kody języków.

**Przepis 7. Pomoc przy braku argumentów**

```bash przepis
argos-translate
# oczekiwane: Open-source offline translation.
# oczekiwane: --from-lang
```

**Przepis 8. Plik wielowierszowy jednym wywołaniem**

```bash przepis
printf '%s\n' 'Dziekujemy za zlozenie zamowienia.' 'Prosimy o potwierdzenie odbioru przesylki.' > wej.txt
sh $SKILL_DIR/scripts/tlumacz-plik.sh pl en wej.txt wyj.txt 2>&1
cat wyj.txt
# oczekiwane: wiersze: 2 -> 2
# oczekiwane: Thank you for ordering.
# oczekiwane: Please confirm receipt.
```

Skrypt tłumaczy cały plik jednym wywołaniem i porównuje liczbę wierszy źródła i wyniku.

**Przepis 9. Brak pliku wejściowego**

```bash przepis
sh $SKILL_DIR/scripts/tlumacz-plik.sh pl en nie-ma.txt 2>&1; echo kod=$?
# oczekiwane: brak pliku wejściowego: nie-ma.txt
# oczekiwane: kod=2
```

**Przepis 10. Niezainstalowany język w skrypcie pliku**

```bash przepis
printf '%s\n' 'Dzien dobry.' > wej.txt
sh $SKILL_DIR/scripts/tlumacz-plik.sh pl de wej.txt 2>&1; echo kod=$?
# oczekiwane: 'de' is not an installed language.
# oczekiwane: kod=2
```

**Przepis 11. Zestaw testowy ma dziesięć zdań w każdym języku**

```bash przepis
python3 $SKILL_DIR/scripts/zestaw-testowy.py pl | grep -c ''
python3 $SKILL_DIR/scripts/zestaw-testowy.py en | grep -c ''
# oczekiwane: 10
```

**Przepis 12. Identyczne pliki dają chrF równe 100**

```bash przepis
python3 $SKILL_DIR/scripts/zestaw-testowy.py en > en.txt
python3 $SKILL_DIR/scripts/chrf.py en.txt en.txt
# oczekiwane: 100.0
```

**Przepis 13. Pomiar chrF w obu kierunkach na zestawie testowym**

```bash przepis
# limit: 300
python3 $SKILL_DIR/scripts/zestaw-testowy.py pl > pl.txt
python3 $SKILL_DIR/scripts/zestaw-testowy.py en > en.txt
sh $SKILL_DIR/scripts/tlumacz-plik.sh pl en pl.txt wynik-en.txt
sh $SKILL_DIR/scripts/tlumacz-plik.sh en pl en.txt wynik-pl.txt
python3 $SKILL_DIR/scripts/chrf.py wynik-en.txt en.txt
python3 $SKILL_DIR/scripts/chrf.py wynik-pl.txt pl.txt
# oczekiwane: 77.0
# oczekiwane: 76.2
```

Wynik z 1 października 2026: PL→EN 77,0 i EN→PL 76,2. Inna liczba po aktualizacji modeli oznacza zmianę jakości,
a nie błąd skryptu.

**Przepis 14. Kontrola liczb nie zgłasza zmiany zapisu kwoty**

```bash przepis
printf '%s\n' 'Faktura FV/12/10/2026 na kwotę 1 234,56 zł płatna do 15.10.2026.' > zrodlo.txt
printf '%s\n' 'Invoice FV/12/10/2026 for PLN 1,234.56 payable by 15.10.2026.' > tlumaczenie.txt
python3 $SKILL_DIR/scripts/kontrola-liczb.py zrodlo.txt tlumaczenie.txt
# oczekiwane: wiersze: 1, rozbieżne: 0
```

**Przepis 15. Kontrola liczb wychwytuje zmieniony termin**

```bash przepis
printf '%s\n' 'Zamawiający może odstąpić od umowy w terminie 14 dni.' > zrodlo.txt
printf '%s\n' 'The ordering party may withdraw from the agreement within 7 days.' > tlumaczenie.txt
python3 $SKILL_DIR/scripts/kontrola-liczb.py zrodlo.txt tlumaczenie.txt; echo kod=$?
# oczekiwane: SPRAWDŹ wiersz 1
# oczekiwane: kod=1
```

**Przepis 16. Glosariusz wychwytuje zmieniony termin**

```bash przepis
printf '%s\n' 'Zamawiający może odstąpić od umowy.' > zrodlo.txt
printf '%s\n' 'The Contracting Authority may withdraw from the agreement.' > tlumaczenie.txt
python3 $SKILL_DIR/scripts/glosariusz.py $SKILL_DIR/assets/glosariusz-umowa.tsv zrodlo.txt tlumaczenie.txt; echo kod=$?
# oczekiwane: BRAK TERMINU wiersz 1: "Ordering Party"
# oczekiwane: naruszenia: 1
# oczekiwane: kod=1
```

**Przepis 17. Glosariusz akceptuje zgodne tłumaczenie**

```bash przepis
printf '%s\n' 'Zamawiający zapłaci fakturę.' > zrodlo.txt
printf '%s\n' 'The Ordering Party will pay the invoice.' > tlumaczenie.txt
python3 $SKILL_DIR/scripts/glosariusz.py $SKILL_DIR/assets/glosariusz-umowa.tsv zrodlo.txt tlumaczenie.txt
# oczekiwane: naruszenia: 0
```

**Przepis 18. Aktualizacja indeksu i wyszukiwanie pakietów**

```bash przepis-bez-uruchomienia
# powód: argospm update i search łączą się z siecią, a skill dotyczy pracy offline; pakiety instaluje właściciel serwera
argospm update
argospm search --from-lang pl
```

**Przepis 19. Obliczenia na karcie graficznej**

```bash przepis-bez-uruchomienia
# powód: wymaga karty GPU z CUDA, a serwer liczy na procesorze (ARGOS_DEVICE_TYPE=cpu)
ARGOS_DEVICE_TYPE=cuda argos-translate --from-lang pl --to-lang en 'Dzień dobry.'
```

## 8. Ustawienia silnika

Zmienne `ARGOS_*` (wiązka, rozmiar partii, wątki, typ podziału na zdania) opisuje tabela w
`references/dzialanie-cli.md`. Na serwerze nie zmieniaj `ARGOS_MODEL_PROVIDER`: wartości inne niż domyślna wysyłają tekst do
usług zewnętrznych. Domyślne ustawienia opakowania wystarczają do wszystkich zleceń tego skilla.

## 9. Typowe błędy: objaw, przyczyna, naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik identyczny ze źródłem | pominięty `--from-lang` lub `--to-lang` | podaj oba kody języków |
| `'de' is not an installed language.` | brak pary | `madlad` albo prośba do właściciela o pakiet |
| polecenie wisi i czeka | pusty argument `""` przy podanych językach | przekieruj plik albo sprawdź zmienną |
| tłumaczenie 10 zdań trwa 18–24 s | wywołanie w pętli, model ładowany za każdym razem | jedno wywołanie na plik (`tlumacz-plik.sh`) |
| mniej wierszy w wyniku niż w źródle | puste wiersze na początku pliku | usuń je ze źródła |
| „Contracting Authority” zamiast „Ordering Party” | brak glosariusza | `scripts/glosariusz.py` i poprawka |
| kwota `PLN 1 234,56` w tekście angielskim | brak lokalizacji liczb | popraw zapis na `PLN 1,234.56` |
| znaczniki Markdown lub HTML rozjechane | silnik traktuje je jak tekst | tłumacz czysty tekst, formatowanie złóż po fakcie |
| zmieniony podmiot zdania | zdanie z nazwą własną lub rolą stron | przegląd człowieka |

## 10. Scenariusze zleceń

| Zlecenie | Działanie |
|---|---|
| „przetłumacz to zdanie na angielski” | przepis 2 |
| „przetłumacz poufny plik” | `tlumacz-plik.sh`, potem kontrola liczb |
| „przetłumacz opisy produktów” | plik z opisami w wierszach, jedno wywołanie, kontrola liczb |
| „przetłumacz umowę” | wersja robocza, glosariusz, przegląd człowieka obowiązkowy |
| „który silnik będzie lepszy” | `references/jakosc-i-wybor-silnika.md`, pomiar na zestawie klienta |
| „sprawdź jakość tłumaczenia” | `scripts/chrf.py` z tłumaczeniem wzorcowym oraz `kontrola-liczb.py` |
| „tłumaczenie w skrypcie Pythona” | `python-tlumacz` |
| „przetłumacz na niemiecki” | `madlad` |

## 11. Czego nie robić

- Nie tłumacz pliku zdaniami w pętli powłoki: każde wywołanie ładuje model od nowa.
- Nie traktuj wyniku jako gotowego tekstu prawnego ani marketingowego bez przeglądu człowieka.
- Nie zmieniaj dostawcy modeli (`ARGOS_MODEL_PROVIDER`) ani nie instaluj pakietów bez decyzji właściciela serwera.
- Nie ufaj wynikowi chrF jako dowodowi poprawności sensu: „7 days” zamiast „14 dni” obniża go niewiele.
- Nie pomijaj kontroli liczb i nazw własnych, nawet gdy tłumaczenie brzmi płynnie.
- Nie wklejaj poufnego tekstu do przepisów i raportów w całości; wystarczy liczba wierszy i wyniki kontroli.

## 12. Weryfikacja wyniku

1. Kod wyjścia polecenia wynosi 0, a skrypt `tlumacz-plik.sh` nie zgłosił rozbieżności liczby wierszy.
2. Wynik różni się od źródła (inaczej pominięto kody języków).
3. `kontrola-liczb.py` zwraca 0 rozbieżności albo każda rozbieżność jest wyjaśniona.
4. `glosariusz.py` zwraca 0 naruszeń, gdy klient ma glosariusz.
5. Nazwy własne, numery dokumentów i rachunki występują w wyniku bez zmian.
6. Tekst prawny i publikowany ma oznaczenie wersji roboczej i przekazanie do przeglądu.
7. Raport zawiera kierunek, liczbę wierszy, wyniki kontroli i uwagę o maszynowym charakterze przekładu.

## 13. Pytania, które padają najczęściej

**Czy tekst wychodzi z serwera?**
Nie. Tłumaczenie liczy się lokalnie na procesorze. Poza serwer wychodzą tylko dane poleceń `argospm update`,
`search` i `install`.

**Czy można dodać niemiecki lub inny język?**
Nie bez decyzji właściciela serwera, który zatwierdza instalację pakietów. Do innych języków służy `madlad`.

**Dlaczego tłumaczenie pierwszego zdania trwa kilka sekund?**
Pierwsze tłumaczenie w procesie ładuje model (około 3 s). Kolejne zdania w tym samym wywołaniu są szybkie, dlatego
przekazuj cały plik naraz.

**Jak przetłumaczyć wiele krótkich tekstów?**
Zapisz je w pliku jeden pod drugim i przetłumacz jednym wywołaniem. W skrypcie Pythona użyj `python-tlumacz`,
który ładuje model raz.

**Czy mogę użyć wyniku bez przeglądu?**
Tylko do zrozumienia treści. Umowy, regulaminy, reklamacje i materiały publikowane wymagają przeglądu człowieka.

**Jak sprawdzić, że nic nie zginęło?**
Porównaj liczbę wierszy, uruchom `kontrola-liczb.py` i `glosariusz.py`, a nazwy własne sprawdź według
`references/tlumaczenie-dokumentow.md`.

## 14. Wzorce wywołań w skryptach powłoki

Poniższe bloki są ilustracjami, nie przepisami paczki.

Wiele plików, jedno wywołanie na plik (model ładuje się raz na plik, a rozbieżność liczby wierszy trafia na listę):

```bash
for plik in opisy/*.txt; do
    sh "$SKILL_DIR/scripts/tlumacz-plik.sh" pl en "$plik" "wyniki/$(basename "$plik")" || echo "SPRAWDŹ: $plik"
done
```

Zmienna, która może być pusta. Pusty argument przy podanych językach oznacza oczekiwanie na standardowe wejście,
więc sprawdź go przed wywołaniem:

```bash
if [ -n "$tekst" ]; then
    argos-translate --from-lang pl --to-lang en "$tekst"
fi
```

Kilka wierszy z heredocu, jeden wiersz wyniku na jeden wiersz źródła:

```bash
argos-translate --from-lang pl --to-lang en <<'KONIEC'
Pierwszy akapit oferty.
Drugi akapit oferty.
KONIEC
```

## 15. Przygotowanie wejścia według formatu

| Format źródła | Przygotowanie | Uwaga |
|---|---|---|
| zwykły tekst UTF-8 | jedno zdanie lub akapit w wierszu | gotowy do `tlumacz-plik.sh` |
| Markdown | osobno treść zdań, osobno struktura | znaczniki w zdaniach potrafią się rozjechać |
| DOCX, ODT | zamiana na tekst programem `pandoc`, po tłumaczeniu złożenie dokumentu | formatowanie składa się po fakcie |
| HTML | wyodrębnienie tekstów elementów | adresy i atrybuty zostaw bez tłumaczenia |
| lista pozycji (opisy produktów) | jedna pozycja w wierszu | kody i numery pozycji zostają poza tłumaczeniem |
| wiadomość e-mail | usunięcie cytatów i stopek | cytowany fragment tłumacz osobno, jeśli jest potrzebny |

## 16. Odczyt wyników skryptów paczki

| Skrypt | Kod 0 | Kod różny od 0 |
|---|---|---|
| `tlumacz-plik.sh` | wynik zapisany, liczba wierszy zgodna | 1: liczba wierszy różna (wynik jest zapisany); 2: błędne argumenty, brak pliku albo niezainstalowany język |
| `kontrola-liczb.py` | brak rozbieżności | 1: wiersze z napisem SPRAWDŹ, różna liczba wierszy albo błędne argumenty |
| `glosariusz.py` | brak naruszeń | 1: wiersze z napisem BRAK TERMINU, błędny glosariusz albo błędne argumenty |
| `chrf.py` | wypisana liczba od 0 do 100 | 1: różna liczba wierszy lub błędne argumenty |
| `zestaw-testowy.py` | wypisane dziesięć zdań | 1: nieznany język zestawu |

Kod 1 z kontroli liczb nie oznacza błędu tłumaczenia, tylko miejsce do sprawdzenia. Zapis daty słownie (`15 October 2026`)
zmienia ciąg cyfr i zostanie zgłoszony nawet przy poprawnym przekładzie.

## 17. Wzór raportu z tłumaczenia

```text
Tłumaczenie: pl -> en, plik zrodlo.txt, 42 wiersze
Silnik: argos-translate 1.11.0, praca offline
Wynik: wynik.txt, liczba wierszy zgodna (42 -> 42)
Kontrola liczb: 0 rozbieżności
Glosariusz: 0 naruszeń
Przegląd człowieka: wymagany (umowa) albo niewymagany (do zrozumienia treści)
Uwagi: przekład maszynowy, wersja robocza
```

Liczby w przykładzie zastąp wartościami z kontroli. Raport nie zawiera treści poufnego dokumentu.

## 18. Łączenie z innymi programami

- `python-tlumacz`: ten sam silnik w skryptach Pythona, model ładowany raz.
- `translateLocally`: szybkie tłumaczenie EN→PL, najlepszy wynik chrF w tym kierunku.
- `madlad`: tekst do publikacji i inne języki.
- `pandoc`: wyodrębnienie tekstu z DOCX lub Markdown i złożenie dokumentu po tłumaczeniu.
- `languagetool`, `hunspell`: korekta polskiego tekstu po tłumaczeniu EN→PL.
- `translate-toolkit`: pliki lokalizacyjne i słowniki tłumaczeń.

## 19. Licencja programu

Argos Translate i CTranslate2 mają licencję MIT. Modele pl-en i en-pl są wydawane na licencjach otwartych; dokładne
warunki zapisano w metadanych pakietu, które zobaczysz w katalogu modeli. Skill nie nakłada ograniczeń komercyjnych
ponad te warunki.

## 20. Pliki paczki

- `references/dzialanie-cli.md` — sięgnij, gdy wynik zaskakuje (tekst bez zmian, brak wierszy, program czeka) lub trzeba zmienić ustawienia `ARGOS_*`; zawiera tryby wywołania, błędy, drogę tekstu przez silnik i `argospm`.
- `references/jakosc-i-wybor-silnika.md` — sięgnij przy wyborze silnika i przy pomiarze jakości chrF; zawiera wyniki pomiaru trzech silników i procedurę własnego pomiaru.
- `references/tlumaczenie-dokumentow.md` — sięgnij przy tłumaczeniu dokumentów dla klienta; zawiera przebieg pracy, ochronę nazw i liczb, glosariusz i tabelę wymaganego przeglądu.
- `scripts/tlumacz-plik.sh` — przetłumaczenie pliku jednym wywołaniem z kontrolą liczby wierszy.
- `scripts/kontrola-liczb.py` — porównanie ciągów cyfr źródła i tłumaczenia wiersz do wiersza.
- `scripts/glosariusz.py` — kontrola, czy tłumaczenie używa uzgodnionych terminów.
- `scripts/chrf.py` — obliczenie miary chrF2 dla pary plików.
- `scripts/zestaw-testowy.py` — dziesięć zdań biznesowych po polsku i po angielsku do pomiaru jakości.
- `assets/glosariusz-umowa.tsv` — wzór glosariusza (rdzeń polskiego słowa i termin docelowy) do skopiowania i zastąpienia terminami klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `argos-translate` · danaco-id-0374 · plik `SKILL.md`
