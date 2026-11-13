---
skill: apt
danaco-id: danaco-id-1215
program: apt
plik: references/permissions-and-package-guard.md
temat: "apt bez roota i z sudo: kod 100 i blokady, straż pakietów Danaco (haki apt i dpkg, lista dozwolonych, odmowy, zatwierdzanie przez właściciela), aktualizacje automatyczne"
---

# Uprawnienia, blokady i straż pakietów

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy polecenie `apt` kończy się kodem 100, gdy zlecenie dotyczy instalacji pakietu
systemowego, gdy w wyniku pojawia się ramka `DANACO: ODMOWA instalacji nowych pakietów` albo gdy trzeba
ustalić, co robi automat aktualizacji. Opis stanu z 09.10.2026 (danaco-nexus i danaco-kvm-gra2).

## 1. Co wymaga roota

| Operacja | Bez roota | Dlaczego |
|---|---|---|
| `apt list`, `apt show`, `apt-cache *`, `apt-mark show*` | działa | czytają bazę `/var/lib/apt/lists` i `/var/lib/dpkg/status` |
| `apt-get -s ...` | działa z uwagą `NOTE: This is only a simulation!` | symulacja wyłącza blokady |
| `apt history-list`, `history-info` | działa | `/var/log/apt/history.log` ma prawa `0644` |
| `/var/log/apt/term.log` | brak (grupa `adm`) | pełny zapis terminala dpkg |
| `/var/log/unattended-upgrades/` | `Permission denied` | katalog roota |
| `apt update` | kod 100: `Nie udało się zablokować katalogu /var/lib/apt/lists/` | blokada list |
| `apt-get check`, `install`, `upgrade`, `remove` | kod 100: `Could not open lock file /var/lib/dpkg/lock-frontend` | blokada dpkg |

`apt update` bez roota próbuje też usunąć `/var/cache/apt/pkgcache.bin` i zgłasza
`Problem przy odlinkowywaniu pliku ... (13: Brak dostępu)` — nic nie zmienia, ale nie ma sensu go
uruchamiać. Kod 100 oznacza w `apt` ogólny błąd operacji, nie „są aktualizacje”.

## 2. Straż pakietów Danaco

Na dysku systemowym (`/`) instaluje się wyłącznie składniki systemu. Straż pilnuje tego na dwóch
poziomach:

| Element | Ścieżka | Działanie |
|---|---|---|
| hak apt | `/etc/apt/apt.conf.d/05danaco-package-allowlist` (`DPkg::Pre-Install-Pkgs`) | sprawdza listę pakietów przed przekazaniem do dpkg |
| hak dpkg | `/etc/dpkg/dpkg.cfg.d/danaco-package-allowlist` (`pre-invoke`) | sprawdza także `dpkg -i plik.deb` |
| program | `/usr/local/sbin/danaco-package-allowlist` | decyzja i komunikat |
| lista | `/danaco-nexus/danaco-services/danaco-diagnostic/config/allowed-packages` (atrybut niezmienności `i`) | wzorce glob, po jednym w wierszu |
| zatwierdzanie | `/usr/local/sbin/danaco-package-approve` | tylko właściciel, w terminalu interaktywnym |
| dziennik | `journalctl -t danaco-package-allowlist` (z `sudo`) | `odmowa: ...`, `zatwierdzono: ...` |

Zasady z kodu straży:

- **Dozwolone zawsze:** aktualizacja i przeinstalowanie pakietu już zainstalowanego oraz usuwanie.
- **Dozwolone jako aktualizacja systemu:** nowe pakiety wciągane przez `unattended-upgrade` albo przez
  `apt upgrade` / `full-upgrade` / `dist-upgrade` bez nazw pakietów (np. nowe jądro).
- **Wymaga wpisu na liście:** każda nowa instalacja z nazwą (`apt install x`, `dpkg -i x.deb`).

Lista dozwolonych 09.10.2026 zawierała wzorce `linux-*`, `*-microcode`, pakiety Veeam (`veeam`,
`veeamma`, `veeam-libs`, `veeamsnap`, `veeam-nosnap`), `blksnap` i `dkms` — z datą i kontem zatwierdzenia
w komentarzu. Odmowę widać w dzienniku, np.
`odmowa: blksnap (uid=0 sudo_user=veeam-usr-vspc-agent ppid=1380774)`, a zatwierdzenie jako
`zatwierdzono: blksnap dkms (admin)`.

## 3. Co robi asystent, gdy zlecenie wymaga pakietu

1. Sprawdza, czy program nie jest już dostępny jako program Danaco: serwer MCP `danaco-programy`
   (`szukaj`), katalog `/danaco-nexus/danaco-programs/bin`.
2. Sprawdza, czy pakiet jest zainstalowany: `apt list --installed PAKIET`, `dpkg -s PAKIET`.
3. Symuluje instalację, żeby znać zależności: `LC_ALL=C apt-get -s install PAKIET`.
4. Przekazuje właścicielowi: nazwę pakietu, zależności z symulacji, uzasadnienie i polecenie
   `sudo danaco-package-approve PAKIET` do wykonania w jego terminalu.
5. Nie instaluje, nie pobiera `.deb`, nie używa `--force-*`, nie zmienia listy ani atrybutu `i`.

Program zatwierdzający wymaga terminala interaktywnego i potwierdzenia `t`, więc nie da się go
uruchomić z sesji agenta — to zamierzone.

## 4. Komunikat odmowy

Odmowa kończy instalację kodem błędu i wypisuje na stderr ramkę:

```text
==============================================================================
 DANACO: ODMOWA instalacji nowych pakietów na dysku systemowym:
   nazwa-pakietu
------------------------------------------------------------------------------
 Na dysku systemowym (/) instaluje się wyłącznie składniki systemu.
 ...
 Pakiet systemowy zatwierdza wyłącznie właściciel serwera poleceniem
 sudo danaco-package-approve <pakiet>. Agent nie zmienia tej listy.
==============================================================================
```

Ramka wskazuje miejsca na programy spoza systemu: `/danaco-nexus/danaco-programs/<dziedzina>/<program>`
(narzędzia dla modeli i agentów) i `/<serwer>/danaco-services/<usługa>` (narzędzia produktów).

## 5. Automatyczne aktualizacje

| Ustawienie | Wartość |
|---|---|
| `/etc/apt/apt.conf.d/20auto-upgrades` | `APT::Periodic::Update-Package-Lists "1"`, `APT::Periodic::Unattended-Upgrade "1"` |
| znaczniki | `/var/lib/apt/periodic/update-success-stamp` (06:19), `upgrade-stamp` (06:42) — 09.10.2026 |
| dziennik | `/var/log/unattended-upgrades/unattended-upgrades.log` (root), `apt history-list` |
| po aktualizacji | hak `needrestart` restartuje automatycznie usługi spoza wyłączeń |

Wiek list sprawdzisz bez roota: `ls -l --time-style=long-iso /var/lib/apt/periodic/`. Lista starsza niż
doba znaczy, że automat nie odświeżył źródeł (sieć, błąd serwera lustrzanego) — szczegóły w dzienniku
`sudo journalctl -u apt-daily.service -n 30`.

## 6. danaco-kvm-gra2

Ten sam apt 3.2.1 i automat aktualizacji (`unattended-upgrades`, aktywny); straży pakietów nie ma (brak plików straży w `/etc/apt/apt.conf.d`). Odczyt przez SSH bez `sudo`:

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 'apt -qq list --upgradable 2>/dev/null | wc -l'  # opcja-spoza-pomocy: --upgradable — apt(8)
ssh -o BatchMode=yes danaco-kvm-gra2 '/usr/lib/update-notifier/apt-check 2>&1; echo'
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `apt` · danaco-id-1215 · plik `references/permissions-and-package-guard.md`
