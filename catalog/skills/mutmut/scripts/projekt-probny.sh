#!/usr/bin/env bash
# skill: mutmut
# danaco-id: danaco-id-1039
# program: mutmut
# plik: scripts/projekt-probny.sh
# Zakłada w KATALOG projekt Pythona (src/kalk, tests/) z funkcją rabat() i konfiguracją mutmut
# w pyproject.toml. Domyślnie testy są słabe; --mocne-testy dodaje dokładne wartości i granice;
# --pytest-ini przenosi konfigurację pytest do pytest.ini (odtwarza pułapkę „not checked”).
# Użycie: projekt-probny.sh KATALOG [--mocne-testy] [--pytest-ini]
set -euo pipefail
katalog=${1:?Użycie: projekt-probny.sh KATALOG [--mocne-testy] [--pytest-ini]}
shift
mocne=0; ini=0
for opcja in "$@"; do
  case "$opcja" in
    --mocne-testy) mocne=1 ;;
    --pytest-ini) ini=1 ;;
    *) echo "nieznana opcja: $opcja" >&2; exit 2 ;;
  esac
done
mkdir -p "$katalog/src/kalk" "$katalog/tests"
cd "$katalog"
cat > src/kalk/__init__.py <<'PY'
def rabat(kwota_gr, staly=False):
    """Rabat w groszach: 5% od 100 000 gr, stały klient +2 pp."""
    proc = 5 if kwota_gr >= 100_000 else 0
    if staly:
        proc += 2
    return kwota_gr * proc // 100
PY
cat > tests/test_kalk.py <<'PY'
from kalk import rabat


def test_duza_kwota():
    assert rabat(200_000) > 0


def test_mala_kwota():
    assert rabat(1_000) == 0
PY
if [ "$mocne" = 1 ]; then
  cat >> tests/test_kalk.py <<'PY'


def test_dokladna_wartosc():
    assert rabat(200_000) == 10_000


def test_granica_progu():
    assert rabat(100_000) == 5_000
    assert rabat(99_999) == 0


def test_staly_klient():
    assert rabat(1_999, staly=True) == 39
    assert rabat(200_000, staly=True) == 14_000
PY
fi
if [ "$ini" = 1 ]; then
  printf '[tool.mutmut]\nsource_paths = ["src/"]\n' > pyproject.toml
  printf '[pytest]\npythonpath = src\n' > pytest.ini
else
  printf '[tool.mutmut]\nsource_paths = ["src/"]\n\n[tool.pytest.ini_options]\npythonpath = ["src"]\n' > pyproject.toml
fi
echo "$katalog"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mutmut` · danaco-id-1039 · plik `scripts/projekt-probny.sh`
