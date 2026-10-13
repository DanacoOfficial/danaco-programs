---
name: gpt-oss
description: "Odpowiada lokalnie modelem gpt-oss-20b albo gpt-oss-120b (MXFP4, llama.cpp na CPU, bez chmury i klucza): zadania po polsku, odpowiedź z kontekstu, ekstrakcja do JSON, korekta, streszczenie, arytmetyka z rozumowaniem w tle. Model MoE (3,6 mld parametrów aktywnych) generuje 6 do 9 tokenów na sekundę, 2 do 3 razy szybciej niż Bielik 11B, a na siedmiu zadaniach po polsku nie popełnił poważnego błędu. Wariant 120b (GPTOSS_MODEL=120b, plik 59 GB, RSS do 99 GB) daje poprawną polszczyznę z diakrytykami i dobrymi hasłami przy tym samym tempie. Używaj, gdy treść nie może opuścić serwera, a liczy się poprawność i tempo; do haseł i stylu polskiego sprawdź też bielik."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie gpt-oss; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1280
  program: gpt-oss
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "gpt-oss-20b i gpt-oss-120b MXFP4"
---

# gpt-oss

`gpt-oss` to nakładka na `llama-completion` z modelem gpt-oss-20b (21 mld parametrów, 3,6 mld aktywnych na token, wagi MXFP4, 12,1 GB); zmienna `GPTOSS_MODEL=120b` wybiera
gpt-oss-120b (117 mld parametrów, 5,1 mld aktywnych, MXFP4, 63,4 GB). Model rozumuje przed odpowiedzią
w osobnym kanale; nakładka składa prompt w formacie Harmony, a na wyjście przekazuje wyłącznie odpowiedź końcową. Dane nie opuszczają serwera.

## Który model lokalny

Zmierzone 10.10.2026 na siedmiu zadaniach po polsku (`assets/zadania-polskie.json`), 16 wątków, serwer obciążony (load 20–95):

| Model | Generowanie (llama-bench) | Zadań bez poważnego błędu z 7 | Mocna strona |
|---|---|---|---|
| `gpt-oss` (gpt-oss-20b) | 8,6 tok/s | 7 | poprawność, liczby, JSON, kontekst, tempo |
| `GPTOSS_MODEL=120b` (gpt-oss-120b) | 1,9–8,3 tok/s na zadaniach (llama-bench przy load 70: 1,1) | 7, bez błędów diakrytyków | najlepsza polszczyzna z lokalnych modeli ogólnych, hasła, RSS do 99 GB |
| `qwen3` (Qwen3-30B-A3B) | 12,5 tok/s | 5 | najwyższe tempo, tryb myślenia |
| `bielik` (Bielik 11B v3) | 3,1 tok/s | 7 | idiom i styl polski, hasła |
| `pllum` (PLLuM 12B) | 2,7 tok/s | 5 | formalny język urzędowy |

Wybór: hasła i redakcja polska — `bielik` albo `GPTOSS_MODEL=120b`, gdy jest 70 GB wolnej pamięci; odpowiedzi z kontekstu, liczby, ekstrakcja danych, streszczenia — `gpt-oss`; najwyższe tempo albo myślenie krok po kroku — `qwen3`.

## Wywołanie

```bash
gpt-oss "TREŚĆ ZAPYTANIA" [opcje llama-completion, np. --temp 0.1]
```

| Zmienna | Znaczenie | Domyślnie |
|---|---|---|
| `GPTOSS_MODEL` | `20b` albo `120b` (63,4 GB; polecenie odmawia z kodem 2, gdy dostępnej pamięci jest poniżej 70 GB) | `20b` |
| `GPTOSS_SYSTEM` | instrukcje dla modelu (rola `developer`) | poprawna polszczyzna, zwięźle |
| `GPTOSS_ROZUMOWANIE` | poziom rozumowania `low`, `medium`, `high` | `low` |
| `GPTOSS_TOKENY` | limit tokenów razem z rozumowaniem | 900 |
| `GPTOSS_WATKI` | wątki CPU | 16 — na współdzielonym serwerze ustaw 8 |
| `GPTOSS_KONTEKST` | rozmiar kontekstu w tokenach | 8192 |
| `GPTOSS_MYSLENIE` | `1` — rozumowanie modelu na stderr | wyłączone |
| `GPTOSS_LOG` | `1` — dziennik llama.cpp na stderr | wyłączony |

Modele: `/danaco-nexus/danaco-programs/modele/tekst/gpt-oss-20b-gguf/gpt-oss-20b-MXFP4.gguf` i `/danaco-nexus/danaco-programs/modele/tekst/gpt-oss-120b-gguf/gpt-oss-120b-MXFP4.gguf`. Gdy limit skończy się przed odpowiedzią końcową, polecenie wypisuje komunikat na stderr
i kończy się kodem 1; zwiększ `GPTOSS_TOKENY`.

## Zasady i pułapki

1. **Pamięć 22 GB w szczycie dla 20b, do 99 GB RSS dla 120b** (zmierzone, w tym zmapowany plik 59 GB), jeden proces gpt-oss naraz; pierwsze wczytanie po przerwie trwa do kilku minut (120b: do 3 minut z dysku), potem kilka sekund. Sprawdź `free -g` i `cat /proc/loadavg`.
2. **Pisownia znaków diakrytycznych w 20b bywa zaburzona** (w 120b nie zaobserwowano). W teście zdanie o Wiśle wyszło z „Wiśla”. Wynik z nazwami własnymi sprawdź `hunspell` i okiem.
3. **Rozumowanie liczy się do limitu.** Przy `low` zadania z testu zużywały 40–170 tokenów razem z rozumowaniem, ale trudne zadanie na `high` potrzebuje 1000 i więcej; limit 900 domyślnie wystarcza do krótkich zadań.
4. **JSON żądaj w instrukcjach.** Z `GPTOSS_SYSTEM="Zwracasz wyłącznie poprawny JSON, bez ogrodzeń markdown."` wynik jest czysty; bez tego model owija JSON w ogrodzenie markdown. Opcji `--json-schema` z tym modelem nie stosuj: wymusza ona format całego wyjścia, w tym kanału rozumowania.
5. **Fakty podawaj w kontekście.** Z instrukcją „odpowiadasz wyłącznie na podstawie kontekstu” model odpowiedział „brak informacji” na pytanie bez pokrycia w tekście.
6. **Styl bywa urzędowy i sztywny.** Hasła i teksty z charakterem pisz w `bielik`; `gpt-oss` użyj do treści faktograficznej.
7. Każde wywołanie to nowa rozmowa; historię wklejaj w treść zapytania.

## Przepisy

Przepisy 2–5 wczytują model (12 GB) i liczą na 8 wątkach.

### Przepis 1: ściągawka bez wczytywania modelu

```bash przepis
gpt-oss --help > pomoc.txt
grep -o 'GPTOSS_ROZUMOWANIE' pomoc.txt
# oczekiwane: GPTOSS_ROZUMOWANIE
```

### Przepis 2: odpowiedź wyłącznie z kontekstu

```bash przepis
env GPTOSS_WATKI=8 GPTOSS_TOKENY=400 GPTOSS_SYSTEM="Odpowiadasz wyłącznie na podstawie kontekstu. Gdy brak informacji, napisz: brak informacji." \
  nice -n 10 timeout 400 gpt-oss "Kontekst: Kawiarnia otwiera się o ósmej. Pytanie: O której kawiarnia się otwiera?" --temp 0.1 > odp.txt
grep -o 'ósm[a-z]*' odp.txt | head -1
# limit: 500
# oczekiwane: ósm
```

### Przepis 3: ekstrakcja do JSON

```bash przepis
env GPTOSS_WATKI=8 GPTOSS_TOKENY=600 GPTOSS_SYSTEM="Zwracasz wyłącznie poprawny JSON, bez ogrodzeń markdown." \
  nice -n 10 timeout 400 gpt-oss "Wyodrębnij pola stanowisko, miasto, stawka_godzinowa (liczba) z ogłoszenia: Szukamy kierowcy kat. C do Gdańska, stawka 32 zł za godzinę, umowa o pracę." --temp 0.1 > wynik.json
jq -r '.miasto' wynik.json
# limit: 500
# oczekiwane: Gdańsk
```

### Przepis 4: rozumowanie modelu na stderr

```bash przepis
env GPTOSS_WATKI=8 GPTOSS_MYSLENIE=1 GPTOSS_ROZUMOWANIE=medium nice -n 10 timeout 400 gpt-oss "Sklep sprzedaje długopisy po 3,50 zł, przy 10 sztukach i więcej daje 15% rabatu na całość. Ania kupiła 12 długopisów i zapłaciła 50 zł. Ile reszty dostała? Podaj wynik." > odp.txt 2> rozumowanie.txt
cat odp.txt
grep -qE '35[.,]70?' rozumowanie.txt && echo "rozumowanie liczy kwotę 35,70"
# limit: 500
# oczekiwane: 14,30
# oczekiwane: rozumowanie liczy kwotę 35,70
```

### Przepis 5: limit wyczerpany przed odpowiedzią

```bash przepis
kod=0
env GPTOSS_WATKI=8 GPTOSS_TOKENY=20 nice -n 10 timeout 400 gpt-oss "Opisz Wisłę w pięciu zdaniach." > odp.txt 2> blad.txt || kod=$?
echo "kod=$kod"
cat blad.txt
# limit: 500
# oczekiwane: kod=1
# oczekiwane: brak odpowiedzi koncowej
```

### Przepis 6: model 120b

```bash przepis-bez-uruchomienia
# powód: wczytuje 63 GB i wymaga 70 GB wolnej pamięci; serwer współdzielony, jeden ciężki model naraz
env GPTOSS_MODEL=120b GPTOSS_WATKI=16 GPTOSS_TOKENY=600 nice -n 10 gpt-oss "Napisz trzy hasła reklamowe dla piekarni rzemieślniczej z Krakowa, do ośmiu słów każde."
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/porownaj-zadania.py` | gdy porównujesz model z innym na siedmiu zadaniach po polsku przez `llama-server` |
| `assets/zadania-polskie.json` | zadania do porównania modeli (wejście dla `porownaj-zadania.py`) |
| `references/wyniki-na-zadaniach.md` | gdy chcesz zobaczyć odpowiedzi, tempo na każdym zadaniu i porównanie z Bielikiem, PLLuM i Qwen3 |
| `references/rozumowanie-i-limity.md` | gdy dobierasz poziom rozumowania, limit tokenów, kontekst i pamięć |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gpt-oss` · danaco-id-1280 · plik `SKILL.md`
