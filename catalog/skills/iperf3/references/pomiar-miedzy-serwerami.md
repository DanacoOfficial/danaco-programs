---
skill: iperf3
danaco-id: danaco-id-1219
program: iperf3
plik: references/pomiar-miedzy-serwerami.md
temat: "Pomiar przepustowości danaco-nexus i danaco-kvm-gra2: stan programów i zapory, decyzje właściciela, kolejność pomiaru, tunel SSH, sprzątanie po teście"
---

# Pomiar między danaco-nexus a danaco-kvm-gra2

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zlecenie dotyczy przepustowości między serwerami Danaco (sieć prywatna
10.10.0.0/24, tunel `danaco-vrack` 10.77.0.0/24 albo adresy publiczne). Plik opisuje stan z 09.10.2026,
czego brakuje do pomiaru, jakie decyzje należą do właściciela, w jakiej kolejności wykonać pomiar i
jak po nim posprzątać. Stan sprawdzisz w każdej chwili skryptem `scripts/sprawdz-gotowosc.sh`.

## 1. Stan na 09.10.2026

| Element | danaco-nexus | danaco-kvm-gra2 |
|---|---|---|
| `iperf3` | 3.22, `/danaco-nexus/danaco-programs/bin/iperf3` | brak; `apt-cache policy iperf3`: `Installed: (none)`, `Candidate: 3.20-2` |
| straż pakietów | jest | jest (`/etc/danaco/pakiety-dozwolone`, 7 pozycji, bez `iperf3`) |
| biblioteki potrzebne binarce nexusa | — | `libcrypto.so.3`, `libz.so.1`, `libzstd.so.1` obecne |
| zapora `ufw` | aktywna, `deny (incoming)`, brak reguły 5201 | aktywna, `deny (incoming)`, brak reguły 5201 |
| reguły w tunelu | `9180/tcp on danaco-vrack` (diagnostyka) | `9180/tcp on danaco-vrack` |
| `enp7s0` | 10.10.0.2/24, MTU 9000, 1000 Mbit/s | 10.10.0.1/24, MTU 9000, 1000 Mbit/s |
| `danaco-vrack` | 10.77.0.2/24, MTU 1420 | 10.77.0.1/24, MTU 1420 |
| ping między serwerami | około 2 ms, 0% strat obiema drogami | — |

Wynik skryptu gotowości dla tunelu: `iperf3 na danaco-kvm-gra2: brak`, `zapora na danaco-kvm-gra2: brak reguły
dla portu 5201`, `braki: 2`, kod 3.

## 2. Decyzje właściciela

Asystent diagnostyczny nie instaluje pakietów i nie zmienia zapory. Przedstawia właścicielowi warianty:

| Wariant | Co trzeba zrobić | Zalety | Wady |
|---|---|---|---|
| A. pakiet systemowy | właściciel zatwierdza pakiet w straży na danaco-kvm-gra2 i instaluje `iperf3` (3.20-2) | aktualizacje z systemu | zmiana listy pakietów; inna wersja niż na nexusie |
| B. kopia binarki | jednorazowe skopiowanie `bin/iperf3` z nexusa do katalogu tymczasowego na danaco-kvm-gra2 i usunięcie po teście | ta sama wersja 3.22, nic nie zostaje | ręczna czynność przy każdym pomiarze |
| C. tunel SSH | bez zmian zapory: `ssh -L` do portu na 127.0.0.1 serwera; nadal wymaga programu (A lub B) | brak reguły zapory | tylko TCP; wynik ograniczony szyfrowaniem SSH |

Do wariantów A i B potrzebna jest reguła zapory na czas testu, ograniczona do interfejsu i portu,
na przykład (polecenia dla właściciela, wymagają `sudo` na danaco-kvm-gra2):

```bash
sudo ufw allow in on danaco-vrack to any port 5201 proto tcp comment 'iperf3 pomiar'
sudo ufw allow in on enp7s0 to any port 5201 proto tcp comment 'iperf3 pomiar'
sudo ufw delete allow in on danaco-vrack to any port 5201 proto tcp
```

Dla testów UDP ta sama reguła z `proto udp`. Regułę usuwa się po pomiarze.

## 3. Kolejność pomiaru po decyzji właściciela

1. `bash $SKILL_DIR/scripts/sprawdz-gotowosc.sh danaco-kvm-gra2 10.77.0.1` (oraz 10.10.0.1): `braki: 0`.
2. Serwer jednorazowy z limitem po stronie danaco-kvm-gra2, związany z adresem drogi:

   ```bash
   ssh -o BatchMode=yes danaco-kvm-gra2 'timeout 120 iperf3 -s -1 -p 5201 -B 10.10.0.1' &
   ```

3. Klient na nexusie po sekundzie przerwy, z wiązaniem i rozbiegiem:

   ```bash
   iperf3 -c 10.10.0.1 -B 10.10.0.2 -p 5201 -t 10 -O 1 -J --extra-data enp7s0 > "$TMPDIR/enp7s0-zwykly.json"
   ```

4. Powtórzenie dla `-R`, dla `-P 4` i dla drogi `10.77.0.1` (tunel); każdy test z nowym serwerem `-s -1`.
5. Ocena: `python3 $SKILL_DIR/scripts/ocena-iperf3.py PLIK --oczekiwane 940` dla `enp7s0`.
6. Sprzątanie: `pgrep -a iperf3` na obu serwerach, usunięcie reguły zapory, usunięcie kopii binarki
   (wariant B), wyniki do katalogu projektu.

## 4. Wariant z tunelem SSH (bez zmiany zapory)

```bash
ssh -o BatchMode=yes -f -N -L 15201:127.0.0.1:5201 danaco-kvm-gra2
ssh -o BatchMode=yes danaco-kvm-gra2 'timeout 60 iperf3 -s -1 -p 5201 -B 127.0.0.1' &
iperf3 -c 127.0.0.1 -p 15201 -t 10 -O 1 -J > "$TMPDIR/ssh.json"
```

Ruch idzie przez połączenie SSH (port 22, otwarty w zaporze), więc mierzysz przepustowość SSH, a nie
surowego łącza. Opcja `-R` działa, UDP nie. Tunel `ssh -f -N` zamykasz po teście po PID procesu.

## 5. Pomiar w obu kierunkach i z obu stron

`-R` mierzy kierunek serwer → klient bez zamiany ról. Gdy wynik jest zaskakujący, warto zamienić role
(serwer na nexusie, klient na danaco-kvm-gra2); wymaga to reguły zapory na nexusie (tam także `deny
(incoming)`). Porównanie obu układów odróżnia problem kierunku od problemu jednej maszyny.

## 6. Co zapisać w raporcie

- Wariant przygotowania (A, B, C) i kto go zatwierdził.
- Wersje `iperf3` po obu stronach.
- Dla każdej drogi i kierunku: `receiver` w Mbit/s, retransmisje, CPU obu stron.
- Zestawienie z `ping` i MTU drogi (9000 dla `enp7s0`, 1420 dla tunelu).
- Potwierdzenie sprzątania: brak procesów, reguła usunięta, kopia binarki usunięta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `iperf3` · danaco-id-1219 · plik `references/pomiar-miedzy-serwerami.md`
