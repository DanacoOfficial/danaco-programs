---
name: locust
description: "Testy obciążeniowe HTTP opisane w Pythonie (locustfile): scenariusze użytkowników z dowolną logiką, zadania z wagami, narastanie obciążenia, tryb bez interfejsu --headless do CI, raporty CSV i HTML (Locust 2.46.6). Używaj, gdy pada: test wydajności API pod obciążeniem, scenariusze użytkowników z logiką w Pythonie, ile równoczesnych użytkowników wytrzyma serwis. Proste obciążenie skryptem JavaScript robi k6, a jeden adres bez scenariusza autocannon. Obciążaj wyłącznie własne usługi."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program locust: MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie locust; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1036
  program: locust
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "2.46.6"
---

# locust — testy obciążeniowe ze scenariuszem w Pythonie

Locust opisuje obciążenie jako klasy użytkowników z zadaniami w Pythonie (`locustfile.py`). Każdy
wirtualny użytkownik wykonuje zadania, a Locust mierzy czasy odpowiedzi i odsetek błędów. Scenariusz
w Pythonie pozwala na dowolną logikę (sekwencje, dane z plików, warunki). Obciążaj tylko własne cele.

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| obciążenie ze scenariuszem i logiką w Pythonie | `locust` |
| scenariusz w JavaScript z progami | `k6` |
| szybki benchmark jednego adresu bez scenariusza | `autocannon` |
| porównanie czasu poleceń powłoki | `hyperfine` |

## 2. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-f PLIK` | plik ze scenariuszem (locustfile) |
| `--headless` | bez panelu WWW, do CI (inaczej panel na porcie 8089 i czeka bez końca) |
| `-u N` | docelowa liczba równoczesnych użytkowników |
| `-r N` | tempo przyrostu użytkowników na sekundę |
| `-t CZAS` | czas trwania (np. `1m`, `30s`) |
| `-H ADRES` | adres bazowy testowanej usługi |
| `--only-summary` | tylko tabela zbiorcza na końcu |
| `--csv PREFIKS` / `--html PLIK` | raporty do plików |

## 3. Praca na serwerze

- W skryptach zawsze `--headless -t <czas>`; bez `--headless` Locust uruchamia panel WWW i czeka bez
  końca.
- Działa w środowisku Pythona narzędzia; biblioteki importowane w locustfile muszą być w nim dostępne.
- Obciążaj wyłącznie własne, lokalne usługi; zaczynaj od małego `-u` i `-r`.

## 4. Scenariusz (locustfile)

Minimalny scenariusz to klasa dziedzicząca po `HttpUser` z metodami oznaczonymi `@task`. Metoda
używa `self.client` (klient HTTP z pomiarem) do żądań względem adresu z `-H`.

## 5. Przepisy

Uruchamiaj w pustym katalogu. Skrypt `obciaz-locust.sh` startuje lokalny serwer HTTP na `127.0.0.1`
i uruchamia Locust w trybie headless na pliku `locustfile.py` z katalogu bieżącego.

### Przepis 1: wersja

```bash przepis
locust --version 2>&1 | head -1
# oczekiwane: 2.46.6
```

### Przepis 2: obciążenie lokalnego serwera

```bash przepis
cat > locustfile.py <<'EOF'
from locust import HttpUser, task


class Uzytkownik(HttpUser):
    @task
    def strona(self):
        self.client.get("/")
EOF
bash $SKILL_DIR/scripts/obciaz-locust.sh > wynik.txt 2>&1 || true
grep -q 'Aggregated' wynik.txt && echo obciazenie-ok
# oczekiwane: obciazenie-ok
# limit: 120
```

### Przepis 3: raport CSV do pliku

```bash przepis
cat > locustfile.py <<'EOF'
from locust import HttpUser, task


class Uzytkownik(HttpUser):
    @task
    def strona(self):
        self.client.get("/")
EOF
bash $SKILL_DIR/scripts/obciaz-locust.sh --csv raport > /dev/null 2>&1 || true
test -s raport_stats.csv && echo csv-zapisany
# oczekiwane: csv-zapisany
# limit: 120
```

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie wisi bez końca | brak `--headless` (panel WWW) | zawsze `--headless -t <czas>` |
| `ModuleNotFoundError` w locustfile | import spoza środowiska narzędzia | dodaj bibliotekę do środowiska |
| brak pliku z wynikiem | tylko `--only-summary` | `--csv PREFIKS` albo `--html PLIK` |
| wyniki skaczą | współdzielony serwer | powtórz pomiar, cel lokalny |

## 7. Weryfikacja wyniku

1. `locust --version` wypisuje 2.46.6.
2. Tabela zbiorcza zawiera wiersz `Aggregated` z liczbą żądań, odsetkiem błędów i percentylami.
3. Dla sprawnej usługi liczba błędów (`# fails`) powinna być zerowa.

## 8. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/obciaz-locust.sh` | gdy chcesz uruchomić locustfile headless przeciw jednorazowemu lokalnemu serwerowi HTTP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `locust` · danaco-id-1036 · plik `SKILL.md`
