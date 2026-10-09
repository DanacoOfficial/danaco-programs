---
name: llama-cli
description: "llama-cli to wiersz poleceń silnika llama.cpp (0.5.0-dev) na CPU serwera Danaco: rozmowa i generowanie tekstu lokalnym modelem GGUF bez API i bez wysyłania danych poza serwer (na dysku Bielik 11B i 7B oraz PLLuM 12B w /danaco-nexus/danaco-programs/modele). Sięgaj po ten skill przy zleceniach: zapytaj lokalny model językowy, przetestuj model GGUF przed wdrożeniem, wygeneruj krótki tekst w skrypcie bez sieci, sprawdź polską gramatykę lub styl modelu. Opcja -st kończy po jednej odpowiedzi i jest obowiązkowa w skryptach. Do wielu zapytań do tego samego modelu używaj llama-server, do pytań o obraz llama-mtmd-cli, a do własnego rozumowania agenta modelu docelowego agenta, nie lokalnego modelu."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program llama-cli (llama.cpp): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-ai, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0038
  program: llama-cli
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "0.5.0-dev"
---

# llama-cli

`llama-cli` uruchamia model językowy w formacie GGUF na procesorze serwera i generuje tekst: jedną
odpowiedź na zadany prompt albo rozmowę w terminalu. Działa lokalnie, bez klucza API i bez sieci, więc
nadaje się do danych, które nie mogą opuścić serwera. To najprostszy sposób, żeby sprawdzić, jak
dany model odpowiada, zanim zostanie wpięty do aplikacji. Do wielu zapytań `llama-cli` jest
niewygodny, bo każde wywołanie od nowa wczytuje model z dysku do pamięci.

## Kiedy użyć llama-cli

- zapytanie do lokalnego modelu językowego bez wysyłania danych na zewnątrz;
- test modelu GGUF przed wdrożeniem: czy się wczytuje, jak odpowiada po polsku, jak szybko;
- krótka generacja tekstu w skrypcie bez sieci (jedno wywołanie, jedna odpowiedź);
- porównanie polskich modeli (Bielik, PLLuM) na tym samym poleceniu.

## Kiedy użyć innego programu

| Sytuacja | Program |
|---|---|
| Wiele zapytań do tego samego modelu, API zgodne z OpenAI, osadzenia | `llama-server` (model ładowany raz) |
| Pytania o obraz modelem wizyjnym z projektorem mmproj | `llama-mtmd-cli` |
| Odczyt tekstu z dokumentu | `ocr-vlm` albo `ocrmypdf` i `tesseract` |
| Własne rozumowanie agenta (analiza, kod, streszczenie dla agenta) | model docelowy agenta, nie lokalny model |
| Dedykowany polski model | skille `bielik` i `pllum` |

Lokalny model to funkcja produktu offline, a nie kanał myślenia agenta. Nie proponuj `llama-cli` jako
sposobu rozwiązywania zadań tekstowych agenta: lokalne modele są wolniejsze i słabsze od modelu
docelowego.

## Instalacja i ścieżki

| Co | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/llama-cli` |
| silnik | llama.cpp 0.5.0-dev, procesor (bez GPU) |
| modele tekstu | `/danaco-nexus/danaco-programs/modele/tekst/` |
| Bielik 11B v3 Instruct (Q4_K_M) | `/danaco-nexus/danaco-programs/modele/tekst/bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf` |
| Bielik-Minitron 7B v3 Instruct (Q5_K_M) | `/danaco-nexus/danaco-programs/modele/tekst/bielik-minitron-7b-v3-instruct-gguf/minitron-Bielik-7B-v3.0-Instruct-GGUF.Q5_K_M.gguf` |
| PLLuM 12B chat | katalog `/danaco-nexus/danaco-programs/modele/tekst/pllum-12b-chat-2512-gguf/` |
| rejestr | wpis `llama-cli`, dział ai, próba `llama-cli --version` |

Modele leżą w szafce tylko do odczytu. Wyniki zapisuj w `$TMPDIR` albo w katalogu projektu, nigdy w
`/danaco-nexus/danaco-programs`.

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-m <plik.gguf>` | model do wczytania |
| `-p '<tekst>'` | prompt |
| `-n <liczba>` | maksymalna liczba generowanych tokenów |
| `-c <liczba>` | rozmiar kontekstu w tokenach; zwiększa zużycie pamięci |
| `-t <liczba>` | liczba wątków procesora |
| `-st` | jedna tura: po jednej odpowiedzi program kończy pracę |
| `-no-cnv` | wyłącza tryb rozmowy, jak `-st` w skryptach |
| `--simple-io` | prosty tryb wejścia i wyjścia, lepszy w podprocesie |
| `--version` | wersja programu |

Pełna lista opcji jest w `llama-cli --help`. Nie dopisuj flag z pamięci: ta paczka zna tylko opcje
potwierdzone w źródłach. Szczegóły i dobór wartości: `references/opcje-generowania.md`.

## Najważniejsza pułapka: tryb rozmowy

Model instrukcyjny uruchomiony bez `-st` wchodzi w interaktywny czat i czeka na wejście z klawiatury.
W skrypcie lub podprocesie wypisuje wyłącznie znak zachęty `>` i nie kończy się nigdy: w teście
trwało to 81 sekund bez żadnego wyniku. W skryptach zawsze podawaj `-st` albo `-no-cnv`, dodaj `-n`
oraz zewnętrzny `timeout`.

## Przepisy sprawdzalne

Wersja programu jest dostępna:

```bash przepis
llama-cli --version >/dev/null 2>&1 && echo wersja-dostepna
# oczekiwane: wersja-dostepna
```

Pomoc programu zawiera opcję jednej tury:

```bash przepis
llama-cli --help > pomoc.txt 2>&1
grep -q -e '--single-turn' pomoc.txt && echo opcja-jest
# oczekiwane: opcja-jest
```

Jedna odpowiedź modelu Bielik-Minitron 7B na pytanie po polsku (przepis przeniesiony ze starego
skilla i dopasowany do wpisu rejestru):

```bash przepis
MODEL=/danaco-nexus/danaco-programs/modele/tekst/bielik-minitron-7b-v3-instruct-gguf/minitron-Bielik-7B-v3.0-Instruct-GGUF.Q5_K_M.gguf
timeout 280 nice -n 19 llama-cli -m "$MODEL" -p 'Wymień trzy stolice Europy.' -n 60 -st -t 8 --simple-io > odpowiedz.txt 2>/dev/null
test -s odpowiedz.txt && echo plik-utworzony
# limit: 300
# oczekiwane: plik-utworzony
```

Ta sama generacja z wyłączonym trybem rozmowy i małym kontekstem:

```bash przepis
MODEL=/danaco-nexus/danaco-programs/modele/tekst/bielik-minitron-7b-v3-instruct-gguf/minitron-Bielik-7B-v3.0-Instruct-GGUF.Q5_K_M.gguf
timeout 280 nice -n 19 llama-cli -m "$MODEL" -p 'Napisz jedno zdanie o Gdańsku.' -n 40 -c 512 -no-cnv -t 8 > odpowiedz.txt 2>/dev/null
test -s odpowiedz.txt && echo plik-utworzony
# limit: 300
# oczekiwane: plik-utworzony
```

Prompt zapisany w pliku z polskimi znakami i przekazany przez podstawienie:

```bash przepis
cat > prompt.txt <<'KONIEC'
Podaj jedno zdanie zaproszenia na wyprzedaż mebli ogrodowych. Użyj dopełniacza liczby mnogiej słowa „mebel”.
KONIEC
MODEL=/danaco-nexus/danaco-programs/modele/tekst/bielik-minitron-7b-v3-instruct-gguf/minitron-Bielik-7B-v3.0-Instruct-GGUF.Q5_K_M.gguf
timeout 280 nice -n 19 llama-cli -m "$MODEL" -p "$(cat prompt.txt)" -n 60 -st -t 8 --simple-io > odpowiedz.txt 2>/dev/null
test -s odpowiedz.txt && echo plik-utworzony
# limit: 300
# oczekiwane: plik-utworzony
```

Tryb rozmowy (bez `-st`) czeka na wejście z klawiatury, więc nie nadaje się do uruchomienia
automatycznego:

```bash przepis-bez-uruchomienia
# powód: tryb interaktywny czeka na wejście człowieka i nie kończy się sam
llama-cli -m /danaco-nexus/danaco-programs/modele/tekst/bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf -c 4096
```

Model PLLuM wymaga nazwy pliku, której źródła nie podają:

```bash przepis-bez-uruchomienia
# powód: dokładna nazwa pliku GGUF w katalogu pllum-12b-chat-2512-gguf nie jest potwierdzona w źródłach
llama-cli -m /danaco-nexus/danaco-programs/modele/tekst/pllum-12b-chat-2512-gguf/<plik>.gguf -p 'Napisz jedno zdanie o Gdańsku.' -n 80 -st
```

## Najczęstsze pułapki

- Brak `-st` albo `-no-cnv` w skrypcie: program czeka na wejście. Zawsze też `timeout`.
- Duże modele (12B) generują tylko kilka tokenów na sekundę; ogranicz `-n` i `-c`.
- Każde wywołanie wczytuje model od nowa. Dla powtarzalnej pracy użyj `llama-server`.
- Jeden ciężki model naraz: przed startem sprawdź wolną pamięć (`free -g`), a ciężkie procesy
  uruchamiaj z `nice -n 19` (i `ionice -c3`).
- Nie używaj lokalnego modelu do własnego rozumowania agenta.
- Polska gramatyka różni się między modelami: sprawdź model na swoim zadaniu
  (`references/modele-i-wydajnosc.md`).
- Nie diagnozuj programu i nie zgłaszaj jego usterek: wpis rejestru ma status „działa”.

## Weryfikacja wyniku

| Co sprawdzasz | Jak |
|---|---|
| program jest dostępny | `llama-cli --version` kończy się kodem 0 |
| model się wczytał i odpowiedział | plik z odpowiedzią jest niepusty |
| odpowiedź kończy się sama | wywołanie wróciło przed `timeout`, wynik nie jest samym znakiem `>` |
| odpowiedź jest po polsku i poprawna | przeczytaj tekst; poprawność merytoryczną ocenia człowiek |

## Licencja programu

`llama-cli` jest częścią llama.cpp na licencji MIT. Licencje modeli są odrębne: karty modeli Bielik,
PLLuM i pozostałych sprawdź przed użyciem wyniku w materiale dla klienta. Treść tej paczki należy do
Danaco Holding Group Sp. z o.o.

## Pliki paczki

- `references/opcje-generowania.md` — sięgnij, gdy dobierasz opcje wywołania, piszesz skrypt z `llama-cli` albo diagnozujesz zawieszenie w trybie rozmowy.
- `references/modele-i-wydajnosc.md` — sięgnij, gdy wybierasz model do zadania, szacujesz czas i pamięć albo porównujesz modele po polsku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-cli` · danaco-id-0038 · plik `SKILL.md`
