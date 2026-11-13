---
name: id
description: "Pokazuje tożsamość konta: UID, GID, grupę główną i grupy dodatkowe (uutils coreutils 0.10). Używaj, gdy trzeba ustalić, jako kto działa skrypt albo proces, czy konto należy do grupy dającej dostęp (docker, danaco-programs-users-access, wlasciciel), jakie grupy ma inne konto, albo dlaczego mimo członkostwa w grupie pojawia się „Permission denied”. Prawa konkretnego pliku sprawdza stat, nazwę maszyny hostname."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0283
  program: id
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# id

`id` (uutils coreutils 0.10.0, `/usr/bin/id` przez `/danaco-nexus/danaco-programs/bin/id`) wypisuje
numer i nazwę użytkownika, grupę główną i grupy dodatkowe. Niczego nie zapisuje.

## Kiedy użyć, a kiedy innego programu

- Jako kto działa skrypt: `id -un`, `id -u`.
- Czy konto należy do grupy: `id -nG KONTO` (baza kont) albo `id -nG` (grupy bieżącego procesu).
- Prawa do pliku: `stat -c '%A %U:%G'` albo `ls -l` — `id` nic nie mówi o plikach.
- Czy konto ma `sudo`: polityka serwera (`sudo -l`), nie `id`.
- Członkowie grupy: `getent group NAZWA`.

## Opcje

| Opcja | Wynik |
|---|---|
| (brak) | `uid=1001(danaco-official) gid=1001(danaco-official) groups=…` |
| `-u`, `-g`, `-G` | numer UID, GID grupy głównej, numery wszystkich grup |
| `-n` z `-u`/`-g`/`-G` | nazwy zamiast numerów (`-un`, `-gn`, `-nG`) |
| `KONTO` | dane wskazanego konta z bazy kont |

## Pułapki

- **Sesja a baza kont.** `id` bez nazwy pokazuje grupy procesu ustalone przy logowaniu; grupa dodana
  później jest widoczna tylko w `id KONTO`, a działa dopiero w nowej sesji. Rozbieżność obu wyników
  wyjaśnia „Permission denied” mimo członkostwa.
- **Nie zakładaj grup z pamięci.** Konto `danaco-official` należy m.in. do grup `adm`, `docker`, `danaco-programs-users-access`,
  `danaco-vm-users-access`, `danaco-xvfb`, `kvm`; zawsze sprawdzaj poleceniem `id`.
- **Nieistniejące konto** kończy się komunikatem `id: 'nazwa': no such user` i kodem 1 — w skryptach
  sprawdzaj kod wyjścia.
- **Dostęp przez grupę** wymaga też prawa przejścia (`x`) na każdym katalogu ścieżki: `namei -l ŚCIEŻKA`.

## Przepisy

### Konto root z bazy kont

```bash przepis
id root
id -nG root
# oczekiwane: uid=0(root) gid=0(root)
```

### Nazwa bieżącego konta zgodna z whoami

```bash przepis
[ "$(id -un)" = "$(whoami)" ] && echo zgodne
# oczekiwane: zgodne
```

### Czy bieżąca sesja ma grupę główną na liście grup

```bash przepis
id -G | tr ' ' '\n' | grep -qx "$(id -g)" && echo grupa-glowna-na-liscie
# oczekiwane: grupa-glowna-na-liscie
```

### Nieistniejące konto i kod wyjścia

```bash przepis
id konto-ktorego-nie-ma 2>&1 || echo "kod=$?"
# oczekiwane: no such user
# oczekiwane: kod=1
```

### Warunek grupy w skrypcie

```bash przepis-bez-uruchomienia
# powód: wynik zależy od konta uruchamiającego i jego członkostwa w grupie docker
id -nG | tr ' ' '\n' | grep -qx docker || { echo "konto $(id -un) bez grupy docker" >&2; exit 1; }
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `id` · danaco-id-0283 · plik `SKILL.md`
