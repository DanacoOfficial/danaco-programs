---
skill: syncthing
danaco-id: danaco-id-0345
program: syncthing
plik: references/wdrozenie-u-klienta.md
temat: "Konfiguracja Syncthing dla klienta: foldery, .stignore, wersjonowanie, parowanie, systemd, konflikty, migracja"
---

# Wdrożenie Syncthing u klienta

Kiedy czytać ten plik: gdy przygotowujesz konfigurację do przekazania klientowi (typy folderów,
wzorce ignorowania, strategia wersji, parowanie urządzeń, usługa systemd) albo odpowiadasz na
pytanie o zamianę Dropboxa lub OneDrive na Syncthing. Zachowanie sprawdzaj na parze instancji
(`scripts/para-lokalna.py`).

## Folder przez REST API

```bash
curl -s -X PUT -H "X-API-Key: $API_KEY" http://127.0.0.1:8384/rest/config/folders/dokumenty \
  -d '{"id":"dokumenty","label":"Dokumenty klienta","path":"/srv/dokumenty","type":"sendreceive",
       "devices":[{"deviceID":"ID-DRUGIEGO-URZADZENIA"}],
       "versioning":{"type":"staggered","params":{"maxAge":"2592000"}}}'
```

| `type` | Zachowanie | Kiedy |
|---|---|---|
| `sendreceive` | zmiany z obu stron | wspólna praca na plikach |
| `sendonly` | tylko wysyła, ignoruje zmiany z zewnątrz | źródło prawdy (serwer, eksport) |
| `receiveonly` | tylko odbiera; zmiany lokalne widać jako „Local Additions”, cofa je `POST /rest/db/revert` | odbiorcy kopii |

Ten sam `id` folderu musi być po obu stronach; `label` i `path` mogą się różnić.

## Składnia .stignore

```
// komentarz
*.tmp
(?i)*.bak          // bez rozróżniania wielkości liter
!wazny.log         // wyjątek od wcześniejszego wykluczenia
/build             // tylko w katalogu głównym folderu
node_modules
(?d).DS_Store      // pozwala usunąć katalog, gdy blokuje go tylko ten plik
#include wspolne.stignore
```

Pierwsza pasująca reguła wygrywa, więc wyjątki `!` stawiaj przed regułami ogólnymi. Plik działa
lokalnie i nie jest synchronizowany; wspólne wzorce trzymaj w pliku dołączanym `#include`, który
jest zwykłym plikiem folderu. Wzorców z `.gitignore` nie przenoś bez sprawdzenia: gwiazdka na
granicy katalogów i `(?i)` działają inaczej.

## Strategie wersjonowania

| `versioning.type` | Zachowanie | Parametry |
|---|---|---|
| brak | nadpisane i usunięte pliki znikają | — |
| `trashcan` | kosz w `.stversions/` | `cleanoutDays` |
| `simple` | N ostatnich wersji pliku | `keep`, `cleanoutDays` |
| `staggered` | gęsto dla świeżych zmian, rzadziej dla starszych | `maxAge` (s) |
| `external` | własne polecenie dla każdej zmiany | `command` |

Dla dokumentów finansowych i prawnych zawsze ustaw którąś strategię u odbiorców: w synchronizacji
dwukierunkowej przypadkowe usunięcie dociera wszędzie.

## Parowanie dwóch urządzeń

1. Na każdym urządzeniu `syncthing generate --home=… --gui-user=… --gui-password=-` (hasło ze
   standardowego wejścia) i `syncthing device-id --home=…`.
2. Na A dodaj urządzenie B (`PUT /rest/config/devices/<ID B>`), na B urządzenie A.
3. Na jednym urządzeniu dodaj folder z `devices` zawierającym drugie ID; drugie urządzenie dostaje
   propozycję folderu do akceptacji (albo ustaw `autoAcceptFolders` dla zaufanego urządzenia).
4. Urządzenia muszą mieć łączność na porcie synchronizacji (domyślnie 22000) albo dostęp do
   publicznych serwerów wykrywania i przekaźników. Bez tego połączenie nie powstanie niezależnie od
   konfiguracji.

## Usługa systemd u klienta

```ini
# ~/.config/systemd/user/syncthing.service
[Unit]
Description=Syncthing
After=network-online.target
[Service]
ExecStart=/usr/local/bin/syncthing serve --no-browser --no-restart --home=%h/.local/state/syncthing
Restart=on-failure
[Install]
WantedBy=default.target
```

Aktywacja u klienta: `systemctl --user enable --now syncthing`, a na serwerze bez sesji
`loginctl enable-linger UŻYTKOWNIK`. Na danaco-nexus nie uruchamiaj Syncthing jako stałej usługi.

## Konflikty

Gdy ten sam plik zmieni się po obu stronach przed synchronizacją, wygrywa nowszy czas modyfikacji,
a druga wersja zostaje obok jako `plik.sync-conflict-RRRRMMDD-GGMMSS-IDURZ.txt` (żadna nie ginie).
Limit kopii konfliktów to `maxConflicts` (domyślnie 10). Rozstrzygnięcie jest ręczne: `find . -name
'*.sync-conflict-*'`, `diff`, połączenie, usunięcie kopii. Na parze testowej konflikt wywołasz,
wstrzymując urządzenie (`POST /rest/system/pause?device=ID`), zmieniając plik po obu stronach i
wznawiając (`/rest/system/resume`).

## Migracja z chmury i z wersji 1.x

- Nie ma centralnej kopii ani dostępu z przeglądarki: dostęp ma tylko urządzenie z instancją.
  Kopia zapasowa wymaga osobnej strategii.
- Klient odpowiada za dostępność urządzeń: gdy wszystkie są wyłączone, synchronizacja czeka.
- Instalacja 1.x przechodzi na 2.x przy pierwszym starcie (baza LevelDB → SQLite, może trwać przy
  dużych folderach). Urządzenia 1.x i 2.x łączą się ze sobą, ale aktualizuj wszystkie w krótkim
  odstępie.
- GUI domyślnie bez TLS (`<gui tls="false">`). Gdy ma być dostępne spoza `127.0.0.1`, włącz `tls`
  albo postaw `caddy` z HTTPS przed nim.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `syncthing` · danaco-id-0345 · plik `references/wdrozenie-u-klienta.md`
