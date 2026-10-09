---
name: meshcentral
description: MeshCentral 1.2.5 — samodzielnie hostowany portal zdalnego zarządzania komputerami i telefonami (pulpit, terminal, przesyłanie plików, wykonywanie poleceń) przez agenta instalowanego na urządzeniu końcowym. Sięgaj po ten skill, gdy trzeba przygotować dla klienta własną, odizolowaną instancję narzędzia do zdalnej pomocy technicznej/zarządzania flotą urządzeń, zamiast płatnych usług chmurowych (TeamViewer, AnyDesk) — pełna kontrola nad danymi, hostowana na serwerze klienta. W piaskownicy agenta instancja działa WYŁĄCZNIE jako proces tymczasowy do przygotowania/przetestowania konfiguracji (konta, ustawienia, generowanie linków instalacyjnych agenta) — nie ma tu żadnego prawdziwego urządzenia do podłączenia, więc realne zarządzanie zdalnym pulpitem nie jest testowalne w tej piaskownicy.
license: MeshCentral — licencja Apache License 2.0 — bez ograniczeń użycia komercyjnego, w tym uruchamiania jako usługi dla klienta.
---

# meshcentral — własny portal zdalnej pomocy (MeshCentral 1.2.5)

## 1. Co to jest i kiedy sięgać

Serwer Node.js (`/danaco-nexus/danaco-programs/bin/meshcentral`) + agent na urządzeniach (Windows, Linux,
macOS, Android): zdalny pulpit, terminal, pliki, polecenia, Intel AMT. Baza domyślnie NeDB (pliki),
własna PKI (root, HTTPS, agent, podpis kodu, MPS) generowana przy pierwszym starcie; agenty Windows
podpisywane własnym certyfikatem. Do automatyzacji — `meshctrl.js` (sekcja 4).

**Kiedy nie:** jednorazowy dostęp bez instalacji agenta → narzędzie typu „pomoc na kod”;
serwery Linux bez GUI → `ssh`; telefon z Androidem pod ręką → `adb`/`scrcpy`. Na tym serwerze
nie podłączysz prawdziwego urządzenia — przygotowujesz i sprawdzasz serwer, konfigurację, grupy,
konta i linki instalacyjne; urządzenia podłącza klient.

**Bezpieczeństwo w jednym zdaniu:** MeshCentral daje pełną kontrolę nad każdym podłączonym
komputerem — przejęte konto administratora to przejęta cała flota. Konfiguracja z sekcji 3 nie jest
opcjonalna.

## 2. Uruchomienie i zatrzymanie (sprawdzone 02.10.2026)

```bash
W=$TMPDIR/mesh; mkdir -p $W/dane $W/kopie && cd $W
# config.json z sekcji 3 zapisz do $W/dane/config.json
meshcentral --datapath $W/dane --filespath $W/pliki > m.log 2>&1 & echo $! > mesh.pid
for i in $(seq 1 60); do /usr/bin/grep -q 'HTTPS server running' m.log && break; sleep 1; done
kill $(cat mesh.pid)        # zatrzymuje oba procesy (sprawdzone: 0 pozostałych)
```
- Pierwszy start z nowym `--datapath`: generacja certyfikatów i podpis agentów, do kilkudziesięciu
  sekund. Kolejne: ~1 s.
- **Dwa procesy**: nadzorca (PID z `$!`) i serwer-dziecko. Zabicie samego dziecka (np. po PID z
  `ss -ltnp`) → nadzorca **uruchamia je ponownie** po kilku sekundach (sprawdzone: instancja
  „wróciła” na porcie). Zawsze `kill` PID nadzorcy.
- **Zajęty port → po cichu następny**: przy zajętym 13180 serwer wystartował na **13181**
  („HTTPS server running on 127.0.0.1:13181”). Port czytaj z logu, nie zakładaj.
- Bez `portBind` serwer słucha na **wszystkich interfejsach** (`*:13180`), mimo że log pisze
  „running on 127.0.0.1”; bez `mpsPort: 0` otwiera dodatkowo **`*:4433`** (serwer Intel AMT MPS).
  Sprawdź `ss -ltnp` po każdym starcie.
- Operacje na bazie z CLI (`--createaccount`, `--adminaccount`, `--resetaccount`, `--dbexport`)
  wykonuj przy **zatrzymanym** serwerze („This command will only work if MeshCentral is stopped”).

## 3. Konfiguracja bezpieczna — `dane/config.json` (sprawdzona)

```json
{
  "settings": {
    "cert": "127.0.0.1",
    "port": 13180,
    "portBind": "127.0.0.1",
    "redirPort": 0,
    "mpsPort": 0,
    "WANonly": true,
    "selfUpdate": false,
    "autoBackup": { "backupPath": "/ścieżka/kopie", "backupIntervalHours": 24, "keepLastDaysBackup": 10 }
  },
  "domains": {
    "": {
      "title": "Pomoc zdalna Danaco",
      "newAccounts": false,
      "passwordRequirements": { "min": 12, "upper": 1, "lower": 1, "numeric": 1, "force2factor": true }
    }
  }
}
```
Wyniki próby: nasłuch tylko `127.0.0.1:13180`, brak 4433; brak ostrzeżenia `EACCES` o kopiach
(bez `autoBackup.backupPath` domyślny katalog kopii leży w katalogu instalacji, tylko do odczytu —
serwer działa wtedy **bez kopii zapasowych**, zgłaszając tylko ostrzeżenie); `adduser` z hasłem
`krotkie1` → **„Invalid password”** (polityka działa).

Decyzje dla wdrożenia u klienta:
- `newAccounts: false` — konta zakłada tylko administrator; inaczej każdy, kto zna adres, założy konto.
- `force2factor: true` — wymusza 2FA w interfejsie WWW. Uwaga z próby: konto założone z CLI bez
  skonfigurowanego 2FA zalogowało się przez `meshctrl` — pierwsze logowanie w przeglądarce
  wymusi konfigurację; nie zostawiaj kont bez pierwszego logowania.
- `WANonly: true` — wyłącza wykrywanie agentów w sieci lokalnej (multicast); serwer publiczny.
- Za odwrotnym proxy (Caddy z prawdziwym certyfikatem): `"tlsOffload": "127.0.0.1"`,
  `"trustedProxy": "127.0.0.1"`, `"aliasPort": 443`, `"cert": "pomoc.klient.pl"` — certyfikat
  agenta (`agentserver-cert`) zostaje własny i **musi przetrwać** migracje: agenci rozpoznają
  serwer po nim (zgubienie katalogu `dane` = ponowna instalacja agentów na wszystkich urządzeniach).
  Opcje proxy wg kodu `webserver.js` (`args.tlsoffload`, `args.trustedproxy`, `args.aliasport`);
  pełny scenariusz z Caddy niesprawdzony na tym serwerze.
- `selfUpdate: false` — aktualizacje kontroluje Operator, nie serwer sam.

## 4. Konta, grupy, zaproszenia — `meshctrl.js` (sprawdzone)

```bash
MC="/danaco-nexus/danaco-programs/kod/node/bin/node /danaco-nexus/danaco-programs/serwery/meshcentral/srodowisko/node_modules/meshcentral/meshctrl.js"
meshcentral --datapath $W/dane --createaccount admin --pass "$(< adminhaslo)" --email admin@example.com
meshcentral --datapath $W/dane --adminaccount admin        # KONIECZNE — patrz niżej
# start serwera (sekcja 2), potem:
export NODE_TLS_REJECT_UNAUTHORIZED=0                     # tylko próba z certyfikatem samopodpisanym
A="--url wss://127.0.0.1:13180 --loginuser admin --loginpass $(< adminhaslo)"
$MC serverinfo $A
$MC adddevicegroup $A --name "Biuro klienta" --desc "Komputery biura"   # ok mesh//…
$MC listdevicegroups $A --json 2>/dev/null                               # JSON (ostrzeżenia idą na stderr)
$MC generateinvitelink $A --group "Biuro klienta" --hours 24             # https://…/agentinvite?c=…
$MC adduser $A --user jan --pass "$(< haslo_jana)" --email jan@example.com
$MC addusertodevicegroup $A --userid user//jan --group "Biuro klienta" --rights 0x08
```
Pułapki z próby:
- `--createaccount` na pustej bazie **nie** dał uprawnień administratora serwera, mimo komunikatu
  „next new account will be site administrator” — `listusers`/`adduser` zwracały „Access denied” /
  „Permission denied” do czasu `--adminaccount admin` (przy zatrzymanym serwerze).
- Hasło w `--loginpass`/`--pass` widać w liście procesów — na serwerze współdzielonym to ryzyko;
  krótkie sesje, hasła z plików 0600, po pracy zmiana hasła administratora.
- `--json` + `2>&1` miesza ostrzeżenie Node o TLS z JSON-em — przekierowuj stderr osobno.

Model uprawnień: **grupa urządzeń** (mesh) = jednostka uprawnień i zaproszeń; użytkownik dostaje
prawa do grupy (`--rights` — maska bitowa: m.in. pulpit, terminal, pliki; `0xFFFFFFFF` = pełne).
Zasady: osobna grupa per lokalizacja/dział klienta; technicy z prawami tylko do potrzebnych grup;
pełne prawa wyłącznie administratorowi; link zaproszenia z krótkim terminem (`--hours 24`) i
wysyłany konkretnej osobie — każdy, kto go ma, może dołączyć urządzenie do grupy.

## 5. Kopie i odtwarzanie

- `autoBackup` (sekcja 3) — archiwum bazy i certyfikatów w `backupPath` co `backupIntervalHours`.
- Ręcznie przy zatrzymanym serwerze: `meshcentral --datapath $W/dane --dbexport` → `Exported 8
  objects(s) to …/meshcentral.db.json` (zawiera skróty haseł — plik jak sekret, 0600).
- Kopia **całego** `dane/` (24 MB po próbie: baza + klucze prywatne PKI + podpisane agenty).
  Klucze prywatne = możliwość podszycia się pod serwer wobec agentów — kopie szyfrowane (`age`,
  `restic`), poza serwerem.

## 6. Lista kontrolna przed oddaniem klientowi

1. `ss -ltnp`: nasłuch tylko na zamierzonym adresie/porcie, brak `*:4433` (chyba że klient używa AMT).
2. `newAccounts: false`, polityka haseł i `force2factor` aktywne (próba słabego hasła → „Invalid password”).
3. Administrator z `--adminaccount`, działa `listusers`; konta techników z ograniczonymi prawami.
4. Grupy urządzeń zgodne z ustaleniami; link zaproszenia z terminem.
5. `autoBackup` z istniejącą ścieżką; procedura odtworzenia `dane/` opisana.
6. HTTPS publiczny przez Caddy z prawdziwą domeną; certyfikat agenta zachowany.
7. Instancja próbna zatrzymana (`kill` nadzorcy), porty wolne, `dane/` usunięte (`rm -r`).

## 7. Licencja

Apache-2.0 — użycie komercyjne, także jako usługa dla klienta, bez ograniczeń.
