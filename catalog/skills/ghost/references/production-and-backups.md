---
skill: ghost
danaco-id: danaco-id-1081
program: ghost
plik: references/production-and-backups.md
temat: "Ghost w produkcji: kopie, aktualizacje, wiele instancji, bezpieczeństwo, MySQL i proxy"
---

# Produkcja i kopie

## Kiedy czytać ten plik

Przed oddaniem bloga klientowi, przy planowaniu kopii i aktualizacji, przy kilku blogach na jednym serwerze.

## Co sprawdzono na serwerze, a co nie

Na serwerze uruchamiano instancję lokalną (`ghost install local`, SQLite, proces CLI, bez systemd). Instalacji produkcyjnej (`ghost install` bez `local`) z MySQL, systemd i nginx nie uruchamiano: Ghost-CLI tworzy w niej użytkownika systemowego, jednostkę usługi i konfigurację nginx. Poniższe zasady produkcyjne pochodzą z pomocy CLI i wymagań Ghost, nie z próby na tym serwerze.

## Kopie

| Zakres | Sposób |
|---|---|
| treść bloga | `ghost-api.py BAZA eksport plik-hasla kopia.json` (sprawdzone: 20 tabel) |
| obrazy i motywy | kopia katalogów `content/images` i `content/themes` |
| baza SQLite | zatrzymaj instancję, skopiuj `content/data/*.db` |
| baza MySQL | zrzut narzędziem bazy (`mysqldump`) |
| pełna kopia CLI | `ghost backup` wymaga interaktywnych pytań; z `--no-prompt` kończy się komunikatem `Prompts have been disabled` (zmierzone), więc w automatach nie używaj |

## Aktualizacje

`ghost check-update` sprawdza dostępność, `ghost update` aktualizuje (opcje: `--archive` z lokalnego pliku, `--rollback` powrót do poprzedniej wersji, `--no-restart`). Katalog `versions/` trzyma poprzednie wydania, dzięki czemu `--rollback` nie pobiera niczego. Przed aktualizacją: eksport treści, `ghost doctor` w katalogu instancji, motyw sprawdzony gscanem pod nową wersją (`-6` albo domyślnie najnowsza). Wydanie wzorcowe na serwerze to 6.65.0; nowszą wersję pobiera `ghost update` z sieci.

## Baza produkcyjna

Ghost 6 produkcyjnie używa MySQL 8; SQLite jest przeznaczony do pracy lokalnej i małych testów. Parametry: `ghost install --db mysql --dbhost … --dbuser … --dbname …` (z pomocy CLI). Hasło bazy podawaj z pliku lub zmiennej klienta.

## Proxy i bezpieczeństwo

- Ghost nasłuchuje na `127.0.0.1`; przed nim Caddy kończy TLS (`reverse_proxy 127.0.0.1:PORT`) i przekazuje `X-Forwarded-Proto`.
- Panel `/ghost/` daje pełny dostęp do treści, ustawień poczty i integracji; ogranicz go na poziomie proxy (adresy biura), jeśli klient na to pozwala.
- Plik `config.production.json` zawiera hasła bazy i poczty: prawa 600, właściciel konta usługi, poza repozytorium.
- Weryfikacja dwuetapowa personelu (`security.staffDeviceVerification`) jest w instalacji lokalnej wyłączona; w produkcji włącz ją.
- Aktualizuj regularnie: panel dostępny z sieci jest celem znanych podatności starszych wydań.

## Wiele instancji

Każda instancja ma własny katalog z `content/` (osobna baza, motywy, obrazy) i własny port. Rejestr CLI jest wspólny dla konta, więc `ghost ls` pokazuje wszystkie, a polecenia cyklu życia działają w katalogu bieżącym albo z `--dir`. Instancje różnych klientów trzymaj w oddzielnych katalogach projektów i na osobnych portach powyżej 20000.

## Sprzątanie po pracy testowej

`scripts/instancja.sh usun KATALOG` zatrzymuje proces, odinstalowuje instancję (usuwa wpis z rejestru CLI) i zwalnia port; katalog roboczy pusty zostaje. Instancja zajmuje 1,2 GB, więc nie zostawiaj jej po próbie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ghost` · danaco-id-1081 · plik `references/production-and-backups.md`
