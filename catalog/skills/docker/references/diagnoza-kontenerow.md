---
skill: docker
danaco-id: danaco-id-1211
program: docker
plik: references/diagnoza-kontenerow.md
temat: "Diagnoza pojedynczego kontenera: kody wyjścia i sygnały, OOM, pętla restartów, kontrola zdrowia, dzienniki i historia awarii"
---

# Diagnoza kontenerów: przyczyny zatrzymań i restartów

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy kontener się zatrzymał, restartuje się w kółko, jest oznaczony jako
`unhealthy` albo podejrzewasz zabicie przez brak pamięci, i trzeba ustalić przyczynę na podstawie
`docker inspect`, `docker logs` i dziennika usługi `docker`. Wszystkie opisane tu polecenia tylko czytają.

## 1. Kolejność ustalania przyczyny

1. `docker ps -a --filter name=NAZWA --format '{{.Names}} {{.Status}}'` — stan z czasem („Exited (1) 2
   hours ago”, „Restarting (1) 5 seconds ago”, „Up 3 days (unhealthy)”).
2. `docker inspect --format '{{json .State}}' NAZWA` — pełny stan: kod, OOM, czasy, błąd demona,
   zdrowie.
3. `docker inspect --format '{{.RestartCount}} {{.HostConfig.RestartPolicy.Name}} {{.HostConfig.Memory}}' NAZWA`
   — licznik restartów, polityka, limit pamięci.
4. `docker logs --tail 100 -t NAZWA 2>&1` — ostatnie wiersze przed zakończeniem; `2>&1`, bo aplikacje
   często piszą błędy na stderr.
5. Przy podejrzeniu OOM albo zabicia: `sudo journalctl -k --since …` (komunikaty `Out of memory`,
   `oom-kill`) i `sudo journalctl -u docker --since …`.
6. Wniosek: przyczyna, dowód (pole albo wiersz dziennika), zalecenie.

## 2. Kody wyjścia i sygnały

| Kod | Znaczenie | Typowa przyczyna |
|---|---|---|
| 0 | zakończenie poprawne | zadanie jednorazowe (np. kontener `migrate`) albo zatrzymanie, na które aplikacja odpowiedziała kodem 0 |
| 1 | ogólny błąd aplikacji | wyjątek przy starcie, zła konfiguracja, brak połączenia z bazą |
| 2 | błędne użycie polecenia | zły argument w `command` lub `entrypoint` |
| 125 | błąd samego dockera | nieznana opcja przy tworzeniu kontenera |
| 126 | polecenie nie może być uruchomione | brak prawa wykonania |
| 127 | polecenie nie istnieje | literówka w `command`, brak pliku w obrazie |
| 128+n | zakończenie sygnałem n | 137 = 128+9 (SIGKILL), 143 = 128+15 (SIGTERM), 139 = 128+11 (SIGSEGV) |
| 137 | SIGKILL | OOM (`OOMKilled=true`), `docker kill`, upływ czasu zatrzymania |
| 143 | SIGTERM | zwykłe `docker stop`, `compose down`, zatrzymanie demona |
| 139 | SIGSEGV | błąd ochrony pamięci w programie natywnym |

Na danaco-nexus 09.10.2026 zatrzymane kontenery projektu `nexus` miały kody 137 i 143 przy
`OOMKilled=false` — to zatrzymania po wyłączeniu projektu, nie awarie pamięci.

## 3. Brak pamięci (OOM)

- `OOMKilled=true` w `.State` oznacza, że jądro zabiło proces w cgroup kontenera, bo przekroczył limit
  `HostConfig.Memory` (albo zabrakło pamięci hosta).
- `HostConfig.Memory` równe 0 oznacza brak limitu kontenera; wtedy OOM dotyczy całego hosta i w
  dzienniku jądra widać, który proces wybrano.
- Zużycie bieżące: `docker stats --no-stream --format '{{.Name}} {{.MemUsage}} {{.MemPerc}}'`.
- Dowód w jądrze: `sudo journalctl -k --since "6 hours ago" --no-pager | grep -iE 'oom|killed process'`.
- Zalecenie dla Właściciela opisuje, który limit podnieść (`mem_limit` w pliku Compose) albo który
  proces w kontenerze rośnie; samo podniesienie limitu nie jest zadaniem asystenta diagnostyki.

## 4. Pętla restartów

| Polityka | Zachowanie | Co widać |
|---|---|---|
| `no` | brak automatycznego startu | `Exited (...)`, `RestartCount` 0 |
| `on-failure[:N]` | restart tylko po kodzie różnym od 0, najwyżej N razy | rosnący `RestartCount`, potem `Exited` |
| `always` | restart zawsze, także po starcie demona | po ręcznym `stop` wraca po restarcie demona |
| `unless-stopped` | jak `always`, ale nie po ręcznym zatrzymaniu | `Exited (143)` po `docker stop` zostaje zatrzymany |

Demon wydłuża przerwy między restartami (od 100 ms, podwajane, do 1 min), dlatego w `docker ps` widać
naprzemiennie `Restarting` i `Up Less than a second`. Przyczynę zawsze pokazuje dziennik z ostatniej
próby: `docker logs --tail 50 NAZWA`.

## 5. Kontrola zdrowia

- Stan `starting` trwa do pierwszej udanej próby albo do upływu `start_period`.
- `unhealthy` pojawia się po `retries` kolejnych porażkach; kontener nadal działa — docker go nie
  restartuje (robi to dopiero orkiestrator albo zależność `service_healthy` w Compose przy starcie).
- `.State.Health.Log` przechowuje do 5 ostatnich prób z polami `Start`, `End`, `ExitCode`, `Output`.
  Wynik `Output` jest zwykle najkrótszą drogą do przyczyny.
- Każda próba to zdarzenia `exec_create`, `exec_start`, `exec_die` w `docker events` — przy kontroli co
  5 s i kilkunastu kontenerach bufor demona wypełnia się w minutę.
- Zatrzymany kontener zachowuje ostatni stan zdrowia; `unhealthy` przy `Exited` nie jest nową awarią.

Polecenie: `docker inspect --format '{{range .State.Health.Log}}{{.End}} kod={{.ExitCode}} {{.Output}}{{end}}' NAZWA`.

## 6. Dzienniki kontenera

| Sterownik | `docker logs` | Gdzie leży | Host |
|---|---|---|---|
| `local` | tak | katalog kontenera w `data-root`, format binarny, rotacja 20m × 3 | danaco-nexus |
| `json-file` | tak | `…/containers/ID/ID-json.log`, rotacja 10m × 3 | danaco-kvm-gra2 |
| `journald` | tak | dziennik systemowy | — |
| `syslog`, `fluentd`, `none` | nie | poza dockerem | — |

Zasady: zawsze `--tail` albo `--since`; `-t` dodaje czas zapisu; `--until` zamyka okno; `2>&1`, bo
`docker logs` oddaje stderr kontenera na stderr klienta. Dzienniki mogą zawierać dane osobowe i
sekrety — do raportu przenoś tylko wiersze potrzebne do wniosku.

## 7. Historia awarii

`docker events` czyta bufor demona w pamięci (około 256 zdarzeń). 09.10.2026 na danaco-nexus
`docker events --since 720h --until 0s` zwróciło 244 zdarzenia, wszystkie z ostatniej minuty i wszystkie
typu `exec_*`. Dlatego do historii używaj:

- `docker inspect` (`StartedAt`, `FinishedAt`, `RestartCount`) — stan ostatniego przebiegu;
- `sudo journalctl -u docker --since "…" --until "…"` — komunikaty demona;
- `sudo journalctl -k` — OOM i sygnały jądra;
- dziennika aplikacji w wolumenie, jeśli projekt go prowadzi.

## 8. Pola `inspect`, których nie przenosisz do raportu

`Config.Env` (hasła, tokeny), `HostConfig.Binds` z katalogami sekretów, `Mounts` z plikami `*.key`,
`Config.Labels` z adresami wewnętrznymi. Wybieraj pola szablonem `--format`, nie zrzucaj całego JSON.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `references/diagnoza-kontenerow.md`
