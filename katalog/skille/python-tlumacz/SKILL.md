---
name: python-tlumacz
description: "python-tlumacz uruchamia Pythona 3.13 z Argos Translate 1.11 (CTranslate2, procesor): tłumaczenie maszynowe polski↔angielski offline w skryptach, modele z dysku, bez wysyłania tekstu poza serwer. Użycie: python-tlumacz skrypt.py albo python-tlumacz -c z importem argostranslate.translate. Zainstalowane są tylko pary pl→en i en→pl. Sięgaj po ten skill przy zleceniach: tłumaczenie w skrypcie Pythona, masowe tłumaczenie opisów produktów, tłumaczenie wiersz po wierszu z kontrolą liczb i terminów, alternatywne hipotezy tłumaczenia, pomiar jakości chrF, wybór silnika. Tekst prawny i publikowany wymaga korekty człowieka; do pojedynczych tłumaczeń z wiersza poleceń służy argos-translate, do EN→PL translateLocally, do jakości publikacyjnej PL→EN madlad."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program Argos Translate i CTranslate2: MIT; modele pl-en i en-pl: licencje otwarte, sprawdź metadane pakietu"
compatibility: "danaco-nexus: uruchamianie po nazwie python-tlumacz; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0443
  program: python-tlumacz
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.13.15 (Argos Translate 1.11)"
---

# python-tlumacz — tłumaczenie offline w skryptach Pythona

## 1. Do czego służy i kiedy go użyć

`python-tlumacz` to interpreter Pythona 3.13 ze środowiskiem, w którym jest Argos Translate (silnik CTranslate2, obliczenia
na procesorze). Pozwala tłumaczyć tekst między polskim a angielskim wewnątrz własnego skryptu: modele leżą na dysku
serwera, a tekst nie opuszcza maszyny. Opakowanie `/danaco-nexus/danaco-programs/bin/python-tlumacz` ustawia modele, procesor i podział
na zdania, więc `import argostranslate.translate` działa bez konfiguracji.

Użyj `python-tlumacz`, gdy zlecenie brzmi:

- przetłumacz w skrypcie opisy produktów, treści strony lub plik z wieloma zdaniami;
- przetłumacz poufne dane bez wysyłania ich do usług zewnętrznych;
- potrzebne są alternatywne hipotezy tłumaczenia jednego zdania;
- sprawdź, czy tłumaczenie nie zgubiło liczb, kwot, terminów i nazw;
- zmierz jakość tłumaczenia miarą chrF lub wybierz silnik dla projektu.

Wynik jest wersją roboczą. Teksty prawne, regulaminy i materiały publikowane zawsze przegląda człowiek.

## 2. Kiedy inny program

| Potrzeba | Program |
|---|---|
| pojedyncze tłumaczenie z wiersza poleceń | `argos-translate` |
| szybkie tłumaczenie dużych plików EN→PL | `translateLocally` |
| tekst do publikacji z PL→EN, inne języki niż pl i en | `madlad` |
| pliki lokalizacyjne i słowniki tłumaczeń | `translate-toolkit` |
| konwersja DOCX lub Markdown do tekstu i z powrotem | `pandoc` |
| korekta polskiego tekstu po tłumaczeniu EN→PL | `languagetool`, `hunspell` |

Pełne porównanie silników z liczbami: `references/jakosc-i-wybor-silnika.md`.

## 3. Instalacja, ścieżki i wersje

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/python-tlumacz` |
| Python | 3.13.15 |
| Argos Translate | 1.11 (CTranslate2, torch w wersji na procesor) |
| modele | `/danaco-nexus/danaco-programs/modele/dokumenty/argos-translate` |
| pary języków | `pl`→`en` i `en`→`pl` |
| opakowanie ustawia | `ARGOS_PACKAGES_DIR`, `ARGOS_DEVICE_TYPE=cpu`, `ARGOS_CHUNK_TYPE=MINISBD` |
| test działania | `python-tlumacz -c 'import argostranslate.translate'` |

Opakowanie nie zmienia wartości, które ustawisz w otoczeniu: zmienne `ARGOS_*` z wywołania mają pierwszeństwo.

## 4. Najważniejsze wywołania

```python
import argostranslate.translate as translate

translate.translate("Faktura została wysłana wczoraj.", "pl", "en")
tlumaczenie = translate.get_translation_from_codes("pl", "en")
tlumaczenie.translate("Faktura zostanie wysłana jutro rano.")
tlumaczenie.hypotheses("Faktura została wysłana wczoraj.", 3)
```

| Wywołanie | Wynik |
|---|---|
| `translate(q, od, do)` | przetłumaczony tekst |
| `get_translation_from_codes(od, do)` | obiekt tłumaczenia do wielokrotnego użycia |
| `obiekt.translate(tekst)` | najlepsze tłumaczenie (`str`) |
| `obiekt.hypotheses(tekst, n)` | lista `Hypothesis` z polami `value` i `score` |
| `get_language_from_code(kod)` | `Language` albo `None` |
| `get_installed_languages()` | lista zainstalowanych języków |

Pełny opis funkcji, klas i ustawień: `references/api-argostranslate.md`.

## 5. Procedura: tłumaczenie wsadowe od początku do końca

1. Ustal kierunek (`pl`→`en` lub `en`→`pl`) i typ tekstu (do zrozumienia, roboczy, prawny, publikowany).
2. Przygotuj plik UTF-8: jedno zdanie lub akapit w wierszu, bez pustych wierszy na początku.
3. Wypisz nazwy własne, numery i terminy, które muszą przetrwać tłumaczenie.
4. Przetłumacz plik skryptem `scripts/tlumacz-wsadowo.py` (jeden proces, model ładowany raz).
5. Uruchom kontrolę liczb (`scripts/kontrola-liczb.py`) i glosariusza (`scripts/glosariusz.py`).
6. Dla tekstów prawnych i publikowanych przekaż wynik człowiekowi do przeglądu i oznacz go jako wersję roboczą.
7. W raporcie podaj kierunek, liczbę wierszy, wyniki kontroli i uwagę, że przekład jest maszynowy.

## 6. Przepisy

Przepisy uruchamiane są zapisane na modelu z 1 października 2026. Wyniki tłumaczeń pochodzą z weryfikacji w rejestrze
programu i z prób na serwerze.

**Przepis 1. Środowisko się importuje**

```bash przepis
python-tlumacz -c 'import argostranslate.translate' && echo gotowe
# oczekiwane: gotowe
```

**Przepis 2. Funkcja translate: polski na angielski**

```bash przepis
python-tlumacz -c "import argostranslate.translate as t; print(t.translate('Faktura została wysłana wczoraj.', 'pl', 'en'))"
# oczekiwane: The invoice was sent yesterday.
```

**Przepis 3. Obiekt tłumaczenia użyty wielokrotnie**

```bash przepis
python-tlumacz -c "
import argostranslate.translate as t
tlumaczenie = t.get_translation_from_codes('pl', 'en')
for zdanie in ['Faktura została wysłana wczoraj.', 'Faktura zostanie wysłana jutro rano.']:
    print(tlumaczenie.translate(zdanie))
"
# oczekiwane: The invoice was sent yesterday.
# oczekiwane: The invoice will be sent tomorrow morning.
```

**Przepis 4. Zainstalowane są tylko polski i angielski**

```bash przepis
python-tlumacz -c "import argostranslate.translate as t; print(sorted(j.code for j in t.get_installed_languages()))"
# oczekiwane: ['en', 'pl']
```

**Przepis 5. Ten sam język daje tekst bez zmian**

```bash przepis
python-tlumacz -c "import argostranslate.translate as t; print(t.translate('Dzień dobry.', 'pl', 'pl'))"
# oczekiwane: Dzień dobry.
```

**Przepis 6. Hipotezy tłumaczenia**

```bash przepis
python-tlumacz -c "
import argostranslate.translate as t
hipotezy = t.get_translation_from_codes('pl', 'en').hypotheses('Faktura została wysłana wczoraj.', 2)
print(len(hipotezy), hasattr(hipotezy[0], 'score'))
"
# oczekiwane: 2 True
```

**Przepis 7. Nieznany język: kontrola przed użyciem**

```bash przepis
python-tlumacz -c "
import argostranslate.translate as t
print(t.get_language_from_code('de') is None)
try:
    t.get_translation_from_codes('pl', 'de')
except AttributeError:
    print('wyjatek-bez-kontroli')
"
# oczekiwane: True
# oczekiwane: wyjatek-bez-kontroli
```

Funkcja `get_translation_from_codes` nie sprawdza kodów, więc dla nieznanego języka kończy się wyjątkiem `AttributeError`.
Sprawdź język przez `get_language_from_code`, jak robi to `scripts/tlumacz-wsadowo.py`.

**Przepis 8. Ustawienia silnika na serwerze**

```bash przepis
python-tlumacz -c "import argostranslate.settings as s; print(s.device, s.chunk_type.name, s.beam_size, s.batch_size)"
# oczekiwane: cpu MINISBD 4 32
```

**Przepis 9. Zmienna środowiska zmienia ustawienie**

```bash przepis
ARGOS_BEAM_SIZE=1 python-tlumacz -c "import argostranslate.settings as s; print('beam=%d' % s.beam_size)"
# oczekiwane: beam=1
```

**Przepis 10. Podział tekstu na akapity**

```bash przepis
python-tlumacz -c "import argostranslate.translate as t; print(t.ITranslation.split_into_paragraphs('a\nb\n'))"
# oczekiwane: ['a', 'b', '']
```

Końcowy znak nowej linii daje pusty akapit, dlatego skrypty paczki przycinają go przed porównaniem liczby wierszy.

**Przepis 11. Układ wierszy jest zachowany**

```bash przepis
python-tlumacz -c "
import argostranslate.translate as t
wynik = t.translate('Faktura została wysłana wczoraj.\nFaktura zostanie wysłana jutro rano.', 'pl', 'en')
print('wiersze', len(wynik.split(chr(10))))
"
# oczekiwane: wiersze 2
```

**Przepis 12. Plik wielowierszowy skryptem wsadowym**

```bash przepis
printf '%s\n' 'Faktura została wysłana wczoraj.' 'Faktura zostanie wysłana jutro rano.' > wej.txt
python-tlumacz $SKILL_DIR/scripts/tlumacz-wsadowo.py wej.txt --od pl --do en 2>&1
# opcja-spoza-pomocy: --od — scripts/tlumacz-wsadowo.py (argparse, kod języka źródłowego)
# opcja-spoza-pomocy: --do — scripts/tlumacz-wsadowo.py (argparse, kod języka docelowego)
# oczekiwane: The invoice was sent yesterday.
# oczekiwane: The invoice will be sent tomorrow morning.
# oczekiwane: wiersze: 2, unikalne: 2
```

**Przepis 13. Puste wiersze przechodzą bez tłumaczenia, powtórzenia tłumaczone raz**

```bash przepis
printf '%s\n' 'Faktura została wysłana wczoraj.' '' 'Faktura została wysłana wczoraj.' > wej.txt
python-tlumacz $SKILL_DIR/scripts/tlumacz-wsadowo.py wej.txt --od pl --do en -o wyj.txt 2>&1
echo wyjscie=$(grep -c '' wyj.txt)
# opcja-spoza-pomocy: --od — scripts/tlumacz-wsadowo.py (argparse, kod języka źródłowego)
# opcja-spoza-pomocy: --do — scripts/tlumacz-wsadowo.py (argparse, kod języka docelowego)
# oczekiwane: wiersze: 3, unikalne: 1
# oczekiwane: wyjscie=3
```

**Przepis 14. Tekst ze standardowego wejścia**

```bash przepis
printf '%s\n' 'Faktura została wysłana wczoraj.' | python-tlumacz $SKILL_DIR/scripts/tlumacz-wsadowo.py - --od pl --do en
# opcja-spoza-pomocy: --od — scripts/tlumacz-wsadowo.py (argparse, kod języka źródłowego)
# opcja-spoza-pomocy: --do — scripts/tlumacz-wsadowo.py (argparse, kod języka docelowego)
# oczekiwane: The invoice was sent yesterday.
```

**Przepis 15. Niezainstalowany język w skrypcie wsadowym**

```bash przepis
printf '%s\n' 'Dzień dobry.' > wej.txt
python-tlumacz $SKILL_DIR/scripts/tlumacz-wsadowo.py wej.txt --od pl --do de 2>&1; echo kod=$?
# opcja-spoza-pomocy: --od — scripts/tlumacz-wsadowo.py (argparse, kod języka źródłowego)
# opcja-spoza-pomocy: --do — scripts/tlumacz-wsadowo.py (argparse, kod języka docelowego)
# oczekiwane: język 'de' nie jest zainstalowany
# oczekiwane: kod=1
```

**Przepis 16. Zestaw testowy ma dziesięć zdań w każdym języku**

```bash przepis
python-tlumacz $SKILL_DIR/scripts/zestaw-testowy.py pl | grep -c ''
python-tlumacz $SKILL_DIR/scripts/zestaw-testowy.py en | grep -c ''
# oczekiwane: 10
```

**Przepis 17. Identyczne pliki dają chrF równe 100**

```bash przepis
python-tlumacz $SKILL_DIR/scripts/zestaw-testowy.py en > en.txt
python-tlumacz $SKILL_DIR/scripts/chrf.py en.txt en.txt
# oczekiwane: 100.0
```

**Przepis 18. Pomiar chrF w obu kierunkach na zestawie testowym**

```bash przepis
# limit: 300
python-tlumacz $SKILL_DIR/scripts/zestaw-testowy.py pl > pl.txt
python-tlumacz $SKILL_DIR/scripts/zestaw-testowy.py en > en.txt
python-tlumacz $SKILL_DIR/scripts/tlumacz-wsadowo.py pl.txt --od pl --do en -o wynik-en.txt
python-tlumacz $SKILL_DIR/scripts/tlumacz-wsadowo.py en.txt --od en --do pl -o wynik-pl.txt
python-tlumacz $SKILL_DIR/scripts/chrf.py wynik-en.txt en.txt
python-tlumacz $SKILL_DIR/scripts/chrf.py wynik-pl.txt pl.txt
# opcja-spoza-pomocy: --od — scripts/tlumacz-wsadowo.py (argparse, kod języka źródłowego)
# opcja-spoza-pomocy: --do — scripts/tlumacz-wsadowo.py (argparse, kod języka docelowego)
# oczekiwane: 77.0
# oczekiwane: 76.2
```

Wynik z 1 października 2026: PL→EN 77,0 i EN→PL 76,2. Inna liczba po aktualizacji modeli oznacza zmianę jakości,
a nie błąd skryptu.

**Przepis 19. Kontrola liczb nie zgłasza zmiany zapisu kwoty**

```bash przepis
printf '%s\n' 'Faktura FV/12/10/2026 na kwotę 1 234,56 zł płatna do 15.10.2026.' > zrodlo.txt
printf '%s\n' 'Invoice FV/12/10/2026 for PLN 1,234.56 payable by 15.10.2026.' > tlumaczenie.txt
python-tlumacz $SKILL_DIR/scripts/kontrola-liczb.py zrodlo.txt tlumaczenie.txt
# oczekiwane: wiersze: 1, rozbieżne: 0
```

**Przepis 20. Kontrola liczb wychwytuje zmieniony termin**

```bash przepis
printf '%s\n' 'Zamawiający może odstąpić od umowy w terminie 14 dni.' > zrodlo.txt
printf '%s\n' 'The ordering party may withdraw from the agreement within 7 days.' > tlumaczenie.txt
python-tlumacz $SKILL_DIR/scripts/kontrola-liczb.py zrodlo.txt tlumaczenie.txt; echo kod=$?
# oczekiwane: SPRAWDŹ wiersz 1
# oczekiwane: kod=1
```

**Przepis 21. Glosariusz wychwytuje zmieniony termin**

```bash przepis
printf '%s\n' 'Zamawiający może odstąpić od umowy.' > zrodlo.txt
printf '%s\n' 'The Contracting Authority may withdraw from the agreement.' > tlumaczenie.txt
python-tlumacz $SKILL_DIR/scripts/glosariusz.py $SKILL_DIR/assets/glosariusz-umowa.tsv zrodlo.txt tlumaczenie.txt; echo kod=$?
# oczekiwane: BRAK TERMINU wiersz 1: "Ordering Party"
# oczekiwane: naruszenia: 1
# oczekiwane: kod=1
```

**Przepis 22. Glosariusz akceptuje zgodne tłumaczenie**

```bash przepis
printf '%s\n' 'Zamawiający zapłaci fakturę.' > zrodlo.txt
printf '%s\n' 'The Ordering Party will pay the invoice.' > tlumaczenie.txt
python-tlumacz $SKILL_DIR/scripts/glosariusz.py $SKILL_DIR/assets/glosariusz-umowa.tsv zrodlo.txt tlumaczenie.txt
# oczekiwane: naruszenia: 0
```

**Przepis 23. Obliczenia na karcie graficznej**

```bash przepis-bez-uruchomienia
# powód: wymaga karty GPU z CUDA, a serwer liczy na procesorze (ARGOS_DEVICE_TYPE=cpu, torch w wersji na procesor)
ARGOS_DEVICE_TYPE=cuda python-tlumacz skrypt.py
```

## 7. Wzorce własnych skryptów

Poniższe bloki są ilustracjami, nie przepisami paczki.

Tłumaczenie listy zdań jednym obiektem, z pominięciem pustych wierszy i kontrolą języka:

```python
import argostranslate.translate as translate

zrodlowy = translate.get_language_from_code("pl")
docelowy = translate.get_language_from_code("en")
if zrodlowy is None or docelowy is None:
    raise SystemExit("język nie jest zainstalowany")
tlumaczenie = zrodlowy.get_translation(docelowy)
wyniki = [tlumaczenie.translate(zdanie) if zdanie.strip() else "" for zdanie in zdania]
```

Wybór wariantu zdania krytycznego z trzech hipotez, bez terminu niepożądanego:

```python
hipotezy = tlumaczenie.hypotheses("Zamawiający może odstąpić od umowy.", 3)
dopuszczone = [h.value for h in hipotezy if "Contracting Authority" not in h.value]
wybrane = dopuszczone[0] if dopuszczone else hipotezy[0].value
```

Hipotezy są uporządkowane od najlepszej, więc wybór pierwszej dopuszczonej zachowuje ocenę silnika. Gdy żadna nie przechodzi
filtra, zostaje pierwsza, a wiersz trafia do przeglądu człowieka.

Zapis wyników porcjami przy dużym pliku, żeby przerwanie nie traciło całej pracy:

```python
with open("wyniki.txt", "a", encoding="utf-8") as plik:
    for numer, zdanie in enumerate(zdania, start=1):
        plik.write(tlumaczenie.translate(zdanie) + "\n")
        if numer % 500 == 0:
            plik.flush()
```

## 8. Ustawienia silnika

Zmienne `ARGOS_*` (wiązka, rozmiar partii, wątki, typ podziału na zdania) i atrybuty modułu `settings` opisuje
`references/api-argostranslate.md`. Ustawiaj je przed importem modułu, bo ustawienia są czytane przy imporcie.
Na serwerze nie zmieniaj `ARGOS_MODEL_PROVIDER`: wartości inne niż domyślna wysyłają tekst do usług zewnętrznych.

## 9. Typowe błędy: objaw, przyczyna, naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `AttributeError` przy `get_translation_from_codes` | kod języka niezainstalowany | sprawdź `get_language_from_code(kod)` na `None` |
| tłumaczenie wielu zdań trwa sekundy na zdanie | polecenie `argos-translate` w pętli skryptu | jeden obiekt tłumaczenia w jednym procesie |
| pierwsze tłumaczenie trwa około 2 s | ładowanie modelu | norma; kolejne są szybkie |
| wiersze przesunięte względem źródła | puste wiersze na początku pliku | usuń je ze źródła |
| „Contracting Authority” zamiast „Ordering Party” | brak glosariusza | `scripts/glosariusz.py` i poprawka |
| kwota `PLN 1 234,56` w tekście angielskim | brak lokalizacji liczb | popraw zapis na `PLN 1,234.56` |
| znaczniki Markdown lub HTML rozjechane | silnik traktuje je jak tekst | tłumacz czysty tekst |
| `Permission denied` w `~/.local` | import `settings` tworzy katalogi | ustaw `XDG_DATA_HOME`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME` na katalog w `$TMPDIR` |
| zmieniony podmiot zdania | zdanie z nazwą własną lub rolą stron | przegląd człowieka |

## 10. Scenariusze zleceń

| Zlecenie | Działanie |
|---|---|
| „przetłumacz opisy produktów w skrypcie” | plik z opisami w wierszach, `scripts/tlumacz-wsadowo.py`, kontrola liczb |
| „przetłumacz poufny plik” | `scripts/tlumacz-wsadowo.py`, tekst nie opuszcza serwera |
| „przetłumacz umowę” | wersja robocza, glosariusz, przegląd człowieka obowiązkowy |
| „daj kilka wariantów tłumaczenia zdania” | `hypotheses(tekst, n)` |
| „który silnik będzie lepszy” | `references/jakosc-i-wybor-silnika.md`, pomiar na zestawie klienta |
| „sprawdź jakość tłumaczenia” | `scripts/chrf.py` z tłumaczeniem wzorcowym oraz `kontrola-liczb.py` |
| „przetłumacz jedno zdanie z wiersza poleceń” | `argos-translate` |
| „przetłumacz na niemiecki” | `madlad` |

## 11. Czego nie robić

- Nie wywołuj polecenia `argos-translate` w pętli skryptu: każde wywołanie ładuje model od nowa.
- Nie traktuj wyniku jako gotowego tekstu prawnego ani marketingowego bez przeglądu człowieka.
- Nie zmieniaj dostawcy modeli (`ARGOS_MODEL_PROVIDER`) ani nie instaluj pakietów bez decyzji właściciela serwera.
- Nie ufaj chrF jako dowodowi poprawności sensu: „7 days” zamiast „14 dni” obniża go niewiele.
- Nie pomijaj kontroli liczb i nazw własnych, nawet gdy tłumaczenie brzmi płynnie.
- Nie zapisuj wyników ani pamięci podręcznych w katalogu domowym; używaj katalogu projektu lub `$TMPDIR`.
- Nie wklejaj poufnego tekstu do raportów w całości; wystarczy liczba wierszy i wyniki kontroli.

## 12. Weryfikacja wyniku

1. Skrypt zakończył się kodem 0, a liczba wierszy wyniku równa się liczbie wierszy źródła.
2. Wynik różni się od źródła (inaczej użyto tłumaczenia tożsamościowego lub złych kodów języków).
3. `kontrola-liczb.py` zwraca 0 rozbieżności albo każda rozbieżność jest wyjaśniona.
4. `glosariusz.py` zwraca 0 naruszeń, gdy klient ma glosariusz.
5. Nazwy własne, numery dokumentów i rachunki występują w wyniku bez zmian.
6. Tekst prawny i publikowany ma oznaczenie wersji roboczej i przekazanie do przeglądu.
7. Raport zawiera kierunek, liczbę wierszy, wyniki kontroli i uwagę o maszynowym charakterze przekładu.

## 13. Pytania, które padają najczęściej

**Czy tekst wychodzi z serwera?**
Nie. Tłumaczenie liczy się lokalnie na procesorze z modeli zapisanych na dysku.

**Czy można dodać niemiecki lub inny język?**
Nie bez decyzji właściciela serwera, który zatwierdza instalację pakietów. Do innych języków służy `madlad`.

**Dlaczego pierwsze tłumaczenie trwa dłużej?**
Pierwsze tłumaczenie w procesie ładuje model (około 2 s). Dlatego tłumacz wiele tekstów w jednym procesie, nie w pętli powłoki.

**Czym się różni od `argos-translate`?**
To ten sam silnik. `argos-translate` to polecenie do jednego tłumaczenia, a `python-tlumacz` daje API w skrypcie:
model ładowany raz, hipotezy, własna logika wokół tłumaczenia.

**Czy mogę użyć wyniku bez przeglądu?**
Tylko do zrozumienia treści. Umowy, regulaminy, reklamacje i materiały publikowane wymagają przeglądu człowieka.

**Jak sprawdzić, że nic nie zginęło?**
Porównaj liczbę wierszy, uruchom `kontrola-liczb.py` i `glosariusz.py`, a nazwy własne sprawdź według
`references/tlumaczenie-wsadowe-i-dokumenty.md`.

## 14. Odczyt wyników skryptów paczki

| Skrypt | Kod 0 | Kod różny od 0 |
|---|---|---|
| `tlumacz-wsadowo.py` | wynik zapisany, na standardowym wyjściu błędów liczba wierszy, unikalnych zdań i czas | 1: niezainstalowany język lub brak tłumaczenia; 2: błędne argumenty |
| `kontrola-liczb.py` | brak rozbieżności | 1: wiersze z napisem SPRAWDŹ, różna liczba wierszy albo błędne argumenty |
| `glosariusz.py` | brak naruszeń | 1: wiersze z napisem BRAK TERMINU, błędny glosariusz albo błędne argumenty |
| `chrf.py` | wypisana liczba od 0 do 100 | 1: różna liczba wierszy lub błędne argumenty |
| `zestaw-testowy.py` | wypisane dziesięć zdań | 1: nieznany język zestawu |

Kod 1 z kontroli liczb nie oznacza błędu tłumaczenia, tylko miejsce do sprawdzenia. Zapis daty słownie (`15 October 2026`)
zmienia ciąg cyfr i zostanie zgłoszony nawet przy poprawnym przekładzie.

## 15. Wzór raportu z tłumaczenia

```text
Tłumaczenie: pl -> en, plik zrodlo.txt, 42 wiersze
Silnik: python-tlumacz (Argos Translate 1.11), praca offline
Wynik: wynik.txt, liczba wierszy zgodna (42 -> 42)
Kontrola liczb: 0 rozbieżności
Glosariusz: 0 naruszeń
Przegląd człowieka: wymagany (umowa) albo niewymagany (do zrozumienia treści)
Uwagi: przekład maszynowy, wersja robocza
```

Liczby w przykładzie zastąp wartościami z kontroli. Raport nie zawiera treści poufnego dokumentu.

## 16. Łączenie z innymi programami

- `argos-translate`: ten sam silnik jako polecenie do pojedynczych tłumaczeń.
- `translateLocally`: szybkie tłumaczenie EN→PL, najlepszy wynik chrF w tym kierunku.
- `madlad`: tekst do publikacji i inne języki.
- `pandoc`: wyodrębnienie tekstu z DOCX lub Markdown i złożenie dokumentu po tłumaczeniu.
- `languagetool`, `hunspell`: korekta polskiego tekstu po tłumaczeniu EN→PL.
- `translate-toolkit`: pliki lokalizacyjne i słowniki tłumaczeń.

## 17. Licencja programu

Argos Translate i CTranslate2 mają licencję MIT. Modele pl-en i en-pl są wydawane na licencjach otwartych; dokładne
warunki zapisano w metadanych pakietu w katalogu modeli. Skill nie nakłada ograniczeń komercyjnych ponad te warunki.

## 18. Pliki paczki

- `references/api-argostranslate.md` — sięgnij przy własnym skrypcie, gdy potrzebujesz hipotez, obiektu tłumaczenia, sprawdzenia języków, ustawień `ARGOS_*` lub obsługi błędów; opisuje funkcje, klasy i drogę tekstu przez silnik.
- `references/jakosc-i-wybor-silnika.md` — sięgnij przy wyborze silnika i pomiarze jakości chrF; zawiera wyniki pomiaru trzech silników i procedurę własnego pomiaru przez API.
- `references/tlumaczenie-wsadowe-i-dokumenty.md` — sięgnij przy tłumaczeniu wielu tekstów lub dokumentów dla klienta; zawiera budowę wejścia, ochronę nazw i liczb, glosariusz i tabelę wymaganego przeglądu.
- `scripts/tlumacz-wsadowo.py` — tłumaczenie pliku wiersz po wierszu w jednym procesie, z kontrolą języków i zapamiętywaniem powtórzeń.
- `scripts/kontrola-liczb.py` — porównanie ciągów cyfr źródła i tłumaczenia wiersz do wiersza.
- `scripts/glosariusz.py` — kontrola, czy tłumaczenie używa uzgodnionych terminów.
- `scripts/chrf.py` — obliczenie miary chrF2 dla pary plików.
- `scripts/zestaw-testowy.py` — dziesięć zdań biznesowych po polsku i po angielsku do pomiaru jakości.
- `assets/glosariusz-umowa.tsv` — wzór glosariusza (rdzeń polskiego słowa i termin docelowy) do skopiowania i zastąpienia terminami klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-tlumacz` · danaco-id-0443 · plik `SKILL.md`
