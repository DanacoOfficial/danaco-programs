---
skill: sar
danaco-id: danaco-id-1202
program: sar
plik: references/pliki-danych-i-zbieranie.md
temat: "Jak sysstat zbiera dane: timery, pliki saDD i sarDD, HISTORY, zakres SADC_OPTIONS, własny zapis sar -o, odczyt z danaco-kvm-gra2"
---

# Pliki danych sysstat i zbieranie

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `sar` nie pokazuje danych, których się spodziewasz („Cannot open”,
„Requested activities not available”), gdy trzeba wybrać plik konkretnego dnia, nagrać własny pomiar o
gęstszym interwale albo przenieść dane z danaco-kvm-gra2 na danaco-nexus.

## Spis treści

1. Zbieranie na serwerach Danaco
2. Pliki w `/var/log/sysstat`
3. Co jest zbierane, a czego nie ma
4. Własny zapis `sar -o`
5. Dane z danaco-kvm-gra2
6. Zmiany konfiguracji (tylko ilustracja)

## 1. Zbieranie na serwerach Danaco

Stan sprawdzony 09.10.2026 na danaco-nexus i danaco-kvm-gra2 (identyczny):

| Element | Wartość |
|---|---|
| `/etc/default/sysstat` | `ENABLED="true"` |
| `sysstat-collect.timer` | co 10 minut (`:00`, `:10`, …), uruchamia `sa1` → `sadc` |
| `sysstat-summary.timer` | codziennie 00:07, raport `sarDD` poprzedniego dnia |
| `sysstat-rotate.timer` | codziennie 00:00, nowy plik dnia |
| `HISTORY` | 7 (pliki starsze są usuwane) |
| `COMPRESSAFTER` | 10 (przy `HISTORY=7` kompresja `xz` praktycznie nie zachodzi) |
| `SADC_OPTIONS` | `-S DISK` |
| strefa czasu | UTC |

Stan timerów bez roota: `systemctl list-timers 'sysstat*'` (tylko odczyt). Próbki mają czasy
`HH:M0:0x` — kilka sekund opóźnienia startu jest normalne.

## 2. Pliki w `/var/log/sysstat`

- `saDD` — binarny plik dnia (około 1,0–1,7 MB na danaco-nexus), DD to dzień miesiąca.
- `sarDD` — tekstowy raport całego dnia (około 2,1–2,5 MB), tworzony o 00:07 następnego dnia; to
  zwykły tekst w locale usługi, można go przeszukać `grep`.
- Bieżący dzień to plik z dzisiejszym DD; `sar -1` oznacza wczoraj, `sar -2` przedwczoraj.
- Po przełomie miesiąca `sa01` z poprzedniego miesiąca jest nadpisywany pierwszego dnia; do 7 dni
  wstecz pliki są ciągłe. Datę pliku podaje `sadf -H plik` (`File date:`) albo `file-date` w JSON.
- Pliki mają prawa `rw-r--r--` (root) — odczyt bez `sudo`.

Wybór pliku dla daty:

```bash
plik=/var/log/sysstat/sa$(date -u -d '2026-10-08' +%d)
LC_ALL=C sadf -H "$plik" | grep 'File date'
```

## 3. Co jest zbierane, a czego nie ma

`-S DISK` dodaje statystyki dysków do zestawu domyślnego. W plikach dziennych są:
CPU (`-u`, `-P`), kolejka i PSI (`-q ALL`), pamięć (`-r ALL`, `-S`), wymiana (`-W`), stronicowanie
(`-B`), we/wy (`-b`, `-d`), sieć (`-n DEV`, `-n EDEV`), procesy i przełączenia (`-w`), tablice jądra
(`-v`), przerwania sumaryczne.

Brak w plikach dziennych (sprawdzone komunikatem „Requested activities not available in file”):

| Raport | Opcja | Zamiast tego |
|---|---|---|
| systemy plików | `sar -F` | `df -h`, na żywo `sar -F 1 1` |
| TCP i inne protokoły | `sar -n TCP,ETCP` | `ss -s`, własny `sar -o` |
| zasilanie, częstotliwość, temperatury | `sar -m ...` | `sensors` |

`sar -F 1 1` na żywo działa bez roota i pokazuje zajętość systemów plików (`MBfsfree`, `%fsused`).

## 4. Własny zapis `sar -o`

Gdy potrzebny jest gęstszy interwał niż 10 minut albo aktywność spoza zbierania:

```bash
sar -o "$TMPDIR/pomiar.sa" 5 720 > /dev/null 2>&1 &   # 1 godzina co 5 s, w tle
LC_ALL=C sar -f "$TMPDIR/pomiar.sa" -n TCP,ETCP       # odczyt po pomiarze
bash "$SKILL_DIR/scripts/podsumowanie-dnia.sh" "$TMPDIR/pomiar.sa"
```

- `sar -o` zapisuje wszystkie aktywności (sprawdzone: plik z 2 próbek zawiera także `-n TCP`); plik z
  dwiema próbkami co sekundę miał 189 kB.
- Zawsze podawaj liczbę próbek — bez niej pomiar trwa do przerwania.
- Plik zapisuj w `$TMPDIR` albo katalogu projektu, nigdy w `/var/log/sysstat` ani `~`.
- Pomiar w tle zatrzymasz `kill %1` albo po PID z `pgrep -f 'sar -o'`.

## 5. Dane z danaco-kvm-gra2

danaco-kvm-gra2 ma sysstat 12.7.7 i te same ustawienia; locale konta to `C.UTF-8`, więc wynik jest od
razu z kropką i `Average:`. Trzy sposoby:

1. Polecenie przez SSH: `ssh -o BatchMode=yes danaco-kvm-gra2 'LC_ALL=C sar -q -1'`.
2. Eksport JSON przez SSH: `ssh -o BatchMode=yes danaco-kvm-gra2 'sadf -j -1 -- -u -q -r -d' > plik.json`.
3. Kopia pliku binarnego i lokalny `sar -f` (format zgodny, bo wersje są równe).

Nagłówek pliku z danaco-kvm-gra2 ma `nodename: danaco-kvm-gra2` i 24 CPU — skrypty paczki biorą te
wartości z pliku, więc działają bez zmian.

## 6. Zmiany konfiguracji (tylko ilustracja)

Zmiana zbierania wymaga roota i polecenia właściciela. Przykład dodania wszystkich aktywności i
dłuższej historii (nie wykonuj samodzielnie):

```bash
sudoedit /etc/sysstat/sysstat     # SADC_OPTIONS="-S XALL", HISTORY=28
sudo systemctl restart sysstat
```

`-S XALL` zwiększa pliki kilkukrotnie (systemy plików, protokoły, przerwania na rdzeń). Przed zmianą
oszacuj miejsce: obecne pliki dzienne zajmują łącznie około 34 MB.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sar` · danaco-id-1202 · plik `references/pliki-danych-i-zbieranie.md`
