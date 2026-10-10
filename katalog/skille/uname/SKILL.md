---
name: uname
description: "Wypisuje nazwę i wersję jądra, architekturę i nazwę maszyny (-s, -r, -m, -n, -a) (uutils coreutils 0.10); na danaco-nexus Linux 7.0 na x86_64. Używaj, gdy trzeba podać wersję jądra w zgłoszeniu błędu, wybrać właściwą binarkę do pobrania (x86_64 czy aarch64), sprawdzić, czy skrypt działa na Linuksie, albo opisać system w raporcie. Wersję dystrybucji (Ubuntu 26.04) podaje /etc/os-release, czas pracy i obciążenie uptime."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0355
  program: uname
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# uname

`uname` (uutils coreutils 0.10.0) podaje dane jądra i maszyny. Stan 10.10.2026: `Linux 7.0.0-38-generic
x86_64`, nazwa `danaco-nexus`.

## Kiedy użyć, a kiedy innego programu

- Wersja jądra, architektura do wyboru binarki, nazwa systemu w skrypcie: `uname -r`, `-m`, `-s`.
- Wersja dystrybucji: `. /etc/os-release; echo "$VERSION_ID"` (Ubuntu 26.04).
- Czas pracy i obciążenie: `uptime`; pełna nazwa hosta: `hostname -f`.

## Opcje

| Opcja | Wynik na danaco-nexus |
|---|---|
| `-s` | `Linux` |
| `-r` | `7.0.0-38-generic` (zmienia się po aktualizacji jądra) |
| `-m` | `x86_64` |
| `-n` | `danaco-nexus` |
| `-o` | `GNU/Linux` |
| `-a` | wszystko w jednym wierszu |

## Pułapki

- **`-p` i `-i` zwracają `unknown`** — architekturę bierz z `-m`.
- **`-a` ma zmienny układ pól** — w skryptach pobieraj pojedyncze pola.
- **Wersji jądra nie wpisuj na stałe** do skryptów i opisów; po aktualizacji systemu się zmienia.
- Nie podaje dystrybucji ani wersji programów (do tego `/etc/os-release` i `PROGRAM --version`).

## Przepisy

### System i architektura

```bash przepis
uname -s
uname -m
# oczekiwane: Linux
# oczekiwane: x86_64
```

### Wybór binarki według architektury

```bash przepis
case "$(uname -m)" in x86_64) a=amd64 ;; aarch64) a=arm64 ;; *) a=nieznana ;; esac
echo "plik-linux-$a.tar.gz"
# oczekiwane: plik-linux-amd64.tar.gz
```

### Opis systemu do zgłoszenia

```bash przepis
. /etc/os-release
echo "$(uname -sr) $(uname -m), $NAME $VERSION_ID"
# oczekiwane: Ubuntu 26.04
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uname` · danaco-id-0355 · plik `SKILL.md`
