#!/usr/bin/env bash
# skill: ast-grep | danaco-id: danaco-id-0631 | program: ast-grep | plik: scripts/przygotuj-probki.sh
# Zakłada w podanym katalogu cztery małe projekty próbne (Go, TypeScript, Python, Rust), które
# kompilują się i mają testy, a jednocześnie zawierają wzorce z biblioteki reguł. Przepisy paczki
# i własne próby reguł działają na nich zamiast na cudzym kodzie.
# Użycie: przygotuj-probki.sh KATALOG
set -euo pipefail
cel=${1:?podaj katalog docelowy}
mkdir -p "$cel/go/pakiet" "$cel/go-stary" "$cel/ts/src" "$cel/py" "$cel/rs/src"

cat > "$cel/go/go.mod" <<'KOD'
module przyklad.pl/magazyn

go 1.21
KOD
cat > "$cel/go/pakiet/magazyn.go" <<'KOD'
package pakiet

import (
	"errors"
	"fmt"
	"io/ioutil"
	"os"
	"path/filepath"
	"strings"
)

// Zapisz zapisuje listę pozycji do pliku w katalogu tymczasowym i zwraca jego ścieżkę.
func Zapisz(pozycje []string) (string, error) {
	katalog, err := ioutil.TempDir("", "magazyn")
	if err != nil {
		return "", fmt.Errorf("katalog tymczasowy: %v", err)
	}
	sciezka := filepath.Join(katalog, "pozycje.txt")
	if err := ioutil.WriteFile(sciezka, []byte(strings.Join(pozycje, "\n")), 0o644); err != nil {
		return "", fmt.Errorf("zapis %s: %v", sciezka, err)
	}
	return sciezka, nil
}

// Wczytaj czyta pozycje z pliku.
func Wczytaj(sciezka string) ([]string, error) {
	dane, err := ioutil.ReadFile(sciezka)
	if err != nil {
		return nil, fmt.Errorf("odczyt: %v", err)
	}
	if len(dane) == 0 {
		return nil, errors.New(fmt.Sprintf("pusty plik %s", sciezka))
	}
	return strings.Split(string(dane), "\n"), nil
}

// Opis opisuje pozycje jako mapę pól.
func Opis(nazwa string, ilosc int) map[string]interface{} {
	return map[string]interface{}{"nazwa": nazwa, "ilosc": ilosc}
}

// Sprzatnij usuwa katalog z pliku zapisanego przez Zapisz.
func Sprzatnij(sciezka string) error {
	return os.RemoveAll(filepath.Dir(sciezka))
}
KOD
cat > "$cel/go/pakiet/magazyn_test.go" <<'KOD'
package pakiet

import (
	"errors"
	"os"
	"testing"
)

func TestZapiszWczytaj(t *testing.T) {
	sciezka, err := Zapisz([]string{"a", "b"})
	if err != nil {
		t.Fatal(err)
	}
	defer Sprzatnij(sciezka)
	pozycje, err := Wczytaj(sciezka)
	if err != nil || len(pozycje) != 2 {
		t.Fatalf("pozycje=%v err=%v", pozycje, err)
	}
}

func TestBladOpakowany(t *testing.T) {
	_, err := Wczytaj("/nie/ma/takiego/pliku")
	if !errors.Is(err, os.ErrNotExist) {
		t.Fatalf("błąd nie zawiera przyczyny: %v", err)
	}
}
KOD
cat > "$cel/go-stary/go.mod" <<'KOD'
module przyklad.pl/stary

go 1.12
KOD
cat > "$cel/go-stary/dane.go" <<'KOD'
package stary

// Pola zwraca dowolne wartości po nazwie.
func Pola() map[string]interface{} {
	return map[string]interface{}{"a": 1}
}
KOD

cat > "$cel/ts/tsconfig.json" <<'KOD'
{
  "compilerOptions": {
    "strict": true,
    "noEmit": true,
    "target": "es2022",
    "module": "esnext",
    "moduleResolution": "bundler",
    "types": []
  },
  "include": ["src"]
}
KOD
cat > "$cel/ts/src/serwer.ts" <<'KOD'
export type Kontekst = { zamknij: (akcja: () => void) => void };
export type OpcjeSerwera = { t: Kontekst; port?: number; parserCiala?: false };
export type Serwer = { port: number; zamknij: () => void };

export function utworzSerwer(opcje: OpcjeSerwera): Serwer {
  const serwer = { port: opcje.port ?? 8080, zamknij: () => undefined };
  opcje.t.zamknij(serwer.zamknij);
  return serwer;
}
KOD
cat > "$cel/ts/src/testy.ts" <<'KOD'
import { utworzSerwer, type Kontekst } from "./serwer";

export function testPierwszy(t: Kontekst) {
  const serwer = utworzSerwer(t);
  return serwer.port;
}

export function testZPortem(t: Kontekst) {
  const serwer = utworzSerwer(t, { port: 9000 });
  return serwer.port;
}

export function testBezCiala(t: Kontekst) {
  const serwer = utworzSerwer(t, { parserCiala: false });
  return serwer.port;
}

export function testDrugiKontekst(kontekst: Kontekst) {
  return utworzSerwer(kontekst, { port: 1 }).port;
}
KOD

cat > "$cel/py/rabaty.py" <<'KOD'
from typing import Dict, List, Optional


def suma(ceny: List[float], rabat: Optional[float] = None) -> float:
    razem = sum(ceny)
    return razem if rabat is None else razem * (1 - rabat)


def indeks(pozycje: List[str]) -> Dict[str, int]:
    return {nazwa: numer for numer, nazwa in enumerate(pozycje)}


def pierwszy(pozycje: List[str], domyslny: Optional[str] = None) -> Optional[str]:
    if domyslny == None:
        return pozycje[0] if pozycje else None
    return domyslny


def zagniezdzone(mapa: Dict[str, List[Optional[float]]]) -> Optional[Dict[str, float]]:
    wynik = {k: sum(x for x in w if x is not None) for k, w in mapa.items()}
    return wynik or None
KOD
cat > "$cel/py/test_rabaty.py" <<'KOD'
import unittest

from rabaty import indeks, pierwszy, suma


class TestRabaty(unittest.TestCase):
    def test_suma(self):
        self.assertEquals(suma([10.0, 20.0]), 30.0)
        self.assertEquals(suma([10.0, 20.0], 0.5), 15.0)

    def test_indeks(self):
        self.assertEquals(indeks(["a", "b"]), {"a": 0, "b": 1})

    def test_pierwszy(self):
        self.assertEquals(pierwszy(["x"]), "x")


if __name__ == "__main__":
    unittest.main()
KOD

cat > "$cel/rs/Cargo.toml" <<'KOD'
[package]
name = "raport"
version = "0.1.0"
edition = "2021"

[dependencies]
KOD
cat > "$cel/rs/src/main.rs" <<'KOD'
fn pozycja(nazwa: &str, ilosc: u32) -> String {
    format!("{nazwa}: {ilosc} szt.")
}

fn main() {
    let ilosc: Option<u32> = Some(3);
    println!("{}", format!("{}", pozycja("śruba", ilosc.unwrap())));
}
KOD

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ast-grep` · danaco-id-0631 · plik `scripts/przygotuj-probki.sh`
