---
name: hyperfine
description: "Mierzy czas wykonania poleceń powłoki w wielu przebiegach z pełną statystyką (średnia, odchylenie σ, min, max) i porównuje kilka wariantów naraz, podając, który jest ile razy szybszy (hyperfine 1.20.0). Rozgrzewka, przygotowanie i sprzątanie między pomiarami, skan parametru, eksport do Markdown, JSON i CSV. Używaj zawsze, gdy zadanie brzmi: zmierz czas polecenia, porównaj wydajność dwóch podejść lub wersji, sprawdź, czy zmiana przyspieszyła, zbadaj wpływ parametru na czas, zbuduj tabelę wyników wydajności, a pojedynczy time nie wystarcza, bo wynik się waha."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie hyperfine; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1025
  program: hyperfine
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "1.20.0"
---

# hyperfine — rzetelny pomiar czasu wykonania poleceń

Pojedynczy `time polecenie` daje jeden pomiar, zafałszowany przez chwilowe obciążenie maszyny i stan
pamięci podręcznej. `hyperfine` uruchamia polecenie wielokrotnie, liczy średnią i odchylenie
standardowe (σ), wykrywa obserwacje odstające i porównuje warianty. Ma to znaczenie zwłaszcza na
współdzielonym serwerze: duże σ to sygnał interferencji innych procesów, a nie właściwości polecenia.

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| pomiar i porównanie czasu poleceń powłoki | `hyperfine` |
| obciążenie usługi HTTP (żądania na sekundę) | `k6`, `autocannon`, `locust` |
| profilowanie, gdzie program traci czas w środku | profilery z działu kod |
| jeden szybki pomiar bez statystyki | `/usr/bin/time` |

## 2. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-w, --warmup N` | N przebiegów rozgrzewki przed pomiarem (wypełnia bufory) |
| `-r, --runs N` | dokładnie N przebiegów (bez adaptacji) |
| `-m, --min-runs N` | minimum przebiegów; może zrobić więcej |
| `-N`, `-S none` | bez powłoki pośredniczącej; dla poleceń rzędu mikrosekund |
| `-p, --prepare CMD` | polecenie przed każdym przebiegiem (czyszczenie stanu) |
| `-s, --setup CMD` | polecenie raz przed serią (np. kompilacja) |
| `-P, --parameter-scan VAR MIN MAX` | seria pomiarów z `{VAR}` w zakresie |
| `-L, --parameter-list VAR A,B,C` | seria z `{VAR}` z listy |
| `-i, --ignore-failure` | nie traktuj niezerowego kodu jako błędu |
| `--export-{markdown,json,csv} PLIK` | zapis wyników |
| `--style basic` | bez kolorów, do logów CI |

## 3. Zasady pracy na serwerze

- Eksporty i dane testowe kieruj do `$TMPDIR` albo katalogu projektu, nigdy do `~` ani do
  `/danaco-nexus/danaco-programs`.
- Polecenie tworzące pliki czyść przez `--prepare`, inaczej drugi przebieg mierzy nadpisanie zamiast
  tworzenia.
- Dla drogich poleceń ograniczaj `-r`, bo seria przebiegów obciąża współdzielony procesor.
- Wszystkie porównywane warianty mierz w tych samych warunkach (wszystkie przez powłokę albo
  wszystkie z `-N`).

## 4. Interpretacja wyniku

`Time (mean ± σ)` — liczy się relacja σ do średniej: σ rzędu kilku procent to pomiar stabilny, σ
rzędu kilkudziesięciu procent to pomiar zaszumiony (zwykle interferencja). W sekcji `Summary`
porównanie `1.99 ± 0.01 times faster` jest wiarygodne, bo niepewność jest dużo mniejsza niż różnica;
gdy niepewność jest porównywalna z różnicą (`1.05 ± 0.20`), warianty są nierozróżnialne — nie
ogłaszaj zwycięzcy, powtórz pomiar z większą liczbą przebiegów.

## 5. Przepisy

Uruchamiaj w pustym katalogu.

### Przepis 1: wersja

```bash przepis
hyperfine --version
# oczekiwane: hyperfine 1.20.0
```

### Przepis 2: porównanie dwóch poleceń i eksport JSON

```bash przepis
hyperfine --warmup 1 -r 5 --export-json wynik.json 'sleep 0.01' 'sleep 0.02' >/dev/null
python3 -c "import json;print('wyniki=%d'%len(json.load(open('wynik.json'))['results']))"
# oczekiwane: wyniki=2
```

Plik JSON zawiera dla każdego wariantu `mean`, `stddev`, `median`, `min`, `max`, surowe `times`
i `memory_usage_byte` — dane do własnego wykresu albo percentyli.

### Przepis 3: eksport tabeli Markdown do dokumentacji

```bash przepis
hyperfine -N -r 3 --export-markdown wynik.md 'true' >/dev/null
grep -qi 'Command' wynik.md && echo tabela-markdown-gotowa
# oczekiwane: tabela-markdown-gotowa
```

### Przepis 4: skan parametru liczbowego

```bash przepis
LC_ALL=C hyperfine -m 3 -P n 1 3 'sleep 0.0{n}' 2>&1 | grep -c 'Benchmark'
# oczekiwane: 3
```

Jedno polecenie zamiast pętli: `{n}` przyjmuje kolejno 1, 2, 3, a `hyperfine` liczy porównanie
względne. Dla wariantów nienumerycznych służy `-L nazwa A,B,C`.

### Przepis 5: dokładna liczba przebiegów dla porównywalnych serii

```bash przepis
hyperfine -N -r 7 --export-json seria.json 'true' >/dev/null
python3 -c "import json;print('przebiegi=%d'%len(json.load(open('seria.json'))['results'][0]['times']))"
# oczekiwane: przebiegi=7
```

`-r N` wymusza dokładnie N przebiegów (nie minimum), więc pomiar przed i po zmianie ma tę samą
liczbę prób i jest porównywalny.

## 6. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| przy `-m 5` wykonało kilkadziesiąt przebiegów | `-m` to minimum, hyperfine dobiera do pewności | `-r N` dla dokładnie N |
| ostrzeżenie o zbyt krótkim czasie | polecenie poniżej kilku ms, dominuje narzut powłoki | `-N` (bez powłoki) |
| hyperfine przerywa z błędem | mierzone polecenie zwraca kod ≠ 0 (np. `grep` bez trafienia) | `-i` |
| drugi przebieg inny niż pierwszy | polecenie tworzy stan niezczyszczony między przebiegami | `--prepare` albo `--warmup` |
| `Permission denied` przy eksporcie | zapis do `~` | eksportuj do `$TMPDIR` lub projektu |

## 7. Weryfikacja wyniku

1. `hyperfine --version` wypisuje 1.20.0.
2. Dla porównania σ jest mała względem średniej, a niepewność w `Summary` mniejsza niż różnica.
3. Eksport JSON ma tyle wpisów `results`, ile wariantów; `times` ma tyle elementów, ile przebiegów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperfine` · danaco-id-1025 · plik `SKILL.md`
