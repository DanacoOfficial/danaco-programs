---
name: k6
description: "Testy obciążeniowe i wydajnościowe HTTP, WebSocket i gRPC według scenariusza w JavaScript: wirtualni użytkownicy, etapy narastania obciążenia, progi (thresholds) na percentyle czasów odpowiedzi i odsetek błędów, podsumowanie i eksport JSON do CI (Grafana k6 2.2.0). Używaj, gdy pada: test obciążeniowy API przed wdrożeniem, ile równoczesnych użytkowników wytrzyma serwis, próg p95 czasu odpowiedzi w CI. Szybki test jednego adresu bez scenariusza robi autocannon, scenariusz w Pythonie locust, a porównanie czasu poleceń hyperfine. Obciążaj wyłącznie własne usługi."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie k6; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1030
  program: k6
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "2.2.0"
---

# k6 — testy obciążeniowe według scenariusza

k6 wykonuje scenariusz w JavaScript równolegle przez wielu wirtualnych użytkowników (VU), mierzy
czasy odpowiedzi i odsetek błędów oraz sprawdza progi (thresholds). Scenariusz działa we własnym
środowisku k6, nie w Node. Obciążaj wyłącznie własne usługi i cele lokalne (`127.0.0.1`).

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| test obciążeniowy według scenariusza, progi, etapy | `k6` |
| szybki test jednego adresu bez scenariusza | `autocannon` |
| scenariusz obciążenia w Pythonie | `locust` |
| porównanie czasu poleceń powłoki | `hyperfine` |

## 2. Opcje i scenariusz

| Element | Działanie |
|---|---|
| `k6 run scen.js` | uruchom scenariusz |
| `--vus N` | liczba wirtualnych użytkowników |
| `--duration 2m` | czas trwania |
| `--stage 30s:50,1m:100` | etapy narastania obciążenia |
| `-e NAZWA=wartość` | zmienna środowiskowa dla scenariusza (`__ENV.NAZWA`) |
| `--summary-export plik.json` | podsumowanie do pliku |
| `options.thresholds` w scenariuszu | progi; przekroczenie daje kod wyjścia 99 |

Scenariusz importuje tylko moduły `k6/*` (na przykład `k6/http`) i pliki lokalne; moduły npm i
`require` nie działają.

## 3. Praca na serwerze

- Zaczynaj od małego `--vus` na lokalnym serwerze; dopiero potem zwiększaj.
- Próg (threshold) przekroczony to kod wyjścia 99 — w CI jest to oczekiwana porażka testu, nie
  awaria k6; odróżniaj ją od innych kodów.
- Obciążanie cudzych usług jest niedopuszczalne — tylko własne cele i `127.0.0.1`.

## 4. Przepisy

Uruchamiaj w pustym katalogu. Skrypt `uruchom-k6.sh` startuje lokalny serwer HTTP na `127.0.0.1`,
uruchamia przeciw niemu podany scenariusz (adres w zmiennej `CEL`) i zatrzymuje serwer.

### Przepis 1: wersja

```bash przepis
k6 version 2>&1 | head -1
# oczekiwane: 2.2.0
```

### Przepis 2: obciążenie lokalnego serwera

```bash przepis
cat > scen.js <<'EOF'
import http from 'k6/http';
import { check } from 'k6';
export default function () {
  check(http.get(__ENV.CEL), { 'status 200': (r) => r.status === 200 });
}
EOF
bash $SKILL_DIR/scripts/uruchom-k6.sh scen.js > wynik.txt 2>&1 || true
grep -q '100.00%' wynik.txt && echo obciazenie-ok
# oczekiwane: obciazenie-ok
# limit: 120
```

### Przepis 3: przekroczony próg daje kod wyjścia 99

```bash przepis
cat > scen.js <<'EOF'
import http from 'k6/http';
import { check } from 'k6';
export const options = { thresholds: { checks: ['rate>1.5'] } };
export default function () {
  check(http.get(__ENV.CEL), { 'status 200': (r) => r.status === 200 });
}
EOF
if bash $SKILL_DIR/scripts/uruchom-k6.sh scen.js >/dev/null 2>&1; then echo kod=0; else echo "kod=$?"; fi
# oczekiwane: kod=99
# limit: 120
```

Próg `rate>1.5` jest nieosiągalny (odsetek jest z zakresu 0–1), więc k6 celowo kończy się kodem 99 —
tak wygląda kontrola w CI, która odpada przy niespełnionym progu.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `require`/moduł npm nie działa | scenariusz nie jest w Node | importuj tylko `k6/*` i pliki lokalne |
| kod wyjścia 99 w CI | przekroczony próg | to oczekiwana porażka testu, nie awaria k6 |
| wyniki skaczą | obciążenie współdzielonego serwera | małe `--vus`, cel lokalny, powtórz pomiar |
| brak podsumowania w pliku | brak `--summary-export` | dodaj ścieżkę pliku |

## 6. Weryfikacja wyniku

1. `k6 version` wypisuje 2.2.0.
2. Podsumowanie zawiera `checks`, `http_req_duration` (z percentylami) i odsetek błędów.
3. Progi decydują o kodzie wyjścia (99 przy przekroczeniu) — to one, a nie średnie, są kontrolą w CI.

## 7. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/uruchom-k6.sh` | gdy chcesz uruchomić scenariusz k6 przeciw jednorazowemu lokalnemu serwerowi HTTP |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `k6` · danaco-id-1030 · plik `SKILL.md`
