# syncthing — konfiguracja folderów, wzorce ignorowania, wersjonowanie

Treść tego pliku opisuje udokumentowany format konfiguracji Syncthing (schemat `config.xml` i REST
API) do przygotowania kompletnej konfiguracji dla klienta — elementy niżej NIE zostały wszystkie
osobno zweryfikowane żywym transferem plików w tej sesji (niemożliwe w piaskownicy, patrz SKILL.md
sekcja 2), ale generowanie/poprawność SKŁADNI tych fragmentów configu jest bezpośrednią konsekwencją
zweryfikowanej struktury bazowej z przepisu 4.8 głównego pliku.

## Dodawanie folderu przez REST API (wzorzec do wdrożenia u klienta)

```bash
curl -s -X POST -H "X-API-Key: $API_KEY" -H "Content-Type: application/json" \
  http://127.0.0.1:8384/rest/config/folders \
  -d '{
    "id": "dokumenty-klienta",
    "label": "Dokumenty klienta",
    "path": "/sciezka/na/tym/urzadzeniu/dokumenty",
    "type": "sendreceive",
    "devices": [{"deviceID": "DEVICE-ID-DRUGIEGO-URZADZENIA"}]
  }'
```

Typy folderu (`type`):
- `sendreceive` — dwukierunkowa synchronizacja, zmiany z obu stron są propagowane (domyślny, typowy
  przypadek użycia).
- `sendonly` — to urządzenie tylko WYSYŁA zmiany, ignoruje zmiany przychodzące z innych urządzeń
  (przydatne dla "źródła prawdy", np. serwer z oryginalnymi plikami).
- `receiveonly` — to urządzenie tylko ODBIERA, lokalne zmiany nie są wysyłane dalej (przydatne dla
  kopii zapasowej/archiwum tylko do odczytu przez ludzi).

## Format `.stignore` — wzorce wykluczeń specyficzne dla Syncthing

Plik `.stignore` w katalogu synchronizowanego folderu (analogiczny do `.gitignore`, ale własna,
nieco inna składnia):

```
// Komentarz zaczyna sie od podwojnego ukosnika
*.tmp
*.log
(?i)*.pdf          // (?i) - dopasowanie bez rozroznienia wielkosci liter
!wazny.log         // wykrzyknik - wyjatek od wczesniejszej reguly wykluczajacej
node_modules
.git
```

Różnice od `.gitignore` warte odnotowania przy tłumaczeniu configu klienta z jednego narzędzia na
drugie: prefiks `(?i)` dla dopasowania bez uwzględnienia wielkości liter (składnia `.gitignore` tego
nie ma), oraz nieco inna interpretacja gwiazdek na granicach katalogów — przy migracji istniejących
wzorców `.gitignore` do `.stignore` nie zakładaj automatycznej, identycznej zgodności bez sprawdzenia
konkretnych, nietrywialnych wzorców.

## Strategie wersjonowania zmian

Konfigurowane per folder, pole `versioning.type` w `config.xml`/REST API:

| Typ | Zachowanie |
|---|---|
| (brak) | Brak wersjonowania — nadpisane/usunięte pliki znikają bezpowrotnie z tego urządzenia |
| `trashcan` | Usunięte/nadpisane pliki trafiają do `.stversions/` w tym samym folderze, z limitem dni przechowywania |
| `simple` | Zachowuje N ostatnich wersji każdego pliku |
| `staggered` | Gęstsze wersje dla niedawnych zmian, coraz rzadsze dla starszych (podobnie do strategii rotacji logów) |
| `external` | Wywołuje ZEWNĘTRZNE polecenie/skrypt przy każdej zmianie — pełna kontrola (np. commit do repozytorium git jako "wersjonowanie") |

Dla materiału klienta z wymogiem zgodności/audytu (np. dokumenty finansowe/prawne) `trashcan` albo
`simple` z rozsądnym limitem to bezpieczny, prosty wybór domyślny — zawsze rekomenduj JAKĄŚ strategię
wersjonowania zamiast pozostawienia domyślnego braku, żeby przypadkowe usunięcie/nadpisanie po
stronie jednego urządzenia nie było nieodwracalne na wszystkich sparowanych węzłach naraz (to jest
realne ryzyko modelu dwukierunkowej synchronizacji — błąd/usunięcie propaguje się TAK SAMO jak
legalna zmiana, bez wersjonowania nie ma odwrotu).

## Discovery i relay — dlaczego oba są poza zasięgiem piaskownicy

Syncthing łączy urządzenia na dwa sposoby: **discovery** (lokalne w sieci LAN przez broadcast UDP
21027, albo globalne przez serwery discovery Syncthing) i **relay** (gdy bezpośrednie połączenie
P2P nie jest możliwe — np. oba urządzenia za NAT — ruch przechodzi przez serwer przekaźnikowy
publiczny albo własny). Oba mechanizmy wymagają albo broadcastu w sieci lokalnej (niedostępne w
piaskownicy — brak dostępu do sieci prywatnej), albo połączenia na porty inne niż 80/443 do adresów
publicznych serwerów discovery/relay Syncthing (też zablokowane polityką pośrednika). To dokładnie
ta sama, fundamentalna granica opisana w SKILL.md sekcja 2 — nie ma obejścia w ramach tej
piaskownicy, niezależnie od tego, jak dokładnie skonfigurowany jest sam plik `config.xml`.

## Uruchamianie jako usługa systemowa u klienta (poza zakresem piaskownicy, do dokumentacji)

Dla wdrożenia u klienta (nie w piaskownicy agenta) typowy wzorzec to jednostka systemd per
użytkownik:

```ini
# ~/.config/systemd/user/syncthing.service (fragment, do przekazania klientowi jako gotowy szablon)
[Unit]
Description=Syncthing
[Service]
ExecStart=/usr/bin/syncthing serve --no-browser --home=%h/.config/syncthing
Restart=on-failure
[Install]
WantedBy=default.target
```
Agent może przygotować taki szablon jako gotowy materiał wdrożeniowy dla klienta, nawet bez
uruchamiania go w piaskownicy (systemd per-user i trwałe usługi tła są poza zakresem jednorazowego
`run_program`).

## Parowanie dwóch urządzeń — pełna sekwencja do udokumentowania dla klienta

Ponieważ agent nie może przetestować tego end-to-end w piaskownicy (sekcja "Discovery i relay"
wyżej), poniższa sekwencja to gotowa checklista instrukcyjna do przekazania klientowi, złożona z
elementów faktycznie zweryfikowanych osobno w tej sesji (generowanie Device ID, struktura REST API):

1. Na urządzeniu A: `syncthing generate --home=... --gui-user=... --gui-password=...` → zanotuj
   wypisany Device ID (przepis 4.2 głównego pliku).
2. Analogicznie na urządzeniu B → drugi Device ID.
3. Na urządzeniu A, przez GUI albo REST API (`POST /rest/config/devices`), dodaj Device ID
   urządzenia B jako zaufane; analogicznie na B dodaj ID urządzenia A.
4. Na jednym z urządzeń dodaj folder (patrz sekcja "Dodawanie folderu" wyżej) i w polu `devices`
   wskaż ID drugiego urządzenia — Syncthing zaproponuje ten sam folder na drugim urządzeniu przy
   najbliższym udanym połączeniu (do zaakceptowania po stronie odbiorcy).
5. Oba urządzenia muszą mieć wzajemną łączność sieciową na porcie synchronizacji (domyślnie 22000)
   ALBO dostęp do serwerów discovery/relay Syncthing (domyślnie publiczne, chyba że klient uruchamia
   własne) — to jest krok, którego agent nie może wykonać ani zweryfikować z poziomu piaskownicy.

## Migracja z usługi chmurowej (Dropbox/OneDrive) — typowe pytanie klienta

Gdy klient pyta o zamianę usługi chmurowej na Syncthing, kluczowe różnice do wyjaśnienia:
- **Brak scentralizowanego serwera** — nie ma jednego miejsca z pełną kopią wszystkich danych; każde
  urządzenie ma pełną (albo częściową, przy `receiveonly` na wybranych folderach) kopię lokalną.
  Backup nadal wymaga OSOBNEJ strategii (Syncthing to synchronizacja, nie backup sam w sobie, mimo
  że wersjonowanie łagodzi część tego ryzyka).
- **Brak dostępu z przeglądarki bez własnego urządzenia** — w przeciwieństwie do Dropbox/OneDrive
  (dostęp przez stronę WWW z dowolnego komputera), Syncthing wymaga zainstalowanej instancji na
  KAŻDYM urządzeniu mającym mieć dostęp do danych.
- **Pełna kontrola nad lokalizacją danych** — żadne dane nie trafiają na serwer trzeciej strony,
  istotne dla wymogów zgodności/prywatności, ale oznacza też, że KLIENT jest odpowiedzialny za
  dostępność własnej infrastruktury (jeśli wszystkie urządzenia są offline jednocześnie, synchronizacja
  po prostu czeka, nie ma żadnej "chmury" utrzymującej dostępność 24/7 niezależnie od urządzeń klienta).

## Bezpieczeństwo: TLS na interfejsie GUI

Domyślnie `<gui tls="false">` (potwierdzone w przepisie 4.8 głównego pliku) — interfejs webowy
Syncthing nasłuchuje bez HTTPS. Dla wdrożenia u klienta, gdzie GUI miałby być dostępny z innego
adresu niż `127.0.0.1` (odradzane, ale zdarza się), zdecydowanie zalecaj włączenie `tls="true"` albo
postawienie odwrotnego proxy (`caddy`, patrz jego skill) terminującego HTTPS przed Syncthing, zamiast
wystawiania GUI bez szyfrowania na adresie innym niż loopback.
