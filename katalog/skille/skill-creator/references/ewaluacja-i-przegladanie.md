---
skill: skill-creator
danaco-id: danaco-id-1195
program: skill-creator
plik: references/ewaluacja-i-przegladanie.md
temat: "Testowanie skilla: przebiegi ze skillem i bazowe, asercje, ocena, benchmark, przeglądarka wyników, poprawianie"
---

# Ewaluacja skilla i przeglądanie wyników

## Kiedy czytać ten plik

Czytaj go, gdy skill ma przejść test na przypadkach: trzeba uruchomić przebiegi ze skillem i bez niego,
napisać asercje, ocenić wyniki, zbudować benchmark i pokazać użytkownikowi wyniki w przeglądarce. W pracy
maszynowej Danaco pętlę z podagentami zwykle pomija się (zlecenie określa, co wolno); ten plik opisuje metodę
w całości, żeby można ją było zastosować tam, gdzie jest dozwolona.

## Spis treści

1. Układ katalogów
2. Krok 1: przebiegi ze skillem i bazowe
3. Krok 2: asercje podczas przebiegów
4. Krok 3: pomiar czasu
5. Krok 4: ocena, benchmark, przeglądarka
6. Co widzi użytkownik w przeglądarce
7. Krok 5: uwagi użytkownika
8. Poprawianie skilla
9. Pętla iteracji
10. Porównanie ślepe

## 1. Układ katalogów

Wyniki trafiają do katalogu `<nazwa-skilla>-workspace/` obok katalogu skilla. Wewnątrz wyniki układa się
według iteracji (`iteration-1/`, `iteration-2/` itd.), a w każdej iteracji każdy przypadek testowy ma własny
katalog (`eval-0/`, `eval-1/` itd., najlepiej z nazwą opisową). Katalogów nie zakłada się z góry, tylko w miarę
potrzeby. Ten układ jest ćwiczony w przepisie 4 w `SKILL.md`.

## 2. Krok 1: przebiegi ze skillem i bazowe

Dla każdego przypadku testowego uruchom w tej samej turze dwa podagenty: jeden ze skillem, drugi bez niego.
To ważne: nie uruchamiaj najpierw przebiegów ze skillem, a bazowych dopiero potem. Wszystko startuje naraz,
żeby skończyło się mniej więcej jednocześnie.

Przebieg ze skillem dostaje polecenie w tej postaci:

```
Wykonaj to zadanie:
- Ścieżka skilla: <ścieżka-skilla>
- Zadanie: <zapytanie testowe>
- Pliki wejściowe: <pliki lub "brak">
- Zapisz wyniki w: <workspace>/iteration-<N>/eval-<ID>/with_skill/outputs/
- Wyniki do zapisania: <co interesuje użytkownika, na przykład "plik .docx", "końcowy CSV">
```

Przebieg bazowy to to samo zapytanie, ale rodzaj bazy zależy od sytuacji:

| Sytuacja | Baza | Katalog wyników |
|---|---|---|
| tworzenie nowego skilla | brak skilla: to samo zapytanie bez ścieżki skilla | `without_skill/outputs/` |
| poprawianie istniejącego skilla | stara wersja: przed edycją zrób migawkę skilla (`cp -r <skill> <workspace>/skill-snapshot/`) i skieruj tam przebieg bazowy | `old_skill/outputs/` |

Dla każdego przypadku zapisz `eval_metadata.json` (asercje mogą być na razie puste). Nadaj przypadkowi nazwę
opisową zależną od tego, co sprawdza, a nie samo „eval-0”; tę samą nazwę ma katalog. Jeśli iteracja używa
nowych lub zmienionych zapytań, utwórz te pliki dla każdego nowego katalogu przypadku: nie przenoszą się
automatycznie.

```json
{
  "eval_id": 0,
  "eval_name": "opisowa-nazwa",
  "prompt": "Zapytanie testowe użytkownika",
  "assertions": []
}
```

## 3. Krok 2: asercje podczas przebiegów

Nie czekaj bezczynnie na przebiegi. Przygotuj w tym czasie asercje ilościowe dla każdego przypadku i
wyjaśnij je użytkownikowi. Jeśli asercje już istnieją w `evals/evals.json`, przejrzyj je i wyjaśnij, co
sprawdzają.

Dobre asercje są obiektywnie sprawdzalne i mają nazwy opisowe: w przeglądarce wyników każdy, kto spojrzy,
od razu rozumie, co dana asercja sprawdza. Skille o wyniku subiektywnym (styl pisania, jakość projektu)
lepiej oceniać jakościowo, bez wciskania asercji tam, gdzie potrzebny jest osąd człowieka. Gdy asercje będą
gotowe, zaktualizuj `eval_metadata.json` i `evals/evals.json`, a użytkownikowi wyjaśnij, co zobaczy w
przeglądarce: zarówno wyniki jakościowe, jak i benchmark ilościowy.

## 4. Krok 3: pomiar czasu

Po zakończeniu każdego podagenta dostajesz powiadomienie z polami `total_tokens` i `duration_ms`. Zapisz je
natychmiast w pliku `timing.json` w katalogu przebiegu:

```json
{
  "total_tokens": 84852,
  "duration_ms": 23332,
  "total_duration_seconds": 23.3
}
```

To jedyna okazja do zapisania tych danych: wynikają z powiadomienia i nigdzie indziej nie są utrwalane.
Przetwarzaj każde powiadomienie, gdy przychodzi, zamiast zbierać je zbiorczo.

## 5. Krok 4: ocena, benchmark, przeglądarka

Gdy wszystkie przebiegi się skończą:

1. **Oceń każdy przebieg.** Uruchom podagenta oceniającego, który czyta `agents/grader.md` i sprawdza każdą
   asercję względem wyników (można też ocenić bezpośrednio). Zapisz wynik w `grading.json` w katalogu
   przebiegu. Tablica `expectations` w `grading.json` używa dokładnie pól `text`, `passed` i `evidence`
   (a nie `name`/`met`/`details` ani innych wariantów), bo od nich zależy przeglądarka. Asercje, które da
   się sprawdzić programowo, sprawdzaj skryptem, a nie na oko: skrypty są szybsze, pewniejsze i nadają się do
   ponownego użycia w kolejnych iteracjach.

2. **Zbierz benchmark.** Z katalogu programu `skill-creator` uruchom:

   ```bash
   python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <nazwa>
   ```

   Powstają `benchmark.json` i `benchmark.md` z odsetkiem zaliczonych asercji, czasem i liczbą tokenów dla
   każdej konfiguracji, ze średnią, odchyleniem standardowym i różnicą. Przy ręcznym tworzeniu
   `benchmark.json` dokładny schemat opisuje `references/schemas.md` w katalogu programu. Każdą wersję ze
   skillem umieszczaj przed jej odpowiednikiem bazowym.

3. **Zrób przegląd analityczny.** Przeczytaj dane benchmarku i wyłap wzorce, które średnie ukrywają. Sposób
   opisuje sekcja „Analyzing Benchmark Results” w `agents/analyzer.md`: asercje, które zawsze przechodzą bez
   względu na skill (niedyskryminujące), przypadki o dużej zmienności (być może niestabilne), kompromisy
   czasu i tokenów.

4. **Uruchom przeglądarkę** z wynikami jakościowymi i ilościowymi:

   ```bash
   nohup python <ścieżka-skill-creator>/eval-viewer/generate_review.py \
     <workspace>/iteration-N \
     --skill-name "moj-skill" \
     --benchmark <workspace>/iteration-N/benchmark.json \
     > /dev/null 2>&1 &
   VIEWER_PID=$!
   ```

   Od drugiej iteracji dodaj `--previous-workspace <workspace>/iteration-<N-1>`. W środowisku bez
   przeglądarki (brak `webbrowser.open()` albo brak ekranu) użyj `--static <ścieżka-wyniku>`, żeby zapisać
   samodzielny plik HTML zamiast uruchamiać serwer. Uwagi pobiorą się wtedy jako plik `feedback.json` po
   kliknięciu „Submit All Reviews”; po pobraniu skopiuj go do katalogu roboczego następnej iteracji. Przeglądarkę
   zawsze twórz przez `generate_review.py`, bez pisania własnego HTML.

5. **Powiedz użytkownikowi**, że wyniki są otwarte: zakładka „Outputs” pozwala przeklikać przypadki i
   zostawić uwagi, zakładka „Benchmark” pokazuje porównanie ilościowe, a po skończeniu trzeba wrócić i dać
   znać.

## 6. Co widzi użytkownik w przeglądarce

Zakładka „Outputs” pokazuje jeden przypadek naraz:

- **Prompt** — zadanie, które zostało wykonane;
- **Output** — pliki wytworzone przez skill, wyświetlone w miarę możliwości w treści strony;
- **Previous Output** (od drugiej iteracji) — zwinięta sekcja z wynikiem poprzedniej iteracji;
- **Formal Grades** (jeśli przeprowadzono ocenę) — zwinięta sekcja z zaliczeniem asercji;
- **Feedback** — pole tekstowe z automatycznym zapisem w trakcie pisania;
- **Previous Feedback** (od drugiej iteracji) — uwagi z poprzedniego razu pod polem tekstowym.

Zakładka „Benchmark” pokazuje statystyki: odsetek zaliczeń, czas i zużycie tokenów dla każdej konfiguracji, z
podziałem na przypadki i uwagami analityka. Nawigacja odbywa się przyciskami następny/poprzedni albo
strzałkami. Po skończeniu użytkownik klika „Submit All Reviews”, co zapisuje wszystkie uwagi do `feedback.json`.

## 7. Krok 5: uwagi użytkownika

Gdy użytkownik zgłosi koniec, przeczytaj `feedback.json`:

```json
{
  "reviews": [
    {"run_id": "eval-0-with_skill", "feedback": "na wykresie brakuje podpisów osi", "timestamp": "..."},
    {"run_id": "eval-1-with_skill", "feedback": "", "timestamp": "..."},
    {"run_id": "eval-2-with_skill", "feedback": "doskonałe", "timestamp": "..."}
  ],
  "status": "complete"
}
```

Puste uwagi oznaczają, że użytkownik uznał wynik za dobry. Poprawki koncentruj na przypadkach, w których
użytkownik zgłosił konkretne zastrzeżenia. Na koniec zatrzymaj serwer przeglądarki poleceniem
`kill $VIEWER_PID 2>/dev/null`.

## 8. Poprawianie skilla

To serce pętli. Cztery zasady:

1. **Uogólniaj z uwag.** Skille mają działać tysiące razy na wielu różnych zapytaniach. Użytkownik i autor
   rozwijają skill na kilku przykładach, bo to przyspiesza pracę. Gdyby skill działał tylko na nich, byłby
   bezużyteczny. Zamiast drobnych poprawek dopasowanych do przykładu albo opresyjnych nakazów, przy upartym
   problemie spróbuj innych metafor lub zaleć inny wzorzec pracy.
2. **Utrzymuj treść szczupłą.** Usuń to, co nie pracuje na wynik. Czytaj zapisy przebiegów, nie tylko wyniki
   końcowe: jeśli skill każe modelowi tracić czas na działania nieproduktywne, usuń odpowiedzialne za to
   fragmenty i sprawdź efekt.
3. **Wyjaśniaj dlaczego.** Dzisiejsze modele są mądre, mają dobrą teorię umysłu i potrafią wyjść poza
   mechaniczne polecenia. Jeśli piszesz WIELKIMI LITERAMI „ZAWSZE” albo „NIGDY” albo używasz bardzo sztywnych
   struktur, to sygnał ostrzegawczy: przeformułuj tak, by model rozumiał przyczynę.
4. **Szukaj powtarzanej pracy.** Jeśli w kilku przypadkach podagenci niezależnie pisali podobne skrypty
   pomocnicze (na przykład `create_docx.py`), skill powinien dołączyć taki skrypt: napisz go raz, umieść w
   `scripts/` i każ skillowi go używać. Oszczędza to każdemu kolejnemu uruchomieniu wymyślania koła od nowa.

## 9. Pętla iteracji

Po poprawkach:

1. zastosuj ulepszenia w skillu;
2. uruchom wszystkie przypadki w nowym katalogu `iteration-<N+1>/` razem z przebiegami bazowymi (dla nowego
   skilla baza zawsze zostaje `without_skill`; dla poprawianego skilla wybierz rozsądnie: wersję wyjściową
   albo poprzednią iterację);
3. uruchom przeglądarkę z `--previous-workspace` wskazującym poprzednią iterację;
4. poczekaj, aż użytkownik skończy przegląd;
5. przeczytaj nowe uwagi, popraw i powtórz.

Kończ, gdy użytkownik jest zadowolony, wszystkie uwagi są puste albo nie ma już znaczącego postępu.

## 10. Porównanie ślepe

Gdy potrzebne jest rygorystyczne porównanie dwóch wersji skilla (na przykład użytkownik pyta, czy nowa wersja
jest naprawdę lepsza), istnieje system porównania ślepego: niezależny podagent dostaje dwa wyniki bez
informacji, który jest którym, i ocenia jakość. Potem analizuje się, dlaczego wygrał zwycięzca. Szczegóły w
`agents/comparator.md` i `agents/analyzer.md`. To rozwiązanie opcjonalne i wymaga podagentów; zwykle
wystarcza pętla z oceną człowieka.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `skill-creator` · danaco-id-1195 · plik `references/ewaluacja-i-przegladanie.md`
