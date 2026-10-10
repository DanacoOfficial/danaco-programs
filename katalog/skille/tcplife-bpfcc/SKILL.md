---
name: tcplife-bpfcc
description: "tcplife-bpfcc (libbpf-tools z bcc 0.35.0, eBPF CO-RE): po zamknięciu każdego połączenia TCP wypisuje proces, PID, adresy i porty lokalne oraz zdalne, kilobajty wysłane i odebrane oraz czas trwania w milisekundach; filtry procesu (-p), portów lokalnych (-L) i zdalnych (-D), tylko IPv4 (-4) albo IPv6 (-6), czas (-T), szerokie kolumny (-w). Nie podsłuchuje treści. Nakładka sama podnosi uprawnienia przez sudo. Sięgaj po ten skill przy zleceniach: z kim łączy się usługa i jak długo trwają połączenia, który proces przesyła najwięcej danych, krótkie połączenia do zewnętrznych usług, ruch sieciowy per proces bez tcpdump."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie tcplife-bpfcc (nakładka wywołuje sudo -n); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1236
  program: tcplife-bpfcc
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "bcc 0.35.0 libbpf-tools"
---

# tcplife-bpfcc — zakończone połączenia TCP z procesem i bajtami

Program śledzi zmiany stanu gniazd TCP w jądrze i po zamknięciu połączenia wypisuje jeden wiersz:
kto (proces, PID), z kim (adresy, porty), ile (kilobajty w obie strony) i jak długo. To przegląd
ruchu bez przechwytywania pakietów i bez treści.

Najważniejsza wiedza:

- `tcplife-bpfcc` na danaco-nexus to nakładka na binarkę CO-RE `diagnostyka/bcc-libbpf/bin/tcplife`
  (bcc 0.35.0). Wersja Pythona z `/usr/sbin/tcplife-bpfcc` nie kompiluje się na jądrze 7.0
  (`use of undeclared identifier 'BPF_TRACE_FSESSION'`), a `sudo tcplife-bpfcc` trafia na nią.
  Uruchamiaj bez `sudo`.
- Program nie ma argumentu czasu: zawsze `timeout -s INT N` (kod 124 przy normalnym końcu).
- Widać tylko połączenia **zakończone** w czasie pomiaru; długie połączenia (SSH, WebSocket, bazy)
  pokaże `ss -tnpi`.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| otwarte gniazda teraz, z procesem | `ss -tnp`, `ss -tnpi` (liczniki bajtów, rtt) |
| treść i flagi pakietów | `tcpdump` |
| retransmisje i utrata pakietów | `tcpretrans-bpfcc`, `nstat` |
| przepustowość na proces na żywo | `nethogs` |
| przepustowość łącza między serwerami | `iperf3` |

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `-T` | kolumna czasu `HH:MM:SS` |
| `-w` | szerokie kolumny (adresy IPv6) |
| `-p PID` | tylko jeden proces |
| `-L PORT[,PORT]` | tylko porty lokalne (usługa na serwerze) |
| `-D PORT[,PORT]` | tylko porty zdalne (połączenia wychodzące) |
| `-4` / `-6` | tylko IPv4 / IPv6 |

## 3. Szybki start

```bash
timeout -s INT 60 tcplife-bpfcc -T -w > "$TMPDIR/tcplife.txt"
python3 $SKILL_DIR/scripts/ranking-polaczen.py "$TMPDIR/tcplife.txt"
timeout -s INT 30 tcplife-bpfcc -D 443 -T
```

Pierwsze dwa: minuta zakończonych połączeń i ranking procesów oraz adresów zdalnych po bajtach.
Trzecie: połączenia wychodzące do portu 443.

## 4. Odczyt wyniku

```text
TIME(s)  PID     COMM             LADDR      LPORT RADDR      RPORT TX_KB  RX_KB  MS
04:20:03 286153  sasiedzi         10.77.0.2  32840 10.77.0.1  9180  0.11   293.45 16.90
```

`TX_KB` i `RX_KB` są z perspektywy serwera, na którym działa program. Połączenia lokalne
(`127.0.0.1`) występują dwa razy — raz dla każdej strony. `PID` i `COMM` to proces, który był
właścicielem gniazda przy zmianie stanu; dla połączeń przychodzących bywa to wątek serwera.

## 5. Przepisy

### Przepis 1: wersja i pomoc

```bash przepis
tcplife-bpfcc -V
tcplife-bpfcc --help | grep -E -- '-D, --remoteport'
# oczekiwane: tcplife 0.1
# oczekiwane: remote ports to trace
```

### Przepis 2: pięć sekund połączeń z czasem

```bash przepis
timeout -s INT 5 tcplife-bpfcc -T -w > wynik.txt || echo "kod=$?"
head -1 wynik.txt
# oczekiwane: kod=124
# oczekiwane: RX_KB
```

### Przepis 3: ranking z zapisu

```bash przepis
cat > zapis.txt <<'TXT'
TIME(s)  PID     COMM             LADDR           LPORT RADDR           RPORT TX_KB  RX_KB  MS
04:20:03 286153  sasiedzi         10.77.0.2       32840 10.77.0.1       9180  0.11   293.45 16.90
04:20:04 286153  sasiedzi         10.77.0.2       32842 10.77.0.1       9180  0.10   100.00 10.00
04:20:05 4100    curl             5.39.69.152     40100 140.82.112.3    443   1.20   35.00  220.00
TXT
python3 $SKILL_DIR/scripts/ranking-polaczen.py zapis.txt
# oczekiwane: sasiedzi: połączeń 2, wysłane 0.2 KB, odebrane 393.4 KB
# oczekiwane: 10.77.0.1:9180: połączeń 2
```

## 6. Pułapki

1. `sudo tcplife-bpfcc` uruchamia niedziałającą wersję Pythona z `/usr/sbin` — pisz bez `sudo`.
2. Bez `timeout` program działa do Ctrl-C.
3. Połączenia trwające dłużej niż pomiar nie pojawią się — uzupełnij `ss -tnpi`.
4. Bez `-w` adresy IPv6 są ucinane.
5. Ruch UDP (DNS, WireGuard `danaco-vrack`) nie jest pokazywany.
6. Wynik zawiera adresy klientów — zapisuj w `$TMPDIR` i usuń po diagnozie.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Z czym łączy się usługa?” | `timeout -s INT 120 tcplife-bpfcc -p PID -T -w`, ranking adresów zdalnych |
| „Kto pobiera najwięcej?” | minuta pomiaru, `ranking-polaczen.py` po bajtach odebranych |
| „Czy klienci łączą się na krótko i często?” | `-L 443 -T` i rozkład kolumny `MS` |

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/ranking-polaczen.py](scripts/ranking-polaczen.py) | gdy chcesz z wyniku policzyć połączenia i kilobajty na proces oraz na adres zdalny |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tcplife-bpfcc` · danaco-id-1236 · plik `SKILL.md`
