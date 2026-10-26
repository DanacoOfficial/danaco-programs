---
skill: bpftrace
danaco-id: danaco-id-0252
program: bpftrace
plik: references/interpretacja-wynikow.md
temat: "Jak czytać wyniki bpftrace: histogramy, profil CPU, kody connect, nazwy procesów w sondach sieciowych, sygnały, narzut sond"
---

# Interpretacja wyników bpftrace

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy masz wynik sondy i musisz ocenić, co oznacza: czy opóźnienie dysku jest
normalne, które procesy obciążają procesor, czy błąd `connect()` jest prawdziwym błędem, kto naprawdę
wysłał sygnał, albo czy sama sonda nie zafałszowała pomiaru.

## Spis treści

1. Histogramy
2. Profil CPU
3. Kody błędów connect
4. Czas nawiązania TCP
5. Sygnały
6. Dysk
7. Pamięć
8. Narzut sond
9. Weryfikacja niezależnym źródłem

## 1. Histogramy

Wiersz `[256, 512)` oznacza przedział wartości (lewy zamknięty, prawy otwarty), a liczba z prawej to liczba
zdarzeń w przedziale. Przykład z `histogram-vfs-read.bt` (2 s, cały serwer): szczyt w `[256, 512)` ns
(10 547 odczytów), ogon do `[16M, 32M)`. Interpretacja: większość odczytów z pamięci podręcznej (setki
nanosekund); garb w milisekundach to odczyty z dysku albo z potoków i gniazd czekających na dane. `vfs_read`
obejmuje też potoki, więc zawęź `comm`, jeśli pytanie dotyczy plików jednego programu.

## 2. Profil CPU

`profile:hz:99` próbkuje 99 razy na sekundę na rdzeń. Liczba próbek podzielona przez (99 razy liczba
sekund) to w przybliżeniu liczba zajętych rdzeni. Bez filtra `/pid != 0/` listę zdominują wątki
bezczynności `swapper/N` (ok. 180 próbek na rdzeń): to nie obciążenie, tylko bezczynny procesor.

## 3. Kody błędów connect

Wynik `bledy-connect.bt`: `@bledy[2]: 20` (ENOENT, gniazda uniksowe, których nie ma), `@bledy[115]: 2`
(EINPROGRESS). EINPROGRESS nie jest błędem: tak kończy się każdy nieblokujący `connect` (curl,
przeglądarki). Prawdziwe błędy sieci to 111 (ECONNREFUSED), 110 (ETIMEDOUT), 113 (EHOSTUNREACH). Czas
`connect()` nie mierzy nawiązania połączenia, bo nieblokujący `connect` wraca od razu.

## 4. Czas nawiązania TCP

Wynik `czas-polaczen-tcp.bt`: `curl -> [2606:4700:10::ac42:93f3]:443  6 ms`. Trzy pułapki:

1. `comm` w chwili ESTABLISHED to proces przerwania programowego (pokazywało `cc1plus` dla połączenia curla),
   więc nazwę zapamiętuj przy SYN_SENT.
2. Dla IPv6 `args.daddr` daje `0.0.0.0`; wybierz `daddr_v6` po `args.family`.
3. Nazwy `TCP_SYN_SENT` i `IPPROTO_TCP` dają ostrzeżenia o znakach typów; liczby z komentarzem są czytelniejsze.

## 5. Sygnały

Numery: 9 KILL, 15 TERM, 2 INT, 6 ABRT, 11 SEGV, 10 USR1. Sygnał SEGV z jądra ma nadawcą sam proces.
Sygnał od OOM-killera widać jako 9 z `comm` procesu, który akurat alokował pamięć. Sprawdź też
`journalctl -k | grep -i oom`. Przykład wyniku: `bash(3235543) wysłał sygnał 10 do PID 3235541`.

## 6. Dysk

Wynik przy zapisie 50 MB z `oflag=direct`: `@us[259, 0]` (urządzenie 259:0 to NVMe; nazwę ustal przez
`lsblk -o NAME,MAJ:MIN`), szczyt `[16, 32)` µs (2491 operacji), pojedyncze operacje do 2–4 ms.
Kryterium: dla NVMe dziesiątki µs to norma, setki ms to problem; dla dysku obrotowego kilka ms to norma.

## 7. Pamięć

`presja-pamieci.bt` przy 109 GB dostępnej pamięci miał puste mapy: oczekiwany wynik zdrowego systemu.
Setki wejść w direct reclaim na 10 s oznaczają, że serwerowi brakuje pamięci; sprawdź `free -h` i pamięć
podręczną.

## 8. Narzut sond

Pomiar 01.10.2026: 2000 uruchomień `cat` trwało 3,04 s bez sondy i 2,23 s z sondą `sys_enter_openat`
liczącą wszystkie procesy. Różnica ginie w szumie obciążonego serwera. Narzut zaczyna się liczyć przy
`printf` na każde częste zdarzenie i przy kprobe na gorących funkcjach. Sondy `tracepoint:syscalls:*` na
zajętym serwerze generują tysiące wierszy na sekundę: filtruj i kończ `exit()` albo `timeout`.

## 9. Weryfikacja niezależnym źródłem

| Wynik sondy | Źródło porównawcze |
|---|---|
| liczba otwarć plików | `strace -c` |
| opóźnienia dysku | `iostat -x 1` |
| połączenia TCP | `ss -tni` |
| sygnały | dziennik usługi |
| procesy obciążające CPU | `top`, `ps` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bpftrace` · danaco-id-0252 · plik `references/interpretacja-wynikow.md`
