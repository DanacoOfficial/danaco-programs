---
name: sleep
description: "Wstrzymuje skrypt na podany czas, także ułamki sekund i jednostki s, m, h, d oraz sumę kilku wartości (uutils coreutils 0.10). Używaj jako odstępu między kolejnymi próbami w pętli oczekiwania na usługę lub plik (z limitem prób), przy ograniczaniu tempa zapytań do API i w przepisach, które muszą chwilę odczekać. Limit czasu dla polecenia daje timeout, czekanie na proces w tle wait, synchronizację z sesją terminala tmux wait-for."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0339
  program: sleep
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# sleep

`sleep` (uutils coreutils 0.10.0) czeka podany czas: `sleep 0.5`, `sleep 2m`, `sleep 1h`, `sleep inf`;
kilka argumentów się sumuje (`sleep 1m 30s`).

## Kiedy użyć, a kiedy innego programu

- Odstęp między próbami w pętli oczekiwania (zawsze z limitem prób): `sleep`.
- Ograniczenie czasu działania polecenia: `timeout 300 polecenie` (kod 124 po przekroczeniu).
- Czekanie na zakończenie procesu w tle: `wait "$PID"`, nie stały `sleep`.
- Czekanie na sygnał z sesji tmux: `tmux wait-for`.

## Pułapki

- **Pętla bez limitu** czeka w nieskończoność, gdy usługa nie wstanie — `for i in $(seq 50)` i błąd po
  wyczerpaniu prób.
- **Stały `sleep 10` „na zapas”** spowalnia i bywa za krótki na obciążonym serwerze — odpytuj stan
  w krótkich odstępach.
- **Zła jednostka** (`sleep 1x`) kończy się `invalid time interval` i kodem 1.
- Proces `sleep` w tle zatrzymany `kill` zwraca w `wait` kod 143 (TERM).

## Przepisy

### Ułamki i suma argumentów

```bash przepis
start=$(date +%s%N)
sleep 0.1 0.1
ms=$(( ($(date +%s%N) - start) / 1000000 ))
[ "$ms" -ge 190 ] && echo "czekal co najmniej 0,2 s"
# oczekiwane: czekal co najmniej 0,2 s
```

### Pętla oczekiwania z limitem prób

```bash przepis
( sleep 0.5; touch gotowe ) &
for i in $(seq 50); do [ -e gotowe ] && break; sleep 0.1; done
[ -e gotowe ] && echo "gotowe po probie $i"
# oczekiwane: gotowe po probie
```

### Limit czasu zamiast długiego czekania

```bash przepis
timeout 1 sleep 5 || echo "kod=$?"
# oczekiwane: kod=124
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sleep` · danaco-id-0339 · plik `SKILL.md`
