---
name: bielik-minitron
description: Bielik Minitron 7B v3.0 Instruct — mniejszy, szybszy brat modelu bielik (11B); polski model językowy GGUF Q5_K_M na CPU (llama.cpp), offline, bez klucza API, ok. 8,3 tokena/s. Sięgaj po niego, gdy trzeba szybko i lokalnie wygenerować krótki tekst po polsku — hasło, nagłówek, 2–3 zdania opisu, przeredagowanie zdania, lista nazw, JSON z wariantami — a liczy się czas odpowiedzi bardziej niż niuanse stylu; do trudniejszych i dłuższych tekstów wybierz bielik (11B) albo pllum.
---

# bielik-minitron — szybszy lokalny model PL 7B (llama.cpp, CPU)

Ten skill opisuje **różnice** względem modelu `bielik` (11B). Mechanizm wywołania jest identyczny —
ta sama nakładka, te same zmienne środowiskowe, ten sam silnik i format czatu. Szczegóły wspólne
(pełna tabela zmiennych, pułapki formatu promptu, łańcuchy redakcyjne) są w skillu **`bielik`**
(`/danaco/programy/katalog/skille/bielik/SKILL.md`) — tu tylko skrót i to, co dla 7B wychodzi inaczej.

## 1. Do czego służy, mocne strony, kiedy nie

Bielik Minitron 7B v3.0 Instruct (SpeakLeash) to przycięta (pruning + destylacja) i ponownie dostrojona
wersja Bielika 11B. Na serwerze leży kwantyzacja **Q5_K_M** (5,29 GB), uruchamiana przez `llama.cpp`
wyłącznie na CPU, bez sieci i bez kosztów API.

**Mocne strony (zmierzone na ns341156, 28.09.2026):**
- **Generacja ok. 1,3× szybsza niż 11B**: 8,45 tok/s wobec 6,39 tok/s przy tym samym poleceniu
  i tych samych 60 tokenach (przepis 12). Cały proces: 8,0 s wobec 11,6 s.
- **Mniejszy plik** (5,29 GB wobec 6,72 GB 11B) — mniej RAM i krótsze ładowanie z zimnego dysku.
- **Krótkie zadania mieszczą się w kilku sekundach**: hasło 2–5 s, lista 5 nazw 7 s, opis 150 tokenów 19 s
  (czas procesu, bez czekania na blokadę).
- **Poprawna polszczyzna** w hasłach, listach, przeredagowaniu urzędowego zdania i opisach produktu.
- **Powtórzone polecenie daje różne warianty** przy domyślnej temperaturze 0,7 (przepis 11) — 11B
  w teście skilla `bielik` trzy razy zwrócił tę samą nazwę.

**Słabsze strony (zaobserwowane w próbach):**
- **Gorzej trzyma się instrukcji i sensu**: poproszony „potwierdź jednym słowem” odpisał
  „Siedemdziesiąt siedem” (przepis 10); zapytany o nieistniejący kontekst odpowiedział echem pytania
  („Odpowiedz, jaką liczbę podałeś przed chwilą.”), gdzie 11B poprawnie odpowiedział, że liczby nie
  podano; w liście nazw dla sklepu z roślinami pojawił się „Sadowniczy Raj” (pomylenie pola
  znaczeniowego); zamiast żądanej tablicy JSON zwrócił obiekt `{"Hasła":[...]}` (przepis 15).
- **Wolniejsze wczytywanie promptu** (prompt eval): ok. 70–88 tok/s wobec ok. 116 tok/s dla 11B —
  przy bardzo długim poleceniu wejściowym przewaga 7B maleje.

**Kiedy który model (serwer ma trzy lokalne modele PL):**

| Zadanie | Wybór | Dlaczego |
|---|---|---|
| hasło, nagłówek, 3–5 nazw, 1–3 zdania, szybkie warianty | **bielik-minitron** | ok. 25% krócej, wystarczająca jakość |
| wiele wywołań w pętli (np. 20 wariantów do selekcji) | **bielik-minitron** | czas sumuje się; różnorodność wyników wyższa |
| tekst wieloakapitowy, trudna instrukcja, ścisły format | **bielik** (11B) | lepsze rozumienie i posłuszeństwo instrukcji |
| odpowiedź, która ma być merytorycznie ostrożna | **bielik** (11B) | mniej pomyłek znaczeniowych |
| rejestr formalny, pismo urzędowe, drugi niezależny głos | **pllum** (12B) | model do tekstów formalnych, wolniejszy |
| tłumaczenie PL↔EN | `translateLocally`, `argos-translate` | modele tłumaczeniowe, ułamek sekundy |
| gotowy tekst do publikacji bez redakcji | żaden z nich | szkic → redakcja (`languagetool`, `typograf`, człowiek) |

Nie używaj do: długich artykułów (400 tokenów = ok. 50 s, 1000 słów = kilka minut), liczb, faktów
i aktualnych danych (brak dostępu do sieci i narzędzi, wiedza z treningu), kodu, wielu równoległych
procesów naraz.

## 2. Uruchamianie na serwerze Nexusa

- Polecenie: `bielik-minitron` (`/danaco/programy/bin/bielik-minitron`, skrypt `sh`).
- Model: `/danaco/programy/modele/tekst/bielik-minitron-7b-v3-instruct-gguf/minitron-Bielik-7B-v3.0-Instruct-GGUF.Q5_K_M.gguf`
  (+ karta modelu `README-hf.md` w tym katalogu).
- Silnik: `/danaco/programy/kod/llama-cpp/program/src/build/bin/llama-completion`, wersja
  `0.5.0-dev (build 1, commit 308883b)` — ten sam plik co dla `bielik`.
- Nakładka nie ma własnego `--version`; `bielik-minitron --help` wypisuje ściągawkę natychmiast, bez
  ładowania modelu (kod 0).
- Wywołanie: `bielik-minitron "TREŚĆ" [opcje llama-completion]`. Stałe w nakładce: `-c 4096`,
  `--temp 0.7`, `-no-cnv`, `--no-display-prompt`, stdin z `/dev/null`. Bez `BIELIK_LOG` stderr jest
  wyciszony (błędy też!).

**Zmienne** (identyczne jak w `bielik`, patrz tamtejsza sekcja 4): `BIELIK_SYSTEM` (prompt systemowy),
`BIELIK_WATKI` (16), `BIELIK_TOKENY` (400), `BIELIK_LOG=1` (dziennik `llama.cpp` z metrykami na stderr).

**Format czatu.** Nakładka sama składa prompt ChatML (`<|im_start|>system … <|im_start|>assistant`)
i podaje go przez `-p` w trybie `-no-cnv`, więc szablon zapisany w pliku GGUF nie jest używany. Karta
modelu na HF pokazuje przykładowy Modfile Ollamy z nagłówkami Llama-3 (`<|start_header_id|>`) — dla
tej nakładki to bez znaczenia; w próbach ChatML dawał czyste zakończenia `[end of text]`.

## 3. Piaskownica agenta (sprawdzone)

Agent uruchamia program przez `run_program`: HOME w katalogu roboczym, zapis tylko tam, sieć przez
pośrednika, tylko CPU. Sprawdzone dwiema próbami:
- `env HOME=…/proby/home-test1 bielik-minitron …` (przepis 8) — po wywołaniu katalog HOME **pusty**
  (`find home-test1 -type f` → 0 plików): brak cache, konfiguracji i historii.
- `unshare -rn env HOME=<katalog tylko do odczytu, chmod 555> bielik-minitron …` (przepis 13) — działa
  **bez żadnego interfejsu sieciowego** i z HOME bez prawa zapisu; odpowiedź „Wisła”, 2,6 s.

Wniosek: model działa w pełni offline, jedynym efektem ubocznym jest to, co agent sam przekieruje do
pliku (stdout). Odczytuje tylko model z `/danaco/programy` (dostęp do odczytu jest w piaskownicy).

Na serwerze współdzielonym uruchamiaj pojedynczo i przez blokadę:
`flock <plik blokady> nice -n 19 ionice -c3 timeout 300 bielik-minitron …`.

## 4. Opcje istotne w praktyce

Wszystko, co stoi **po** treści zapytania, trafia wprost do `llama-completion` (nadpisuje stałe nakładki,
bo jest dalej w wierszu poleceń):

| Opcja / zmienna | Użycie | Uwagi z prób |
|---|---|---|
| `BIELIK_TOKENY=N` albo `-n N` | limit długości odpowiedzi | ucięcie bez ostrzeżenia (przepis 9) |
| `BIELIK_SYSTEM="…"` | ton, rola, format wyjścia | realnie zmienia styl (przepis 2) |
| `--temp 0.1…0.4` | rzeczowe, powtarzalne odpowiedzi, format | listy, JSON, przeredagowanie |
| `--temp 0.9…1.1` | więcej różnorodnych wariantów | hasła, nazwy |
| `--top-p`, `--repeat-penalty 1.1` | mniej powtórzeń w dłuższym tekście | standard llama.cpp |
| `--seed N` | powtarzalność wyniku między wywołaniami | domyślnie ziarno losowe (widać w logu) |
| `BIELIK_WATKI` | liczba wątków | zostaw 16 — patrz przepis 7 |
| `BIELIK_LOG=1` | metryki: `load time`, `prompt eval`, `eval time` | dziennik na stderr, przekieruj `2>` |

## 5. Przepisy (przetestowane na ns341156, 28.09.2026)

Każde wywołanie szło przez wspólną kolejkę autorów dla ciężkich programów (`nice -n 19 ionice -c3
timeout 900`) — dla agenta tę kolejkę zapewnia `run_program` automatycznie, nie trzeba jej odtwarzać.
„Czas procesu” = czas z dziennika `llama.cpp`; „czas ściany” w tej sesji autorskiej zawierał też
czekanie na tę współdzieloną kolejkę (np. przepis 8: 49 s ściany, z czego 47,6 s czekania) — w
`run_program` agent nie zobaczy tego akurat czekania, ale może czekać na inną kolejkę, jeśli program
jest zarejestrowany jako ciężki.

**1. Hasło reklamowe — pierwsze wywołanie w sesji**
```
env BIELIK_LOG=1 BIELIK_TOKENY=60 bielik-minitron "Napisz jedno hasło reklamowe dla lokalnej piekarni rzemieślniczej." > wynik.txt 2> log.txt
```
Wynik: *„Świeżość z pieca, smak z serca - Piekarnia Rzemieślnicza!”*; proces 4,6 s (`load time` 261 ms,
eval 8,43 tok/s), ściana 28,8 s (czekanie na blokadę). Plik modelu był już w pamięci podręcznej systemu,
więc **zimnego startu nie zmierzono** — dla 11B zimny start trwał 136 s przy 6,7 GB; dla 5,3 GB
spodziewaj się rzędu 100 s (szacunek). Przy `mmap` strony modelu doczytują się w trakcie pierwszego
`prompt eval`, więc zimny start objawia się tam, a nie w `load time`.

**2. Własny prompt systemowy (ton)**
```
env BIELIK_TOKENY=60 BIELIK_SYSTEM="Jesteś kreatywnym copywriterem. Piszesz krótko, z polotem, bez wykrzykników." \
  bielik-minitron "Zaproponuj nagłówek na stronę główną firmy consultingowej Danaco."
```
Wynik (4,3 s procesu): *„Optymalizuj swoją firmę z Danaco - Twój partner w rozwoju biznesu.”* — zakaz
wykrzykników zachowany. Porównaj z 11B w skillu `bielik` (przepis 2): 11B dał zgrabniejszą frazę.

**3. Niska temperatura — rzeczowa odpowiedź**
```
env BIELIK_TOKENY=40 bielik-minitron "Wymień trzy polskie miasta." --temp 0.1
```
Wynik: *„Warszawa, Kraków, Gdańsk.”*; proces 2,8 s, eval 8,54 tok/s.

**4. Opis produktu (150 tokenów) — budżet czasu dłuższej odpowiedzi**
```
env BIELIK_LOG=1 BIELIK_TOKENY=150 bielik-minitron "Napisz krótki opis produktu: ekspres do kawy dla biura, 2-3 zdania."
```
Wynik: 19,3 s; model wykorzystał wszystkie 149 tokenów i **zignorował „2–3 zdania”** — trzecie zdanie
urwane (brak `[end of text]`). Wniosek: dla 7B podawaj limit w tokenach, a nie tylko w zdaniach
(ok. 40–50 tokenów na zdanie opisowe), albo dopisz w `BIELIK_SYSTEM` „najwyżej 2 zdania”.

**5. Dokładnie N pozycji w liście**
```
env BIELIK_TOKENY=150 bielik-minitron "Wypisz dokładnie 5 pomysłów na nazwę sklepu z roślinami, w formie listy numerowanej 1-5, bez dodatkowych wyjaśnień."
```
Wynik (7,2 s): 5 pozycji, bez wstępu — „Zielona Przystań”, „Oaza Roślin”, „Sadowniczy Raj”, „Roślinny
Zakątek”, „Zielone Płuca”. Format poprawny; jedna nazwa nietrafiona znaczeniowo — przeglądaj listę.

**6. Pomoc bez ładowania modelu**
```
bielik-minitron --help
```
Natychmiast, kod 0, bez blokady — trzy wiersze ściągawki.

**7. Pułapka: wątki na współdzielonym serwerze**
```
env BIELIK_LOG=1 BIELIK_TOKENY=30 BIELIK_WATKI=4  bielik-minitron "Podaj jedno słowo: przeciwieństwo dnia."
env BIELIK_LOG=1 BIELIK_TOKENY=30 BIELIK_WATKI=32 bielik-minitron "Podaj jedno słowo: przeciwieństwo nocy."
```
Wynik: 4 wątki → eval **7,66 tok/s**; 32 wątki (wszystkie wątki sprzętowe) → eval **0,71 tok/s**
(1,4 s na token), przy obciążeniu serwera przez inne procesy. Generacja jest ograniczona
przepustowością pamięci; nadmiar wątków nie przyspiesza, a przy innych procesach na serwerze potrafi
dziesięciokrotnie spowolnić. Zostaw domyślne 16, na mocno obciążonym serwerze rozważ 8.

**8. Test piaskownicy: HOME w katalogu roboczym**
```
env HOME="$PWD/home-test1" BIELIK_LOG=1 BIELIK_TOKENY=40 bielik-minitron "Podaj jedno słowo: stolica Polski."
find home-test1 -type f | wc -l
```
Wynik: *„Warszawa.”*, proces 1,7 s; w HOME **0 plików**.

**9. Pułapka: ucięta odpowiedź bez ostrzeżenia**
```
env BIELIK_TOKENY=90 BIELIK_SYSTEM="Odpowiadasz wyłącznie w punktach, każdy w nowej linii z myślnikiem." \
  bielik-minitron "Wymień trzy zalety pracy zdalnej." > surowy.txt
sh scripts/czysty-wynik.sh surowy.txt > czysty.txt || echo "UCIĘTE - zwiększ BIELIK_TOKENY"
```
Wynik (12,0 s): trzeci punkt urwany w pół słowa („…co może zwię”), brak `[end of text]`. Skrypt
`scripts/czysty-wynik.sh` zdejmuje znacznik i zwraca kod **3**, gdy odpowiedź jest ucięta — sprawdzone
na tym i na przepisie 5 (kod 0).

**10. Pułapka: brak pamięci i słabsze posłuszeństwo**
```
env BIELIK_TOKENY=40 bielik-minitron "Zapamiętaj liczbę 77. Potwierdź jednym słowem, nic więcej."
env BIELIK_TOKENY=40 bielik-minitron "Jaką liczbę podałem przed chwilą?"
```
Wynik: 1) *„Siedemdziesiąt siedem”* (zamiast potwierdzenia), 2) *„Odpowiedz, jaką liczbę podałeś przed
chwilą.”* — każde wywołanie to nowy proces bez historii, a 7B w odróżnieniu od 11B nie przyznał, że
nie zna kontekstu. Rozmowę wieloturową sklejaj sam w treści zapytania („Wcześniej napisałeś: '…'.
Skróć to do jednego zdania.”).

**11. Warianty z powtórzonego zapytania**
```
for i in 1 2; do env BIELIK_TOKENY=40 bielik-minitron "Zaproponuj krótką nazwę nowej kawiarni w Poznaniu."; done
```
Wynik: *„Kawa na Starówce”* i *„Kawa i Klimat”*, po ok. 2,3 s. Tu 7B różnicuje (11B powtarzał jedną
nazwę). Przy dwóch próbach to obserwacja, nie reguła — do pewnej różnorodności i tak dodaj
`--temp 1.0` albo wymień poprzednie propozycje w zapytaniu. Do powtarzalności: `--seed 42`.

**12. Porównanie z 11B — to samo polecenie, te same tokeny, jedno po drugim**
```
env BIELIK_LOG=1 BIELIK_TOKENY=60 bielik-minitron "Napisz jedno zdanie o zaletach pracy zdalnej."
env BIELIK_LOG=1 BIELIK_TOKENY=60 bielik          "Napisz jedno zdanie o zaletach pracy zdalnej."
```
| Miara | minitron 7B Q5_K_M | bielik 11B Q4_K_M |
|---|---|---|
| plik GGUF | 5,29 GB | 6,72 GB |
| `load time` (pamięć podręczna ciepła) | 0,26 s | 1,70 s |
| prompt eval (67 tokenów) | 87 tok/s | 116 tok/s |
| eval (59 tokenów) | **8,45 tok/s** | **6,39 tok/s** |
| czas procesu | **8,0 s** | **11,6 s** |
| wynik | pełne zdanie, `[end of text]` | ucięte na 60 tokenach („…lepszego work-”) |

Przyspieszenie generacji (1,32×) odpowiada mniej więcej stosunkowi rozmiarów plików (1,27×) — generacja
zależy od liczby bajtów czytanych z pamięci na token, nie od liczby parametrów; Q5 zjada część
przewagi 7B. Minitron jest więc o ok. jedną czwartą szybszy, nie wielokrotnie.

**13. Twarda próba offline: bez sieci i z HOME tylko do odczytu**
```
mkdir home-ro && chmod 555 home-ro
unshare -rn env HOME="$PWD/home-ro" BIELIK_TOKENY=40 bielik-minitron "Podaj jedno słowo: największa polska rzeka."
```
Wynik: *„Wisła”*, 2,6 s, kod 0 — `unshare -rn` (bez sudo) odcina całą sieć; model nic nie pobiera
i niczego nie zapisuje.

**14. Przeredagowanie zdania urzędowego + lektor (łańcuch)**
```
env BIELIK_TOKENY=120 BIELIK_SYSTEM="Jesteś redaktorem. Zwracasz wyłącznie poprawiony tekst, bez komentarzy." \
  bielik-minitron "Przeredaguj prościej, maksymalnie 2 zdania: W związku z koniecznością przeprowadzenia prac konserwacyjnych infrastruktury serwerowej informujemy, iż w dniu jutrzejszym w godzinach nocnych dostępność usług może ulec czasowemu ograniczeniu." --temp 0.4 \
  | sh scripts/czysty-wynik.sh > czysty.txt
/danaco/programy/dzwiek/lektor/piper/program/piper -q -m /danaco/programy/modele/piper/pl_PL-gosia-medium.onnx -f zdanie.wav < czysty.txt
```
Wynik: *„Z powodu prac konserwacyjnych infrastruktury serwerowej, w najbliższą noc dostępność usług może
być ograniczona.”* (8,1 s; zbędny przecinek przed „w” — do korekty). Piper: 0,39 s, 7,07 s nagrania,
312 KB WAV 22 050 Hz.

**15. JSON do dalszego przetwarzania**
```
env BIELIK_TOKENY=120 bielik-minitron "Podaj 3 krótkie hasła reklamowe dla sklepu rowerowego. Odpowiedz wyłącznie tablicą JSON z trzema napisami, bez komentarzy." --temp 0.3 \
  | sh scripts/czysty-wynik.sh | jq -r '.. | strings'
```
Wynik (9,1 s): poprawny JSON, ale **obiekt** `{"Hasła":[…]}` zamiast tablicy. Rozwiązanie sprawdzone 02.10.2026 na 11B i
obowiązujące też tu: `--json-schema '…'` (gramatyka llama.cpp wymusza kształt) i usunięcie
końcowego ` [end of text]` przed parsowaniem — skill `bielik`, sekcja 5a. `jq -r '.. | strings'`
wyciąga napisy niezależnie od kształtu — nie zakładaj dokładnej struktury, zawsze sprawdzaj `jq`.

## 6. Jakość, wydajność, limity, typowe błędy

**Zmierzone metryki (16 wątków, 28.09.2026, obciążenie serwera 3–9):**
- generacja: **7,65–8,73 tok/s** (średnio ok. 8,3) — ok. 0,12 s na token;
- wczytanie promptu: 69–88 tok/s (ok. 1 s na typowe polecenie z promptem systemowym);
- `load time` przy ciepłej pamięci podręcznej: 0,26–0,30 s (pojedynczo 1,15 s);
- reguła budżetu: czas procesu ≈ 1 s + 0,12 s × tokeny odpowiedzi; `BIELIK_TOKENY=400` → ok. 50 s;
  przy zimnym dysku dolicz rzędu 100 s (szacunek z 11B). `timeout 300` wystarcza z zapasem.

**Jak skrócić czas:** niższe `BIELIK_TOKENY` (najsilniejszy czynnik); krótszy `BIELIK_SYSTEM` (każde
~80 tokenów wejścia to ok. 1 s); wywołania jedno po drugim (pamięć podręczna dysku); ścisłe polecenia
„jedno zdanie”, „bez wyjaśnień”. Wątki nie pomagają (przepis 7).

**Jakość do poziomu marki:** wynik to szkic. Zawsze: `sh scripts/czysty-wynik.sh` (ucięcie) → korekta
(`languagetool`, `cspell`) → `typograf` (twarde spacje, cudzysłowy „”) → decyzja człowieka. Dla tekstu
na stronę główną Nexusa generuj kilka wariantów minitronem, a najlepszy dopracuj `bielik` (11B) albo
ręcznie. Przy znaczeniowych pomyłkach (przepis 5) generuj więcej wariantów i wybieraj.

**Typowe błędy i naprawa:**
| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty wynik, kod ≠ 0 | stderr wyciszony w nakładce | powtórz z `BIELIK_LOG=1 … 2> log.txt` i czytaj log |
| odpowiedź urwana w pół słowa | limit `BIELIK_TOKENY` | zwiększ limit; sprawdzaj `[end of text]` |
| „zignorował liczbę zdań” | 7B słabiej trzyma instrukcję | powtórz w `BIELIK_SYSTEM`, obniż `--temp` |
| JSON w innym kształcie | jw. | `jq -r '.. | strings'`, walidacja `jq` |
| bardzo wolno (≤1 tok/s) | wątki > 16 albo obciążony serwer | `BIELIK_WATKI=16` lub 8, uruchom później |
| pierwsze wywołanie trwa minuty | model czytany z zimnego dysku | wyższy `timeout`, kolejne wywołania od razu |
| odpowiedź na „poprzednie” pytanie nie ma sensu | brak historii | wklej historię do treści zapytania |
| polskie znaki zniekształcone | treść podana w innym kodowaniu | UTF-8 w wierszu poleceń |

**Limity:** okno kontekstu 4096 tokenów (prompt + odpowiedź); brak dostępu do sieci i faktów
bieżących; model może „halucynować” — nazwy firm, liczby i dane sprawdzaj; jedna instancja naraz
(ok. 5,5 GB RAM).

## 7. Łączenie z innymi programami

- **Szkic tekstu → redakcja:** `bielik-minitron` (warianty, przepisy 1, 5, 11) → `scripts/czysty-wynik.sh`
  → `languagetool`/`cspell` → `typograf` → `fog-pl` (zrozumiałość). Szczegóły w skillu `bielik`, sekcja 7.
- **Warianty szybko, finał starannie:** 10 haseł minitronem (`--temp 1.0`) → wybór 2–3 → dopracowanie
  modelem `bielik` 11B w jednym wywołaniu z podaną listą.
- **Tekst → lektor:** wynik → `piper` (natychmiast, przepis 14) albo lektor wysokiej jakości:
  `moss-tts` (klon głosu, ok. 2–6× dłużej niż nagranie), `chatterbox`, `python-lektor-voxcpm` → `ffmpeg-normalize`.
- **Dane strukturalne:** `--temp 0.3` + prośba o JSON → `jq` (przepis 15) → szablon strony, `srt`, CSV (`mlr`).
- **Frazy SEO na wejście:** `slowa-kluczowe`/`osadzenia-pl` → wpisanie fraz do zapytania → minitron.
- **Weryfikacja:** `BIELIK_LOG=1` (tempo, ucięcie przez liczbę `runs` = limit), `wc -w`, `jq`,
  `hunspell -d pl_PL -l`.

## 8. Licencja

- **Bielik Minitron 7B v3.0 Instruct** (SpeakLeash, ACK Cyfronet AGH): **Apache License 2.0** według
  karty modelu (`README-hf.md`, pole `license: apache-2.0`) — użycie komercyjne dozwolone.
- **llama.cpp**: MIT.
- Wygenerowany tekst można wykorzystywać komercyjnie; odpowiedzialność za prawdziwość i oryginalność
  treści (np. przypadkową zbieżność z cudzym hasłem reklamowym) spoczywa na użytkowniku — sprawdzaj
  nazwy i hasła przed publikacją (np. wyszukiwarką znaków towarowych).
