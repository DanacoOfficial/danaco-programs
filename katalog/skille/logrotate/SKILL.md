---
name: logrotate
description: "Obraca, kompresuje i usuwa stare dzienniki według reguł w pliku konfiguracji (rotate N, size, daily, compress, copytruncate, missingok) (logrotate 3.22). Używaj, gdy dzienniki aplikacji w katalogu projektu rosną bez końca, trzeba ustawić rotację logów własnej usługi, sprawdzić regułę na sucho (-d) albo wymusić rotację (-f). Na koncie zawsze z własnym plikiem stanu -s, bo systemowy /var/lib/logrotate/status jest tylko dla roota. Dzienniki systemd obsługuje journald, przegląd logów lnav."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0297
  program: logrotate
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.22.0"
---

# logrotate

`logrotate` 3.22.0 (`/usr/sbin/logrotate`) wykonuje reguły z pliku konfiguracji. Systemowe reguły
(`/etc/logrotate.d/`) uruchamia root z timera systemu; konto rotuje dzienniki projektu własną
konfiguracją i własnym plikiem stanu.

## Kiedy użyć, a kiedy innego programu

- Dzienniki aplikacji w katalogu projektu: `logrotate -s logi/stan logrotate.conf` z harmonogramu.
- Dzienniki usług systemd: journald (`journalctl --vacuum-*` — administrator).
- Przegląd i wyszukiwanie w dziennikach: `lnav`, `grep`, `zcat`.

## Najważniejsze dyrektywy

| Dyrektywa | Znaczenie |
|---|---|
| `rotate N` | ile starych plików zachować |
| `size 10M` / `daily`, `weekly` | kiedy obracać: rozmiar albo czas (czas wymaga zapisu w pliku stanu) |
| `compress`, `delaycompress` | gzip starych plików; najnowszy zostaw nieskompresowany |
| `copytruncate` | kopiuje i obcina plik — dla programów, które nie umieją ponownie otworzyć dziennika |
| `missingok`, `notifempty` | brak pliku nie jest błędem; pusty plik nie jest obracany |
| `postrotate … endscript` | polecenie po rotacji (np. sygnał HUP dla usługi) |

Opcje programu: `-s PLIK` stan, `-d` próba bez zmian, `-f` wymuszenie, `-v` szczegóły.

## Pułapki

- **Bez `-s`** konto dostaje `error opening state file /var/lib/logrotate/status: Brak dostępu`.
- **Ścieżki dzienników w konfiguracji muszą być bezwzględne.**
- **`daily` przy pierwszym przebiegu** tylko zapisuje stan — do próby użyj `size` albo `-f`.
- **`copytruncate`** może zgubić wiersze dopisane między kopią a obcięciem; gdy usługa obsługuje
  ponowne otwarcie dziennika, lepszy jest `postrotate` z sygnałem.
- Uruchomiony jako root ostrzega `Potentially dangerous mode` dla konfiguracji zapisywalnej przez grupę
  — trzymaj ją z prawami 644.

## Przepisy

### Rotacja według rozmiaru z kompresją

```bash przepis
printf 'wiersz dziennika\n%.0s' {1..50} > app.log
printf '%s {\n  rotate 2\n  size 1\n  compress\n  missingok\n  copytruncate\n}\n' "$PWD/app.log" > lr.conf
logrotate -s lr.stan lr.conf
ls app.log* | paste -sd' '
# oczekiwane: app.log app.log.1.gz
```

### Próba na sucho

```bash przepis
echo dane > app.log
printf '%s {\n  rotate 3\n  size 1\n}\n' "$PWD/app.log" > lr.conf
logrotate -d -s lr.stan lr.conf 2>&1 | grep -c 'rotating pattern'
ls app.log*
# oczekiwane: 1
# oczekiwane: app.log
```

### Brak własnego pliku stanu

```bash przepis
echo dane > app.log
printf '%s {\n  size 1\n}\n' "$PWD/app.log" > lr.conf
logrotate lr.conf 2>&1 | grep -o 'error opening state file' || true
# oczekiwane: error opening state file
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logrotate` · danaco-id-0297 · plik `SKILL.md`
