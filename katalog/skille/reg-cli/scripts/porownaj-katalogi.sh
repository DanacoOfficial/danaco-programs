#!/usr/bin/env bash
# skill: reg-cli
# danaco-id: danaco-id-1052
# program: reg-cli
# plik: scripts/porownaj-katalogi.sh
# Porównanie dwóch katalogów obrazów (wzorzec vs aktualne) – niezależnie od źródła (Playwright, Backstop,
# render PDF, eksport z Figmy). reg-cli: raport HTML/JSON/JUnit i klasyfikacja (zmienione / nowe / usunięte);
# odiff: dla każdego zmienionego pliku liczba i odsetek pikseli, prostokąt zmiany (bbox) i – osobno –
# czy różnica znika po pominięciu wygładzania krawędzi (różnica „subpikselowa” vs realna).
# Użycie: porownaj-katalogi.sh WZORZEC AKTUALNE [--wyniki wyniki/porownanie] [--prog-procent 0] [--prog-piksela 0.1] [--scisle]
#   --scisle: także pliki „bez zmian” wg reg-cli sprawdza odiff BEZ pomijania wygładzania (drobne zmiany kształtu).
# Kody: 0 brak zmian ponad próg, 1 są zmiany/nowe/usunięte, 3 błąd.
set -uo pipefail
WZ="${1:?katalog wzorców}"; AKT="${2:?katalog aktualnych}"; shift 2
WYN="wyniki/porownanie"; PROG=0; PIKSEL=0.1; SCISLE=0
while [ $# -gt 0 ]; do case "$1" in
  --wyniki) WYN="$2"; shift 2;; --scisle) SCISLE=1; shift;; --prog-procent) PROG="$2"; shift 2;; --prog-piksela) PIKSEL="$2"; shift 2;;
  *) echo "nieznana opcja $1"; exit 3;; esac; done
mkdir -p "$WYN/roznice"
# reg-cli: AKTUALNE OCZEKIWANE DIFF (kolejność ma znaczenie przy -U – tu nie używamy -U)
reg-cli "$AKT" "$WZ" "$WYN/roznice" -R "$WYN/raport.html" -J "$WYN/reg.json" --junit "$WYN/junit.xml" \
  -M "$PIKSEL" -T "$(python3 -c "print($PROG/100)")" -I > "$WYN/reg.log" 2>&1 || { echo "BŁĄD reg-cli:"; tail -5 "$WYN/reg.log"; exit 3; }
python3 - "$WZ" "$AKT" "$WYN" "$PROG" "$PIKSEL" "$SCISLE" <<'PY'
import json, os, re, subprocess, sys
wz, akt, wyn, prog, piksel, scisle = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5], sys.argv[6] == "1"
r = json.load(open(f"{wyn}/reg.json"))
zm, nowe, usun, ok = r.get("failedItems", []), r.get("newItems", []), r.get("deletedItems", []), r.get("passedItems", [])
print(f"PORÓWNANIE: bez zmian={len(ok)} zmienione={len(zm)} nowe={len(nowe)} usunięte={len(usun)} (próg {prog}% pikseli, czułość piksela {piksel})")
for plik in zm:
    a, b = os.path.join(wz, plik), os.path.join(akt, plik)
    def odiff(*opcje):
        p = subprocess.run(["odiff", a, b, os.path.join(wyn, "roznice", "odiff-" + os.path.basename(plik)), "-t", piksel,
                            "--parsable-stdout", "--output-diff-lines", *opcje], capture_output=True, text=True)
        return p.returncode, p.stdout.strip()
    kod, out = odiff()
    kod_aa, _ = odiff("--antialiasing")
    m = re.match(r"(\d+);([\d.]+)(?:;(.*))?", out)
    if kod == 21:
        print(f"  [zmiana] {plik}: INNE WYMIARY – układ strony się zmienił"); continue
    if not m:
        print(f"  [zmiana] {plik}: {out[:120]}"); continue
    n, proc, linie = int(m.group(1)), float(m.group(2)), [int(x) for x in (m.group(3) or "").split(",") if x]
    zakres = f"wiersze {min(linie)}–{max(linie)}" if linie else ""
    rodzaj = "tylko wygładzanie krawędzi (zmiana kształtu ≤ 1 px lub renderowanie)" if kod_aa == 0 else "realna zmiana treści/układu"
    print(f"  [zmiana] {plik}: {n} px ({proc:.3f} %), {zakres}; {rodzaj}")
if scisle:
    for plik in ok:
        p = subprocess.run(["odiff", os.path.join(wz, plik), os.path.join(akt, plik), "-t", "0", "--parsable-stdout"], capture_output=True, text=True)
        if p.returncode == 22:
            n = p.stdout.split(";")[0]
            print(f"  [subtelna] {plik}: {n} px różnych tylko w wygładzaniu krawędzi – reg-cli/pixelmatch je pomija; sprawdź podgląd (zmiana promienia, grubości, 1-px przesunięcie)")
for plik in nowe: print(f"  [nowy] {plik} – brak wzorca (zatwierdź świadomie)")
for plik in usun: print(f"  [usunięty] {plik} – wzorzec bez odpowiednika")
print(f"  raport: {wyn}/raport.html (podgląd obok siebie), {wyn}/reg.json, {wyn}/junit.xml, obrazy różnic: {wyn}/roznice/")
sys.exit(1 if zm or nowe or usun else 0)
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `reg-cli` · danaco-id-1052 · plik `scripts/porownaj-katalogi.sh`
