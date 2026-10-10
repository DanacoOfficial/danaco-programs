---
name: danaco-diagnostic
description: "danaco-diagnostic: usługa i polecenie diagnostyki serwerów Danaco. Usługa stale zbiera stan wszystkich serwerów (danaco-nexus, danaco-server, danaco-system, danaco-web, danaco-data): procesor i PSI, pamięć i swap, dyski i inody, usługi, kontenery, procesy, sieć, kosz, kopie Veeam, zadania, aktualizacje, alarmy z radą i trend z ostatniej godziny, i podaje go jako JSON pod http://127.0.0.1:9180/api/stan albo przez danaco-diagnostic stan; sprawdz to samokontrola instalacji. Skrypt paczki skraca kilkaset KB JSON do podsumowania alarmów. Sięgaj po ten skill zawsze na początku diagnozy serwera: jaki jest stan serwerów, co się dzieje, czy są alarmy, dlaczego serwer zwalnia, czy kopia się wykonała, ile miejsca na dyskach, czy coś przekroczyło progi."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: API 127.0.0.1:9180 (także 10.77.0.2:9180 w danaco-vrack) i polecenie danaco-diagnostic; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1221
  program: danaco-diagnostic
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "7e229ca (kontrakt 1)"
---

# danaco-diagnostic — stan serwerów Danaco jednym zapytaniem

Usługa `danaco-diagnostic` (katalog `/danaco-nexus/danaco-services/danaco-diagnostic`, jednostka
`danaco-diagnostic.service`) co kilkadziesiąt sekund zbiera stan wszystkich serwerów Danaco, wylicza
alarmy według progów i udostępnia całość jako jeden dokument JSON. To pierwszy krok każdej diagnozy:
zanim uruchomisz `top`, `journalctl` czy `smartctl`, sprawdź, co usługa już wie i jakie alarmy zgłasza.

Najważniejsza wiedza:

- `curl -s http://127.0.0.1:9180/api/stan` zwraca gotowy stan bez kosztu zbierania (ok. 800 KB);
  `danaco-diagnostic stan` zbiera jednorazowo stan **tylko bieżącego serwera** (ok. 6 s, ok. 530 KB):
  dokument ma klucze jak `serwery.<nazwa>` w API (`serwer`, `osiagalny`, `procesor`, …), bez `progi`.
- Odpowiedź jest duża: nigdy nie wypisuj jej w całości. Filtruj `jq` albo skryptem
  `scripts/podsumuj-stan.py`.
- Podpolecenia `wykonaj-podpisane`, `pliki`, `poczta`, `aktualizuj`, `asystent` zmieniają stan serwera
  albo uruchamiają procesy — nie służą do diagnozy i nie używaj ich bez polecenia właściciela.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| szczegóły jednego procesu | `ps`, `top -b`, `pidstat` |
| dziennik usługi albo jądra | `journalctl` |
| historia obciążenia dłuższa niż godzina | `sar` |
| zdrowie dysku | `smartctl`, `nvme` |
| czekanie na procesor, opóźnienia I/O | `runqlat-bpfcc`, `biolatency-bpfcc` |
| porządek katalogów, zapis programów | `danaco-porzadek-kontrola`, `danaco-zapis-kontrola` |

## 2. Budowa dokumentu stanu

| Klucz | Zawartość |
|---|---|
| `wygenerowano`, `zrodlo`, `wersja_kontraktu` | czas, serwer źródłowy, wersja formatu |
| `progi` | progi ostrzeżenia i krytyczne, np. `dysk_proc` [85, 95], `obciazenie_na_watek` [1.0, 2.0], `psi_cpu_some10` [25, 50] |
| `serwery.<nazwa>.osiagalny` | czy serwer odpowiada; wyłączony ma `wylaczony: true` i `powod` |
| `procesor` | wątki, `uzycie_proc`, `obciazenie` (1, 5, 15 min), `psi`, `najwiecej` (procesy) |
| `pamiec` | bajty: razem, dostępne, użyte, podręczna, swap, wymiana stron, `oom_od_rozruchu`, grupy |
| `dyski` | punkt montowania, urządzenie, `uzycie_proc`, `inody_proc` |
| `uslugi`, `kontenery`, `procesy`, `siec`, `sesje` | stan usług systemd, Docker, procesy, interfejsy, zalogowani |
| `kosz` | rozmiar, liczba wpisów, najstarszy, następne czyszczenie |
| `kopie` | zadania i sesje Veeam |
| `zadania`, `aktualizacje`, `kontrole` | timery, aktualizacje pakietów, kontrole cykliczne |
| `alarmy` | lista: `id`, `poziom` (`krytyczny`, `ostrzezenie`), `obszar`, `tekst`, `od`, `cel`, `rada` |
| `trend` | punkty co 60 s z ostatniej godziny: CPU, pamięć, swap, obciążenie, PSI |

## 3. Szybki start

```bash
curl -s -m 20 http://127.0.0.1:9180/api/stan > "$TMPDIR/stan.json"
python3 $SKILL_DIR/scripts/podsumuj-stan.py "$TMPDIR/stan.json"
jq -r '.serwery["danaco-nexus"].alarmy[] | "\(.poziom)\t\(.tekst)"' "$TMPDIR/stan.json"
```

## 4. Przepisy

### Przepis 1: pomoc i podpolecenia

```bash przepis
danaco-diagnostic --help | grep -E '^\s+(stan|sprawdz)\s'
# oczekiwane: stan
# oczekiwane: sprawdz
```

### Przepis 2: stan z API i podsumowanie

```bash przepis
curl -s -m 20 http://127.0.0.1:9180/api/stan > stan.json
python3 $SKILL_DIR/scripts/podsumuj-stan.py stan.json
# oczekiwane: danaco-nexus: osiągalny
# oczekiwane: alarmy
```

### Przepis 3: progi alarmowe

```bash przepis
curl -s -m 20 http://127.0.0.1:9180/api/stan | jq -c '.progi.dysk_proc, .progi.obciazenie_na_watek'
# oczekiwane: [85,95]
```

### Przepis 4: podsumowanie dokumentu wzorcowego

```bash przepis
python3 $SKILL_DIR/scripts/podsumuj-stan.py $SKILL_DIR/assets/stan-przyklad.json
# oczekiwane: danaco-nexus: osiągalny, CPU 93.5%, obciążenie 72.7 na 32 wątki
# oczekiwane: [krytyczny] procesor: Procesor jest przeciążony
# oczekiwane: danaco-system: nieosiągalny (Serwer danaco-system jest wyłączony.)
```

### Przepis 5: jednorazowe zebranie stanu

```bash przepis
# limit: 120
danaco-diagnostic stan > biezacy.json
jq -r '"\(.serwer) osiagalny=\(.osiagalny)"' biezacy.json
# oczekiwane: danaco-nexus osiagalny=true
```

## 5. Pułapki

1. Odpowiedź ma setki KB — wypisanie całości zapełnia kontekst; zawsze filtr.
2. Stan z API ma kilkadziesiąt sekund; do sprawdzenia skutku zmiany odczekaj albo użyj `stan`.
3. Alarmy dotyczą chwili zebrania; pole `od` mówi, od kiedy trwają. Alarm procesora przy pracy wielu
   agentów jest oczekiwany — oceniaj go razem z `trend`.
4. `sprawdz` kończy się kodem 1, gdy brakuje składnika asystenta (na 10.10.2026: brak kont Claude w
   katalogu tokenów Nexusa) — to nie awaria zbierania stanu.
5. Serwery wyłączone (`danaco-system`, `danaco-web`, `danaco-data` na 10.10.2026) mają `osiagalny: false`
   i `wylaczony: true` — to stan zamierzony, nie alarm.

## 6. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Co się dzieje z serwerem?” | podsumowanie skryptem, potem obszar alarmu właściwym narzędziem |
| „Czy kopia się wykonała?” | `jq '.serwery["danaco-nexus"].kopie.sesje[0]'` |
| „Ile miejsca?” | `jq -r '.serwery[].dyski[]? | "\(.punkt) \(.uzycie_proc)%"'` |
| „Od kiedy serwer zwalnia?” | `trend.punkty` (CPU, PSI) z ostatniej godziny, dalej `sar` |

## 7. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/podsumuj-stan.py](scripts/podsumuj-stan.py) | gdy chcesz z dokumentu stanu dostać krótkie podsumowanie serwerów, dysków ponad progiem i alarmów |
| [assets/stan-przyklad.json](assets/stan-przyklad.json) | gdy potrzebujesz małego dokumentu wzorcowego do sprawdzenia filtra albo skryptu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `SKILL.md`
