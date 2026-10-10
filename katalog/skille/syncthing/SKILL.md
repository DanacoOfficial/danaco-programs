---
name: syncthing
description: "Syncthing 2.1.5: synchronizacja katalogów peer-to-peer między urządzeniami bez chmury pośredniczącej (TLS 1.3, Device ID), konfiguracja przez REST API i syncthing cli, wzorce .stignore, wersjonowanie, konflikty, test pary instancji na pętli 127.0.0.1. Używaj zawsze, gdy klient chce synchronizować pliki między swoimi komputerami, serwerami lub telefonem bez Dropboxa i OneDrive, gdy trzeba przygotować i sprawdzić konfigurację folderów, urządzeń, ignorowania i wersji przed wdrożeniem, odczytać Device ID albo zdiagnozować instalację Syncthing. Jednorazowe kopiowanie to rsync, chmury i S3 to rclone."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0345
  program: syncthing
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "2.1.5"
---

# syncthing

Syncthing synchronizuje wskazane foldery między urządzeniami połączeniem bezpośrednim. Dane klienta
nie trafiają na serwer trzeciej strony, ale też nie ma centralnej kopii: błąd albo usunięcie
propaguje się tak samo jak zmiana legalna. Dlatego każdą konfigurację dla klienta sprawdzaj na
parze instancji z wersjonowaniem, zanim ją przekażesz.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `syncthing` → nakładka `/danaco-nexus/danaco-programs/bin/syncthing` → `devops/syncthing/program/syncthing` |
| wersja | `syncthing v2.1.5 "Hafnium Hornet"`; nakładka ustawia `STNOUPGRADE=1` (katalog programu tylko do odczytu) |
| stan instancji | zawsze `--home=KATALOG` w projekcie albo `$TMPDIR`; bez niego domyślnie `~/.local/state/syncthing` (zamknięty do zapisu) |
| sieć | synchronizacja domyślnie port 22000, wykrywanie 21027/UDP; na serwerze testuj parę na `127.0.0.1` |
| baza | SQLite w `--home` (`index-v2`); katalogi z 1.x migrują się przy pierwszym starcie 2.x |

Kiedy co innego: jednorazowe przeniesienie plików — `rsync`; chmura, S3, Google Drive — `rclone`;
sieć prywatna między urządzeniami klienta — `tailscale`; kopia zapasowa z historią — osobny program
kopii (Syncthing to synchronizacja, nie backup).

### Różnice 2.x wobec przykładów dla 1.x

- Folder domyślny nie powstaje — `generate --no-default-folder` nie istnieje (błąd `unknown flag`).
- `serve --skip-port-probing` zastąpiło `--no-port-probing`.
- Podpolecenia `device-id`, `paths`, `version` zamiast flag `--device-id`, `--paths`.
- Dziennik ma postać `2026-10-10 12:29:18 INF … log.pkg=…`.

## Przepisy

### Wersja, klucze i Device ID bez uruchamiania serwera

```bash przepis
syncthing --version | cut -d' ' -f1-2
syncthing generate --home="$PWD/konfig" > gen.log 2>&1
ls konfig
syncthing device-id --home="$PWD/konfig" | grep -cE '^([A-Z0-9]{7}-){7}[A-Z0-9]{7}$'
# oczekiwane: syncthing v2.1.5
# oczekiwane: config.xml
# oczekiwane: key.pem
# oczekiwane: 1
```

Klientowi przekazuj tylko Device ID. `config.xml`, `key.pem` i klucz API to sekrety.

### Para instancji: transfer z wymuszonym skanem i .stignore

```bash przepis
python3 "$SKILL_DIR/scripts/para-lokalna.py" p start --porty 28384,28385,28101,28102
K=$(cat p/klucz-api); . p/porty
printf '*.tmp\n' > p/A/dane/.stignore
echo "faktura" > p/A/dane/f1.txt; echo "brudnopis" > p/A/dane/szkic.tmp
curl -s -X POST -H "X-API-Key: $K" "http://127.0.0.1:$GUI_A/rest/db/scan?folder=wspolny"
for i in $(seq 1 60); do [ -f p/B/dane/f1.txt ] && break; sleep 0.5; done
cat p/B/dane/f1.txt; ls p/B/dane | grep -c 'szkic' || true
python3 "$SKILL_DIR/scripts/para-lokalna.py" p stop
# oczekiwane: polaczone: tcp-server
# oczekiwane: faktura
# oczekiwane: zatrzymane
```

Skrypt generuje dwie instancje, wyłącza wykrywanie, przekaźniki i NAT, ustawia nasłuch na
`127.0.0.1`, paruje urządzenia i zakłada folder `wspolny`. Obserwator plików czeka domyślnie 10 s
(`fsWatcherDelayS`), a skan z `?folder=…&sub=ścieżka` daje zmianę u drugiej strony w ułamku
sekundy — w automatyzacji zawsze wymuszaj skan. `.stignore` działa lokalnie i sam nie jest
synchronizowany: wzorce ustaw po każdej stronie.

### Wersjonowanie po stronie odbiorcy

```bash przepis
python3 "$SKILL_DIR/scripts/para-lokalna.py" p start --porty 28386,28387,28103,28104 > /dev/null
K=$(cat p/klucz-api); . p/porty
curl -s -X PATCH -H "X-API-Key: $K" "http://127.0.0.1:$GUI_B/rest/config/folders/wspolny" \
  -d '{"versioning":{"type":"simple","params":{"keep":"5"}}}'
for t in "wersja 1" "wersja 2"; do
  echo "$t" > p/A/dane/umowa.txt
  curl -s -X POST -H "X-API-Key: $K" "http://127.0.0.1:$GUI_A/rest/db/scan?folder=wspolny"
  for i in $(seq 1 60); do grep -qx "$t" p/B/dane/umowa.txt 2>/dev/null && break; sleep 0.5; done
done
ls p/B/dane/.stversions | sed 's/~.*\.txt/~ZNACZNIK.txt/'; cat p/B/dane/umowa.txt
python3 "$SKILL_DIR/scripts/para-lokalna.py" p stop > /dev/null
# oczekiwane: umowa~ZNACZNIK.txt
# oczekiwane: wersja 2
```

Poprzednia treść trafia do `.stversions/` z sygnaturą czasu. Wersjonowanie chroni tylko przed
zmianami przychodzącymi z innych urządzeń, nie przed lokalnym nadpisaniem.

### Foldery i urządzenia przez syncthing cli

```bash przepis
python3 "$SKILL_DIR/scripts/para-lokalna.py" p start --porty 28388,28389,28105,28106 > /dev/null
K=$(cat p/klucz-api); . p/porty; mkdir -p faktury
C="syncthing cli --gui-address=127.0.0.1:$GUI_A --gui-apikey=$K"
$C config folders add --id faktury --label Faktury --path "$PWD/faktury" --type sendonly
$C config folders list
$C config devices list | wc -l
$C show version | jq -r .version
python3 "$SKILL_DIR/scripts/para-lokalna.py" p stop > /dev/null
# oczekiwane: faktury
# oczekiwane: wspolny
# oczekiwane: 2
# oczekiwane: v2.1.5
```

`syncthing cli` wymaga obu flag naraz: `--gui-address` i `--gui-apikey`. Nazwy flag sprawdzaj w
pomocy konkretnego podpolecenia (`config folders add --help`): są `--id`, `--label`, `--path`,
`--type`, a nie `--folder-id`.

## Zasady pracy

- GUI i API tylko na `127.0.0.1:WYSOKI_PORT` z `--no-browser`; jedyny endpoint bez klucza to
  `/rest/noauth/health` (sprawdzenie, czy proces żyje).
- Instancję zatrzymuj przez `POST /rest/system/shutdown` (skrypt robi to w `stop`): `serve` ma
  proces nadzorujący i roboczy, a `kill` jednego PID może zostawić drugi.
- Jedno źródło prawdy (eksport z programu księgowego, katalog wydań) — `sendonly` u źródła,
  `receiveonly` u odbiorców; wtedy nie ma konfliktów.
- Konflikt przy równoczesnej zmianie: wygrywa nowszy czas modyfikacji, przegrana wersja zostaje
  jako `plik.sync-conflict-DATA-GODZINA-ID.txt` — wyszukaj `find . -name '*.sync-conflict-*'`.
- Nie usuwaj `.stfolder`: jego brak zatrzymuje folder zamiast kasować pliki u innych.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `unknown flag --no-default-folder` | przykład dla 1.x | w 2.x pomiń, folder domyślny nie powstaje |
| `Both --gui-address and --gui-apikey should be specified` | jedna flaga `cli` | podaj obie |
| plik dochodzi po ok. 10 s | opóźnienie obserwatora | `POST /rest/db/scan?folder=ID&sub=ścieżka` |
| `permission denied` w `~/.local/state` | brak `--home` | `--home=katalog projektu` |
| `folder marker missing` | usunięty `.stfolder` albo odmontowany dysk | przywróć znacznik, sprawdź montowanie |
| zabity proces wraca | zabity tylko proces roboczy | `/rest/system/shutdown` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/para-lokalna.py` | test konfiguracji, transferu, wersji i konfliktów na dwóch instancjach (`start`, `stop`) |
| `references/wdrozenie-u-klienta.md` | konfiguracja dla klienta: typy folderów, składnia `.stignore`, strategie wersjonowania, parowanie urządzeń, jednostka systemd, konflikty, migracja z chmury i z 1.x |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `syncthing` · danaco-id-0345 · plik `SKILL.md`
