---
skill: bpftrace
danaco-id: danaco-id-0252
program: bpftrace
plik: references/punkty-wpiecia.md
temat: "Dobór sond bpftrace: tracepoint zamiast kprobe, wyszukiwanie przez -l i -lv, argumenty, brakujące funkcje jądra"
---

# Punkty wpięcia: tracepointy, kprobe, uprobe

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wybierasz sondę do własnego skryptu, gdy sonda z przykładu z sieci nie wpina
się w jądro albo gdy szukasz argumentów tracepointu.

## Spis treści

1. Rodzaje sond
2. Dlaczego tracepoint
3. Wyszukiwanie sond
4. Argumenty tracepointu
5. Sprawdzone sondy
6. Funkcje, których nie ma
7. Czas i filtry
8. Typowe błędy

## 1. Rodzaje sond

| Sonda | Zastosowanie | Stabilność |
|---|---|---|
| `tracepoint:` | zdarzenia jądra o stabilnym API (syscalle, sieć, planista, bloki) | stabilna |
| `kprobe:`, `kretprobe:` | wejście i wyjście z funkcji jądra | nazwy zmieniają się między wersjami |
| `uprobe:`, `uretprobe:` | funkcje w programach użytkownika | zależy od symboli programu |
| `profile:hz:N` | próbkowanie CPU N razy na sekundę | stabilna |
| `interval:s:N` | zdarzenie co N sekund (raport okresowy) | stabilna |
| `BEGIN`, `END` | początek i koniec przebiegu | stabilna |

## 2. Dlaczego tracepoint

Tracepointy to stabilne API jądra. Nazwy funkcji jądra (kprobe) zmieniają się, więc skrypt z kprobe
działa na jednej wersji jądra, a na innej nie. Zawsze szukaj najpierw tracepointu; kprobe stosuj, gdy
tracepointu brak (jak `vfs_read`).

## 3. Wyszukiwanie sond

```
sudo bpftrace -l 'tracepoint:*sciezka*'
sudo bpftrace -l 'tracepoint:syscalls:sys_enter_open*'
sudo bpftrace -l 'kprobe:vfs_*'
```

Na danaco-nexus jest 734 tracepointów syscalli i około 80 tysięcy kprobe. Opcja `-l` przyjmuje jeden wzorzec
naraz. Dla funkcji jądra poza listą sprawdź też: `sudo grep słowo /proc/kallsyms`.

## 4. Argumenty tracepointu

```
sudo bpftrace -lv tracepoint:syscalls:sys_enter_openat
```

Wypisuje pola: `dfd`, `filename`, `flags`, `mode`. W programie użyj `args.filename`, `args.flags`.
Ciągi znaków czytaj funkcją `str(args.filename)`, adresy sieciowe `ntop(adres)`.

## 5. Sprawdzone sondy

| Sonda | Do czego | Skrypt |
|---|---|---|
| `tracepoint:syscalls:sys_enter_openat` | otwarcia plików | `pliki-procesu.bt`, `raport-okresowy.bt` |
| `tracepoint:syscalls:sys_exit_connect` | kody błędów `connect()` | `bledy-connect.bt` |
| `tracepoint:syscalls:sys_enter_unlinkat` | kasowanie plików | `kasowanie-plikow.bt` |
| `tracepoint:sched:sched_process_exec` | nowe procesy | `nowe-procesy.bt` |
| `tracepoint:signal:signal_generate` | sygnały | `sygnaly-do-procesu.bt` |
| `tracepoint:block:block_rq_issue`, `block_rq_complete` | opóźnienia dysku | `opoznienia-dysku-us.bt`, `-ms.bt` |
| `tracepoint:sock:inet_sock_set_state` | czas nawiązania TCP | `czas-polaczen-tcp.bt` |
| `tracepoint:tcp:tcp_retransmit_skb` | retransmisje | `retransmisje-tcp.bt` |
| `tracepoint:vmscan:mm_vmscan_direct_reclaim_begin`, `tracepoint:oom:mark_victim` | presja pamięci | `presja-pamieci.bt` |
| `tracepoint:raw_syscalls:sys_enter`, `sys_exit` | czas syscalli procesu | `czas-syscalli-procesu.bt` |
| `kprobe:vfs_read`, `kretprobe:vfs_read` | czas odczytów VFS | `histogram-vfs-read.bt` |
| `profile:hz:99` | profil CPU | `profil-cpu.bt` |

## 6. Funkcje, których nie ma

Funkcje z popularnych przykładów w sieci mogą nie istnieć w jądrze 7.0. Sprawdzone (`bpftrace -l`
zwraca 0 wierszy): `kprobe:blk_account_io_start`, `kprobe:blk_account_io_done`,
`kprobe:__alloc_pages_slowpath`. Zamienniki: tracepointy `block:block_rq_issue` i
`block:block_rq_complete` dla dysku oraz `vmscan:mm_vmscan_direct_reclaim_begin` dla presji pamięci.
Objaw w skrypcie: `Failed to attach kprobe`.

## 7. Czas i filtry

- Zawsze ograniczaj czas: `sudo timeout -s INT 10 bpftrace ...`. Sygnał INT działa jak Ctrl+C i pozwala
  wypisać mapy przed wyjściem.
- Zawężaj od razu: filtr `/comm == "nazwa"/`, `/pid == $1/` (PID jako argument skryptu) albo
  `-c 'polecenie'` z filtrem `/pid == cpid/`.
- `comm` ma najwyżej 15 znaków; długie nazwy procesów są ucięte, więc filtruj po ucięciu.
- Sondy na `sys_enter_*` i `vfs_read` zbierają zdarzenia całego serwera (32 wątki, dziesiątki usług).

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Failed to attach kprobe` | funkcji nie ma w tym jądrze | tracepoint lub `grep` w `/proc/kallsyms` |
| `bpftrace -l` nic nie zwraca | zły wzorzec albo brak roota | `sudo`, szersza gwiazdka |
| `args.pole` nie istnieje | zła nazwa pola | `sudo bpftrace -lv sonda` |
| za dużo zdarzeń | brak filtra | filtr po `comm` lub PID, agregacja |
| `$1` puste | PID nie podany po nazwie skryptu | `bpftrace plik.bt 1234` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bpftrace` · danaco-id-0252 · plik `references/punkty-wpiecia.md`
