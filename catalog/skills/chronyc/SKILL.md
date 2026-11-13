---
name: chronyc
description: "chronyc (chrony 4.8): odczyt stanu synchronizacji czasu serwera z demona chronyd: przesunięcie zegara względem NTP, stratum i źródło odniesienia (tracking), lista źródeł NTP z jakością i osiągalnością (sources -v), stabilność źródeł (sourcestats), liczba źródeł online (activity), wynik CSV do skryptów (-c). Polecenia zmieniające zegar wymagają roota i zgody właściciela. Sięgaj po ten skill przy zleceniach: czy zegar serwera jest zsynchronizowany, błąd certyfikatu TLS not yet valid albo expired przy poprawnej dacie ważności, wygasające tokeny, rozjazd czasu między danaco-nexus i danaco-kvm-gra2, kolejność wpisów w dziennikach się nie zgadza, z jakich serwerów NTP korzysta serwer."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie chronyc (odczyt bez roota); danaco-kvm-gra2: /usr/bin/chronyc przez ssh danaco-kvm-gra2; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1227
  program: chronyc
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "4.8"
---

# chronyc — stan synchronizacji czasu

`chronyc` to klient demona `chronyd`, który utrzymuje zegar serwera zgodny z serwerami NTP. W diagnostyce
służy do odczytu: o ile zegar odbiega od czasu wzorcowego, z jakich źródeł korzysta i czy są osiągalne.
Zły czas psuje TLS (certyfikat „jeszcze nieważny”), tokeny z krótkim terminem, kolejność wpisów
w dziennikach i porównanie zdarzeń między serwerami.

Najważniejsza wiedza:

- Odczyt (`tracking`, `sources`, `sourcestats`, `activity`) działa bez roota przez gniazdo demona.
  `ntpdata`, `authdata` (szczegóły NTS) i polecenia zmieniające (`makestep`, `burst`, `online`) bez
  roota dają `501 Not authorised`.
- Serwery Danaco korzystają z pul Ubuntu (`/etc/chrony/sources.d/ubuntu-ntp-pools.sources`) z NTS;
  `makestep 1 3` w konfiguracji pozwala na skok zegara tylko przy pierwszych trzech aktualizacjach.
- Gdy `chronyd` nie działa, każde polecenie kończy się `506 Cannot talk to daemon` — sprawdź
  `systemctl status chrony`.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| strefa czasowa, czy NTP jest włączony w systemd | `timedatectl` |
| dziennik demona (utrata źródeł, skoki) | `journalctl -u chrony` |
| czas na innym serwerze | `ssh danaco-kvm-gra2 'chronyc -c tracking'` |
| data ważności certyfikatu | `openssl x509 -noout -dates` |

## 2. Polecenia odczytu

| Polecenie | Wynik |
|---|---|
| `tracking` | źródło odniesienia, stratum, `System time` (odchylenie zegara teraz), `Last offset`, `RMS offset`, `Frequency`, `Leap status` |
| `sources -v` | źródła z legendą kolumn: `^` serwer, `*` wybrane, `+` łączone, `-` odrzucone, `?` nieosiągalne, `x` fałszywe |
| `-n sources` | to samo bez rozwiązywania nazw (szybciej, bez DNS) |
| `sourcestats` | stabilność źródeł: odchylenie częstotliwości, offset, odchylenie standardowe |
| `activity` | ile źródeł jest online i offline |
| `-c tracking` | jeden wiersz CSV: identyfikator, adres, stratum, czas odniesienia, offset systemu, ostatni offset, RMS, częstotliwość, … , `Leap status` |

## 3. Szybki start

```bash
chronyc tracking
chronyc -n sources
chronyc -c tracking | python3 $SKILL_DIR/scripts/ocen-czas.py
```

## 4. Odczyt wyniku (danaco-nexus, 10.10.2026)

```text
Reference ID    : B97DBE7B (ntp-nts-3.ps5.canonical.com)
Stratum         : 3
System time     : 0.000333457 seconds fast of NTP time
Leap status     : Normal
```

| Pole | Ocena |
|---|---|
| `System time` | do 10 ms — norma; 10–100 ms — sprawdź źródła; powyżej 1 s — błędy TLS i tokenów |
| `Stratum` | 2–4 typowo; 16 oznacza brak synchronizacji |
| `Leap status` | `Normal`; `Not synchronised` — zegar nie jest prowadzony |
| `Reach` w `sources` | `377` (ósemkowo) — ostatnie 8 zapytań udanych; `0` — źródło nieosiągalne |
| `Last sample` | `+/-` to margines błędu pomiaru |

## 5. Przepisy

### Przepis 1: wersja

```bash przepis
chronyc -v
# oczekiwane: chronyc (chrony) version 4.8
```

### Przepis 2: stan synchronizacji i ocena

```bash przepis
chronyc -c tracking | python3 $SKILL_DIR/scripts/ocen-czas.py
# oczekiwane: ocena:
```

### Przepis 3: źródła bez DNS i aktywność

```bash przepis
chronyc -n sources | head -2
chronyc activity | grep -o 'sources online'
# oczekiwane: MS Name/IP address
# oczekiwane: sources online
```

### Przepis 4: ocena danych zapisanych (rozjechany zegar)

```bash przepis
echo 'B97DBE7B,185.125.190.123,16,0.0,-2.500000000,0.1,0.2,9.1,0.0,0.5,0.01,0.002,1044.2,Not synchronised' > zapis.csv
python3 $SKILL_DIR/scripts/ocen-czas.py < zapis.csv || echo "kod=$?"
# oczekiwane: ocena: zegar niezsynchronizowany
# oczekiwane: kod=2
```

### Przepis 5: polecenia uprzywilejowane bez roota

```bash przepis
(chronyc ntpdata 2>&1 || true) | head -1
# oczekiwane: 501 Not authorised
```

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z innym serwerem
ssh -o BatchMode=yes danaco-kvm-gra2 'chronyc -c tracking' | python3 $SKILL_DIR/scripts/ocen-czas.py
```

## 6. Pułapki

1. `System time ... fast/slow` to odchylenie **teraz**; `Last offset` to ostatnia poprawka. Oceniaj
   pierwsze.
2. `chronyc` bez `-n` rozwiązuje nazwy przez DNS — przy awarii DNS wisi; w diagnozie używaj `-n`.
3. `makestep`, `burst`, `settime`, `online/offline` zmieniają zegar albo źródła: tylko na polecenie
   właściciela, przez `sudo`.
4. Skok zegara w przód o sekundy potrafi unieważnić sesje i zadania cron — nie wymuszaj go w czasie pracy
   usług.
5. Kontenery Docker korzystają z zegara gospodarza; ich czasu nie ustawia się osobno.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Certyfikat jest jeszcze nieważny” | `chronyc tracking`; przy dużym `System time` — `sources`, dziennik `journalctl -u chrony` |
| „Porównaj czas serwerów” | `-c tracking` lokalnie i przez ssh, porównanie offsetów |
| „Czy NTP działa?” | `activity`, kolumna `Reach` w `-n sources` |

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/ocen-czas.py](scripts/ocen-czas.py) | gdy chcesz z wyniku `chronyc -c tracking` dostać ocenę synchronizacji i kod wyjścia do skryptu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `chronyc` · danaco-id-1227 · plik `SKILL.md`
