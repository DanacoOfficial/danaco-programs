---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/jadro-oom-dysk-siec.md
temat: "Komunikaty jądra w dzienniku (-k): OOM killer, błędy dysku, sieć, sterowniki, zapora; jak je rozpoznać i czytać"
---

# Jądro w dzienniku: OOM, dysk, sieć

## Kiedy czytać ten plik

Gdy usługa pada bez własnego błędu (kod 137, `oom-kill`, `signal`), gdy kilka niezwiązanych usług zwalnia lub
pada naraz albo gdy pytanie dotyczy sprzętu, dysku i sieci. Komunikaty jądra są w dzienniku systemowym: czytasz je
`sudo journalctl -k` (z poprzednich rozruchów też: `-k -b -1`). Bufor `dmesg` jest mały i na danaco-nexus
wypierają go wpisy zapory `[UFW BLOCK]`, więc starsze zdarzenia przetrwają tylko w dzienniku.

## 1. Priorytety w jądrze

Ślady stosu OOM, resety dysku i ostrzeżenia mają priorytet 4 (`warning`), nie 3. Filtr `-p err` je pominie.
Do szukania przyczyny: `-k -p warning` albo `-k -g 'wzorzec'`.

## 2. OOM killer: trzy wiersze, które trzeba przeczytać razem

Pełne zdarzenie to kilkadziesiąt wierszy (ślad stosu, tabela procesów). Do dowodu wystarczą trzy:

```bash
bash $SKILL_DIR/scripts/oom-jadro.sh --since "2026-10-10 21:13" --until "2026-10-10 21:16"
```

| Wiersz | Co mówi |
|---|---|
| `NAZWA invoked oom-killer: gfp_mask=..., oom_score_adj=N` | kto zażądał pamięci, gdy jej zabrakło; to świadek, nie sprawca |
| `oom-kill:constraint=CONSTRAINT_NONE,...,cpuset=X,...,task=P,pid=N,uid=U` | rodzaj ograniczenia i ofiara |
| `Out of memory: Killed process N (P) total-vm:... anon-rss:...kB ... UID:U ... oom_score_adj:S` | kto zginął i ile miał pamięci rezydentnej |
| `oom_reaper: reaped process N (P)` | pamięć odzyskana |

### Dwa rodzaje OOM

| `constraint=` | Znaczenie | Dowód pomocniczy |
|---|---|---|
| `CONSTRAINT_MEMCG` | przekroczono limit pamięci grupy (usługi, kontenera); wiersz `Memory cgroup out of memory`, `oom_memcg=/system.slice/X.service` | wiersz `X.service: The kernel OOM killer killed some processes in this unit` i `Failed with result 'oom-kill'` |
| `CONSTRAINT_NONE` (`global_oom`) | brak pamięci w całym serwerze; jądro wybiera ofiarę wg `oom_score_adj` | w tym samym oknie wiele usług i procesów o dużym zużyciu; sprawcą jest zbiór, nie ofiara |

`oom_score_adj` ofiary wskazuje, dlaczego padł akurat ten proces: wartość dodatnia (np. 300 u przeglądarki
bezgłowej) czyni go pierwszym kandydatem, ujemna (−998 u `runc`) chroni. Ofiara nie jest sprawcą: zużycie
`anon-rss` ofiary bywa małe (143 MB), a sprawcą są inne procesy rozsiane po serwerze.

### Przykład z danaco-nexus (10.10.2026)

W oknie 21:13 do 21:16 jądro zabijało kolejne procesy `chrome-headless` (UID 1001, `oom_score_adj:300`) z
`CONSTRAINT_NONE`, czyli z braku pamięci w całym serwerze; wywołujący zmieniali się (`python`, `runc`), a
`cpuset=` pokazywał grupy innych usług (`danaco-nexus-2-qdrant-staging.service`, `containerd.service`,
`danaco-nexus-przedsionek.service`). To wzorzec globalnego niedoboru: kolejne wnioski wymagają drugiego
źródła (zużycie pamięci z `sar -r`, lista procesów, `perf`), nie samego dziennika. Rozpracowanie:
`references/przyklady-rozpracowane.md`.

## 3. Dysk i system plików

| Wzorzec | Co oznacza |
|---|---|
| `I/O error, dev nvme0n1, sector N` | błąd odczytu lub zapisu; zbierz liczbę i sektory |
| `blk_update_request: I/O error` | żądanie zakończone błędem |
| `EXT4-fs error`, `XFS ... metadata I/O error` | uszkodzenie systemu plików; często tryb tylko do odczytu po błędzie |
| `Remounting filesystem read-only` | system plików przełączył się w odczyt z powodu błędu |
| `nvme nvme0: I/O ... timeout, aborting`, `controller reset` | opóźnienie lub reset kontrolera NVMe |
| `ata3: hard resetting link`, `SATA link down` | problem kabla lub dysku SATA |
| `md/raid`, `md: ... degraded` | macierz w stanie zdegradowanym |
| `No space left on device` (w wierszach usług) | brak miejsca albo brak i-węzłów; sprawdź `df -h`, `df -i` |

```bash
sudo journalctl -q --no-pager -k -p warning -b -g 'I/O error|EXT4-fs error|Remounting|nvme.*(timeout|reset)|hard resetting link|degraded' -o short-iso | cut -c1-200
```

Brak wierszy w oknie nie dowodzi zdrowego dysku; stan sprzętu pokazuje `smartctl` i `nvme`. Dziennik mówi, czy
jądro już zgłosiło problem.

## 4. Sieć

| Wzorzec | Co oznacza |
|---|---|
| `Link is Down`, `NIC Link is Down` | utrata łącza fizycznego |
| `carrier lost`, `eth0: Link is Up - 10Gbps` | przełączenie, zmiana prędkości |
| `NETDEV WATCHDOG: eth0 transmit queue 0 timed out` | zawieszenie kolejki nadawczej, zwykle sterownik |
| `nf_conntrack: table full, dropping packet` | przepełniona tabela połączeń; gubione pakiety |
| `TCP: request_sock_TCP: Possible SYN flooding` | przepełniona kolejka SYN |
| `[UFW BLOCK] IN=... SRC=... DPT=...` | zapora odrzuciła pakiet; to zwykle szum skanowania |
| `martian source` | pakiet z nielegalnego adresu źródłowego |

Wiersze `[UFW BLOCK]` mają priorytet 4 i potrafią dominować wyniki `-k -p warning`; wyłącz je
`-g '^(?!.*UFW BLOCK)'` albo policz (`-g 'UFW BLOCK' -o cat | wc -l`) i odłóż.

## 5. Sterowniki, sprzęt, zegar

| Wzorzec | Znaczenie |
|---|---|
| `[Firmware Bug]`, `ACPI BIOS Error` | ostrzeżenia sprzętowe obecne w każdym rozruchu: tło, nie przyczyna |
| `Machine check`, `mce:` | błąd sprzętowy procesora lub pamięci; poważny |
| `EDAC ... CE`, `UE` | poprawialne i niepoprawialne błędy pamięci ECC |
| `watchdog: BUG: soft lockup - CPU#N stuck` | procesor zablokowany w jądrze przez ponad 20 s |
| `rcu: INFO: rcu_sched detected stalls` | opóźnienie jądra, często przeciążenie |
| `thermal ... throttled`, `CPU ... temperature above threshold` | dławienie z powodu temperatury |
| `Out of memory`, `invoked oom-killer` | patrz sekcja 2 |
| `systemd-journald ... Missed N messages` lub `Suppressed N messages` | journald odrzucił nadmiar; dane niepełne |
| `time jumped`, `Time has been changed` | skok zegara; psuje korelację czasu |

## 6. Procedura

1. W oknie awarii: `sudo journalctl -q --no-pager -k --since X --until Y -p warning -o short-iso | cut -c1-200`.
2. Policz źródła wzorców (OOM, dysk, sieć, sprzęt) jednym przebiegiem `-g` i `wc -l`, zanim przeczytasz wiersze.
3. Przy OOM: `scripts/oom-jadro.sh`; rozstrzygnij `MEMCG` czy `NONE`; przy `NONE` poszukaj procesów o dużym zużyciu
   drugim źródłem (`sar`, `ps`).
4. Przy dysku i sprzęcie: potwierdź programem sprzętowym (`smartctl`, `nvme`); dziennik to zgłoszenie jądra.
5. Zapisz w raporcie godzinę, wiersze kluczowe i drugie źródło.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/jadro-oom-dysk-siec.md`
