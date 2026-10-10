---
skill: bielik-minitron
danaco-id: danaco-id-0032
program: bielik-minitron
plik: references/opcje-i-zmienne.md
temat: "Nakładka bielik-minitron: stałe, zmienne środowiskowe, opcje llama-completion, format czatu, piaskownica"
---

# bielik-minitron: opcje, zmienne i uruchamianie

## Kiedy czytać ten plik

Czytaj ten plik, gdy układasz wywołanie `bielik-minitron` poza najprostszym przypadkiem: zmieniasz ton
odpowiedzi, długość, temperaturę, liczbę wątków, chcesz powtarzalny wynik, diagnozujesz pusty wynik
albo uruchamiasz program z piaskownicy agenta. Plik opisuje, co nakładka ustawia sama, co można
nadpisać i czym różni się od modelu `bielik` (11B), który ma ten sam mechanizm wywołania.

## Budowa nakładki

- Polecenie `bielik-minitron` to skrypt `sh` w `/danaco-nexus/danaco-programs/bin/bielik-minitron`.
- Model: `/danaco-nexus/danaco-programs/modele/tekst/bielik-minitron-7b-v3-instruct-gguf/minitron-Bielik-7B-v3.0-Instruct-GGUF.Q5_K_M.gguf`
  (kwantyzacja Q5_K_M, 5,29 GB). W tym katalogu leży też karta modelu `README-hf.md`.
- Silnik: `/danaco-nexus/danaco-programs/kod/llama-cpp/program/src/build/bin/llama-completion`, wersja
  `0.5.0-dev (build 1, commit 308883b)`. To ten sam plik, którego używa `bielik`.
- Nakładka nie ma własnego `--version`. Polecenie `bielik-minitron --help` wypisuje ściągawkę
  natychmiast, bez ładowania modelu, z kodem 0, więc nadaje się do sprawdzenia, że program istnieje.
- Wywołanie: `bielik-minitron "TREŚĆ" [opcje llama-completion]`.
- Stałe zapisane w nakładce: `-c 4096`, `--temp 0.7`, `-no-cnv`, `--no-display-prompt` i standardowe
  wejście z `/dev/null`. Bez `BIELIK_LOG` standardowe wyjście błędów jest wyciszone, co oznacza, że
  błędy też nie są widoczne.

## Zmienne środowiskowe

| Zmienna | Domyślnie | Znaczenie |
|---|---|---|
| `BIELIK_SYSTEM` | prompt systemowy nakładki | rola, ton i format wyjścia; realnie zmienia styl odpowiedzi |
| `BIELIK_WATKI` | 16 | liczba wątków obliczeń |
| `BIELIK_TOKENY` | 400 | limit długości odpowiedzi w tokenach |
| `BIELIK_LOG` | wyłączone | wartość 1 włącza dziennik `llama.cpp` z metrykami na stderr |

Zmienne ustawia się przez `env` w tym samym wierszu, na przykład
`env BIELIK_TOKENY=60 bielik-minitron "Treść zapytania"`. Zmienne są identyczne jak w programie `bielik`.

## Opcje przekazywane do llama-completion

Wszystko, co stoi po treści zapytania, trafia wprost do `llama-completion` i nadpisuje stałe nakładki,
bo jest dalej w wierszu poleceń.

| Opcja lub zmienna | Zastosowanie | Uwagi z prób |
|---|---|---|
| `BIELIK_TOKENY=N` albo `-n N` | limit odpowiedzi | ucięcie następuje bez ostrzeżenia |
| `BIELIK_SYSTEM="..."` | ton, rola, format | skutecznie wpływa na styl |
| `--temp 0.1` do `0.4` | rzeczowe, powtarzalne odpowiedzi | listy, JSON, przeredagowanie |
| `--temp 0.9` do `1.1` | większa różnorodność | hasła, nazwy |
| `--top-p`, `--repeat-penalty 1.1` | mniej powtórzeń w dłuższym tekście | standardowe opcje llama.cpp |
| `--seed N` | powtarzalność między wywołaniami | domyślnie ziarno losowe, widać je w logu |
| `--json-schema '...'` | wymuszenie kształtu JSON gramatyką llama.cpp | patrz `references/zastosowania-i-lancuchy.md` |
| `BIELIK_WATKI` | liczba wątków | zostaw 16; na obciążonym serwerze 8 |
| `BIELIK_LOG=1` | metryki `load time`, `prompt eval`, `eval time` | dziennik na stderr, przekieruj `2>` |

Opcji `llama-completion` spoza tej tabeli nie dopisuj z pamięci: lista zależy od builda silnika.
Przy wątpliwości sprawdź pomoc samego silnika.

## Format czatu

Nakładka sama składa prompt w formacie ChatML (`<|im_start|>system`, `<|im_start|>user`,
`<|im_start|>assistant`) i podaje go przez `-p` w trybie `-no-cnv`. Szablon zapisany w pliku GGUF nie jest
używany. Karta modelu na Hugging Face pokazuje przykładowy plik Ollamy z nagłówkami w stylu Llama-3
(`<|start_header_id|>`); dla tej nakładki nie ma to znaczenia, ponieważ w próbach format ChatML dawał czyste
zakończenia ze znacznikiem `[end of text]`. Nie składaj więc własnych znaczników czatu w treści zapytania.

Każde wywołanie to nowy proces bez historii rozmowy. Rozmowę wieloturową sklejaj samodzielnie w treści
zapytania, na przykład: `Wcześniej napisałeś: '...'. Skróć to do jednego zdania.`

## Zachowanie w piaskownicy agenta

Agent uruchamia program przez `run_program`: HOME wskazuje katalog roboczy, zapis jest możliwy tylko
tam, sieć idzie przez pośrednika, dostępny jest tylko procesor. Dwie próby potwierdziły, że program
w pełni działa w takich warunkach:

- Z `HOME` ustawionym na pusty katalog roboczy po wywołaniu nie powstał żaden plik: brak pamięci
  podręcznej, konfiguracji i historii.
- Z `unshare -rn` (bez interfejsów sieciowych) i `HOME` w katalogu bez prawa zapisu program zwrócił
  poprawną odpowiedź w 2,6 s.

Wniosek: model działa całkowicie offline, odczytuje tylko model z `/danaco-nexus/danaco-programs` i nie zapisuje
niczego poza tym, co sam przekierujesz do pliku.

Na serwerze współdzielonym uruchamiaj program pojedynczo i przez blokadę, na przykład
`flock plik-blokady nice -n 19 ionice -c3 timeout 300 bielik-minitron "..."`. Jedna instancja zajmuje
około 5,5 GB pamięci, więc nie uruchamiaj kilku naraz.

## Diagnoza problemów z wywołaniem

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty wynik i kod różny od 0 | stderr wyciszony w nakładce | powtórz z `BIELIK_LOG=1` i `2> log.txt`, przeczytaj log |
| odpowiedź urwana w pół słowa | limit `BIELIK_TOKENY` | zwiększ limit, sprawdzaj obecność `[end of text]` |
| polskie znaki zniekształcone | treść w innym kodowaniu | podawaj UTF-8 w wierszu poleceń |
| opcja nie działa | stoi przed treścią zapytania | umieść opcje po treści, w cudzysłowie tylko samą treść |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bielik-minitron` · danaco-id-0032 · plik `references/opcje-i-zmienne.md`
