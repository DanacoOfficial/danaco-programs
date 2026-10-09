---
skill: veeamconfig
danaco-id: danaco-id-1220
program: veeamconfig
plik: references/uprawnienia-i-bezpieczenstwo.md
temat: "Uprawnienia veeamconfig (gniazdo veeamservice.sock, grupa veeam), praca przez SSH na danaco-server, polecenia zmieniające kopie i ich skutki"
---

# Uprawnienia i bezpieczeństwo pracy z veeamconfig

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `veeamconfig` zgłasza `Permission denied` albo nie łączy się z usługą, gdy
pracujesz na danaco-server przez SSH, oraz zawsze, gdy zlecenie dotyczy uruchomienia, zatrzymania,
zmiany albo usunięcia zadania, kopii, repozytorium, licencji lub trybu agenta.

## 1. Dlaczego potrzebny jest root

`veeamconfig` nie czyta bazy agenta sam — łączy się z usługą `veeamservice` przez gniazdo:

| Plik | Prawa | Skutek |
|---|---|---|
| `/var/tmp/veeam/socket/veeamservice.sock` | `srw-rw---- root veeam` | połączenie tylko dla root i grupy `veeam` |
| `/var/tmp/veeam/socket/events.sock` | `srw-rw---- root veeam` | zdarzenia usługi |
| `/var/log/veeam/` | `drwxrws--- root veeam` | dzienniki tylko dla root i grupy `veeam` |

Grupa `veeam` (`getent group veeam`) ma jednego członka: `veeam-usr-vspc-agent` (konto agenta
zarządzającego portalu). Konta `admin` i `agent` w niej nie są i nie powinny być — członkostwo daje
pełne sterowanie kopiami bez `sudo`. Pracujesz przez `sudo`.

## 2. Objawy

| Wywołanie | Wynik | Kod |
|---|---|---|
| `veeamconfig --version` bez roota | `Permission denied`, `Failed to connect: /var/tmp/veeam/socket/veeamservice.sock.`, `Failed to connect to veeamservice daemon.` | 255 |
| `veeamconfig session list` bez roota | to samo | 255 |
| `sudo veeamconfig session list` | tabela sesji | 0 |
| `sudo veeamconfig` przy zatrzymanej usłudze | błąd połączenia mimo roota | różny od 0 |

Stan usług (09.10.2026): `veeamservice.service` i `veeammaservice.service` aktywne. Sprawdzenie bez
zmian: `systemctl is-active veeamservice veeammaservice`.

## 3. danaco-server przez SSH

```bash
ssh -o BatchMode=yes danaco-server 'sudo -n veeamconfig session list --7'
ssh -o BatchMode=yes danaco-server 'sudo -n veeamconfig session log --id <ID>' | tail -5
```

`sudo -n` nie pyta o hasło (konto `admin` ma `NOPASSWD`); gdy hasło byłoby wymagane, kończy się
błędem zamiast zawiesić sesję. Bez `sudo` na danaco-server wynik jest taki sam jak na danaco-nexus:
`Permission denied` i `Failed to connect: /var/tmp/veeam/socket/veeamservice.sock.`

## 4. Tryb zarządzania

`sudo veeamconfig mode info` na obu serwerach: `Owner: Backup portal (Management Agent)`,
`Mode: Read-only`. Zadania, harmonogram, retencja i repozytorium pochodzą z portalu kopii dostawcy
(nazwy z prefiksem `vspc-tenant-...`). Konsekwencje:

- zmiany wprowadza się w portalu, nie lokalnie;
- `veeamconfig mode reset` odłącza agenta od portalu — kopie przestają być zarządzane centralnie;
- lokalne polecenia zmieniające są niezgodne z modelem zarządzania nawet wtedy, gdy program je przyjmie.

## 5. Polecenia zmieniające i ich skutki

| Polecenie | Skutek dla serwera | Odwracalność |
|---|---|---|
| `job start --name NAZWA` | migawka, odczyt 1,4 TB (danaco-nexus), godziny obciążenia dysków i łącza | sesji nie da się cofnąć, można ją przerwać |
| `job start --activeFull` | nowa pełna kopia, przesłanie setek GB | jak wyżej |
| `job start --nosnap` | kopia bez migawki: dane zmieniane w trakcie dają niespójny obraz | jak wyżej |
| `session stop --id ID` | przerywa kopię; brak nowego punktu | nie |
| `job delete`, `repository delete` | usuwa definicję, kopie przestają powstawać | odtworzenie z portalu |
| `backup delete` | usuwa kopię z bazy albo z repozytorium | nie (w okresie niezmienności 4 dni repozytorium odmówi) |
| `backup restore`, `point restore` | nadpisuje woluminy danymi z punktu | nie |
| `backup mount`, `point mount` | montuje kopię w systemie plików | tak (odmontowanie) |
| `schedule disable` | zatrzymuje kopie nocne | tak |
| `license remove` | agent przestaje działać w trybie licencjonowanym | wymaga ponownej instalacji licencji |
| `grabLogs`, `downloadIso`, `patchIso` | zapis dużych plików na dysku | usunięcie plików |

Asystent diagnostyczny tych poleceń nie wykonuje. W raporcie opisuje rekomendację, skutek i koszt;
decyzję podejmuje właściciel.

## 6. Odczyt bez skutków ubocznych

Polecenia `list`, `info`, `show`, `log`, `mode info`, `license show`, `agreement show` tylko czytają
bazę agenta. Każde wywołanie dopisuje wiersze do `/var/log/veeam/config/veeamconfig.log` (rotowany
przez agenta), co nie wpływa na kopie.

## 7. Typowe błędy

| Objaw | Przyczyna | Postępowanie |
|---|---|---|
| `Permission denied` | brak roota | `sudo` |
| `Failed to connect to veeamservice daemon.` przy `sudo` | usługa nie działa | `systemctl status veeamservice`, dziennik usługi; restart tylko na polecenie właściciela |
| `Failed to get job session by id` | złe ID | skopiuj ID z `session list` |
| zawieszona sesja po `veeamconfig ui` | interfejs pełnoekranowy | nie uruchamiaj `ui` w sesji agenta |
| `sudo` pyta o hasło przez SSH | brak `-n` | `sudo -n` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `veeamconfig` · danaco-id-1220 · plik `references/uprawnienia-i-bezpieczenstwo.md`
