---
name: scancode
description: "Wykrywa licencje, prawa autorskie i pakiety w istniejącym kodzie — własnym, cudzym, nieoznaczonym, w zależnościach i manifestach (ScanCode Toolkit 32.5.0, lista SPDX 3.27): dopasowanie tekstu do bazy tysięcy licencji, deklaracje z package.json, pyproject.toml, Cargo.toml, polityka licencji dozwolonych i zabronionych, raporty JSON, HTML, SPDX, CycloneDX. Używaj zawsze przy audycie licencji przed oddaniem kodu klientowi, przed przejęciem cudzego projektu, przy sprawdzaniu zależności node_modules lub vendor i przy budowie SBOM z licencjami, także gdy użytkownik pyta tylko, na jakiej licencji jest dany kod."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/scancode, Python 3.12), offline, bez okna, CPU wielordzeniowo; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0867
  program: scancode
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "32.5.0"
---

# scancode — licencje, prawa autorskie i pakiety w kodzie

Narzędzie odkrywcze: skanuje istniejący kod i **wykrywa**, jaka licencja, prawa autorskie
i pakiety faktycznie w nim są — także bez żadnych nagłówków SPDX, przez dopasowanie tekstu do
lokalnej bazy licencji. Działa offline. Jest wolny: start silnika i ładowanie bazy to około 8 s
nawet dla jednego pliku, duże drzewa liczy się w minutach.

## Kiedy sięgać, a kiedy po inny program

- Audyt przed oddaniem kodu klientowi albo publikacją; przejęcie cudzego projektu („co tu jest”).
- Licencje zależności (`node_modules`, `vendor`, `site-packages`) i deklaracje w manifestach.
- SBOM z licencjami (`--spdx-tv`, `--cyclonedx`).
- Oznaczanie własnego kodu nagłówkami i bramka kompletności — `reuse` (scancode jedynie odczyta
  to, co reuse zapisał — dobra kontrola krzyżowa).
- Podatności zależności i obrazów — `trivy`, `osv-scanner`; sam wykaz składników obrazu — `syft`.
- Szybki spis licencji pakietów npm bez analizy tekstu — pole `license` z `package.json`
  (sekundy zamiast minut), scancode dopiero dla pakietów spornych.

## Sposób użycia

Skanuje tylko to, co włączysz: `-l` licencje, `-c` prawa autorskie, `-p` pakiety i manifesty
(`-clp` = pełny audyt), `-i` informacje o pliku (rozmiar, sumy). Wynik zawsze do pliku przez opcję
formatu (`--json-pp PLIK`, `-` = stdout). `-n N` — liczba procesów (domyślnie liczba rdzeni minus
jeden; na współdzielonym serwerze ogranicz, dla jednego pliku `-n 0`), `-q` — bez paska postępu.

```bash przepis
# limit: 300
mkdir -p p
printf '# SPDX-License-Identifier: MIT\n# Copyright (c) 2024 Jan Kowalski\nprint(1)\n' > p/a.py
printf '{"name": "demo", "version": "1.0.0", "license": "Apache-2.0"}\n' > p/package.json
scancode -clp -n 2 -q --json-pp wynik.json p
python3 "$SKILL_DIR/scripts/podsumuj.py" wynik.json
# oczekiwane: p/a.py	MIT	Copyright (c) 2024 Jan Kowalski
# oczekiwane: p/package.json	Apache-2.0
# oczekiwane: pkg:npm/demo@1.0.0	Apache-2.0
```

Najważniejsze pola JSON: `files[].detected_license_expression_spdx` (licencja pliku),
`files[].copyrights[].copyright`, `files[].package_data[].declared_license_expression_spdx`
(deklaracja z manifestu), `packages[]` z `purl`, `headers[0].errors` (pusta lista = skan bez błędów,
niezależnie od wyniku). Nie wyciągaj wniosków z surowych `matches` — licencję pliku czytaj
z pola `detected_license_expression_spdx`.

### Tekst bez nagłówka SPDX i pewność dopasowania

Licencja zapisana zwykłym zdaniem też zostanie rozpoznana. `--license-text` dołącza dopasowany
fragment (do ręcznej weryfikacji spornych przypadków), `--license-score N` odcina dopasowania
o niższej pewności (na dużych, obcych drzewach 80–90 usuwa przypadkowe wzmianki).

```bash przepis
# limit: 300
printf 'Licensed under the GNU General Public License v3.0 or later.\n' > gpl.txt
scancode -l --license-text --license-score 90 -n 0 -q --json-pp w.json gpl.txt
python3 -c "import json; m=json.load(open('w.json'))['files'][0]['license_detections'][0]['matches'][0]; print(m['license_expression_spdx'], m['score'], m['matched_text'])"
# oczekiwane: GPL-3.0-or-later 100.0 Licensed under the GNU General Public License v3.0 or later.
```

### Polityka licencji i wykluczenia

`--license-policy plik.yml` oznacza pliki etykietami (wzór w `assets/polityka-licencji.yml`; klucze
licencji ScanCode, np. `gpl-3.0-plus`, nie identyfikatory SPDX). `--ignore WZORZEC` pomija pliki —
dopasowuje nazwę albo ścieżkę względem skanowanego katalogu: `--ignore node_modules` działa,
`--ignore "node_modules/*"` przy skanie katalogu nadrzędnego **nie** działa.

```bash przepis
# limit: 300
mkdir -p p/node_modules/x
printf 'Licensed under the GNU General Public License v3.0 or later.\n' > p/gpl.txt
printf 'MIT License\n' > p/node_modules/x/LICENSE
scancode -l -n 2 -q --ignore node_modules --license-policy "$SKILL_DIR/assets/polityka-licencji.yml" --json-pp w.json p
python3 "$SKILL_DIR/scripts/podsumuj.py" w.json
grep -c 'node_modules/x/LICENSE' w.json || echo "LICENSE z node_modules pominięty"
# oczekiwane: p/gpl.txt	GPL-3.0-or-later		Zabroniona
# oczekiwane: LICENSE z node_modules pominięty
```

### Podsumowanie projektu i SBOM

`--summary` wymaga `--classify` (bez niego kod 2): daje `summary.declared_license_expression`
i `license_clarity_score` całego projektu. `--tallies` liczy licencje i prawa autorskie na poziomie
całego drzewa. SBOM: `--spdx-tv PLIK` (dodaj `-i`, inaczej brak sum SHA1 i ostrzeżenie
„Incomplete SPDX document”), `--cyclonedx PLIK`. Raport dla człowieka: `--html PLIK`.

```bash przepis
# limit: 300
mkdir -p p
printf '{"name": "demo", "version": "1.0.0", "license": "MIT"}\n' > p/package.json
printf 'MIT License\n\nCopyright (c) 2026 Danaco\n' > p/LICENSE
scancode -clpi -n 2 -q --classify --summary --spdx-tv bom.spdx --json-pp w.json p
python3 -c "import json; print('deklaracja:', json.load(open('w.json'))['summary']['declared_license_expression'])"
grep -m1 SPDXVersion bom.spdx
# oczekiwane: deklaracja: mit
# oczekiwane: SPDXVersion: SPDX-2.2
```

## Pułapki

- Własne artefakty w skanowanym drzewie (`bom.spdx`, `LICENSES/`, poprzednie raporty) też dostaną
  licencję — `DataLicense: CC0-1.0` dokumentu SPDX to nie licencja projektu. Raporty zapisuj poza
  skanowanym katalogiem (`$TMPDIR` albo katalog raportów).
- `MIT OR GPL-3.0-or-later` w zależności to wybór — polityka „GPL zabroniona” zgłosi pakiet, ale
  wolno skorzystać z MIT; zapisz wybór w raporcie.
- Dla zależności ufaj `package_data[].declared_license_expression` i plikowi LICENSE pakietu;
  wykrycia z pojedynczych plików (np. `dco-1.1` w `CONTRIBUTING.md`) to wskazówki.
- Duże drzewa: `nice -n 19`, `-n` ograniczone do części rdzeni, `--ignore` dla `.git`
  i katalogów budowy; 777 plików `node_modules` to około 40 s i 1,4 GB RAM przy 8 procesach.
- Pamięć podręczna w `~/.cache/scancode-tk` (dowiązanie do `/danaco-nexus/danaco-cache/konta/<konto>/xdg`),
  pliki tymczasowe w `$TMPDIR` (`SCANCODE_TEMP` zmienia miejsce).

## Pliki paczki

- `references/audyt-licencji.md` — czytaj przed audytem dla klienta: kategorie licencji i ich
  obowiązki, wyrażenia SPDX `OR` i `AND`, kolejność pracy (szybki spis, głęboki skan spornych
  pakietów, raport z decyzjami), interpretacja `tallies` i polityki.
- `scripts/podsumuj.py` — zamienia wynik JSON w tabelę TSV (ścieżka, licencja, prawa autorskie,
  polityka) z licznikiem licencji i listą pakietów; użyj zawsze zamiast ręcznego czytania JSON.
- `assets/polityka-licencji.yml` — wzorcowa polityka (licencje permisywne dozwolone, GPL i AGPL
  zabronione) do `--license-policy`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scancode` · danaco-id-0867 · plik `SKILL.md`
