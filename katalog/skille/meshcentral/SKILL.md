---
name: meshcentral
description: "MeshCentral 1.2.5: samodzielnie hostowany portal zdalnej pomocy i zarządzania komputerami oraz telefonami (pulpit, terminal, pliki, polecenia) przez agenta instalowanego na urządzeniu, z automatyzacją meshctrl (konta, grupy urządzeń, linki instalacyjne agenta). Używaj zawsze, gdy trzeba przygotować dla klienta własną instancję zdalnej pomocy zamiast TeamViewera lub AnyDeska, skonfigurować ją bezpiecznie (nasłuch, polityka haseł, 2FA, kopie), założyć konta i grupy, wygenerować zaproszenie dla urządzenia albo sprawdzić konfigurację przed oddaniem. Serwery Linux bez pulpitu obsługuje ssh, telefon pod ręką adb i scrcpy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0304
  program: meshcentral
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.2.5"
---

# meshcentral

MeshCentral daje pełną kontrolę nad każdym podłączonym komputerem, więc przejęte konto
administratora to przejęta cała flota klienta. Dlatego instancję zawsze stawiaj z bezpiecznej
konfiguracji z `assets/`, a dopiero potem zakładaj konta i grupy. Na tym serwerze nie podłączysz
prawdziwego urządzenia: przygotowujesz i sprawdzasz serwer, konta, grupy i linki instalacyjne,
a agenta instaluje klient.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `meshcentral` → nakładka `/danaco-nexus/danaco-programs/bin/meshcentral` (Node, pakiet w `serwery/meshcentral/srodowisko`) |
| wersja | `meshcentral --help` → `MeshCentral v1.2.5` |
| dane instancji | nakładka dopisuje `--datapath ./meshcentral-data` i `--filespath ./meshcentral-files`, gdy ich nie podasz (`MESHCENTRAL_DANE`, `MESHCENTRAL_PLIKI`) |
| automatyzacja | `meshctrl.js` z pakietu — przez `scripts/meshctrl.sh` |
| pierwszy start | ok. 25–30 s (certyfikaty PKI i podpis agentów); kolejne ok. 1 s |

Kiedy co innego: jednorazowa pomoc bez instalowania agenta — narzędzie typu „pomoc na kod”;
serwery Linux — `ssh`; sieć prywatna między urządzeniami — `tailscale` z `headscale`;
publiczny HTTPS przed portalem — `caddy`.

## Przepisy

### Wersja bez uruchamiania serwera

```bash przepis
meshcentral --help 2>&1 | head -1
# oczekiwane: MeshCentral v1.2.5
```

### Instancja próbna i kontrola konfiguracji

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/instancja-prob.sh" start 28181
bash "$SKILL_DIR/scripts/meshctrl.sh" serverinfo | grep -E '^(port|redirport|mpsport):'
jq -r '"portBind: " + .settings.portBind' dane/config.json
bash "$SKILL_DIR/scripts/instancja-prob.sh" stop
# oczekiwane: meshcentral gotowy na 127.0.0.1:
# oczekiwane: mpsport: 0
# oczekiwane: redirport: 0
# oczekiwane: portBind: 127.0.0.1
```

Skrypt zapisuje `dane/config.json` z `assets/config-bezpieczny.json`, zakłada administratora
(hasło losowe w `admin.haslo`, prawa 0600) przy zatrzymanym serwerze, nadaje mu prawa
`--adminaccount`, startuje serwer w tle i czyta faktyczny port z dziennika. Zajęty port serwer
po cichu zamienia na następny, dlatego port bierz z `instancja.env`, nie z polecenia.

### Grupa urządzeń, zaproszenie, polityka haseł i eksport bazy

```bash przepis
# limit: 300
S="$SKILL_DIR/scripts"
bash "$S/instancja-prob.sh" start 28182 > /dev/null
bash "$S/meshctrl.sh" adddevicegroup --name "Biuro klienta" --desc "Komputery biura" | cut -c1-7
bash "$S/meshctrl.sh" generateinvitelink --group "Biuro klienta" --hours 24 | grep -o 'agentinvite?c='
bash "$S/meshctrl.sh" adduser --user jan --pass krotkie1 --email jan@przyklad.test 2>&1 | head -1
bash "$S/meshctrl.sh" listusers --json 2>/dev/null | jq -r '.[] | select(.siteadmin) | "administrator: " + .name'
bash "$S/instancja-prob.sh" stop > /dev/null
# opcja-spoza-pomocy: --datapath — nakładka bin/meshcentral i pełna pomoc meshcentral --help
# opcja-spoza-pomocy: --dbexport — pełna pomoc meshcentral --help (Server recovery commands)
meshcentral --datapath "$PWD/dane" --dbexport 2>&1 | grep -o 'Exported [0-9]* objects'
# oczekiwane: ok mesh
# oczekiwane: agentinvite?c=
# oczekiwane: Invalid password
# oczekiwane: administrator: admin
# oczekiwane: Exported
```

Grupa urządzeń jest jednostką uprawnień i zaproszeń. Link zaproszenia pozwala każdemu, kto go
ma, dołączyć urządzenie do grupy — dawaj krótki termin (`--hours 24`) i wysyłaj konkretnej osobie.
Słabe hasło odrzuca `passwordRequirements` z konfiguracji. Eksport (`--dbexport`, tylko przy
zatrzymanym serwerze) zawiera skróty haseł: traktuj plik jak sekret.

### Uprawnienia technika do jednej grupy

```bash przepis-bez-uruchomienia
# powód: ilustracja nadania praw; maska praw zależy od ustaleń z klientem
bash "$SKILL_DIR/scripts/meshctrl.sh" adduser --user technik --pass "$(cat technik.haslo)" --email technik@klient.pl
bash "$SKILL_DIR/scripts/meshctrl.sh" addusertodevicegroup --userid user//technik --group "Biuro klienta" --rights 0x08
```

`--rights` to maska bitowa (pulpit, terminal, pliki i inne; `0xFFFFFFFF` = pełne). Technik dostaje
prawa tylko do potrzebnych grup, pełne prawa ma wyłącznie administrator.

## Konfiguracja bezpieczna

`assets/config-bezpieczny.json` (sprawdzona: nasłuch tylko `127.0.0.1`, bez `*:4433`, słabe hasło
odrzucone):

| Ustawienie | Po co |
|---|---|
| `portBind: "127.0.0.1"` | bez niego serwer słucha na wszystkich interfejsach, choć dziennik pisze „127.0.0.1” |
| `redirPort: 0` | bez tego próbuje zająć port 80 (przekierowanie HTTP → HTTPS) |
| `mpsPort: 0` | bez tego otwiera `*:4433` (serwer Intel AMT) |
| `newAccounts: false` | inaczej każdy, kto zna adres, założy konto |
| `passwordRequirements` z `force2factor: true` | min. 12 znaków i 2FA w interfejsie WWW |
| `WANonly: true` | bez wykrywania agentów w sieci lokalnej |
| `selfUpdate: false` | aktualizacje kontroluje operator |
| `autoBackup.backupPath` | domyślny katalog kopii leży w katalogu programu (tylko do odczytu) — serwer działałby bez kopii |

Za odwrotnym proxy (`caddy` z prawdziwym certyfikatem) dodaj `"tlsOffload": "127.0.0.1"`,
`"trustedProxy": "127.0.0.1"`, `"aliasPort": 443`, `"cert": "pomoc.klient.pl"` (opcje z kodu
`webserver.js`; pełny scenariusz z Caddy nie był sprawdzany na tym serwerze). Certyfikat agenta
(`agentserver-cert-*` w katalogu danych) musi przetrwać migracje: agenci rozpoznają serwer po nim,
a jego utrata oznacza ponowną instalację agentów na wszystkich urządzeniach.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Access denied` przy `listusers`/`adduser` | `--createaccount` nie nadaje praw administratora serwera | `--adminaccount admin` przy zatrzymanym serwerze (robi to skrypt) |
| `This command will only work if MeshCentral is stopped` | operacja na bazie z CLI przy działającym serwerze | zatrzymaj instancję (`instancja-prob.sh stop`) |
| instancja „wraca” po zabiciu procesu | zabity proces dziecka, nadzorca wznawia serwer | zatrzymuj PID nadzorcy (`mesh.pid`) |
| inny port niż podany | port był zajęty | czytaj port z `instancja.env` |
| JSON z `--json` nie parsuje się | ostrzeżenie Node o TLS w tym samym strumieniu | `2>/dev/null`, nie `2>&1` |
| hasło widoczne w `ps` | `--pass` i `--loginpass` w argumentach | hasła z plików 0600, po pracy zmiana hasła administratora |
| konto z CLI loguje się przez meshctrl bez 2FA | 2FA wymusza dopiero pierwsze logowanie w przeglądarce | nie zostawiaj kont bez pierwszego logowania |

## Kopie i lista kontrolna przed oddaniem

Kopia całego katalogu danych zawiera bazę, klucze prywatne PKI i podpisane agenty — klucze
pozwalają podszyć się pod serwer, więc kopie szyfruj (`age`, `restic`) i trzymaj poza serwerem.

1. `ss -ltnp`: nasłuch tylko na zamierzonym adresie, brak `*:4433` (chyba że klient używa AMT).
2. `newAccounts: false`, polityka haseł i `force2factor` aktywne (słabe hasło → `Invalid password`).
3. Administrator z `--adminaccount`, technicy z prawami tylko do swoich grup.
4. Grupy urządzeń zgodne z ustaleniami, link zaproszenia z terminem.
5. `autoBackup` z istniejącą ścieżką i opisana procedura odtworzenia katalogu danych.
6. Publiczny HTTPS przez `caddy` z domeną klienta, certyfikat agenta zachowany.
7. Instancja próbna zatrzymana, porty wolne, katalog danych próby usunięty.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/instancja-prob.sh` | `start PORT` stawia instancję z bezpiecznej konfiguracji w bieżącym katalogu i zakłada administratora; `stop` ją zatrzymuje |
| `scripts/meshctrl.sh` | każde polecenie `meshctrl` (konta, grupy, zaproszenia, `serverinfo`) — loguje się danymi z `instancja.env` i `admin.haslo` |
| `assets/config-bezpieczny.json` | wzór `config.json` dla instancji klienta: nasłuch lokalny, bez portów 80 i 4433, polityka haseł, kopie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `meshcentral` · danaco-id-0304 · plik `SKILL.md`
