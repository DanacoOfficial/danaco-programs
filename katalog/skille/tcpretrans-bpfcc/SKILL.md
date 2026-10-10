---
name: tcpretrans-bpfcc
description: "tcpretrans-bpfcc: wypisuje na żywo każdą retransmisję TCP z czasem, PID, adresem i portem lokalnym oraz zdalnym i stanem połączenia (ESTABLISHED, SYN_SENT i inne). Na danaco-nexus to nakładka na skrypt bpftrace /usr/sbin/tcpretrans.bt (bpftrace 0.25.0), bo wersja Pythona z bcc nie działa na jądrze 7.0; zliczanie per połączenie daje skrypt paczki. Nakładka sama podnosi uprawnienia przez sudo i nie przyjmuje opcji. Sięgaj po ten skill przy zleceniach: skąd biorą się retransmisje TCP, które połączenie albo host gubi pakiety, nstat pokazuje rosnące TcpRetransSegs, niestabilna sieć do konkretnego hosta, wolne transfery do jednego klienta."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie tcpretrans-bpfcc (nakładka wywołuje sudo -n i bpftrace); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1237
  program: tcpretrans-bpfcc
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "bpftrace 0.25.0, tcpretrans.bt"
---

# tcpretrans-bpfcc — retransmisje TCP na żywo

Retransmisja to ponowne wysłanie segmentu TCP, na który nie przyszło potwierdzenie. Pojedyncze są
normalne; seria do jednego hosta oznacza utratę pakietów na łączu, przeciążenie albo zaporę gubiącą
ruch. Program podpina się pod funkcję jądra `tcp_retransmit_skb` i wypisuje wiersz na każdą
retransmisję, z niewielkim narzutem w porównaniu z `tcpdump`.

Najważniejsza wiedza:

- Polecenie `tcpretrans-bpfcc` na danaco-nexus to nakładka `/danaco-nexus/danaco-programs/bin/tcpretrans-bpfcc`
  uruchamiająca `bpftrace /usr/sbin/tcpretrans.bt`. Oryginał w Pythonie z pakietu `bpfcc-tools`
  (`/usr/sbin/tcpretrans-bpfcc`) nie kompiluje się na jądrze 7.0 (`BPF_TRACE_FSESSION`,
  `struct bpf_task_work`), a bcc 0.35.0 nie ma wersji CO-RE tego narzędzia.
- Nakładka **nie przyjmuje opcji** poza `-h`: opcje `-c` (zliczanie) i `-l` (sondy utraty) z oryginału
  są odrzucane kodem 2. Zliczanie per połączenie robi `scripts/zlicz-retransmisje.py`.
- Nie pisz `sudo tcpretrans-bpfcc` (trafia na zepsuty oryginał przez `secure_path`); nakładka sama
  wywołuje `sudo -n`. Zawsze `timeout -s INT N`.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| ile retransmisji w sumie, trend liczników | `nstat -az TcpRetransSegs TcpExtTCPLostRetransmit` |
| treść i flagi pakietów, duplikaty ACK | `tcpdump` |
| na którym przeskoku giną pakiety | `mtr` |
| połączenia z bajtami i czasem trwania | `tcplife-bpfcc` |
| stan gniazda, rtt i retransmisje jednego połączenia | `ss -tni dst ADRES` |

## 2. Szybki start

```bash
nstat -az TcpRetransSegs
timeout -s INT 60 tcpretrans-bpfcc > "$TMPDIR/retrans.txt"
python3 $SKILL_DIR/scripts/zlicz-retransmisje.py "$TMPDIR/retrans.txt"
```

Najpierw licznik systemowy (czy retransmisje w ogóle rosną), potem minuta śledzenia i ranking połączeń.

## 3. Odczyt wyniku

```text
Attached 3 probes
Tracing tcp retransmits. Hit Ctrl-C to end.
TIME     PID               LADDR:LPORT           RADDR:RPORT  STATE
04:20:11 2226755     5.39.69.152:22      178.43.193.50:63964  ESTABLISHED
```

`PID` to proces na procesorze w chwili retransmisji — zwykle `0` (jądro z przerwania timera), więc nie
wskazuje właściciela połączenia. Właściciela ustalisz z portu lokalnego: `ss -tnp sport = :22`.
`STATE` inny niż `ESTABLISHED` (np. `SYN_SENT`) oznacza retransmisję nawiązania połączenia — cel nie
odpowiada albo zapora odrzuca pakiety bez odpowiedzi.

## 4. Przepisy

### Przepis 1: pomoc nakładki

```bash przepis
tcpretrans-bpfcc -h
# oczekiwane: Użycie: tcpretrans-bpfcc
```

### Przepis 2: opcje oryginału są odrzucane

```bash przepis
tcpretrans-bpfcc -c 2>&1 || echo "kod=$?"
# oczekiwane: opcja -c nieobsługiwana
# oczekiwane: kod=2
```

### Przepis 3: pięć sekund śledzenia

```bash przepis
timeout -s INT 5 tcpretrans-bpfcc > wynik.txt 2>&1 || echo "kod=$?"
grep -E 'LADDR:LPORT' wynik.txt
# oczekiwane: RADDR:RPORT  STATE
```

### Przepis 4: zliczanie per połączenie z zapisu

```bash przepis
cat > zapis.txt <<'TXT'
TIME     PID               LADDR:LPORT           RADDR:RPORT  STATE
04:20:11 0           5.39.69.152:22      178.43.193.50:63964  ESTABLISHED
04:20:12 0           5.39.69.152:22      178.43.193.50:63964  ESTABLISHED
04:20:13 0           5.39.69.152:443       31.0.12.7:51000   ESTABLISHED
TXT
python3 $SKILL_DIR/scripts/zlicz-retransmisje.py zapis.txt
# oczekiwane: 2  5.39.69.152:22 -> 178.43.193.50:63964  ESTABLISHED
# oczekiwane: hosty zdalne: 178.43.193.50 2
```

## 5. Pułapki

1. `sudo tcpretrans-bpfcc` uruchamia zepsuty oryginał z `/usr/sbin` — pisz bez `sudo`.
2. Opcje `-c`, `-l`, `-4`, `-6` oryginału nie działają w nakładce; zliczanie daje skrypt paczki.
3. Skrypt `tcpretrans.bt` nie śledzi sond utraty (TLP), tylko właściwe retransmisje.
4. Kolumna `PID` prawie zawsze pokazuje `0` albo przypadkowy proces — nie przypisuj po niej winy.
5. Retransmisje własnej sesji SSH (port 22) przy słabym łączu klienta są normalne; odfiltruj je przed
   oceną usług.
6. Pierwsze wiersze `Attached 3 probes` i `Tracing tcp retransmits` trafiają do tego samego wyjścia;
   skrypt zliczający je pomija.

## 6. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „nstat pokazuje rosnące retransmisje” | minuta `tcpretrans-bpfcc`, ranking połączeń i hostów |
| „Transfer do klienta jest wolny” | śledzenie z filtrem adresu w wyniku, potem `mtr` do tego hosta |
| „Połączenia wychodzące wiszą” | retransmisje w stanie `SYN_SENT`: cel albo zapora po drodze |

## 7. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/zlicz-retransmisje.py](scripts/zlicz-retransmisje.py) | gdy chcesz policzyć retransmisje na połączenie i na host zdalny (zamiast opcji -c oryginału) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tcpretrans-bpfcc` · danaco-id-1237 · plik `SKILL.md`
