---
skill: hostname
danaco-id: danaco-id-0280
program: hostname
plik: references/serwery-i-kontekst-pracy.md
temat: "Który serwer, które konto, jaki program: hostname, id, uname, command -v; serwery Danaco i miejsce działania programów"
---

# Kontekst pracy: serwer, konto i polecenia

## Kiedy czytać ten plik

Czytaj go, gdy pierwszą rzeczą jest ustalenie, na którym serwerze i na jakim koncie pracujesz, gdy skrypt ma
dopisywać nazwę hosta do logu albo raportu, gdy polecenie zachowuje się inaczej niż w innej sesji albo gdy
trzeba wybrać serwer, na którym działa dany program.

## Pytania o kontekst

| Pytanie | Polecenie |
|---|---|
| na którym serwerze działa skrypt | `hostname` |
| jaka jest pełna nazwa domenowa | `hostname -f` |
| jakie są adresy IP maszyny | `hostname -I` |
| jakie to konto i jakie grupy | `id` |
| jaka wersja jądra | `uname -r` |
| skąd pochodzi polecenie | `command -v nazwa`, `type -a nazwa` |

Przykład zestawu na początku skryptu:

```bash
id; hostname; uname -r
command -v find; type -a find
```

## Serwery Danaco

Serwery właściciela to `danaco-nexus`, `danaco-server`, `danaco-system`, `danaco-web` i `danaco-data`. Dostęp
do nich daje `ssh <nazwa>`. Programy katalogu Danaco działają wyłącznie na `danaco-nexus`, zarówno po nazwie
w powłoce, jak i przez serwer MCP `danaco-programy`. `hostname` pozwala upewnić się, że polecenie wykonuje się
na właściwej maszynie:

```bash
hostname
```

Wynik `danaco-nexus` oznacza maszynę, na której działają programy katalogu.

## Nazwa hosta w logu i raporcie

W logu lub raporcie zapisuj nazwę maszyny razem z czasem w UTC:

```bash
echo "$(hostname) $(date -u -Iseconds) start zadania"
```

Zapisuj `hostname` (krótka nazwa maszyny), nie adresy IP: adresy mogą się zmienić, a lista bywa długa przez
mostki Dockera.

## Skąd pochodzi polecenie

`which` szuka tylko w `PATH`. `type -a` pokazuje także funkcje i aliasy. W sesjach interaktywnych `find` i
`grep` bywają funkcjami powłoki podstawiającymi inne programy. W skryptach i pomiarach używaj pełnych
ścieżek (`/usr/bin/find`, `/usr/bin/grep`), żeby wynik nie zależał od powłoki.

## Konta i uprawnienia

`id` wypisuje identyfikator użytkownika, grupę i grupy dodatkowe. Konta serwera: `admin` (pełne uprawnienia,
`sudo` bez hasła), `agent` (`sudo` bez `rm`, `unlink`, `shred`), `danaco-nexus` (konto usług, bez `sudo` i
SSH). Sprawdzenie konta przed operacją administracyjną oszczędza pomyłek.

## Wersja jądra

`uname -r` zwraca wersję jądra (na `danaco-nexus` 7.0.0-34 według pomiaru z 01.10.2026). Przydaje się przy
diagnozie problemów zależnych od jądra, na przykład PSI lub BPF.

## Piaskownica agenta

W piaskownicy `run_program` agenta Nexusa `hostname` zwraca nazwę maszyny, a procesy i pliki są ograniczone
do zadania. Sieć idzie wyłącznie przez pośrednika na `127.0.0.1:3128`, tylko na porty 80 i 443.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie zachowuje się inaczej niż w innej sesji | funkcja powłoki zamiast programu | `type -a`, pełna ścieżka |
| program katalogu nie działa na innym serwerze | programy tylko na `danaco-nexus` | `ssh danaco-nexus` albo serwer MCP |
| w logu brak informacji o maszynie | skrypt nie zapisuje `hostname` | dopisz `$(hostname)` |
| operacja administracyjna odrzucona | konto bez uprawnień | sprawdź `id` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hostname` · danaco-id-0280 · plik `references/serwery-i-kontekst-pracy.md`
