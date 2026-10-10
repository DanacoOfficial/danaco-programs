---
name: kill
description: "Wysyła sygnał do procesu po numerze PID: TERM (domyślnie, proces może posprzątać), HUP (przeładowanie konfiguracji), INT, KILL (ostateczność), 0 (czy proces żyje); -l zamienia nazwy i numery sygnałów (procps-ng 4.0.4; w bashu działa polecenie wbudowane). Używaj, gdy trzeba zatrzymać własny proces zawieszony w tle albo serwer testowy po próbie, przeładować konfigurację własnej usługi, sprawdzić, czy proces jeszcze działa, albo zrozumieć kod wyjścia 143 lub 137. Zatrzymuj po PID z $!, nigdy po wzorcu pkill -f; usługi systemd obsługuje systemctl, limit czasu daje timeout."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0290
  program: kill
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "procps-ng 4.0.4"
---

# kill

`kill` wysyła sygnał; nie czeka na zakończenie procesu. W bashu działa polecenie wbudowane, plik
`/usr/bin/kill` pochodzi z procps-ng 4.0.4. Konto sygnalizuje tylko własne procesy (cudze:
`Operation not permitted`).

## Kiedy użyć, a kiedy innego programu

- Własny proces w tle, serwer testowy, przeładowanie własnej usługi: `kill` po PID.
- Ograniczenie czasu polecenia: `timeout -k 5 300 polecenie` (kod 124).
- Usługi systemd: `systemctl` (decyzja właściciela); znalezienie PID: `ps`, `ss -ltnp`, `lsof`.

## Sygnały i kody wyjścia

| Sygnał | Nr | Kiedy | Kod procesu po sygnale |
|---|---|---|---|
| `TERM` | 15 | zwykłe zatrzymanie | 143 |
| `HUP` | 1 | przeładowanie konfiguracji (jeśli usługa obsługuje) | 129 |
| `INT` | 2 | jak Ctrl+C | 130 |
| `KILL` | 9 | proces nie reaguje na TERM | 137 |
| `0` | — | czy proces istnieje (nic nie wysyła) | — |

## Pułapki

- **Zatrzymuj po PID zapisanym przy starcie** (`prog & PID=$!`). `pkill -f wzorzec` trafia też własną
  powłokę i procesy innych sesji.
- **Najpierw TERM, KILL po odczekaniu** — KILL nie pozwala zapisać danych ani usunąć blokad.
- **`kill` wraca od razu** — port bywa jeszcze zajęty; czekaj pętlą z `kill -0` i zbierz kod `wait`.
- **Proces w stanie `D`** (dysk, FUSE) nie reaguje na żaden sygnał; zombie (`Z`) zbiera rodzic.
- W skryptach podawaj sygnał nazwą (`-TERM`): `kill -l` wbudowany i `/usr/bin/kill -l` piszą inaczej.
- Procesów innych kont i usług serwera nie zatrzymuj bez polecenia właściciela.

## Przepisy

### Kody wyjścia po TERM i KILL

```bash przepis
sleep 100 & P=$!; kill -TERM "$P"; wait "$P" || echo "term=$?"
sleep 100 & P=$!; kill -KILL "$P"; wait "$P" || echo "kill=$?"
# oczekiwane: term=143
# oczekiwane: kill=137
```

### Czy proces żyje i nazwy sygnałów

```bash przepis
sleep 30 & P=$!
kill -0 "$P" && echo zyje
kill "$P"; wait "$P" 2>/dev/null || true
kill -0 "$P" 2>/dev/null || echo nie-zyje
/usr/bin/kill -l TERM
# oczekiwane: zyje
# oczekiwane: nie-zyje
# oczekiwane: 15
```

### Zatrzymanie z eskalacją do KILL

```bash przepis
bash -c 'trap "" TERM; while :; do sleep 1; done' & P=$!
sleep 0.5
sh "$SKILL_DIR/scripts/zatrzymaj-proces.sh" "$P" 1
wait "$P" 2>/dev/null || true
# oczekiwane: zatrzymany-KILL
```

### Przeładowanie konfiguracji własnej usługi

```bash przepis-bez-uruchomienia
# powód: wymaga działającej własnej usługi z plikiem PID, która obsługuje sygnał HUP
kill -HUP "$(cat usluga.pid)"
```

## Pliki paczki

- `scripts/zatrzymaj-proces.sh PID [LIMIT_SEKUND]` — TERM, oczekiwanie do limitu (domyślnie 5 s), potem
  KILL; wypisuje `zatrzymany-TERM`, `zatrzymany-KILL` albo `proces-nie-istnieje`. Użyj przy sprzątaniu
  serwerów testowych i procesów w tle po próbie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kill` · danaco-id-0290 · plik `SKILL.md`
