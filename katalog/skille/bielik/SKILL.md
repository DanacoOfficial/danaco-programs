---
name: bielik
description: "Bielik 11B v3.0 Instruct — polski model językowy (GGUF Q4_K_M, llama.cpp na CPU) do lokalnego copywritingu po polsku bez chmury i bez klucza API: hasła, nagłówki, krótkie opisy, warianty tekstu, korekta, ekstrakcja danych ze schematem JSON; około 6 tokenów na sekundę. Sięgaj po ten skill, gdy potrzebny jest szkic tekstu po polsku offline, gdy treść nie może opuścić serwera albo gdy model w chmurze jest niedostępny, oraz gdy trzeba ustawić prompt systemowy, temperaturę, limit tokenów lub wykryć ucięcie odpowiedzi. Nie używaj go do długich tekstów wieloakapitowych (za wolno na CPU), do ustalania faktów ani zamiast finalnej redakcji człowieka."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Model Bielik 11B v3.0 Instruct: Apache-2.0; llama.cpp: MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0031
  program: bielik
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "11B v3.0 Q4_K_M"
---

# bielik — lokalny polski model językowy na CPU

## 1. Do czego służy i kiedy po niego sięgnąć

`bielik` to wrapper na polski model językowy Bielik (SpeakLeash, Politechnika Wrocławska) w wariancie 11B
v3.0 Instruct, skwantyzowany do formatu GGUF Q4_K_M i uruchamiany przez `llama.cpp` w całości lokalnie na
CPU. Nie wymaga sieci ani klucza API, a dane zapytania nie opuszczają serwera. Wrapper `bielik` ukrywa
złożoność `llama-completion` za jednym argumentem: treścią zapytania. Sam buduje prompt w formacie ChatML,
więc wywołujący nie musi znać formatu promptu tego modelu.

Sięgnij po `bielik`, gdy:

- potrzebny jest szkic tekstu reklamowego po polsku bez chmury: hasła, nagłówki, krótkie opisy;
- treść zapytania, na przykład dane klienta w briefie, nie może trafić do zewnętrznego API;
- model w chmurze jest niedostępny;
- trzeba wykonać redakcję, korektę, streszczenie lub ekstrakcję danych na krótkim tekście.

Nie używaj `bielik`, gdy:

- tekst ma wiele akapitów: przy około 6 tokenach na sekundę 1000 słów to kilkanaście minut;
- trzeba ustalić fakty (dane firm, ceny, daty, prawo): model zmyśla je pewnym tonem;
- zadanie jest niejęzykowe (kod, liczby);
- treść może trafić do chmury i liczy się jakość lub czas — wtedy model w chmurze.

Powiązane programy: `bielik-minitron` (model 7B), `pllum`, `llama-server`. Zależność: `llama-cli`.

## 2. Instalacja i ścieżki

- Polecenie: `/danaco/programy/bin/bielik`.
- Model: `/danaco/programy/modele/tekst/bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf`
  (około 7 GB).
- Silnik: `/danaco/programy/kod/llama-cpp/program/src/build/bin/llama-completion`.
- Praca w piaskownicy agenta: katalog roboczy do zapisu, `/danaco/programy` tylko do odczytu, sieć nie
  jest używana. Domyślny limit uruchomienia wynosi 600 s.
- Programy Danaco działają na danaco-nexus. Z innych serwerów używaj narzędzia `uruchom` serwera MCP
  `danaco-programy`.

## 3. Wywołanie i zmienne

```bash
bielik "TREŚĆ ZAPYTANIA" [dodatkowe opcje llama-completion]
```

Jedyny argument pozycyjny to treść zapytania w cudzysłowie. Dodatkowe opcje silnika (`--temp`, `--top-p`,
`--repeat-penalty`, `-n`, `--json-schema`) dopisuj po treści zapytania: wrapper przekazuje je wprost.
Zmienne środowiskowe ustawiasz przez `env ZMIENNA=wartość bielik …` albo `export`.

| Zmienna | Znaczenie | Domyślnie |
|---|---|---|
| `BIELIK_SYSTEM` | prompt systemowy (rola i ton modelu) | neutralny asystent po polsku |
| `BIELIK_WATKI` | liczba wątków CPU | 16 |
| `BIELIK_TOKENY` | maksymalna długość odpowiedzi w tokenach | 400 |
| `BIELIK_LOG` | `1` wypisuje pełny dziennik `llama.cpp` na stderr | wyłączony |

Pomoc `bielik --help` (także `-h` lub wywołanie bez argumentu) wypisuje ściągawkę natychmiast, bez
ładowania modelu, z kodem wyjścia 0.

## 4. Najważniejsze zasady pracy

1. **Uruchamiaj pojedynczo i z niskim priorytetem.** Proces zajmuje około 7 GB pamięci i znaczną część
   wątków. Wzorzec: `flock /danaco/cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 300 bielik …`.
2. **Pierwsze wywołanie jest wolne, kolejne szybkie.** Zimny cache pliku modelu: do 136 s; ciepły: około 1,6 s
   ładowania. Kilka wywołań rób jedno po drugim. Szczegóły: `references/wydajnosc-i-czasy.md`.
3. **Limit tokenów ucina tekst bez ostrzeżenia.** Sprawdzaj znacznik `[end of text]` na końcu wyniku;
   jego brak oznacza odpowiedź ucięta. Skrypt: `scripts/sprawdz-odpowiedz.sh`.
4. **Fakty podawaj w kontekście.** Bez kontekstu model zmyśla adresy, lata i liczby. Z promptem „odpowiadasz
   wyłącznie na podstawie kontekstu” odmawia poprawnie. Szczegóły: `references/jakosc-wyniku.md`.
5. **Wątki nie przyspieszają.** `BIELIK_WATKI` ponad 16 nie zmienia tempa; zmienia je tylko długość odpowiedzi.
6. **Wrapper nie pamięta rozmowy.** Każde wywołanie to nowy proces; historię sklejaj w treści zapytania.
7. **Powtórzone zapytanie daje ten sam wynik.** Różne warianty wymagają `--temp 1.1` albo przeformułowania.
8. **Wynik to szkic.** Dodaj korektę i redakcję (łańcuchy: `references/lancuchy-i-weryfikacja.md`).

## 5. Przepisy

Pomoc wrappera bez ładowania modelu:

```bash przepis
bielik --help 2>&1 | grep -q BIELIK_SYSTEM && echo pomoc-opisuje-prompt-systemowy
# oczekiwane: pomoc-opisuje-prompt-systemowy
```

Krótkie hasło z kontrolą kompletności odpowiedzi (ładuje model, pierwsze wywołanie może trwać ponad 2 minuty):

```bash przepis
env BIELIK_TOKENY=60 nice -n 19 timeout 600 bielik "Napisz jedno hasło reklamowe dla kawiarni z Krakowa." > odpowiedz.txt
sh $SKILL_DIR/scripts/sprawdz-odpowiedz.sh odpowiedz.txt
# limit: 700
# oczekiwane: odpowiedz-pelna
```

Własny prompt systemowy zmienia styl (nagłówek dla firmy, zwięźle, bez wykrzykników):

```bash przepis
env BIELIK_TOKENY=60 BIELIK_SYSTEM="Jesteś kreatywnym copywriterem. Piszesz krótko, z polotem, bez wykrzykników." nice -n 19 timeout 600 bielik "Zaproponuj nagłówek na stronę główną firmy doradczej." > naglowek.txt
sh $SKILL_DIR/scripts/sprawdz-odpowiedz.sh naglowek.txt --czysty > naglowek-czysty.txt
test -s naglowek-czysty.txt && echo naglowek-wygenerowany
# limit: 700
# oczekiwane: naglowek-wygenerowany
```

Odpowiedź z dodatkową opcją silnika, niska temperatura:

```bash przepis
env BIELIK_TOKENY=40 nice -n 19 timeout 600 bielik "Wymień trzy polskie miasta." --temp 0.1 > miasta.txt
sh $SKILL_DIR/scripts/sprawdz-odpowiedz.sh miasta.txt
# limit: 700
# oczekiwane: odpowiedz-pelna
```

Przepisy dotyczące metryk, ucięcia odpowiedzi, ekstrakcji JSON, kontroli fraz i liczenia słów znajdują się
w plikach `references/wydajnosc-i-czasy.md`, `references/pulapki-i-ograniczenia.md`,
`references/jakosc-wyniku.md` i `references/lancuchy-i-weryfikacja.md`.

## 6. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tekst urwany w połowie zdania | za małe `BIELIK_TOKENY` | zwiększ limit, sprawdź `[end of text]` |
| `json.load` zgłasza `Extra data` | znacznik ` [end of text]` | usuń przed parsowaniem (`--czysty`) |
| pierwsze wywołanie ponad 2 minuty | zimny cache modelu | normalne, kolejne szybsze |
| trzy wywołania dają to samo | niska losowość | `--temp 1.1` albo nowe sformułowanie |
| wymyślone fakty | brak kontekstu | podaj kontekst i zakaz zgadywania |
| brak „pamięci” rozmowy | osobny proces | wklej historię do zapytania |

Pełna tablica objawów: `references/pulapki-i-ograniczenia.md`.

## 7. Weryfikacja wyniku

- Kompletność: skrypt `scripts/sprawdz-odpowiedz.sh` daje `odpowiedz-pelna` albo `odpowiedz-uciete`.
- Długość: `wc -w` odpowiedzi po usunięciu znacznika porównaj z oczekiwaniem.
- Diagnoza czasu: `BIELIK_LOG=1` i `2> log.txt`; w dzienniku szukaj `load time`, `prompt eval`, `eval time`.
- Pisownia i typografia: `hunspell` albo `cspell`, zrozumiałość: `fog-pl` (skill `narzedzia-tekstu-pl`).
- Fakty (nazwy własne, liczby, daty) sprawdź ze źródłem; model nie ma dostępu do wyszukiwania.

## 8. Licencja programu

Bielik 11B v3.0 Instruct (SpeakLeash, we współpracy z Politechniką Wrocławską i ACK Cyfronet): Apache
License 2.0, z wolnym użyciem także komercyjnym. `llama.cpp`: MIT. Żadna z licencji nie nakłada obowiązku
ujawniania treści wygenerowanych przez model ani nie ogranicza ich komercyjnego użycia. Odpowiedzialność za
faktyczną poprawność i oryginalność treści przed publikacją pozostaje po stronie publikującego: model może
przypadkiem wygenerować frazę zbieżną z istniejącą, jak każdy generator języka.

## 9. Pliki paczki

- `references/wydajnosc-i-czasy.md` — sięgnij po niego, gdy planujesz limit czasu, dobierasz `BIELIK_TOKENY` lub `BIELIK_WATKI` albo porównujesz model 11B z 7B.
- `references/jakosc-wyniku.md` — sięgnij po niego przy ekstrakcji, korekcie, odpowiedziach z kontekstu, listach o stałej liczbie pozycji i doborze temperatury.
- `references/pulapki-i-ograniczenia.md` — sięgnij po niego, gdy odpowiedź jest ucięta, wyniki się powtarzają, model nie pamięta rozmowy albo zadanie może przekraczać możliwości modelu.
- `references/lancuchy-i-weryfikacja.md` — sięgnij po niego, gdy wynik ma wejść do dalszego procesu albo trzeba go sprawdzić bez interfejsu graficznego.
- `scripts/sprawdz-odpowiedz.sh` — wywołaj go po każdym wywołaniu `bielik`, żeby wykryć ucięcie odpowiedzi i usunąć znacznik końca generacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bielik` · danaco-id-0031 · plik `SKILL.md`
