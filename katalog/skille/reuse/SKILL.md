---
name: reuse
description: "Oznacza i sprawdza licencje oraz prawa autorskie każdego pliku projektu według specyfikacji REUSE 3.3 (reuse 6.2.0, FSFE): nagłówki SPDX-FileCopyrightText i SPDX-License-Identifier wstawiane przez annotate, pliki .license dla formatów bez komentarzy, REUSE.toml dla obrazów i danych, teksty licencji w LICENSES/, kontrola lint z kodem 0/1, raport SPDX do dostawy. Używaj zawsze, gdy projekt ma dostać nagłówki licencyjne, przed publikacją repozytorium albo oddaniem kodu klientowi, jako bramki licencyjnej w CI i przy licencji własnościowej LicenseRef."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/reuse, Python), bez okna; reuse download wymaga sieci, reszta działa offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0848
  program: reuse
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.2.0"
---

# reuse — licencja i prawa autorskie każdego pliku (REUSE, SPDX)

Narzędzie normatywne: Ty decydujesz o licencji, reuse zapisuje ją w ustandaryzowanej formie
i pilnuje kompletności. Projekt jest zgodny, gdy **każdy** plik ma informację o prawach autorskich
i licencji (nagłówek, plik `.license` obok albo wpis w `REUSE.toml`) **i** każda użyta licencja ma
tekst w `LICENSES/<identyfikator>.txt`. Samodzielnie niczego nie wykrywa — kod nieoznaczony,
przejęty albo cudzy najpierw zbadaj `scancode`.

## Kiedy sięgać, a kiedy po inny program

- Nowy projekt Danaco albo klienta: nagłówki przy każdym pliku, `reuse lint` w haku i CI.
- Publikacja repozytorium jako open source albo dostawa z wymogiem wykazu licencji (`reuse spdx`).
- Kod własnościowy klienta: identyfikator `LicenseRef-…` z własnym tekstem w `LICENSES/`.
- Co naprawdę jest w nieoznaczonym, cudzym kodzie i jakie licencje mają zależności — `scancode`.
- Sekrety w repozytorium — `gitleaks`; podatności i SBOM obrazów — `trivy`, `syft`.

## Sposób użycia

`reuse lint` sprawdza całe drzewo od korzenia projektu (w repozytorium git z pominięciem plików
z `.gitignore`). Kod 0 — zgodny, 1 — niezgodny. `--lines` daje jedną uwagę na wiersz
(`ścieżka: no license identifier`), `--json` — raport maszynowy, `-q` — sam kod wyjścia.

`reuse annotate -c WŁAŚCICIEL -l IDENTYFIKATOR -y ROK PLIKI` dopisuje nagłówek w składni komentarza
rozpoznanej po rozszerzeniu. Formaty bez komentarzy (JSON) dostają plik `PLIK.license` obok —
sprawdź, gdzie trafił nagłówek. Nierozpoznane rozszerzenie kończy się kodem 2; wtedy `--style`,
`--fallback-dot-license` albo `--skip-unrecognised`.

```bash przepis
mkdir -p src
printf 'print("x")\n' > src/hello.py
printf '{"name": "demo"}\n' > package.json
reuse lint -q || echo "przed: kod=$?"
reuse annotate -c "Danaco Holding Group Sp. z o.o." -l LicenseRef-Danaco-Wlasnosciowa -y 2026 src/hello.py package.json
head -3 src/hello.py
reuse lint --lines || echo "po nagłówkach: kod=$?"
# oczekiwane: przed: kod=1
# oczekiwane: Successfully changed header of package.json.license
# oczekiwane: # SPDX-FileCopyrightText: 2026 Danaco Holding Group Sp. z o.o.
# oczekiwane: missing license 'LicenseRef-Danaco-Wlasnosciowa'
# oczekiwane: po nagłówkach: kod=1
```

Sam nagłówek to połowa zgodności — brakuje tekstu licencji. Dla licencji z listy SPDX pobierz go
`reuse download MIT` albo `reuse download --all` (potrzebna sieć); dla `LicenseRef-…` napisz plik
sam (treść umowy albo zastrzeżenia praw).

```bash przepis
printf 'x = 1\n' > a.py
reuse annotate -c "Danaco Holding Group Sp. z o.o." -l LicenseRef-Danaco-Wlasnosciowa -y 2026 a.py >/dev/null
mkdir -p LICENSES
printf 'Wszelkie prawa zastrzeżone. Kod przekazany na podstawie umowy z klientem.\n' > LICENSES/LicenseRef-Danaco-Wlasnosciowa.txt
reuse lint | tail -2
reuse lint-file a.py && echo "lint-file: kod=0"
# oczekiwane: Congratulations! Your project is compliant with version 3.3 of the REUSE Specification
# oczekiwane: lint-file: kod=0
```

`lint-file` przy sukcesie nic nie wypisuje — w skrypcie sprawdzaj kod wyjścia, nie tekst.

### Obrazy, dane i pliki generowane: `REUSE.toml`

Pliki, w których nie ma miejsca na komentarz, oznacz zbiorczo w `REUSE.toml` (wzór w `assets/`):
wzorce ścieżek, właściciel, licencja, `precedence = "aggregate"` (łączy z nagłówkami w plikach).

```bash przepis
cp "$SKILL_DIR/assets/REUSE.toml" REUSE.toml
mkdir -p dane LICENSES
printf 'png' > logo.png
printf '1,2\n' > dane/wynik.csv
printf 'Wszelkie prawa zastrzeżone.\n' > LICENSES/LicenseRef-Danaco-Wlasnosciowa.txt
reuse lint -q && echo "REUSE.toml: zgodny"
# oczekiwane: REUSE.toml: zgodny
```

### Raport SPDX do dostawy

`reuse spdx -o plik.spdx --creator-organization NAZWA` tworzy dokument SPDX 2.1 (tag-value): dla
każdego pliku `FileName`, `FileChecksum`, `LicenseInfoInFile`, `FileCopyrightText`.

```bash przepis
printf 'x = 1\n' > a.py
reuse annotate -c "Danaco Holding Group Sp. z o.o." -l LicenseRef-Danaco-Wlasnosciowa -y 2026 a.py >/dev/null
reuse spdx --creator-organization "Danaco Holding Group" -o bom.spdx
grep -E '^(SPDXVersion|Creator: Organization|LicenseInfoInFile)' bom.spdx
# oczekiwane: SPDXVersion: SPDX-2.1
# oczekiwane: Creator: Organization: Danaco Holding Group
# oczekiwane: LicenseInfoInFile: LicenseRef-Danaco-Wlasnosciowa
```

Linia `DataLicense: CC0-1.0` w raporcie to licencja samego dokumentu SPDX, nie projektu — nie
wpisuj jej do zestawienia licencji kodu. Raport trzymaj poza skanowanym drzewem albo w `REUSE.toml`.

## Pułapki

- `annotate` zmienia pliki w miejscu bez kopii — uruchamiaj na czystym drzewie git i przeglądaj
  `git diff`; `--skip-existing` pomija pliki z nagłówkiem, `--merge-copyrights` łączy wpisy różniące
  się tylko rokiem.
- Identyfikator musi być dokładnie z listy SPDX (`reuse supported-licenses`) albo z prefiksem
  `LicenseRef-`; w nowym kodzie używaj form `GPL-3.0-only` / `GPL-3.0-or-later`.
- `reuse download` bez sieci kończy się `Failed to download license` i kodem 1 — wtedy tekst licencji
  dołóż ręcznie.
- Nieużywany plik w `LICENSES/` też psuje zgodność (`Unused licenses`).
- Pliki robocze i raporty spoza projektu trzymaj w `$TMPDIR`; `~` jest zamknięty do zapisu.

## Pliki paczki

- `references/licencje-i-ci.md` — czytaj, gdy trzeba wybrać licencję albo ocenić obowiązki
  (kategorie licencji, wyrażenia SPDX `OR` i `AND`), wpiąć `reuse lint` w lefthook, pre-commit lub CI
  albo przenieść stare `.reuse/dep5` do `REUSE.toml`.
- `assets/REUSE.toml` — wzór zbiorczego oznaczenia obrazów i danych licencją własnościową.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `reuse` · danaco-id-0848 · plik `SKILL.md`
