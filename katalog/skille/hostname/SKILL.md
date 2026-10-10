---
name: hostname
description: "Pokazuje nazwę maszyny (tu danaco-nexus), krótką (-s) i pełną (-f) nazwę, wszystkie adresy IP (-I) oraz nazwy z odwrotnego DNS (-A) (hostname 3.25); tylko odczyt. Używaj, gdy skrypt ma sprawdzić, na którym serwerze działa (programy Danaco działają wyłącznie na danaco-nexus), gdy potrzebna jest nazwa hosta do logu albo raportu lub lista adresów IP maszyny. Interfejsy i trasy pokazuje ip, rekordy DNS z zewnątrz dig, nasłuchujące porty ss, konto id, jądro uname."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0280
  program: hostname
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "3.25"
---

# hostname

`hostname` 3.25 (`/usr/bin/hostname`, pakiet Debiana) wypisuje nazwę i adresy maszyny. Używaj go
tylko do odczytu.

## Kiedy użyć, a kiedy innego programu

- Na której maszynie działa skrypt, nazwa do logu: `hostname`.
- Adresy maszyny w skrócie: `hostname -I`; szczegóły interfejsów i stały adres do skryptu: `ip -4 addr`.
- Rekordy DNS domeny: `dig`; porty: `ss -ltnp`; konto: `id`; jądro: `uname -r`.
- Inne serwery właściciela (danaco-server, danaco-web, danaco-data, danaco-system): `ssh NAZWA`.

## Opcje (stan 10.10.2026)

| Wywołanie | Wynik na danaco-nexus |
|---|---|
| `hostname`, `-s`, `-f` | `danaco-nexus` (bez domeny) |
| `-I` | adres publiczny `5.39.69.152`, sieci prywatne `10.x`, mostki Dockera `172.17–172.23.x`, IPv6 |
| `-A` | nazwy z odwrotnego DNS, m.in. `mail.danaco-nexus.pl` |

## Pułapki

- **Argument zmienia nazwę systemu.** `hostname NAZWA` bez roota kończy się błędem; zmiana nazwy
  maszyny należy wyłącznie do właściciela.
- **`-I` zawiera mostki Dockera** (172.17–172.23) i adresy sieci wewnętrznych; kolejność nie jest
  gwarantowana — stały adres w skryptach bierz z `ip -4 addr show DEV`.
- **`-f` nie zwraca domeny** na tym serwerze; pełne nazwy z DNS daje `-A`.
- W logach zapisuj nazwę maszyny, nie adres; w materiałach dla klienta nie ujawniaj adresów serwerów.

## Przepisy

### Kontrola maszyny na początku skryptu

```bash przepis
[ "$(hostname)" = danaco-nexus ] && echo wlasciwa-maszyna
# oczekiwane: wlasciwa-maszyna
```

### Wpis do dziennika z nazwą i czasem UTC

```bash przepis
echo "$(hostname) $(date -u -Iseconds) start" > zadanie.log
grep -c '^danaco-nexus 20' zadanie.log
# oczekiwane: 1
```

### Adresy IPv4 bez mostków Dockera

```bash przepis
hostname -I | tr ' ' '\n' | grep -E '^[0-9.]+$' | grep -v '^172\.' | head -1
# oczekiwane: 5.39.69.152
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hostname` · danaco-id-0280 · plik `SKILL.md`
