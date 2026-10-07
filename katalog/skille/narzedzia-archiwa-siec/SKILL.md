---
name: narzedzia-archiwa-siec
description: "Archiwa i diagnoza sieci podstawowymi narzędziami: gzip/gunzip i unzip (bezpieczne rozpakowanie archiwum od klienta, polskie nazwy z Windows, bomby kompresyjne, test integralności) oraz dig, mtr, ss i wget (rekordy DNS domeny — A, MX, SPF, DMARC, CAA, odwrotny; trasa i straty do hosta; co nasłuchuje na porcie; pobieranie z kodami błędów). Sięgaj po ten skill przy „rozpakuj zip od klienta”, „krzaki w nazwach plików”, „czy archiwum jest całe”, „domena nie działa / poczta nie dochodzi”, „sprawdź DNS”, „gdzie giną pakiety”, „co słucha na porcie”, „pobierz plik”."
license: "gzip (GPL-3.0-or-later), Info-ZIP unzip (licencja Info-ZIP), GNU Wget (GPL-3.0-or-later), dig z BIND (MPL-2.0), mtr (GPL-2.0-or-later), ss z iproute2 (GPL-2.0-or-later); użycie komercyjne bez ograniczeń."
---

# narzedzia-archiwa-siec — archiwa od klienta i diagnoza sieci

## 1. Do czego służy i kiedy po co innego

Dwie umiejętności: **przyjąć i wydać archiwum bez szkody** (gzip, gunzip, unzip) oraz **ustalić,
dlaczego coś w sieci nie działa** (dig → DNS, mtr → trasa, ss → gniazda lokalne, wget → pobranie).

| Zadanie | Tu | Gdzie indziej |
|---|---|---|
| jeden plik/strumień do `.gz` | `gzip -k`, `pigz` (wielowątkowo) | — |
| archiwum wielu plików z prawami Unix | — | `tar` (skill `tar`) |
| `.7z`, `.rar`, zip z AES | — | `7z`, `unar` |
| zapytania API, nagłówki, POST | — | `curl` |
| pełna kontrola poczty domeny (SPF/DMARC z oceną) | `dig` do szybkiego podglądu | `checkdmarc` (skill `bezpieczenstwo-poczty-i-biura`) |
| TLS i certyfikat | — | `testssl.sh`, `openssl s_client` |

## 2. Gdzie co działa (sprawdzone 01.10.2026)

- **Sesja konta na danaco-nexus** (admin, agent): pełna sieć bez pośrednika — `dig`, `mtr`, `wget`
  działają; resolver lokalny `127.0.0.53` (systemd-resolved).
- **Piaskownica `run_program` agenta Nexusa:** sieć tylko przez pośrednika HTTP(S)
  `127.0.0.1:3128` na portach 80/443, adresy publiczne. `wget` działa (zmienne proxy ustawia
  `run_program`), `dig` i `mtr` NIE (DNS/UDP i ICMP nie przechodzą przez pośrednika HTTP). W
  piaskownicy rekordy DNS sprawdzisz przez DNS-over-HTTPS:
  `curl -s -H 'accept: application/dns-json' 'https://cloudflare-dns.com/dns-query?name=DOMENA&type=MX'`.
- `gzip`, `unzip`, `ss` działają wszędzie (lokalne).

## 3. Archiwa — przepisy

### Przepis 1. Archiwum od klienta: najpierw obejrzyj, potem rozpakuj do pustego katalogu

```bash
unzip -l paczka.zip | tail -3                  # liczba plików i rozmiar PO rozpakowaniu
zipinfo -t paczka.zip                          # „N files, X bytes uncompressed, Y compressed”
unzip -l paczka.zip | awk '$4 ~ /^\// || $4 ~ /\.\.\//'   # ścieżki bezwzględne i ../
d=$(mktemp -d "$TMPDIR/paczka.XXXXXX") && unzip -q -d "$d" paczka.zip
```

Decyzje przed rozpakowaniem:
- rozmiar po rozpakowaniu > wolne miejsce / 2 albo stopień kompresji > 100:1 → podejrzenie bomby;
  rozpakuj fragment (`unzip paczka.zip 'katalog/*'`) albo odmów;
- ścieżki z `../` lub `/` → archiwum złośliwe albo niedbałe. **Sprawdzone:** Info-ZIP `unzip` 6.00
  obcina `../` (plik `../ucieczka.txt` trafił do katalogu docelowego jako `ucieczka.txt`, nic nie
  wyszło poza katalog); własne skrypty rozpakowujące tę ochronę muszą mieć same;
- zawsze do **pustego** katalogu z `mktemp` — `unzip` bez `-o` pyta o nadpisanie i w skrypcie bez
  terminala zawiśnie (`-n` = nigdy nie nadpisuj, `-o` = zawsze).

### Przepis 2. „Krzaki” w polskich nazwach z Windows

Zip spakowany Eksploratorem Windows zapisuje nazwy w stronie kodowej DOS (CP852), bez flagi UTF-8.

```bash
unzip -l windows.zip          # Za����_g��l�.txt   ← znak rozpoznawczy
unzip -O CP852 -d cel windows.zip    # Zażółć_gęślą.txt — poprawnie
```

Sprawdzone na archiwum z nazwą zakodowaną w CP852: bez `-O` nazwa z bajtami spoza UTF-8, z
`-O CP852` poprawna. Python `zipfile` pokazuje taką nazwę jako `Za╛óêå_g⌐ÿlÑ.txt` (dekoduje CP437)
— naprawa w Pythonie: `nazwa.encode('cp437').decode('cp852')`, gdy flaga UTF-8 (bit 0x800) nie jest
ustawiona. Archiwa z macOS/Linuksa mają UTF-8 i nie wymagają `-O`. Odwrotny kierunek (wydajesz
klientowi na Windows): `zip` z Info-ZIP zapisuje UTF-8 z flagą — współczesny Eksplorator Windows
czyta poprawnie; dla bardzo starych systemów `7z a -tzip -mcu=on`.

### Przepis 3. Integralność: zanim użyjesz pobranego archiwum

```bash
gzip -t plik.gz; echo $?          # 0 = całe; obcięte: „unexpected end of file”, kod 1
unzip -tq paczka.zip              # „No errors detected in compressed data of paczka.zip.”
sha256sum -c plik.gz.sha256       # gdy dostawca publikuje sumę — to jedyny dowód autentyczności
```

`-t` wykrywa uszkodzenie (CRC), nie podmianę — do tego suma od dostawcy albo podpis (`gpg --verify`).

### Przepis 4. Kompresja gzip: poziom i wątki

```bash
gzip -k plik          # -k zostawia oryginał (bez niego gzip KASUJE źródło)
pigz -k -p 8 plik     # to samo wielowątkowo, wynik zgodny z gzip
gzip -l plik.gz       # stopień kompresji bez rozpakowania (poprawny dla < 4 GiB rozmiaru)
```

Pomiar na `INDEKS.md` (290 003 B): poziom 1 → 127 081 B w 0,011 s; 6 (domyślny) → 110 652 B w
0,015 s; 9 → 110 548 B w 0,017 s. Poziom 9 prawie nic nie daje ponad 6 — nie warto. Gdy liczy się
rozmiar, lepszy jest inny format (`zstd -19`, `xz`, skill `tar`), gdy czas — `-1` albo `zstd -3`.
Już skompresowanych danych (JPEG, MP4, PDF, zip) nie kompresuj — zysk ~0%.

### Przepis 5. Bomba kompresyjna w praktyce

```bash
head -c 1G /dev/zero | gzip -1 > bomba.gz     # 4 683 762 B na dysku
gzip -l bomba.gz                               # uncompressed 1073741824, ratio 99,6%
zcat plik.gz | head -c 100M > probka           # bezpieczne: czytasz najwyżej 100 MB
```

1 GiB zer kompresuje się do 4,5 MB (229:1). Strumieniuj i ograniczaj (`head -c`), zamiast
rozpakowywać w całości plik z nieznanego źródła.

## 4. Sieć — przepisy

### Przepis 6. DNS domeny — szybki przegląd (strona, poczta, certyfikat)

```bash
D=danacogroup.com.pl
dig +short $D A; dig +short $D AAAA        # 137.74.41.149; brak AAAA = brak IPv6
dig +short $D MX                           # 1 mail.danaco-group.pl.
dig +short TXT $D | grep -i spf            # SPF (v=spf1 …)
dig +short TXT _dmarc.$D                   # "v=DMARC1; p=none; rua=mailto:…; aspf=r"
dig +short CAA $D                          # 0 issue "letsencrypt.org"
dig +short -x 5.39.69.152                  # odwrotny: mail.danaco-nexus.pl.
```

Jak czytać (sprawdzone 01.10.2026 na domenie firmowej):
- **MX** wskazuje host poczty — musi mieć rekord A i (dla wysyłki) zgodny rekord odwrotny PTR.
- **DMARC `p=none`** tylko raportuje; ochrona przed podszywaniem zaczyna się od `p=quarantine`/`reject`.
  Pełną ocenę (liczba zapytań SPF ≤ 10, składnia) daje `checkdmarc`.
- **CAA** ogranicza, kto wystawi certyfikat: tu tylko Let's Encrypt — inny dostawca (np. Cloudflare
  z innym CA) dostanie odmowę wystawienia.

### Przepis 7. Zmiana DNS „nie działa” — cache, TTL i autorytatywne serwery

```bash
dig +noall +answer $D A                    # 299 IN A …   ← TTL pozostały w cache resolvera
dig @1.1.1.1 +noall +answer +stats $D A    # 300 … Query time: 18 msec — inny resolver
dig +short NS $D; dig @<serwer-NS> $D A +norecurse   # odpowiedź u źródła
dig +trace $D A | tail -5                  # pełna ścieżka od root
```

Decyzja: autorytatywny NS ma nową wartość, a resolver starą → poczekaj TTL (sekundy w drugiej
kolumnie). Autorytatywny ma starą → zmiana nie została zapisana u operatora DNS. Przed planowaną
migracją obniż TTL (np. do 300) dobę wcześniej.

### Przepis 8. Gdzie giną pakiety — `mtr` w trybie raportu

```bash
mtr -rwzc 20 -n HOST          # 20 próbek na skok, numery AS, bez rozwiązywania nazw
```

Wynik do 1.1.1.1 (sprawdzone): skok 8 `???` z **100% strat**, a skoki 9–11 z 0% → to NIE awaria:
router po drodze ogranicza odpowiedzi ICMP. Prawdziwy problem to strata, która **zaczyna się na
skoku N i trwa do celu**. Skok 10 miał średnio 12,5 ms przy 4–5 ms sąsiadów i dużym odchyleniu —
to obciążony router odpowiadający wolno na ICMP, nie opóźnienie ruchu. Oceniaj zawsze ostatni
wiersz (cel): strata > 1% albo opóźnienie rosnące od pewnego skoku do końca.

### Przepis 9. Co nasłuchuje i z kim rozmawiamy — `ss`

```bash
ss -ltnp                                # porty TCP w stanie LISTEN (+ procesy: własne; sudo — wszystkie)
ss -ltnp 'sport = :16000'               # czy mój serwer testowy już wstał
ss -tn state established '( dport = :443 )' | wc -l
ss -s                                   # podsumowanie: estab, timewait, orphaned
```

Odczyt: `127.0.0.1:PORT` — tylko lokalnie; `0.0.0.0:PORT`/`*:PORT` — na wszystkich interfejsach
(z zewnątrz dostępny, o ile zapora przepuści — na serwerze działa UFW). Serwer testowy zawsze na
`127.0.0.1`. Tysiące `TIME-WAIT` do jednego celu → klient otwiera nowe połączenie na każde żądanie
(brak keep-alive). Czekanie na start serwera w skrypcie:
`for i in $(seq 50); do ss -ltn 'sport = :16000' | grep -q LISTEN && break; sleep 0.2; done`.

### Przepis 10. Pobieranie `wget` z kontrolą błędów

```bash
wget -q -c --tries=3 --timeout=30 -O plik.iso URL; echo $?
wget -q --spider URL; echo $?          # istnieje? bez pobierania
```

Kody wyjścia (sprawdzone): 0 sukces; **4** błąd sieci/DNS (`nieistnieje.invalid`); **8** odpowiedź
błędu serwera (404 przy `--spider`); 5 błąd TLS; 6 uwierzytelnienie. `-c` wznawia przerwane
pobieranie (ponowne uruchomienie przy kompletnym pliku kończy się kodem 0 bez pobierania). Do API i
nagłówków — `curl`.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Za����` w nazwach po rozpakowaniu | zip z Windows w CP852 | `unzip -O CP852` |
| skrypt wisi na `unzip` | pytanie o nadpisanie | pusty katalog, `-n` albo `-o` |
| `gzip plik` „zgubił” oryginał | domyślne zachowanie | `gzip -k` |
| `gzip -l` pokazuje bzdurny rozmiar | pole 32-bitowe (> 4 GiB) | `zcat plik.gz | wc -c` |
| `dig`: `connection timed out` w `run_program` | brak UDP/53 przez pośrednika | DNS-over-HTTPS przez `curl` |
| `mtr`: 100% strat w środku trasy | ograniczanie ICMP przez router | patrz na cel, nie na środek |
| port zajęty przy starcie | stary proces | `ss -ltnp`, zatrzymaj po PID |
| zmiana DNS niewidoczna | TTL w cache | przepis 7 |

## 6. Weryfikacja i łączenie

Po rozpakowaniu: liczba plików i suma rozmiarów zgodna z `unzip -l`, `file` na plikach o podejrzanych
rozszerzeniach, `find -xtype l` (martwe linki). Po diagnozie sieci: wynik potwierdzony z drugiego
miejsca (inny resolver `@1.1.1.1`, `curl -w` z czasami, `mtr` w przeciwnym kierunku z serwera
docelowego, jeśli masz dostęp — `ssh danaco-web mtr -rwc 10 …`). Powiązane skille: `tar`, `7z`,
`curl`, `testssl-sh`, `bezpieczenstwo-poczty-i-biura`, `narzedzia-system-procesy`.

## 7. Licencja

gzip, wget — GPL-3.0-or-later; unzip — licencja Info-ZIP (permisywna); dig (BIND 9) — MPL-2.0;
mtr, ss (iproute2) — GPL-2.0-or-later. Użycie komercyjne bez ograniczeń.
