---
name: qwen3
description: "Odpowiada lokalnie modelem Qwen3-30B-A3B (GGUF Q4_K_M, llama.cpp na CPU, bez chmury i klucza): zadania po polsku, ekstrakcja do JSON ze schematem, streszczenia, kod, rozumowanie w trybie myślenia. Model MoE aktywuje 3 mld parametrów na token, więc generuje około 10 tokenów na sekundę, czyli 3 do 4 razy szybciej niż Bielik 11B i PLLuM 12B. Używaj, gdy treść nie może opuścić serwera, a potrzebna jest odpowiedź dłuższa niż hasło albo tryb myślenia. Dla polszczyzny redakcyjnej sprawdź też bielik i gpt-oss."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie qwen3; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1278
  program: qwen3
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "Qwen3-30B-A3B Q4_K_M"
---

# qwen3

`qwen3` to nakładka na `llama-completion` z modelem Qwen3-30B-A3B w kwantyzacji Q4_K_M (18,6 GB). Model ma 30,5 mld parametrów, ale na każdy token
liczy tylko 3 mld (mieszanka ekspertów), dlatego na procesorze generuje około 10 tokenów na sekundę przy 16 wątkach. Dane nie opuszczają serwera.
Nakładka buduje prompt ChatML i domyślnie wyłącza tryb myślenia; `QWEN3_MYSLENIE=1` włącza go.

## Który model lokalny

Zmierzone 10.10.2026 na tych samych siedmiu zadaniach po polsku (`assets/zadania-polskie.json`), 16 wątków, serwer obciążony (load 20–95):

| Model | Generowanie (llama-bench) | Poprawnych zadań z 7 | Mocna strona |
|---|---|---|---|
| `qwen3` (Qwen3-30B-A3B) | 12,5 tok/s | 5 | tempo, arytmetyka, tryb myślenia, kod |
| `gpt-oss` (gpt-oss-20b) | 8,6 tok/s | 7 | poprawność na tym zestawie, rozumowanie w tle |
| `gpt-oss` z `GPTOSS_MODEL=120b` | 1,9–8,3 tok/s | 7 | najlepsza polszczyzna z modeli ogólnych, RSS do 99 GB |
| `bielik` (Bielik 11B v3) | 3,1 tok/s | 7 | idiom i styl polski, hasła |
| `pllum` (PLLuM 12B) | 2,7 tok/s | 5 | formalny język urzędowy |

Wybór: tekst reklamowy i redakcja polska — `bielik`; zadanie z kontekstem, liczbami albo JSON przy dużej liczbie zapytań — `qwen3` lub `gpt-oss`; zadanie wymagające
myślenia krok po kroku — `qwen3` z `QWEN3_MYSLENIE=1`. Szczegóły i błędy każdego modelu: `references/porownanie-polskie-zadania.md`.

## Wywołanie

```bash
qwen3 "TREŚĆ ZAPYTANIA" [opcje llama-completion, np. --temp 0.1 --json-schema '{…}']
```

| Zmienna | Znaczenie | Domyślnie |
|---|---|---|
| `QWEN3_SYSTEM` | prompt systemowy | neutralny asystent po polsku |
| `QWEN3_TOKENY` | limit długości odpowiedzi (w trybie myślenia wlicza rozumowanie) | 600 |
| `QWEN3_WATKI` | wątki CPU | 16 — na współdzielonym serwerze ustaw 8 |
| `QWEN3_KONTEKST` | rozmiar kontekstu w tokenach | 8192 |
| `QWEN3_MYSLENIE` | `1` — blok `<think>` z rozumowaniem przed odpowiedzią | wyłączone |
| `QWEN3_LOG` | `1` — dziennik llama.cpp na stderr | wyłączony |

Model: `/danaco-nexus/danaco-programs/modele/tekst/qwen3-30b-a3b-gguf/Qwen3-30B-A3B-Q4_K_M.gguf`. Wiele zapytań pod rząd: `llama-server` z tym samym plikiem i opcją `--jinja`;
tryb bez myślenia ustawia wtedy pole żądania `chat_template_kwargs` z `enable_thinking` równym `false`.

## Zasady i pułapki

1. **Pamięć: 33 GB w szczycie** (zmierzone), więc jeden proces tego modelu naraz; sprawdź `free -g`. Pierwsze wczytanie po przerwie 20–60 s, kolejne kilka sekund.
2. **Tryb myślenia jest drogi.** Proste zadanie (pociąg dogania pociąg) zużyło ponad 1000 tokenów rozumowania, 249 s. Ustaw `QWEN3_TOKENY` na 2000–3000
   i sprawdź wynik `scripts/czysta-odpowiedz.py` — kod 3 oznacza, że limit skończył się w rozumowaniu i odpowiedzi nie ma. Rozumowanie jest po angielsku.
3. **Bez myślenia model czasem źle rozumie polecenie.** W teście „formalny akapit oferty” napisał ogłoszenie szkoły zamiast oferty firmy transportowej. Polecenie formułuj
   wprost (kto, do kogo, co oferuje) i czytaj wynik.
4. **Wartości w JSON bywają odmienione** („hybrydową”, „niemieckiego”). Podaj w schemacie `enum` albo w poleceniu: „wartości w mianowniku”.
5. **Korekta zmienia słowa.** Przy poleceniu „nie dodawaj nowych zdań” zamienił „dopełnione” na „uzupełnione”. Porównaj wynik z oryginałem; do korekty lepszy `bielik`.
6. **Limit ucina bez ostrzeżenia.** Brak ` [end of text]` na końcu oznacza ucięcie; `scripts/czysta-odpowiedz.py` zwraca wtedy kod 2.
7. **Fakty podawaj w kontekście.** Z poleceniem „odpowiadasz wyłącznie na podstawie kontekstu” model poprawnie odpowiedział „brak informacji”; bez kontekstu zmyśla.
8. Wyjście zaczyna się pustymi wierszami; `scripts/czysta-odpowiedz.py` je usuwa.

## Przepisy

Przepisy 2, 3 i 5 wczytują model (18,6 GB) i liczą na 8 wątkach.

### Przepis 1: ściągawka bez wczytywania modelu

```bash przepis
qwen3 --help > pomoc.txt
grep -o 'QWEN3_MYSLENIE' pomoc.txt
# oczekiwane: QWEN3_MYSLENIE
```

### Przepis 2: odpowiedź wyłącznie z kontekstu

```bash przepis
env QWEN3_WATKI=8 QWEN3_TOKENY=60 QWEN3_SYSTEM="Odpowiadasz wyłącznie na podstawie kontekstu. Gdy brak informacji, napisz: brak informacji."   nice -n 10 timeout 300 qwen3 "Kontekst: Kawiarnia otwiera się o ósmej. Pytanie: O której kawiarnia się otwiera?" --temp 0.1 > odp.txt
python3 "$SKILL_DIR/scripts/czysta-odpowiedz.py" odp.txt > czysta.txt
grep -o 'ósm[a-z]*' czysta.txt | head -1
# limit: 400
# oczekiwane: ósm
```

### Przepis 3: ekstrakcja do JSON ze schematem

```bash przepis
env QWEN3_WATKI=8 QWEN3_TOKENY=150 nice -n 10 timeout 300 qwen3 "Wyodrębnij dane z ogłoszenia. Ogłoszenie: Szukamy kierowcy kat. C do Gdańska, stawka 32 zł za godzinę, umowa o pracę."   --temp 0.1 --json-schema '{"type":"object","properties":{"stanowisko":{"type":"string"},"miasto":{"type":"string"},"stawka_godzinowa":{"type":"number"}},"required":["stanowisko","miasto","stawka_godzinowa"]}' > json.txt
python3 "$SKILL_DIR/scripts/czysta-odpowiedz.py" json.txt > czysty.json
jq -r '.miasto' czysty.json
# limit: 400
# oczekiwane: Gdańsk
```

### Przepis 4: czyszczenie wyjścia z trybu myślenia

```bash przepis
printf '\n<think>\nIle to 17 razy 23? 340 + 51 = 391.\n</think>\n\n391 [end of text]\n' > surowe.txt
python3 "$SKILL_DIR/scripts/czysta-odpowiedz.py" surowe.txt
python3 "$SKILL_DIR/scripts/czysta-odpowiedz.py" surowe.txt --myslenie
# oczekiwane: 391
# oczekiwane: 340 + 51
```

### Przepis 5: tryb myślenia

```bash przepis
env QWEN3_WATKI=8 QWEN3_MYSLENIE=1 QWEN3_TOKENY=1500 nice -n 10 timeout 400 qwen3 "Ile to jest 17 razy 23? Podaj tylko wynik." --temp 0.6 > surowe.txt
python3 "$SKILL_DIR/scripts/czysta-odpowiedz.py" surowe.txt
# limit: 500
# oczekiwane: 391
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/czysta-odpowiedz.py` | po każdym wywołaniu: usuwa `<think>` i znacznik końca, kod 2 przy ucięciu, kod 3 przy ucięciu w rozumowaniu |
| `scripts/porownaj-zadania.py` | gdy porównujesz model z innym na siedmiu zadaniach po polsku przez `llama-server` |
| `assets/zadania-polskie.json` | zadania do porównania modeli (wejście dla `porownaj-zadania.py`) |
| `references/porownanie-polskie-zadania.md` | gdy wybierasz model do zadania po polsku: odpowiedzi, błędy, tempo każdego z czterech modeli |
| `references/tryb-myslenia-i-parametry.md` | gdy ustawiasz tryb myślenia, próbkowanie, kontekst, pamięć i czas |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qwen3` · danaco-id-1278 · plik `SKILL.md`
