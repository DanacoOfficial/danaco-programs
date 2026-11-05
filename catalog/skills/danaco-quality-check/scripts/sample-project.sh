#!/bin/bash
# skill: danaco-quality-check
# danaco-id: danaco-id-0643
# program: danaco-quality-check
# plik: scripts/sample-project.sh
# Tworzy repozytorium próbne z jedną zatwierdzoną funkcją i niezatwierdzoną zmianą wraz z testami,
# żeby pokazać tryby kontroli bez ryzyka dla prawdziwego projektu.
# Użycie: sample-project.sh KATALOG [WARIANT] [JĘZYK]
#   JĘZYK:   python (domyślnie) | go | rust | ts
#   WARIANT: weak (testy bez mocy), good (tabela przypadków granicznych),
#            bug (tylko go: zatwierdzony błąd i niezatwierdzony test regresji, który go ujawnia)
set -euo pipefail
katalog=${1:?podaj katalog}
wariant=${2:-weak}
jezyk=${3:-python}

case "$wariant" in weak | good | bug) ;; *) echo "nieznany wariant: $wariant" >&2; exit 2 ;; esac
if [ "$wariant" = bug ] && [ "$jezyk" != go ]; then
  echo "wariant bug jest tylko dla go" >&2
  exit 2
fi

mkdir -p "$katalog"
cd "$katalog"
git init -q
git config user.email kontrola@przyklad.invalid
git config user.name kontrola

commit_all() { git add -A && git commit -qm "$1"; }

create_python_project() {
  mkdir -p sklep tests
  printf '[project]\nname = "sklep"\nversion = "0.1.0"\n\n[tool.pytest.ini_options]\ntestpaths = ["tests"]\n' > pyproject.toml
  : > sklep/__init__.py
  printf 'def cena_brutto(netto, stawka):\n    return round(netto * (1 + stawka), 2)\n' > sklep/rabaty.py
  printf 'from sklep import rabaty\n\n\ndef test_cena_brutto():\n    assert rabaty.cena_brutto(100, 0.23) == 123.0\n' > tests/test_rabaty.py
  commit_all "Moduł cen"
  cat >> sklep/rabaty.py <<'KOD'


def rabat_progowy(kwota):
    if kwota >= 100:
        return round(kwota * 0.9, 2)
    return kwota
KOD
  if [ "$wariant" = good ]; then
    cat > tests/test_rabat_progowy.py <<'KOD'
import pytest

from sklep import rabaty


@pytest.mark.parametrize(
    ("kwota", "oczekiwana"),
    [(0, 0), (99.99, 99.99), (100, 90.0), (123.45, 111.11)],
)
def test_rabat_progowy(kwota, oczekiwana):
    assert rabaty.rabat_progowy(kwota) == oczekiwana
KOD
  else
    cat > tests/test_rabat_progowy.py <<'KOD'
from sklep import rabaty


def test_rabat_progowy_dziala():
    rabaty.rabat_progowy(150)


def test_rabat_duzy():
    assert rabaty.rabat_progowy(200) == 180.0
KOD
  fi
}

create_go_project() {
  mkdir -p faktury
  printf 'module przyklad/faktury\n\ngo 1.22\n' > go.mod
  cat > faktury/vat.go <<'KOD'
package faktury

import "math"

func Brutto(netto, stawka float64) float64 {
	return math.Round(netto*(1+stawka)*100) / 100
}
KOD
  cat > faktury/vat_test.go <<'KOD'
package faktury

import "testing"

func TestBrutto(t *testing.T) {
	if got := Brutto(100, 0.23); got != 123 {
		t.Fatalf("Brutto(100, 0.23) = %v, oczekiwano 123", got)
	}
}
KOD
  if [ "$wariant" = bug ]; then
    cat > faktury/termin.go <<'KOD'
package faktury

import "time"

// DniOpoznienia zwraca liczbę pełnych dni po terminie płatności.
func DniOpoznienia(termin, dzis time.Time) int {
	if dzis.Before(termin) {
		return 0
	}
	return int(dzis.Sub(termin).Hours()/24) + 1
}
KOD
    cat > faktury/termin_test.go <<'KOD'
package faktury

import (
	"testing"
	"time"
)

func TestDniOpoznieniaPoTerminie(t *testing.T) {
	termin := time.Date(2026, 10, 1, 0, 0, 0, 0, time.UTC)
	dzis := time.Date(2026, 10, 11, 0, 0, 0, 0, time.UTC)
	if got := DniOpoznienia(termin, dzis); got != 11 {
		t.Fatalf("got %d", got)
	}
}
KOD
    commit_all "Moduł cen i opóźnienia"
    cat > faktury/termin_regresja_test.go <<'KOD'
package faktury

import (
	"testing"
	"time"
)

func TestDniOpoznieniaWDniuTerminu(t *testing.T) {
	termin := time.Date(2026, 10, 1, 0, 0, 0, 0, time.UTC)
	if got := DniOpoznienia(termin, termin); got != 0 {
		t.Fatalf("w dniu terminu opóźnienie to %d dni, oczekiwano 0", got)
	}
}

func TestDniOpoznieniaDzienPoTerminie(t *testing.T) {
	termin := time.Date(2026, 10, 1, 0, 0, 0, 0, time.UTC)
	dzis := termin.AddDate(0, 0, 1)
	if got := DniOpoznienia(termin, dzis); got != 1 {
		t.Fatalf("dzień po terminie to %d dni, oczekiwano 1", got)
	}
}
KOD
    return
  fi
  commit_all "Moduł cen"
  cat >> faktury/vat.go <<'KOD'

func Odsetki(kwota float64, dni int) float64 {
	if dni <= 0 {
		return 0
	}
	stawka := 0.08
	if dni > 30 {
		stawka = 0.12
	}
	return math.Round(kwota*stawka*float64(dni)/365*100) / 100
}
KOD
  if [ "$wariant" = good ]; then
    cat > faktury/odsetki_test.go <<'KOD'
package faktury

import "testing"

func TestOdsetki(t *testing.T) {
	przypadki := []struct {
		nazwa      string
		kwota      float64
		dni        int
		oczekiwane float64
	}{
		{"zero dni", 1000, 0, 0},
		{"ujemne dni", 1000, -3, 0},
		{"jeden dzien", 36500, 1, 8},
		{"stawka podstawowa", 1000, 10, 2.19},
		{"granica 30 dni", 1000, 30, 6.58},
		{"stawka podwyzszona", 1000, 31, 10.19},
		{"pelny rok", 36500, 365, 4380},
	}
	for _, p := range przypadki {
		t.Run(p.nazwa, func(t *testing.T) {
			if got := Odsetki(p.kwota, p.dni); got != p.oczekiwane {
				t.Fatalf("Odsetki(%v, %d) = %v, oczekiwano %v", p.kwota, p.dni, got, p.oczekiwane)
			}
		})
	}
}
KOD
  else
    cat > faktury/odsetki_test.go <<'KOD'
package faktury

import "testing"

func TestOdsetki(t *testing.T) {
	if Odsetki(1000, 10) <= 0 {
		t.Fatal("odsetki powinny być dodatnie")
	}
}
KOD
  fi
}

create_rust_project() {
  mkdir -p src
  printf '[package]\nname = "faktury"\nversion = "0.1.0"\nedition = "2021"\n' > Cargo.toml
  printf 'target/\n' > .gitignore
  cat > src/lib.rs <<'KOD'
pub fn brutto(netto: f64, stawka: f64) -> f64 {
    (netto * (1.0 + stawka) * 100.0).round() / 100.0
}

#[cfg(test)]
mod testy_brutto {
    use super::*;

    #[test]
    fn brutto_podstawowe() {
        assert_eq!(brutto(100.0, 0.23), 123.0);
    }
}
KOD
  commit_all "Moduł cen"
  cat > src/lib.rs <<'KOD'
pub fn brutto(netto: f64, stawka: f64) -> f64 {
    (netto * (1.0 + stawka) * 100.0).round() / 100.0
}

pub fn odsetki(kwota: f64, dni: i32) -> f64 {
    if dni <= 0 {
        return 0.0;
    }
    let stawka = if dni > 30 { 0.12 } else { 0.08 };
    (kwota * stawka * dni as f64 / 365.0 * 100.0).round() / 100.0
}

#[cfg(test)]
mod testy_brutto {
    use super::*;

    #[test]
    fn brutto_podstawowe() {
        assert_eq!(brutto(100.0, 0.23), 123.0);
    }

    #[test]
    fn odsetki_poprawne() {
KOD
  if [ "$wariant" = good ]; then
    cat >> src/lib.rs <<'KOD'
        let przypadki = [
            (1000.0, 0, 0.0),
            (1000.0, -3, 0.0),
            (36500.0, 1, 8.0),
            (1000.0, 10, 2.19),
            (1000.0, 30, 6.58),
            (1000.0, 31, 10.19),
            (36500.0, 365, 4380.0),
        ];
        for (kwota, dni, oczekiwane) in przypadki {
            assert_eq!(odsetki(kwota, dni), oczekiwane, "kwota {kwota}, dni {dni}");
        }
    }
}
KOD
  else
    cat >> src/lib.rs <<'KOD'
        assert!(odsetki(1000.0, 10) > 0.0);
    }
}
KOD
  fi
}

create_ts_project() {
  mkdir -p src test node_modules
  printf '{"name":"faktury","version":"1.0.0","type":"module","devDependencies":{"vitest":"*"}}\n' > package.json
  printf '{"compilerOptions":{"target":"ES2022","module":"ESNext","moduleResolution":"Bundler","strict":true,"noEmit":true,"skipLibCheck":true},"include":["src","test"]}\n' > tsconfig.json
  printf 'node_modules/\n' > .gitignore
  ln -s /danaco-nexus/danaco-programs/code/node/lib/node_modules/vitest node_modules/vitest
  cat > src/vat.ts <<'KOD'
export function brutto(netto: number, stawka: number): number {
  return Math.round(netto * (1 + stawka) * 100) / 100;
}
KOD
  cat > test/vat.test.ts <<'KOD'
import { expect, test } from "vitest";
import { brutto } from "../src/vat";

test("brutto z podstawową stawką", () => {
  expect(brutto(100, 0.23)).toBe(123);
});
KOD
  commit_all "Moduł cen"
  cat >> src/vat.ts <<'KOD'

export function odsetki(kwota: number, dni: number): number {
  if (dni <= 0) return 0;
  const stawka = dni > 30 ? 0.12 : 0.08;
  return Math.round(((kwota * stawka * dni) / 365) * 100) / 100;
}
KOD
  if [ "$wariant" = good ]; then
    cat > test/odsetki.test.ts <<'KOD'
import { expect, test } from "vitest";
import { odsetki } from "../src/vat";

test.each([
  [1000, 0, 0],
  [1000, -3, 0],
  [36500, 1, 8],
  [1000, 10, 2.19],
  [1000, 30, 6.58],
  [1000, 31, 10.19],
  [36500, 365, 4380],
])("odsetki(%d, %d) = %d", (kwota, dni, oczekiwane) => {
  expect(odsetki(kwota, dni)).toBe(oczekiwane);
});
KOD
  else
    cat > test/odsetki.test.ts <<'KOD'
import { expect, test } from "vitest";
import { odsetki } from "../src/vat";

test("odsetki są dodatnie", () => {
  expect(odsetki(1000, 10)).toBeGreaterThan(0);
});
KOD
  fi
}

case "$jezyk" in
  python) create_python_project ;;
  go) create_go_project ;;
  rust) create_rust_project ;;
  ts) create_ts_project ;;
  *) echo "nieznany język: $jezyk" >&2; exit 2 ;;
esac
echo "projekt próbny ($jezyk, $wariant): $katalog"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-quality-check` · danaco-id-0643 · plik `scripts/sample-project.sh`
