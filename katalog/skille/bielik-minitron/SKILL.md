---
name: bielik-minitron
description: "bielik-minitron: lokalny polski model językowy Bielik Minitron 7B v3.0 Instruct (GGUF Q5_K_M, llama.cpp, tylko CPU, offline, bez klucza API, około 8,3 tokena na sekundę). Mniejszy i szybszy brat modelu bielik (11B). OBOWIĄZKOWO użyj, gdy trzeba szybko wygenerować krótki tekst po polsku: hasło, nagłówek, 2-3 zdania opisu, 3-5 nazw, przeredagowanie zdania, warianty do wyboru, krótki JSON. Do długich i trudnych tekstów, ścisłych formatów i ostrożnych odpowiedzi wybierz bielik (11B), a do pism formalnych pllum. Wynik to szkic wymagający redakcji."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program bielik-minitron: model Apache-2.0, llama.cpp MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0032
  program: bielik-minitron
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "7B v3.0 Q5_K_M"
---

# bielik-minitron

## Do czego służy

`bielik-minitron` uruchamia lokalnie model Bielik Minitron 7B v3.0 Instruct (SpeakLeash, ACK Cyfronet
AGH): przycięty i ponownie dostrojony wariant modelu Bielik 11B. Na serwerze leży kwantyzacja Q5_K_M
(5,29 GB), obsługiwana przez `llama.cpp` wyłącznie na procesorze. Program działa offline, bez sieci i
bez kosztów API. Pisze krótkie teksty po polsku: hasła, nagłówki, listy nazw, krótkie opisy,
przeredagowania i warianty do wyboru. Generacja jest około 1,3 razy szybsza niż w modelu 11B.

Ten skill opisuje program `bielik-minitron`. Mechanizm wywołania jest taki sam jak w programie `bielik`:
ta sama nakładka, te same zmienne środowiskowe, ten sam silnik i format czatu.

## Kiedy użyć, a kiedy innego programu

Użyj `bielik-minitron`, gdy:

- potrzebny jest szkic haseł i nagłówków po polsku bez API,
- trzeba krótko przeredagować zdanie albo dopasować ton,
- trzeba wygenerować wiele wariantów w pętli (na przykład 20 do selekcji),
- liczy się czas odpowiedzi bardziej niż niuanse stylu.

Wybierz inny program, gdy:

- tekst jest długi, trudny albo ma ścisły format: `bielik` (11B),
- odpowiedź ma być merytorycznie ostrożna: `bielik` (11B),
- potrzebny jest rejestr formalny albo drugi niezależny głos: `pllum`,
- chodzi o tłumaczenie PL i EN: `translateLocally` albo `argos-translate`,
- tekst ma trafić do publikacji bez redakcji: żaden model, najpierw redakcja i człowiek.

Pełna tabela wyboru i wyniki prób: `references/zastosowania-i-lancuchy.md`.

## Instalacja i ścieżki na serwerze

- Polecenie: `bielik-minitron` w `/danaco/programy/bin/bielik-minitron` (skrypt `sh`, jest w PATH).
- Model: `/danaco/programy/modele/tekst/bielik-minitron-7b-v3-instruct-gguf/minitron-Bielik-7B-v3.0-Instruct-GGUF.Q5_K_M.gguf`.
- Silnik: `/danaco/programy/kod/llama-cpp/program/src/build/bin/llama-completion`
  (`0.5.0-dev`, build 1, commit 308883b).
- Nakładka nie ma `--version`. Polecenie `bielik-minitron --help` wypisuje ściągawkę natychmiast, bez
  ładowania modelu.
- Wyniki zapisuj w katalogu projektu, a pliki tymczasowe w `$TMPDIR`. Katalog `/danaco/programy` jest tylko
  do odczytu.

## Zasady uruchamiania

1. **Treść zapytania w cudzysłowie, opcje po niej.** Wszystko po treści trafia do `llama-completion`
   i nadpisuje stałe nakładki (`-c 4096`, `--temp 0.7`).
2. **Pojedynczo i z ograniczeniem zasobów.** Jedna instancja zajmuje około 5,5 GB. Na serwerze
   współdzielonym: `flock plik-blokady nice -n 19 ionice -c3 timeout 300 bielik-minitron "..."`.
3. **Nie zwiększaj liczby wątków.** Domyślne 16 jest właściwe; 32 wątki dały spadek z 7,66 do 0,71 tok/s.
4. **Zawsze licz się z ucięciem.** Odpowiedź dłuższa niż `BIELIK_TOKENY` (domyślnie 400) jest urwana bez
   ostrzeżenia. Wykrywa to `scripts/czysty-wynik.sh` (kod 3).
5. **Brak historii.** Każde wywołanie to nowy proces; historię wklejaj w treść zapytania.
6. **Diagnoza.** Standardowy błąd jest wyciszony. Przy pustym wyniku powtórz z `BIELIK_LOG=1` i `2> log.txt`.

## Najważniejsze zmienne i opcje

| Zmienna lub opcja | Znaczenie |
|---|---|
| `BIELIK_SYSTEM="..."` | rola, ton i format wyjścia |
| `BIELIK_TOKENY=N` (domyślnie 400) | limit długości odpowiedzi |
| `BIELIK_WATKI=N` (domyślnie 16) | liczba wątków |
| `BIELIK_LOG=1` | dziennik llama.cpp z metrykami na stderr |
| `--temp 0.1` do `0.4` | odpowiedzi rzeczowe i powtarzalne |
| `--temp 0.9` do `1.1` | większa różnorodność wariantów |
| `--seed N` | powtarzalność wyniku między wywołaniami |

Pełny opis, w tym `--json-schema`, `--repeat-penalty` i format ChatML: `references/opcje-i-zmienne.md`.

## Przepisy sprawdzalne

Przepisy uruchamiane nie zależą od treści odpowiedzi modelu: sprawdzają obecność niepustego wyniku,
działanie skryptu czyszczącego, brak plików w katalogu HOME i wykrywanie ucięcia.

Ściągawka bez ładowania modelu:

```bash przepis
bielik-minitron --help > pomoc.txt 2>&1
test -s pomoc.txt && echo pomoc-wypisana
# oczekiwane: pomoc-wypisana
```

Hasło reklamowe dla piekarni (model ładuje się i odpowiada):

```bash przepis
# limit: 300
env BIELIK_TOKENY=60 bielik-minitron "Napisz jedno hasło reklamowe dla lokalnej piekarni rzemieślniczej." > wynik.txt
test -s wynik.txt && echo wynik-niepusty
# oczekiwane: wynik-niepusty
```

Skrypt czyszczący zdejmuje znacznik końca odpowiedzi:

```bash przepis
printf 'Warszawa, Kraków, Gdańsk. [end of text]\n' | sh "$SKILL_DIR/scripts/czysty-wynik.sh"
# oczekiwane: Warszawa, Kraków, Gdańsk.
```

Skrypt czyszczący zgłasza ucięcie kodem 3, gdy brakuje znacznika końca:

```bash przepis
printf 'Trzeci punkt urwany w pół sło' | sh "$SKILL_DIR/scripts/czysty-wynik.sh" > /dev/null || echo "UCIETE kod=$?"
# oczekiwane: UCIETE kod=3
```

Model w piaskownicy z pustym katalogiem HOME nie zostawia żadnych plików:

```bash przepis
# limit: 300
mkdir -p home-test
env HOME="$PWD/home-test" BIELIK_TOKENY=40 bielik-minitron "Podaj jedno słowo: stolica Polski." > wynik.txt
echo "plikow-w-home=$(find home-test -type f | wc -l)"
# oczekiwane: plikow-w-home=0
```

Zbyt niski limit tokenów ucina odpowiedź, a skrypt to wykrywa:

```bash przepis
# limit: 300
env BIELIK_TOKENY=5 bielik-minitron "Wymień trzy zalety pracy zdalnej." > surowy.txt
sh "$SKILL_DIR/scripts/czysty-wynik.sh" surowy.txt > czysty.txt || echo "UCIETE"
# oczekiwane: UCIETE
```

Własny prompt systemowy zmienia ton (treść zależy od odpowiedzi modelu):

```bash przepis
# limit: 300
env BIELIK_TOKENY=60 BIELIK_SYSTEM="Jesteś kreatywnym copywriterem. Piszesz krótko, z polotem, bez wykrzykników." \
  bielik-minitron "Zaproponuj nagłówek na stronę główną firmy consultingowej." > naglowek.txt
test -s naglowek.txt && echo naglowek-niepusty
# oczekiwane: naglowek-niepusty
```

Kształt JSON wymuszony gramatyką (zakładany do sprawdzenia na serwerze przed użyciem w produkcji):

```bash przepis-bez-uruchomienia
# powód: opcja --json-schema nie była uruchamiana w tej wersji nakładki, a wynik zależy od odpowiedzi modelu
env BIELIK_TOKENY=120 bielik-minitron "Podaj 3 krótkie hasła reklamowe dla sklepu rowerowego." --temp 0.3 \
  --json-schema '{"type":"array","items":{"type":"string"},"minItems":3,"maxItems":3}' \
  | sh "$SKILL_DIR/scripts/czysty-wynik.sh" | jq -r '.[]'
```

Porównanie z modelem bielik 11B, to samo polecenie jedno po drugim:

```bash przepis-bez-uruchomienia
# powód: wymaga załadowania dwóch modeli po kolei, co zajmuje minuty przy zimnym dysku
env BIELIK_LOG=1 BIELIK_TOKENY=60 bielik-minitron "Napisz jedno zdanie o zaletach pracy zdalnej." 2> log-minitron.txt
env BIELIK_LOG=1 BIELIK_TOKENY=60 bielik "Napisz jedno zdanie o zaletach pracy zdalnej." 2> log-bielik.txt
```

## Jak czytać wynik

Odpowiedź kończy się znacznikiem `[end of text]`, gdy model sam zakończył generację. Brak znacznika
oznacza ucięcie limitem `BIELIK_TOKENY`. Wynik zawsze traktuj jako szkic: sprawdź polszczyznę i
sens, bo model ma słabsze posłuszeństwo instrukcji niż 11B (ignoruje liczbę zdań, myli pola
znaczeniowe, zwraca obiekt zamiast tablicy JSON). Przy pomyłkach generuj więcej wariantów i wybieraj.

## Najczęstsze pułapki

- **Ucięcie bez ostrzeżenia.** Zwiększ `BIELIK_TOKENY` i sprawdzaj kod `scripts/czysty-wynik.sh`.
- **Ignorowanie liczby zdań.** Podawaj limit w tokenach (około 40 do 50 na zdanie) albo wpisz
  ograniczenie w `BIELIK_SYSTEM`.
- **Zbyt wiele wątków.** Powyżej 16 generacja zwalnia dziesięciokrotnie przy obciążonym serwerze.
- **Zimny start.** Pierwsze wywołanie po przerwie może trwać minuty; podnieś `timeout`.
- **Brak historii.** Nie pytaj o `poprzednie` wywołanie.
- **Zmyślone dane.** Nazwy firm, liczby i fakty sprawdzaj; model nie ma dostępu do sieci.
- **JSON w innym kształcie.** Waliduj `jq`, w razie potrzeby użyj `--json-schema`.

Pełna lista objawów i napraw: `references/wydajnosc-i-limity.md`.

## Weryfikacja wyniku

1. Sprawdź, że wynik nie jest pusty (`test -s wynik.txt`).
2. Uruchom `scripts/czysty-wynik.sh`: kod 0 oznacza kompletną odpowiedź, kod 3 ucięcie.
3. Przeczytaj tekst pod kątem polszczyzny, sensu i zgodności z poleceniem; zastosuj korektę
   (`languagetool`, `cspell`) i `typograf`.
4. Przy tekstach na stronę lub do marki dopracuj najlepszy wariant modelem `bielik` albo ręcznie.

## Łączenie z innymi programami

Szkic modelu przechodzi przez `scripts/czysty-wynik.sh`, następnie `languagetool` albo `cspell`,
`typograf` i `fog-pl`. Gotowy tekst można zamienić na mowę przez `piper` albo lektory wyższej jakości
(`moss-tts`, `chatterbox`, `python-lektor-voxcpm`) i znormalizować `ffmpeg-normalize`. Dane strukturalne
trafiają do `jq`. Szczegóły łańcuchów: `references/zastosowania-i-lancuchy.md`.

## Pliki paczki

- `references/opcje-i-zmienne.md`: sięgnij po nią, gdy układasz wywołanie z własnym tonem, temperaturą,
  limitem albo ziarnem, diagnozujesz pusty wynik lub uruchamiasz program w piaskownicy agenta.
- `references/wydajnosc-i-limity.md`: sięgnij po nią, gdy planujesz budżet czasu, porównujesz z modelem
  `bielik` albo odpowiedź jest wolna, ucięta lub nie trzyma się instrukcji.
- `references/zastosowania-i-lancuchy.md`: sięgnij po nią, gdy zlecenie to konkretny rodzaj tekstu albo
  budujesz łańcuch redakcyjny z korektą, typografią i lektorem.
- `scripts/czysty-wynik.sh`: uruchom go na wyniku modelu, żeby zdjąć znacznik końca i wykryć ucięcie.

## Licencja programu

Model Bielik Minitron 7B v3.0 Instruct (SpeakLeash, ACK Cyfronet AGH) jest wydany na licencji Apache
License 2.0 według karty modelu (`README-hf.md`, pole `license: apache-2.0`), więc użycie komercyjne jest
dozwolone. Silnik `llama.cpp` jest na licencji MIT. Wygenerowany tekst można wykorzystywać komercyjnie,
ale odpowiedzialność za prawdziwość i oryginalność treści, na przykład za przypadkową zbieżność z cudzym
hasłem, spoczywa na użytkowniku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bielik-minitron` · danaco-id-0032 · plik `SKILL.md`
