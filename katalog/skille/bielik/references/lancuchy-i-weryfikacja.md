---
skill: bielik
danaco-id: danaco-id-0031
program: bielik
plik: references/lancuchy-i-weryfikacja.md
temat: "Łańcuchy z innymi programami i weryfikacja wyniku bielik: szkic offline, dobór słownictwa, kontrole bez interfejsu"
---

# Łańcuchy z innymi programami i weryfikacja wyniku

## Kiedy czytać ten plik

Czytaj ten plik, gdy wynik `bielik` ma wejść do dalszego procesu — redakcji, kontroli pisowni, kontroli
zrozumiałości, szablonu strony — albo gdy trzeba sprawdzić, czy wynik nadaje się do użycia, bez
oglądania go w interfejsie graficznym. Plik opisuje też, który program wybrać zamiast `bielik`, gdy
zadanie wykracza poza jego możliwości.

## Spis treści

1. Programy powiązane i zamienniki
2. Łańcuch szkicu tekstu marketingowego offline
3. Łańcuch doboru słownictwa przed generacją
4. Weryfikacja wyniku bez interfejsu graficznego
5. Przekazanie wyniku do potoku
6. Wybór programu do zadania

## 1. Programy powiązane i zamienniki

| Program | Kiedy zamiast `bielik` albo razem z nim |
|---|---|
| `bielik-minitron` | krótkie generacje w pętli; model 7B jest szybszy, ale gorzej czyta długi prompt |
| `pllum` | inny polski model językowy do porównania wyniku |
| `llama-server` | gdy potrzebna jest usługa z wieloma zapytaniami zamiast jednorazowego wywołania |
| `llama-cli` | zależność: silnik `llama.cpp`, z którego korzysta wrapper |

Rejestr wskazuje zależność od `llama-cli`. Sam model leży w
`/danaco-nexus/danaco-programs/modele/tekst/bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf`, a silnik
`llama-completion` w `/danaco-nexus/danaco-programs/kod/llama-cpp/program/src/build/bin/`.

## 2. Łańcuch szkicu tekstu marketingowego offline

Kolejność kroków przy tekście, który ma nie opuszczać serwera:

1. brief klienta jako treść zapytania albo kontekst;
2. `bielik` generuje kilka wariantów hasła lub nagłówka, z różnymi `BIELIK_SYSTEM` dla różnych tonów;
3. wybór najlepszego wariantu;
4. `fog-pl` — kontrola zrozumiałości tekstu;
5. `cspell` i `typograf` — korekta pisowni i typografii;
6. redakcja końcowa przez człowieka.

Programy `fog-pl`, `cspell` i `typograf` należą do skilla `narzedzia-tekstu-pl`. Każdy krok lokalny
działa bez sieci, więc cały łańcuch może pozostać na serwerze.

## 3. Łańcuch doboru słownictwa przed generacją

Gdy tekst ma zawierać wybrane frazy kluczowe, najpierw przygotuj słownictwo, potem generuj:

1. `osadzenia-pl` (skill `seo-tresc`) — synonimy i frazy kluczowe do uwzględnienia;
2. wpisanie wybranych słów do promptu: w `BIELIK_SYSTEM` albo bezpośrednio w treści zapytania;
3. generacja tekstu uwzględniającego te frazy;
4. sprawdzenie, czy frazy występują w wyniku (`grep -c`).

Skrót sprawdzenia obecności fraz w wyniku:

```bash przepis
printf 'Kawa jak u krakowskiego mistrza. Świeżo palona kawa. [end of text]\n' > wynik.txt
for fraza in "świeżo palona" "krakowskiego"; do
  grep -qi "$fraza" wynik.txt && echo "fraza-jest: $fraza"
done
# oczekiwane: fraza-jest: świeżo palona
# oczekiwane: fraza-jest: krakowskiego
```

## 4. Weryfikacja wyniku bez interfejsu graficznego

Cztery kontrole wykonuje się na pliku z wynikiem:

- **Kompletność.** Sprawdź znacznik końca generacji `[end of text]` skryptem
  `$SKILL_DIR/scripts/sprawdz-odpowiedz.sh`. Brak znacznika oznacza ucięcie limitem `BIELIK_TOKENY`.
- **Długość.** `wc -w plik.txt` porównaj z oczekiwaną liczbą słów. Wynik znacznie krótszy niż oczekiwany to
  sygnał, że model urwał odpowiedź albo zrozumiał polecenie inaczej.
- **Diagnoza wydajności.** `BIELIK_LOG=1` i przekierowanie błędów do pliku dają metryki `llama.cpp`
  (`load time`, `prompt eval`, `eval time`); rozstrzygają, czy wolne wywołanie to ładowanie modelu, czy
  generacja.
- **Pisownia.** `hunspell` albo `cspell` (skill `narzedzia-tekstu-pl`) na wygenerowanym tekście, mimo że w
  próbach tekst był poprawny ortograficznie.

```bash przepis
printf 'Dwa zdania na test. Drugie jest tu. [end of text]\n' > wynik.txt
sh $SKILL_DIR/scripts/sprawdz-odpowiedz.sh wynik.txt --czysty | wc -w
# oczekiwane: 7
```

Przepis liczy słowa odpowiedzi po usunięciu znacznika. W tekście jest siedem słów: „Dwa zdania na test. Drugie
jest tu.”.

## 5. Przekazanie wyniku do potoku

- Znacznik ` [end of text]` usuń przed każdym przetwarzaniem maszynowym (`--czysty` w skrypcie).
- Dla struktur danych używaj `--json-schema`, a po usunięciu znacznika sprawdź wynik poleceniem
  `python3 -m json.tool`.
- Gdy dalszy krok oczekuje dokładnie N elementów, poproś o listę numerowaną i sprawdź liczbę wierszy
  po stronie wywołującego.
- Kilka wywołań pod rząd wykonuj jedno po drugim, bez przerw: ciepły cache pliku modelu skraca kolejne
  wywołania z ponad 100 s do kilkunastu sekund.

## 6. Wybór programu do zadania

| Zadanie | Wybór |
|---|---|
| krótkie hasło, nagłówek, opis po polsku, treść nie może opuścić serwera | `bielik` |
| dłuższy tekst, treść może trafić do chmury | model w chmurze |
| wiele krótkich generacji | `bielik-minitron` |
| usługa z wieloma zapytaniami | `llama-server` |
| fakty, ceny, dane prawne | nie model; źródło danych lub kontekst z dokumentu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bielik` · danaco-id-0031 · plik `references/lancuchy-i-weryfikacja.md`
