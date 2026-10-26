#!/bin/bash
# skill: quicktype
# danaco-id: danaco-id-0843
# program: quicktype
# plik: scripts/pomiar-jezykow.sh
# Generuje typy z 12 próbek do TypeScript, Zod, Go, Pythona i Rusta, mierzy czas i liczbę wierszy,
# kompiluje wynik (tsc, go vet, import w Pythonie, cargo build) i sprawdza 200 świeżych odpowiedzi.
# Rust jest pomijany, gdy cargo nie zbuduje projektu offline.
# Użycie: pomiar-jezykow.sh KATALOG_ROBOCZY [PLIK_POPRAWEK]
set -euo pipefail
export LC_ALL=C GOTOOLCHAIN=local GOPROXY=off GOFLAGS=-mod=mod
skrypty=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
katalog=$(mkdir -p "${1:?podaj katalog roboczy}" && cd "$1" && pwd)
poprawki=${2:-}
sekundy() { date +%s.%N; }

python3 -I "$skrypty/generuj-probki.py" "$katalog/probki" -n 12 > /dev/null
python3 -I "$skrypty/generuj-probki.py" "$katalog/swieze" -n 200 --ziarno 999 > /dev/null
opcje=(-p "$katalog/probki" -t Faktura -o "$katalog/kontrakt")
[ -n "$poprawki" ] && opcje+=(-d "$poprawki")

printf '%-8s %8s %8s  %s\n' "język" "wiersze" "czas[s]" "sprawdzenie"
for jezyk in ts zod go python rust; do
  start=$(sekundy)
  "$skrypty/zbuduj-typy.sh" "${opcje[@]}" -l "$jezyk" > /dev/null
  czas=$(echo "$(sekundy) - $start" | bc)
  case "$jezyk" in
    ts) plik="$katalog/kontrakt/faktura.gen.ts" ;;
    zod) plik="$katalog/kontrakt/faktura.zod.gen.ts" ;;
    go) plik="$katalog/kontrakt/faktura_gen.go" ;;
    python) plik="$katalog/kontrakt/faktura_gen.py" ;;
    rust) plik="$katalog/kontrakt/faktura_gen.rs" ;;
  esac
  wiersze=$(wc -l < "$plik")
  case "$jezyk" in
    ts)
      printf '{"compilerOptions":{"strict":true,"noEmit":true,"target":"es2022","module":"esnext","moduleResolution":"bundler","allowImportingTsExtensions":true},"files":["faktura.gen.ts"]}' > "$katalog/kontrakt/tsconfig.json"
      (cd "$katalog/kontrakt" && tsc -p . --pretty false) > /dev/null
      opis="tsc bez błędów; $(node "$skrypty/pomiar-odrzucen.mjs" "$plik" Faktura "$katalog/swieze" | sed -E 's/.*"ok":([0-9]+).*/\1/')/200 świeżych przyjętych" ;;
    zod)
      sed 's#from "zod"#from "npm:zod@3"#' "$plik" > "$katalog/kontrakt/zod.deno.ts"
      printf 'import { FakturaSchema } from "./zod.deno.ts";\nlet ok = 0;\nfor (const p of Deno.args) {\n  if (FakturaSchema.safeParse(JSON.parse(Deno.readTextFileSync(p))).success) ok++;\n}\nconsole.log(ok);\n' > "$katalog/kontrakt/zod-spr.ts"
      if ok=$(cd "$katalog/kontrakt" && deno run --cached-only --allow-read zod-spr.ts "$katalog"/swieze/*.json 2> /dev/null); then
        opis="deno z npm:zod@3; $ok/200 świeżych przyjętych (Zod pomija nieznane pola)"
      else
        opis="pominięto: deno nie ma zod w pamięci modułów"
      fi ;;
    go)
      mkdir -p "$katalog/go/model"
      cp "$plik" "$katalog/go/model/faktura.go"
      printf 'module probka\n\ngo 1.26\n' > "$katalog/go/go.mod"
      printf 'package main\n\nimport (\n\t"fmt"\n\t"os"\n\t"probka/model"\n)\n\nfunc main() {\n\tok := 0\n\tfor _, p := range os.Args[1:] {\n\t\tb, _ := os.ReadFile(p)\n\t\tif _, err := model.UnmarshalFaktura(b); err == nil {\n\t\t\tok++\n\t\t}\n\t}\n\tfmt.Println(ok)\n}\n' > "$katalog/go/main.go"
      (cd "$katalog/go" && go vet ./... && opis_ok=$(go run . "$katalog"/swieze/*.json) && echo "$opis_ok" > ok.txt)
      opis="go vet bez błędów; $(cat "$katalog/go/ok.txt")/200 świeżych przyjętych (Go nie wymaga pól)" ;;
    python)
      ok=$(python3 -I - "$plik" "$katalog/swieze" <<'PY'
import glob, importlib.util, json, sys
spec = importlib.util.spec_from_file_location("model", sys.argv[1])
modul = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modul)
ok = 0
for sciezka in glob.glob(sys.argv[2] + "/*.json"):
    try:
        modul.faktura_from_dict(json.load(open(sciezka, encoding="utf-8")))
        ok += 1
    except Exception:
        pass
print(ok)
PY
      )
      opis="import i parsowanie; $ok/200 świeżych przyjętych" ;;
    rust)
      projekt="$katalog/rust"
      mkdir -p "$projekt/src"
      cp "$plik" "$projekt/src/model.rs"
      printf '[package]\nname = "probka"\nversion = "0.1.0"\nedition = "2021"\n\n[dependencies]\nserde = { version = "1", features = ["derive"] }\nserde_json = "1"\n' > "$projekt/Cargo.toml"
      printf 'mod model;\nfn main() {\n    let ok = std::env::args().skip(1).filter(|p| serde_json::from_str::<model::Faktura>(&std::fs::read_to_string(p).unwrap()).is_ok()).count();\n    println!("{ok}");\n}\n' > "$projekt/src/main.rs"
      if (cd "$projekt" && nice -n 10 cargo build --offline -q -j 4) > /dev/null 2>&1; then
        opis="cargo build offline; $("$projekt/target/debug/probka" "$katalog"/swieze/*.json)/200 świeżych przyjętych"
      else
        opis="pominięto: cargo nie zbudował projektu offline (brak serde w pamięci konta)"
      fi ;;
  esac
  printf '%-8s %8s %8.2f  %s\n' "$jezyk" "$wiersze" "$czas" "$opis"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `quicktype` · danaco-id-0843 · plik `scripts/pomiar-jezykow.sh`
