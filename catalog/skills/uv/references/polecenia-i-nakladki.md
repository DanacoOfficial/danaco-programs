---
skill: uv
danaco-id: danaco-id-0905
program: uv
plik: references/polecenia-i-nakladki.md
temat: "Polecenia uv, workspace, odtwarzalność w czasie, nakładka na środowisko domenowe, aktualizacje"
---

# Polecenia uv i nakładki

## Kiedy czytać ten plik

Sięgnij tu, gdy potrzebujesz polecenia spoza przepisów `SKILL.md`, zakładasz workspace kilku
pakietów, odtwarzasz środowisko z określonej daty, dokładasz brakujący pakiet obok gotowego
środowiska domenowego serwera albo aktualizujesz zależności.

## Polecenia

| Polecenie | Co robi |
|---|---|
| `uv init [--lib] [--no-readme] [--no-workspace] [--name N] [katalog]` | nowy projekt (aplikacja / biblioteka z `src/`) |
| `uv add P` / `--dev` / `--group G` / `--optional E` / `--package P` | zależność + lock + instalacja |
| `uv remove P` | usunięcie z zależnościami przechodnimi |
| `uv lock [--check] [--upgrade-package P] [--upgrade] [--exclude-newer DATA]` | przeliczenie albo kontrola locka |
| `uv sync [--locked\|--frozen] [--no-dev] [--all-packages]` | `.venv` zgodne z lockiem |
| `uv run [--with P] [--python V] [--no-project] [--isolated] polecenie` | uruchomienie w środowisku projektu |
| `uv add --script plik.py P`, `uv run --script plik.py`, `uv lock --script plik.py` | skrypty PEP 723 i ich lock |
| `uv tree [--depth 1] [--outdated] [--invert --package P]` | drzewo, nowsze wersje, kto wymaga P |
| `uv export [--no-hashes] [--no-dev] -o requirements.txt` | eksport |
| `uv venv [--python V] katalog`, `uv pip install --python …/bin/python P` | luźne środowisko poza projektem |
| `uv pip freeze --python PY`, `uv pip install -c ograniczenia.txt P` | zrzut wersji, instalacja z ograniczeniami |
| `uv build [--package P]`, `uv version [--bump major\|minor\|patch]` | koło i sdist, wersja w `pyproject.toml` |
| `uv tool install`, `uv tool run` (= `uvx`) | narzędzia CLI |
| `uv format`, `uv check` | formatowanie i kontrole projektu |
| `uv python list --only-installed`, `uv python pin V` | interpretery |
| `uv cache dir\|size\|clean P\|prune` | pamięć podręczna (`clean` bez argumentu — nie) |

## Workspace: aplikacja i biblioteka w jednym repozytorium

```bash
uv init --no-workspace --no-readme --name sklep
uv init --lib --no-readme pakiety/rdzen      # dopisuje [tool.uv.workspace] members = ["pakiety/rdzen"]
uv add --package sklep rdzen                 # [tool.uv.sources] rdzen = { workspace = true }
uv run python -c 'import rdzen; print(rdzen.hello())'
uv build --package rdzen
```

Jeden `uv.lock` dla całości, zmiany w `rdzen` widoczne od razu (instalacja edytowalna). Ten sam
mechanizm zadziała niechcący, gdy `uv init` trafi do podkatalogu innego projektu — stąd
`--no-workspace` przy projekcie głównym.

## Odtwarzalność w czasie

`uv lock --exclude-newer 2025-01-01` rozwiązuje zależności tak, jakby był ten dzień (01.10.2026:
`rich` 13.9.4 zamiast 15.0.0). Przydaje się do odtworzenia starego błędu klienta. Data zapisuje się
w locku; jej usunięcie wymaga ponownego `uv lock`.

## Aktualizacja jednej zależności z przeglądem

```bash
uv tree --outdated --depth 1
uv lock --upgrade-package rich
git diff --stat uv.lock
uv run pytest
```

Zmiana głównej wersji wymaga przeczytania listy zmian i testów przed commitem.

## Nakładka: brakujący lekki pakiet obok środowiska domenowego

Środowisko domenowe jest venv, więc `--system-site-packages` nie widzi jego pakietów. Działa plik
`.pth` (sprawdzone 01.10.2026):

```bash
# opcja-spoza-pomocy: --python — uv pip install --help, uv pip freeze --help
D=/danaco-nexus/danaco-programs/code/python/srodowiska/dane/bin/python
uv venv --python "$D" nakladka
SP=$("$D" -c 'import site; print(site.getsitepackages()[0])')
echo "$SP" > nakladka/lib/python3.13/site-packages/zz-srodowisko-dane.pth
uv pip freeze --python "$D" > ogr-dane.txt
uv pip install --python nakladka/bin/python -c ogr-dane.txt python-slugify
nakladka/bin/python -c 'import pandas, slugify; print(pandas.__version__, slugify.slugify("Zażółć gęślą jaźń"))'
```

Nakładka waży ok. 0,5 MB. Ograniczenia z `freeze` chronią biblioteki domenowe: próba `numpy<2`
kończy się `requirements are unsatisfiable` zamiast cichego zepsucia pandas. Nigdy nie instaluj do
samego środowiska domenowego (katalog programów jest tylko do odczytu).

## Łączenie z innymi programami

- Testy i typy w projekcie: `uv add --dev pytest mypy`, potem `uv run pytest`, `uv run mypy src`.
- Zależności zadeklarowane a importowane: `deptry` z `PYTHONPATH=.venv/lib/python3.13/site-packages`.
- Podatności: `osv-scanner scan -L uv.lock` (01.10.2026: wskazał pygments 2.18.0 w locku z
  `--exclude-newer 2025-01-01`).
- Pakowanie: `uv build`, potem `pyinstaller`, `nuitka` albo `briefcase`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uv` · danaco-id-0905 · plik `references/polecenia-i-nakladki.md`
