---
skill: bielik-minitron
danaco-id: danaco-id-0032
program: bielik-minitron
plik: references/zastosowania-i-lancuchy.md
temat: "Zastosowania z wynikami prób: hasła, listy, opisy, przeredagowanie, JSON, lektor oraz łańcuchy redakcyjne"
---

# bielik-minitron: zastosowania i łańcuchy

## Kiedy czytać ten plik

Czytaj ten plik, gdy zlecenie to konkretny rodzaj tekstu (hasło, lista nazw, opis produktu,
przeredagowanie, dane strukturalne) i chcesz wiedzieć, jak sformułować wywołanie oraz czego się spodziewać,
a także gdy składasz łańcuch: szkic modelem, korekta, typografia, lektor. Wyniki w tekście to wyniki
prób z 28 września 2026; traktuj je jako przykłady jakości, a nie gwarancję powtarzalnego tekstu.

## Który model wybrać

Na serwerze są trzy lokalne modele polskie.

| Zadanie | Wybór | Dlaczego |
|---|---|---|
| hasło, nagłówek, 3 do 5 nazw, 1 do 3 zdań, szybkie warianty | `bielik-minitron` | około 25% krócej, wystarczająca jakość |
| wiele wywołań w pętli, na przykład 20 wariantów do selekcji | `bielik-minitron` | czas się sumuje, różnorodność wyników wyższa |
| tekst wieloakapitowy, trudna instrukcja, ścisły format | `bielik` (11B) | lepsze rozumienie i posłuszeństwo instrukcji |
| odpowiedź merytorycznie ostrożna | `bielik` (11B) | mniej pomyłek znaczeniowych |
| rejestr formalny, pismo urzędowe, drugi niezależny głos | `pllum` (12B) | model do tekstów formalnych, wolniejszy |
| tłumaczenie PL i EN | `translateLocally`, `argos-translate` | modele tłumaczeniowe, ułamek sekundy |
| gotowy tekst do publikacji bez redakcji | żaden | szkic, potem redakcja (`languagetool`, `typograf`) i człowiek |

## Hasło reklamowe

Wywołanie z limitem 60 tokenów dla piekarni rzemieślniczej zwróciło `Świeżość z pieca, smak z serca -
Piekarnia Rzemieślnicza!` w 4,6 s procesu. Własny prompt systemowy zmienia ton: z rolą kreatywnego
copywritera, który pisze krótko i bez wykrzykników, nagłówek dla firmy consultingowej brzmiał
`Optymalizuj swoją firmę z Danaco - Twój partner w rozwoju biznesu.` i zakaz wykrzykników został
zachowany. Model 11B dał w tej próbie zgrabniejszą frazę, więc finalny tekst na stronę główną dopracuj
nim albo ręcznie.

## Lista z dokładną liczbą pozycji

Polecenie `Wypisz dokładnie 5 pomysłów na nazwę sklepu z roślinami, w formie listy numerowanej 1-5, bez
dodatkowych wyjaśnień.` z limitem 150 tokenów zwróciło pięć pozycji bez wstępu w 7,2 s. Format był
poprawny, ale jedna nazwa nie trafiła znaczeniowo, więc zawsze przeglądaj listę. Przy pomyłkach
znaczeniowych generuj więcej wariantów i wybieraj.

## Opis produktu

Opis ekspresu do kawy dla biura (150 tokenów) zajął 19,3 s i model zignorował `2-3 zdania`: wykorzystał
cały limit i urwał trzecie zdanie. Dla 7B podawaj limit w tokenach albo ogranicz liczbę zdań w
`BIELIK_SYSTEM`.

## Rzeczowa odpowiedź

Z niską temperaturą (`--temp 0.1`) prośba o trzy polskie miasta dała `Warszawa, Kraków, Gdańsk.` w 2,8 s
przy 8,54 tok/s. Niskiej temperatury używaj do list, formatu i przeredagowania, a wysokiej (`--temp 1.0`)
do wariantów.

## Przeredagowanie zdania urzędowego

Z rolą redaktora zwracającego wyłącznie poprawiony tekst i z `--temp 0.4` zdanie o pracach
konserwacyjnych infrastruktury serwerowej zostało skrócone do `Z powodu prac konserwacyjnych
infrastruktury serwerowej, w najbliższą noc dostępność usług może być ograniczona.` (8,1 s). W wyniku
został zbędny przecinek przed `w`, więc wynik wymaga korekty. Wynik przepuść przez
`scripts/czysty-wynik.sh`, żeby zdjąć znacznik końca i wykryć ucięcie.

```bash przepis-bez-uruchomienia
# powód: wymaga modelu Piper i pliku modelu głosu na serwerze, a wynik zależy od losowej odpowiedzi
env BIELIK_TOKENY=120 BIELIK_SYSTEM="Jesteś redaktorem. Zwracasz wyłącznie poprawiony tekst, bez komentarzy." \
  bielik-minitron "Przeredaguj prościej, maksymalnie 2 zdania: W związku z koniecznością przeprowadzenia prac konserwacyjnych informujemy, iż jutro w nocy usługi mogą być ograniczone." --temp 0.4 \
  | sh "$SKILL_DIR/scripts/czysty-wynik.sh" > czysty.txt
/danaco-nexus/danaco-programs/dzwiek/lektor/piper/program/piper -q -m /danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx -f zdanie.wav < czysty.txt
```

Piper zamienił zdanie na 7,07 s nagrania w 0,39 s (312 KB, WAV 22 050 Hz). Do lektora wyższej jakości
służą `moss-tts` (klon głosu, 2 do 6 razy dłużej niż nagranie), `chatterbox` i `python-lektor-voxcpm`, a
nagranie normalizuje `ffmpeg-normalize`.

## JSON do dalszego przetwarzania

Prośba o tablicę JSON z trzema hasłami dla sklepu rowerowego przy `--temp 0.3` zwróciła poprawny JSON,
ale obiekt `{"Hasła":[...]}` zamiast tablicy (9,1 s). Wyciągaj napisy niezależnie od kształtu:
`jq -r '.. | strings'`. Kształt można wymusić opcją `--json-schema` (gramatyka llama.cpp), a przed
parsowaniem trzeba usunąć końcowy ` [end of text]`, co robi `scripts/czysty-wynik.sh`. Nie zakładaj
dokładnej struktury i zawsze waliduj wynik przez `jq`.

## Brak pamięci między wywołaniami

Prośba `Zapamiętaj liczbę 77. Potwierdź jednym słowem` dała `Siedemdziesiąt siedem`, a osobne
pytanie `Jaką liczbę podałem przed chwilą?` odpowiedź będącą echem pytania. Każde wywołanie to
nowy proces bez historii, a model 7B, w odróżnieniu od 11B, nie przyznaje, że nie zna kontekstu.
Historię sklejaj w treści zapytania.

## Łańcuchy redakcyjne

- Szkic, potem redakcja: `bielik-minitron` (warianty) i `scripts/czysty-wynik.sh`, następnie
  `languagetool` lub `cspell`, `typograf` (twarde spacje, cudzysłowy) i `fog-pl` (zrozumiałość).
- Warianty szybko, finał starannie: dziesięć haseł modelem `bielik-minitron` z `--temp 1.0`, wybór dwóch
  lub trzech, dopracowanie modelem `bielik` w jednym wywołaniu z podaną listą.
- Tekst do lektora: wynik, potem `piper` (natychmiast) albo lektor wyższej jakości.
- Dane strukturalne: `--temp 0.3` i prośba o JSON, potem `jq`, szablon strony, `srt` albo CSV (`mlr`).
- Frazy SEO na wejście: `slowa-kluczowe` albo `osadzenia-pl`, wpisanie fraz do zapytania, model.
- Weryfikacja: `BIELIK_LOG=1` (tempo i ucięcie), `wc -w`, `jq` i `hunspell -d pl_PL -l`.

## Jakość do poziomu marki

Wynik jest szkicem. Kolejność kontroli: `scripts/czysty-wynik.sh` (ucięcie), korekta (`languagetool`,
`cspell`), `typograf`, decyzja człowieka. Nazwy i hasła sprawdź przed publikacją, na przykład
w wyszukiwarce znaków towarowych, bo odpowiedzialność za oryginalność spoczywa na użytkowniku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bielik-minitron` · danaco-id-0032 · plik `references/zastosowania-i-lancuchy.md`
