---
name: autocannon
description: "Szybki test obciążeniowy jednego adresu HTTP lub HTTPS bez pisania scenariusza: liczba połączeń -c, czas -d, pipelining, metoda, nagłówki i treść żądania; wynik to żądania na sekundę, opóźnienia p50–p99, przepustowość oraz --json (autocannon 8.0.0, Node). Używaj, gdy pada: test obciążeniowy endpointu API, ile żądań na sekundę wytrzyma serwer, porównaj opóźnienia p99 przed i po optymalizacji. Scenariusze wielokrokowe z etapami i progami prowadzi k6, scenariusz w Pythonie locust, a porównanie czasu poleceń hyperfine. Obciążaj wyłącznie własne usługi."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie autocannon; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1002
  program: autocannon
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "8.0.0"
---

# autocannon — szybki benchmark HTTP jednego adresu

autocannon obciąża jeden adres HTTP(S) wieloma równoległymi połączeniami i podaje żądania na sekundę,
percentyle opóźnień i przepustowość. Nie wymaga scenariusza — to najszybszy sposób zmierzenia
pojedynczego endpointu. Obciążaj wyłącznie własne, lokalne usługi.

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| szybki benchmark jednego adresu bez scenariusza | `autocannon` |
| scenariusz wielokrokowy, etapy, progi | `k6` |
| scenariusz obciążenia w Pythonie | `locust` |
| porównanie czasu poleceń powłoki | `hyperfine` |

## 2. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-c N` | liczba równoległych połączeń (domyślnie 10) |
| `-d N` | czas trwania w sekundach (domyślnie 10) |
| `-p N` | pipelining — ile żądań na połączenie bez czekania |
| `-m METODA`, `-H "Nagłówek: wartość"`, `-b treść` | metoda, nagłówki, treść żądania |
| `--json` | wynik maszynowy na stdout (tabela i pasek postępu idą na stderr) |
| `-a N` | zatrzymaj po N żądaniach zamiast po czasie |

## 3. Praca na serwerze

- Zaczynaj od `-c 5 -d 5` na słabym serwerze deweloperskim; domyślne 10 połączeń przez 10 s może go
  przeciążyć.
- `--json` wypisuje wynik na stdout, a tabelę i pasek postępu na stderr — przekierowuj je osobno
  (`--json > wynik.json`).
- Obciążanie cudzych usług jest niedopuszczalne — tylko własne cele i `127.0.0.1`.

## 4. Przepisy

Uruchamiaj w pustym katalogu. Skrypt `obciaz-autocannon.sh` startuje lokalny serwer HTTP na
`127.0.0.1`, uruchamia autocannon z podanymi argumentami i zatrzymuje serwer.

### Przepis 1: wersja

```bash przepis
autocannon --version 2>&1 | head -1
# oczekiwane: 8.0.0
```

### Przepis 2: obciążenie lokalnego serwera

```bash przepis
bash $SKILL_DIR/scripts/obciaz-autocannon.sh -c 2 -d 2 > wynik.txt 2>&1 || true
grep -qiE 'Req/Sec|requests in' wynik.txt && echo obciazenie-ok
# oczekiwane: obciazenie-ok
# limit: 120
```

### Przepis 3: wynik maszynowy JSON

```bash przepis
bash $SKILL_DIR/scripts/obciaz-autocannon.sh --json -c 2 -d 2 > wynik.json 2>/dev/null || true
grep -q '"requests"' wynik.json && echo json-ok
# oczekiwane: json-ok
# limit: 120
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| serwer deweloperski pada pod testem | domyślnie 10 połączeń przez 10 s | zacznij od `-c 5 -d 5` |
| `--json` miesza się z tabelą | tabela idzie na stderr | `--json > plik.json` i osobno stderr |
| wyniki skaczą | obciążenie współdzielonego serwera | powtórz pomiar, cel lokalny |
| wysoka liczba błędów | serwer odrzuca połączenia | zmniejsz `-c`, sprawdź limity serwera |

## 6. Weryfikacja wyniku

1. `autocannon --version` wypisuje 8.0.0.
2. Wynik zawiera żądania na sekundę, percentyle opóźnień (p50–p99) i przepustowość.
3. Pole `non2xx`/błędów w `--json` powinno być zerowe dla sprawnego endpointu.

## 7. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/obciaz-autocannon.sh` | gdy chcesz uruchomić autocannon przeciw jednorazowemu lokalnemu serwerowi HTTP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `autocannon` · danaco-id-1002 · plik `SKILL.md`
