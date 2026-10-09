---
skill: ping
danaco-id: danaco-id-1210
program: ping
plik: references/tracepath.md
temat: "Alias tracepath z iputils: ścieżka i PMTU bez roota, odczyt kolumn, no reply, asymm, Too many hops, porównanie z mtr i traceroute"
---

# tracepath — ścieżka do hosta i MTU ścieżki bez roota

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy używasz polecenia `tracepath` (alias tej paczki): chcesz zobaczyć kolejne
przeskoki do hosta, ustalić PMTU ścieżki albo zrozumieć wynik z `no reply`, `asymm` i `Too many hops`.
Plik zawiera też porównanie z `mtr`, który jest w katalogu programów, i z `traceroute`.

## 1. Zasada działania

- Wysyła datagramy UDP na port docelowy zaczynający się od 44444 (zmiana: `-p`) z TTL rosnącym od 1.
- Router, na którym TTL spada do zera, odsyła ICMP `time exceeded`; `tracepath` wypisuje jego adres i czas.
- Cel odsyła ICMP `port unreachable` (nikt nie słucha na tym porcie UDP); `tracepath` wypisuje `reached`.
- Pakiety mają rozmiar MTU interfejsu i zakaz fragmentacji; komunikat o zbyt dużym pakiecie zmniejsza
  rozmiar i daje wiersz `pmtu N`.
- Nie wymaga roota ani uprawnień plikowych (`getcap /usr/bin/tracepath` nic nie zwraca), bo używa
  zwykłego gniazda UDP z odbiorem błędów.

Wersja: `tracepath from iputils 20250605` na danaco-nexus i danaco-server (`/usr/bin/tracepath`), licencja
GPL-2.0-or-later.

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `-n` | adresy bez nazw (szybciej, bez ruchu DNS) |
| `-b` | nazwa i adres |
| `-m N` | najwyżej N przeskoków (domyślnie 30) |
| `-l N` | początkowa długość pakietu (np. `-l 1600` wymusza test od 1600) |
| `-p PORT` | port docelowy pierwszej próby |
| `-4`, `-6` | rodzina adresów |
| `-V` | wersja |

## 3. Odczyt wyniku

Przykład z danaco-nexus do `1.1.1.1` (fragment):

```text
 1?: [LOCALHOST]                      pmtu 1500
 ...
 9:  141.101.65.185                                        6.085ms asymm 11
10:  141.101.67.193                                        4.817ms asymm 14
11:  no reply
     Too many hops: pmtu 1500
     Resume: pmtu 1500
```

| Element | Znaczenie |
|---|---|
| `1?: [LOCALHOST] pmtu N` | MTU interfejsu wyjściowego, punkt startowy pomiaru |
| `N:  adres  czas` | przeskok N odpowiedział po tym czasie |
| `asymm M` | odpowiedź wróciła inną liczbą przeskoków (M) niż pakiet szedł: trasa niesymetryczna, zwykle bez znaczenia |
| `no reply` | przeskok nie odpowiedział (filtr ICMP, ograniczanie odpowiedzi albo cel bez odpowiedzi) |
| `pmtu N` w środku | router zgłosił mniejsze MTU na dalszym odcinku |
| `reached` | cel odpowiedział `port unreachable` |
| `Resume: pmtu N hops H back B` | PMTU ścieżki, liczba przeskoków tam (H) i z powrotem (B) |
| `Too many hops: pmtu N` | skończył się limit `-m` przed osiągnięciem celu |

Ten sam numer przeskoku może pojawić się dwa razy (dwie próby, dwa różne routery albo dwie odpowiedzi);
tak wygląda np. pierwszy przeskok IPv6 na nexusie.

## 4. Wyniki dla serwerów Danaco (09.10.2026)

| Polecenie | Wynik | Znaczenie |
|---|---|---|
| `tracepath -n 127.0.0.1` | `reached`, `Resume: pmtu 65535 hops 1 back 1` | pętla zwrotna |
| `tracepath -n -m 5 10.77.0.1` | `pmtu 1420`, potem `no reply` do limitu | cel istnieje, ale zapora `ufw` odrzuca UDP po cichu |
| `tracepath -n -m 5 10.10.0.1` | `pmtu 9000`, potem `no reply` | jak wyżej, sieć prywatna z MTU 9000 |
| `tracepath -n -m 15 ADRES_PUBLICZNY_SERWERA` | 10 przeskoków sieci dostawcy, potem `no reply` | droga publiczna; cel milczy z tego samego powodu |
| `tracepath -n -m 12 1.1.1.1` | 10 przeskoków, `pmtu 1500` | Internet |
| `tracepath -n 127.0.0.1` w `unshare -rn` z `lo mtu 1420` | `Resume: pmtu 1420 hops 1 back 1` | odtworzenie MTU tunelu |

Domyślna polityka `ufw` na obu serwerach to `deny (incoming)`, a reguły nie otwierają portów UDP 44444+.
Dlatego cel nie odsyła `port unreachable` i `tracepath` nie wypisze `reached`. PMTU z pierwszego wiersza
jest nadal poprawne. Do sprawdzenia, że cel żyje, użyj `ping` (ICMP echo jest przepuszczane).

## 5. Porównanie z mtr i traceroute

| Cecha | `tracepath` | `mtr` (w katalogu) | `traceroute` (nie jest zainstalowany na nexusie) |
|---|---|---|---|
| uprawnienia | bez roota | bez roota (`cap_net_raw`) | UDP bez roota; ICMP (`-I`) i TCP (`-T`) wymagają roota |
| protokół | UDP | ICMP domyślnie, `-T`/`-u` opcjonalnie | UDP domyślnie |
| PMTU | tak | nie | nie (bez dodatkowych opcji) |
| strata na przeskok | nie | tak, z wielu prób | nie |
| statystyka RTT | jedna próba na przeskok | min, średnia, max, odchylenie | trzy próby na przeskok |
| tryb do skryptu | wynik zwykły | `-r -c N`, `--json` | wynik zwykły |

Zasada wyboru: MTU i szybki obraz drogi — `tracepath`; gdzie giną pakiety i jak zmienne są opóźnienia
— `mtr -r -c 100 -n CEL`; port TCP po drodze (zapora po drodze) — `mtr -T -P 443 -r -c 20 -n CEL`.
Przykład `mtr` z nexusa do tunelu: `1.|-- 10.77.0.1  0.0%  3  2.1  2.0  1.9  2.1  0.1`.

## 6. Pułapki

- `no reply` na pośrednich przeskokach jest normalne: wiele routerów nie odpowiada na wygasłe pakiety.
- `no reply` na końcu przy działającym `ping` oznacza zaporę celu, nie awarię.
- Bez `-n` każdy przeskok czeka na odwrotne DNS; w diagnozie zawsze `-n`.
- Bez `-m` i przy milczącym celu `tracepath` próbuje do 30 przeskoków; z `timeout 60` nie zawiesi skryptu.
- `asymm` nie jest błędem; ruch w Internecie często wraca inną drogą.
- Wynik dotyczy UDP; zapora może inaczej traktować TCP i ICMP.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ping` · danaco-id-1210 · plik `references/tracepath.md`
