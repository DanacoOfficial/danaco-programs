---
name: danaco-porzadek-kontrola
description: "danaco-porzadek-kontrola: kontrola porządku katalogów serwera danaco-nexus według standardu katalogów (każdy katalog ma README.md z sekcjami Cel, Kto korzysta, Wykaz, Sprzątanie). Wypisuje katalogi bez pliku opisowego, pliki i katalogi spoza wykazu (narośle), trwałe wpisy wykazu bez pliku, nazwy nieopisowe (kopie, pliki tymczasowe, zbyt krótkie) i opisy niepełne. Tylko czyta; --zakres zawęża do katalogu, --bez-raportu daje samo podsumowanie, --raport zapisuje szczegóły do wskazanego pliku. Sięgaj po ten skill przy zleceniach: sprawdź porządek po założeniu plików, czy w katalogu są narośle spoza README.md, przed oddaniem pracy w projekcie, raport porządku serwera, co oznacza alarm porządku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie danaco-porzadek-kontrola (odczyt bez roota przy --bez-raportu albo własnym --raport); pozostałe serwery: nie dotyczy"
metadata:
  danaco-id: danaco-id-1222
  program: danaco-porzadek-kontrola
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "skrypt serwera 2026-10"
---

# danaco-porzadek-kontrola — porządek katalogów według standardu

Standard katalogów serwera (`/danaco-nexus/danaco-config/danaco-serwer-config/docs/standard-katalogow.md`)
wymaga, by każdy katalog miał `README.md` z sekcjami `## Cel`, `## Kto korzysta`, `## Wykaz` (tabela
`Plik/katalog | Rola | Kto tworzy | Trwały`) i `## Sprzątanie`. Plik spoza wykazu to narośl. Program
(`/usr/local/sbin/danaco-directory-check`) sprawdza to maszynowo i niczego nie zmienia.

Najważniejsza wiedza:

- Bez `--zakres` przegląda `/danaco-nexus`, `/etc/danaco`, `/usr/local/sbin`, `/usr/local/bin`
  i `/etc/systemd/system/danaco-*`. Bez `--bez-raportu` i bez `--raport` próbuje nadpisać raport dzienny
  `/danaco-nexus/danaco-cache/system/directory-check/report.md` (należy do roota). Dla własnej kontroli zawsze
  `--zakres KATALOG --bez-raportu` albo `--raport "$TMPDIR/porzadek.md"`.
- Wpis wykazu z `Trwały: nie` nie jest zgłaszany, gdy pliku brak; z `tak` — jest („wpisy bez pliku”).
- Kontrolę uruchamia codziennie `danaco-directory-check.timer`; raport z 09.10.2026 dla całego serwera:
  29 katalogów opisanych, 32 pozycje spoza wykazu, 31 wpisów bez pliku, 9 nazw nieopisowych.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| zajętość katalogów | `du`, `dust` |
| czy programy piszą do katalogu programów | `danaco-zapis-kontrola` |
| stan serwera i alarmy | `danaco-diagnostic` |
| porządek paczek skilli katalogu | `danaco-skill-test` |

## 2. Opcje

| Opcja | Znaczenie |
|---|---|
| `--zakres K [K ...]` | tylko wskazane katalogi (z podkatalogami) |
| `--bez-raportu` | tylko jednowierszowe podsumowanie na wyjściu |
| `--raport PLIK` | pełny raport Markdown do pliku (tabele ścieżek z powodem) |

## 3. Szybki start

```bash
danaco-porzadek-kontrola --bez-raportu --zakres /danaco-nexus/danaco-projects/moj-projekt
danaco-porzadek-kontrola --raport "$TMPDIR/porzadek.md" --zakres /danaco-nexus/danaco-projects/moj-projekt
grep -A20 '## 2. Pliki i katalogi spoza wykazu' "$TMPDIR/porzadek.md"
```

## 4. Odczyt podsumowania

```text
danaco-porzadek-kontrola: opisane 1, bez opisu 0, spoza wykazu 2, wpisy bez pliku 1, nazwy 2, opisy niepełne 0, zarządzane bez opisu 0
```

| Pozycja | Co zrobić |
|---|---|
| bez opisu | dopisz `README.md` w standardzie |
| spoza wykazu | wyjaśnij plik i dopisz do wykazu albo zgłoś do usunięcia |
| wpisy bez pliku | usuń wiersz z wykazu albo przywróć plik |
| nazwy | zmień nazwę na opisową (bez `.bak`, `.tmp`, `-old`, skrótów) |
| opisy niepełne | uzupełnij brakujące sekcje |
| zarządzane bez opisu | drzewo narzędzia (repozytorium, `node_modules`) opisz jednym wierszem w katalogu nadrzędnym |

## 5. Przepisy

### Przepis 1: pomoc

```bash przepis
danaco-porzadek-kontrola --help
# oczekiwane: --bez-raportu
# oczekiwane: --zakres
```

### Przepis 2: narośl i wpis bez pliku w katalogu wzorcowym

```bash przepis
mkdir -p katalog-probny
cp $SKILL_DIR/assets/README-wzor.md katalog-probny/README.md
touch katalog-probny/notatki.bak
danaco-porzadek-kontrola --bez-raportu --zakres "$PWD/katalog-probny"
# oczekiwane: opisane 1
# oczekiwane: spoza wykazu 1
# oczekiwane: wpisy bez pliku 1
```

### Przepis 3: raport szczegółowy do własnego pliku

```bash przepis
mkdir -p katalog-probny
cp $SKILL_DIR/assets/README-wzor.md katalog-probny/README.md
touch katalog-probny/notatki.bak
danaco-porzadek-kontrola --raport "$PWD/porzadek.md" --zakres "$PWD/katalog-probny" > /dev/null
grep -o 'przyrostek kopii lub pliku tymczasowego' porzadek.md | head -1
# oczekiwane: przyrostek kopii lub pliku tymczasowego
```

### Przepis 4: ostatni raport dzienny

```bash przepis
head -3 /danaco-nexus/danaco-cache/system/directory-check/report.md
# oczekiwane: Raport porządku katalogów
```

## 6. Pułapki

1. Bez `--zakres` kontrola obejmuje cały serwer, a bez `--bez-raportu`/`--raport` próbuje zapisać raport
   dzienny roota.
2. Heurystyka nazw zgłasza też nazwy zbyt krótkie — oceniaj ją, nie poprawiaj ślepo.
3. Pusty podkatalog bez `README.md` też jest pozycją spoza wykazu katalogu nadrzędnego.
4. Program nie kasuje i nie przenosi: każdą narośl wyjaśnia albo zgłasza człowiek; kasowanie przez `rm`
   (kosz).
5. Pliki `OPIS.md` są akceptowane przejściowo, ale zgłaszane do zmiany na `README.md`.

## 7. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „Sprawdź porządek po mojej pracy” | `--bez-raportu --zakres` katalogów, w których powstały pliki |
| „Raport porządku serwera” | ostatni raport dzienny albo `--raport "$TMPDIR/…"` bez zakresu |
| „Co to za plik spoza wykazu?” | historia (`git log`), właściciel i data z raportu, wpis do wykazu albo zgłoszenie |

## 8. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [assets/README-wzor.md](assets/README-wzor.md) | gdy potrzebujesz wzorcowego `README.md` w standardzie katalogów do sprawdzenia kontroli albo jako szablon |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-porzadek-kontrola` · danaco-id-1222 · plik `SKILL.md`
