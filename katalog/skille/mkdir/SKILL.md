---
name: mkdir
description: "Tworzy katalogi (uutils coreutils 0.10): -p całą ścieżkę naraz i bez błędu, gdy katalog już istnieje, -m z podanymi prawami, -v z wypisaniem utworzonych. Używaj zawsze przy zakładaniu struktury katalogów projektu, katalogu na wyniki przed zapisem plików, katalogu z prawami 700 na dane poufne, a także gdy mkdir zwraca „Permission denied” w katalogu domowym. Katalog tymczasowy o unikalnej nazwie tworzy mktemp -d, plik razem z katalogami pośrednimi install -D."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0305
  program: mkdir
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# mkdir

`mkdir` (uutils coreutils 0.10.0) zakłada katalogi. `umask` kont to `0002`, więc nowe katalogi mają
prawa `775`.

## Kiedy użyć, a kiedy innego programu

- Struktura katalogów projektu albo wyników: `mkdir -p wyniki/{raporty,wykresy}`.
- Katalog tymczasowy o unikalnej nazwie: `mktemp -d` (w `$TMPDIR`).
- Plik kopiowany razem z brakującymi katalogami i prawami: `install -D -m 640`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-p` | tworzy katalogi pośrednie; istniejący katalog nie jest błędem |
| `-m TRYB` | prawa ostatniego katalogu ścieżki (np. `700`) |
| `-v` | wypisuje `mkdir: created directory '…'` dla każdego katalogu |

## Pułapki

- **Katalog domowy jest zamknięty** (`root:<konto> 0750`): `mkdir ~/cokolwiek` → `Permission denied`.
  Wyniki zakładaj w katalogu projektu (`/danaco-nexus/danaco-projects/…`), próby w `$TMPDIR`.
- **Komunikaty bez ścieżki.** uutils pisze tylko `mkdir: No such file or directory` albo
  `mkdir: Permission denied` — w dzienniku skryptu dopisz ścieżkę sam (`mkdir -p "$d" || echo "brak $d"`).
- **`-m` dotyczy tylko ostatniego katalogu.** `mkdir -p -m 700 p1/p2` daje `p1` 775 i `p2` 700;
  poufne drzewo zabezpiecz od góry (`chmod 700 p1`).
- **Bez `-p` istniejący katalog to błąd** (`mkdir: a: File exists`, kod 1) — w skryptach `-p`.

## Przepisy

### Struktura z rozwinięciem nawiasów

```bash przepis
mkdir -p wyniki/{raporty,wykresy}/2026
ls wyniki
# oczekiwane: raporty
# oczekiwane: wykresy
```

### Prawa przy -m tylko na ostatnim poziomie

```bash przepis
umask 0002
mkdir -p -m 700 poufne/klient
stat -c '%a %n' poufne poufne/klient
# oczekiwane: 775 poufne
# oczekiwane: 700 poufne/klient
```

### Istniejący katalog z -p i bez -p

```bash przepis
mkdir a
mkdir -p a && echo p-bez-bledu
mkdir a 2>&1 || echo "kod=$?"
# oczekiwane: p-bez-bledu
# oczekiwane: kod=1
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mkdir` · danaco-id-0305 · plik `SKILL.md`
