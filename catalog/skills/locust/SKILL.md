---
name: locust
description: "Locust 2.46.6 wykonuje testy obciążeniowe HTTP opisane w Pythonie (locustfile): użytkownicy z zadaniami o wagach, logowanie, sekwencje, własne kryteria sukcesu, narastanie obciążenia, tryb --headless do CI, raporty CSV, JSON i HTML oraz kod wyjścia przy błędach. Używaj zawsze, gdy trzeba sprawdzić, ile równoczesnych użytkowników wytrzyma własny serwis lub API, zmierzyć percentyle czasu odpowiedzi, ustawić próg wydajności w CI albo zasymulować scenariusz z logiką. Obciążaj tylko własne usługi. Prosty skrypt JavaScript to k6, jeden adres bez scenariusza to autocannon."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1036
  program: locust
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "2.46.6"
---

# locust

Locust opisuje obciążenie jako klasy użytkowników z zadaniami w Pythonie. Każdy wirtualny użytkownik wykonuje
zadania w pętli, a Locust mierzy czasy odpowiedzi i błędy. Wynik testu jest wiarygodny tylko wtedy, gdy
scenariusz przypomina prawdziwy ruch, kryterium sukcesu jest jawne, a maszyna z generatorem obciążenia nie
jest wąskim gardłem. Ten plik uczy tych trzech rzeczy i podaje gotowe narzędzia do progów w CI.

Obciążaj wyłącznie własne usługi i środowiska testowe; zaczynaj od małej liczby użytkowników.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `locust` 2.46.6 w środowisku `python-analiza-kodu` (Python 3.13, gevent 26.9) |
| `FastHttpUser` | dostępny (`geventhttpclient` 2.5.0): szybszy klient przy tysiącach żądań na sekundę |
| bez `--headless` | panel WWW na porcie 8089 i czekanie bez końca; w zadaniach zawsze `--headless -t CZAS` |
| generator i cel na jednym serwerze | wspólny procesor: wyniki mierzą też generator, więc liczby traktuj względnie |
| kod wyjścia | 0; z `--exit-code-on-error N` kod N, gdy były błędy żądań |
| `--json-file X` | zapisuje `X.json` (dopisuje `.json`) i wyłącza tabelę na stdout |

## Zasady dobrego testu

1. **Scenariusz z prawdziwego ruchu**: proporcje zadań (`@task(3)`) wynikają z logów lub analityki, a nie z zgadywania.
2. **Czas namysłu** (`wait_time = between(1, 3)`): bez niego jeden użytkownik generuje setki żądań na sekundę, więc `-u 50`
   nie oznacza 50 osób. Zacznij od tego, ile żądań na sekundę ma robić prawdziwy użytkownik.
3. **Jawne kryterium sukcesu** (`catch_response=True`): kod 200 nie dowodzi poprawnej treści; sprawdzaj pole lub fragment odpowiedzi.
4. **Rozgrzewka i narastanie**: `-r` małe (np. 2–5 na sekundę), pierwsze sekundy odrzuć (`--reset-stats`).
5. **Progi na percentylach** (p95, p99) i odsetku błędów, nie na średniej: średnia ukrywa ogony opóźnień.
6. **Generator nie jest wąskim gardłem**: gdy procesor generatora przekracza ok. 80%, dodaj `--processes N` (najwyżej 4 na wspólnym serwerze) albo `FastHttpUser`.

## Droga pracy

1. Napisz `locustfile.py` według `assets/locustfile-wzor.py`.
2. Uruchom krótki test: `scripts/obciaz-locust.sh locustfile.py --users 5 --czas 10s` (bez `--host` startuje lokalny serwer próbny).
3. Zwiększaj obciążenie krokami, aż p95 przekroczy próg lub pojawią się błędy; zapisz punkt przełamania.
4. Progi w CI: `scripts/progi.py wyniki/locust --p95 300 --bledy 1`.
5. Zachowaj `*_stats.csv` i `report.html` jako dowód.

## Przepisy

### Wersja

```bash przepis
locust --version | head -1 | cut -d' ' -f1,2
# oczekiwane: locust 2.46.6
```

### Obciążenie lokalnego serwera próbnego z raportem

```bash przepis
cp "$SKILL_DIR/assets/locustfile-wzor.py" locustfile.py
bash "$SKILL_DIR/scripts/obciaz-locust.sh" locustfile.py --users 3 --czas 4s --wyniki wyniki > log.txt 2>&1 || echo "kod=$?"
grep -c Aggregated log.txt
ls wyniki | grep -E 'locust_stats.csv|report.html'
# oczekiwane: 2
# oczekiwane: locust_stats.csv
# oczekiwane: report.html
```

### Próg wydajności: spełniony i niespełniony

```bash przepis
cp "$SKILL_DIR/assets/locustfile-wzor.py" locustfile.py
bash "$SKILL_DIR/scripts/obciaz-locust.sh" locustfile.py --users 3 --czas 4s --wyniki wyniki > /dev/null 2>&1 || true
python3 "$SKILL_DIR/scripts/progi.py" wyniki/locust --p95 500 --bledy 100
python3 "$SKILL_DIR/scripts/progi.py" wyniki/locust --p95 0 || echo "kod=$?"
# oczekiwane: progi spełnione
# oczekiwane: p95
# oczekiwane: kod=1
```

### Błędy żądań dają kod wyjścia

```bash przepis
cat > locustfile.py <<'EOF'
from locust import HttpUser, between, task


class Uzytkownik(HttpUser):
    wait_time = between(0.05, 0.1)

    @task
    def brak_strony(self):
        with self.client.get("/nie-ma", catch_response=True) as odpowiedz:
            if odpowiedz.status_code == 404:
                odpowiedz.failure("oczekiwano strony")
EOF
bash "$SKILL_DIR/scripts/obciaz-locust.sh" locustfile.py --users 2 --czas 3s --wyniki wyniki > log.txt 2>&1 || echo "kod=$?"
grep -o '100.00%' log.txt | head -1
# oczekiwane: kod=1
# oczekiwane: 100.00%
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie wisi | brak `--headless` | `--headless -t CZAS` |
| `ModuleNotFoundError` w locustfile | import spoza środowiska narzędzia | funkcje z biblioteki standardowej lub zainstalowane w środowisku |
| brak tabeli na stdout | użyto `--json-file` | `--csv` i `--html` dają tabelę i pliki |
| `wynik.json.json` | `--json-file` dopisuje rozszerzenie | podaj nazwę bez `.json` |
| wszystko sukces, a serwis zepsuty | sprawdzany tylko kod HTTP | `catch_response` i asercje na treści |
| bardzo duże RPS przy małej liczbie użytkowników | brak `wait_time` | czas namysłu |
| wyniki gorsze niż w prawdziwym ruchu | generator na tym samym procesorze | `--processes`, test z innej maszyny |
| błędy połączenia przy rosnącym `-u` | limit otwartych plików generatora | `ulimit -n`, mniej użytkowników, `FastHttpUser` |
| zerowe percentyle | `--reset-stats` odrzucił próbki albo test zbyt krótki | dłuższy czas, mniejsze `-r` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/locustfile-patterns.md` | logowanie, sekwencje, dane z plików, kształt obciążenia, własne zdarzenia i progi w kodzie |
| `references/results-and-thresholds.md` | kolumny CSV, percentyle, punkt przełamania, raport dla klienta |
| `scripts/obciaz-locust.sh` | test headless z raportami CSV i HTML, opcjonalnie z lokalnym serwerem próbnym |
| `scripts/progi.py` | progi p95, odsetka błędów i RPS na plikach CSV, kod wyjścia 1 przy naruszeniu |
| `assets/locustfile-wzor.py` | wzorcowy scenariusz: wagi zadań, czas namysłu, kryterium sukcesu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `locust` · danaco-id-1036 · plik `SKILL.md`
