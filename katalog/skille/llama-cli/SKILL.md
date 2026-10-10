---
name: llama-cli
description: "Generuje tekst lokalnym modelem językowym GGUF na CPU serwera (llama.cpp 0.5.0-dev, polecenie llama-cli): jedna odpowiedź na prompt (-st), prompt systemowy (-sys), prompt z pliku (-f), limit tokenów, temperatura, bez API i bez wysyłania danych poza serwer; na dysku Bielik 11B, PLLuM 12B i EuroLLM 22B. Używaj zawsze, gdy trzeba zapytać lokalny model o dane, które nie mogą opuścić serwera, sprawdzić, jak model GGUF odpowiada po polsku, porównać modele albo zmierzyć ich szybkość przed wdrożeniem. Wiele zapytań do jednego modelu i API zgodne z OpenAI daje llama-server, pytania o obraz llama-mtmd-cli, gotowe teksty po polsku nakładki bielik i pllum."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie llama-cli; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0038
  program: llama-cli
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "0.5.0-dev (build 1, commit 308883b)"
---

# llama-cli

`llama-cli` wczytuje model GGUF i prowadzi rozmowę w terminalu albo — z `-st` — odpowiada raz
i kończy pracę. Każde wywołanie od nowa wczytuje model (kilkanaście sekund, kilka do kilkunastu GB
pamięci), więc nadaje się do pojedynczych pytań i prób, nie do obsługi wielu zapytań.

## Kiedy llama-cli, a kiedy inny program

| Zadanie | Program |
|---|---|
| jedno pytanie do lokalnego modelu, próba modelu, pomiar szybkości | `llama-cli` |
| wiele zapytań, API zgodne z OpenAI, osadzenia | `llama-server` (model wczytany raz) |
| pytanie o obraz | `llama-mtmd-cli` |
| tekst po polsku z czystym wyjściem | `bielik`, `pllum` |
| rozumowanie i praca samego agenta | model agenta — lokalne modele są wolniejsze i słabsze |

## Zasady i pułapki

1. **W skrypcie zawsze `-st`, `-n` i zewnętrzny `timeout`.** Bez `-st` program wchodzi w rozmowę
   i czeka na wejście bez końca. Opcji `-no-cnv` w tej wersji nie ma (`invalid argument`).
2. **Wyjście zawiera baner, listę poleceń, echo promptu i statystyki** (`[ Prompt: … | Generation: … ]`).
   Odpowiedź wyciągaj wzorcem albo użyj `bielik` lub `llama-server`, które zwracają sam tekst.
3. **Podawaj `-c`.** Domyślne `-c 0` bierze pełny kontekst modelu (dla Bielika 32k) i zajmuje
   wielokrotnie więcej pamięci; do krótkich pytań wystarczy 512–4096.
4. **Serwer jest współdzielony.** Jeden ciężki model naraz, `nice -n 10`, `-t 4`–`8`; sprawdź
   `free -g` przed modelem 22B.
5. **Model Bielik-Minitron 7B usunięto** z dysku; aktualna lista modeli i pomiary:
   `references/modele-i-opcje.md`.

## Przepisy

### Przepis 1: wersja i opcja jednej tury

```bash przepis
llama-cli --version 2>&1 | head -1
llama-cli --help 2>&1 | grep -o -- '-st,   --single-turn'
# oczekiwane: version: 0.5.0-dev
# oczekiwane: --single-turn
```

### Przepis 2: jedna odpowiedź Bielika 11B

```bash przepis
M=/danaco-nexus/danaco-programs/modele/tekst/bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf
timeout 280 nice -n 10 llama-cli -m "$M" -p 'Podaj stolicę Polski jednym słowem.' -n 8 -c 512 -st -t 4 --simple-io > odp.txt 2> log.txt
grep -o 'Warszawa' odp.txt | head -1
grep -o 'Generation: [0-9,]* t/s' odp.txt
# limit: 300
# oczekiwane: Warszawa
# oczekiwane: Generation:
```

### Przepis 3: prompt systemowy i prompt z pliku

```bash przepis
M=/danaco-nexus/danaco-programs/modele/tekst/bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf
printf 'Ile nóg ma pająk? Odpowiedz liczbą.\n' > pytanie.txt
timeout 280 nice -n 10 llama-cli -m "$M" -sys 'Odpowiadasz wyłącznie liczbą zapisaną cyframi.' -f pytanie.txt -n 6 -c 512 --temp 0.1 -st -t 4 --simple-io > odp.txt 2> log.txt
sed -n '/nóg ma pająk/,$p' odp.txt | grep -o '[0-9]\+' | head -1
# limit: 300
# oczekiwane: 8
```

### Przepis 4: -no-cnv nie istnieje w tej wersji

```bash przepis
{ llama-cli -m /brak.gguf -no-cnv -p test 2>&1 || true; } | grep -o 'invalid argument: -no-cnv'
# oczekiwane: invalid argument: -no-cnv
```

### Przepis 5: rozmowa w terminalu

```bash przepis-bez-uruchomienia
# powód: tryb rozmowy czeka na wejście człowieka i nie kończy się sam
llama-cli -m /danaco-nexus/danaco-programs/modele/tekst/pllum-12b-chat-2512-gguf/PLLuM-12B-chat-2512.i1-Q4_K_M.gguf -c 4096 -t 8
```

## Weryfikacja wyniku

| Co sprawdzasz | Jak |
|---|---|
| model się wczytał | brak `failed to load model` w wyjściu błędów, kod 0 |
| odpowiedź skończyła się sama | wywołanie wróciło przed `timeout` |
| szybkość | wiersz `[ Prompt: … t/s \| Generation: … t/s ]` |
| treść | przeczytaj odpowiedź; fakty, liczby i nazwy własne sprawdź u źródła |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/modele-i-opcje.md` | gdy wybierasz model, szacujesz czas i pamięć albo dobierasz opcje generowania |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-cli` · danaco-id-0038 · plik `SKILL.md`
