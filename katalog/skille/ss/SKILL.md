---
name: ss
description: "Gniazda sieciowe serwera (iproute2 6.19, następca netstat): porty nasłuchujące TCP i UDP (-ltn, -lun), procesy gniazd (-p), połączenia według stanu (established, time-wait), filtry po porcie i adresie ('sport = :443'), podsumowanie (-s), szczegóły TCP (-i: rtt, retransmisje, okno). Używaj zawsze, gdy trzeba ustalić, co nasłuchuje na porcie, czy aplikacja otworzyła port i na jakim adresie, ile jest połączeń do usługi, czy port testowy jest wolny, albo zbadać retransmisje połączenia. Otwarte pliki procesu pokazuje lsof, trasę mtr, pakiety tcpdump."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; -p bez sudo pokazuje procesy tylko własnego konta; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0340
  program: ss
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "iproute2 6.19.0"
---

# ss — gniazda, porty i połączenia

## Zasady

1. `-n` zawsze (numery zamiast nazw usług); `-H` usuwa nagłówek w skryptach.
2. `-p` bez sudo pokazuje proces tylko dla gniazd własnego konta. Pusta kolumna procesu nie znaczy,
   że port jest wolny.
3. Filtr ma składnię wyrażeń i wymaga spacji: `'sport = :8080'`, `'( dport = :443 or dport = :80 )'`.
   Całość w apostrofach.
4. Adres nasłuchu: `127.0.0.1:PORT` tylko lokalnie; `0.0.0.0:PORT` i `[::]:PORT` na wszystkich
   interfejsach (z zewnątrz, o ile przepuści zapora UFW). Serwery testowe uruchamiaj na `127.0.0.1`.
5. Tysiące `TIME-WAIT` do jednego celu oznaczają klienta otwierającego połączenie na każde żądanie
   (brak keep-alive).

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-l`, `-a` | tylko nasłuchujące / wszystkie |
| `-t`, `-u`, `-x` | TCP, UDP, gniazda uniksowe |
| `-n`, `-H` | bez nazw / bez nagłówka |
| `-p` | proces gniazda |
| `-s` | podsumowanie |
| `-i` | szczegóły TCP (rtt, cwnd, retrans) |
| `-e`, `-m` | rozszerzone informacje, pamięć gniazda |
| `state established`, `state time-wait` | filtr stanu |
| `'sport = :P'`, `'dport = :P'`, `'dst 1.2.3.4'` | filtr portu i adresu |

## Przepisy

### Przepis 1. Kto nasłuchuje na porcie SSH

```bash przepis
ss -ltn 'sport = :22'
# oczekiwane: LISTEN
# oczekiwane: :22
```

### Przepis 2. Czekanie, aż serwer testowy otworzy port

```bash przepis
python3 -m http.server 18767 --bind 127.0.0.1 >/dev/null 2>&1 & S=$!
for i in $(seq 50); do ss -Hltn 'sport = :18767' | grep -q LISTEN && break; sleep 0.1; done
ss -Hltnp 'sport = :18767' | grep -o 'python3' | head -1
kill "$S"
# oczekiwane: python3
```

### Przepis 3. Czy port jest wolny przed startem usługi

```bash przepis
P=18768
if ss -Hltn "sport = :$P" | grep -q .; then echo "port-$P-zajety"; else echo "port-$P-wolny"; fi
# oczekiwane: port-18768-wolny
```

### Przepis 4. Podsumowanie gniazd

```bash przepis
ss -s | head -2
# oczekiwane: TCP:
```

### Przepis 5. Liczba połączeń w każdym stanie TCP

```bash przepis
ss -Htan | awk '{print $1}' | sort | uniq -c | sort -rn | head -5
# oczekiwane: LISTEN
```

### Przepis 6. Szczegóły TCP: rtt i retransmisje połączeń

```bash przepis
ss -tni state established | grep -o 'rtt:[0-9.]*/[0-9.]*' | head -2
# oczekiwane: rtt:
```

Rosnące `retrans` przy połączeniu z klientem wskazuje straty na trasie; dalej `mtr` i
`tcpretrans-bpfcc`.

### Przepis 7. Procesy wszystkich kont na portach

```bash przepis-bez-uruchomienia
# powód: wymaga sudo (procesy innych kont)
sudo ss -ltnp
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Error: an inet prefix is expected` | filtr bez spacji (`sport=:80`) | `'sport = :80'` |
| pusta kolumna procesu | gniazdo innego konta | `sudo ss -ltnp` |
| usługa niedostępna z zewnątrz | nasłuch na `127.0.0.1` albo zapora | adres nasłuchu, `ufw status` |
| port zajęty po zatrzymaniu procesu | gniazdo w `TIME-WAIT` albo proces jeszcze żyje | `ss -tan 'sport = :P'`, `SO_REUSEADDR` w serwerze |

## Powiązane programy

`lsof` (pliki i gniazda procesu), `nstat` (liczniki protokołów), `tcpdump` (pakiety), `mtr` (trasa),
`tcplife-bpfcc` (czas życia połączeń), `ip` (adresy i trasy).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ss` · danaco-id-0340 · plik `SKILL.md`
