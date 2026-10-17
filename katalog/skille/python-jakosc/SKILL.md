---
name: python-jakosc
description: "Uruchamia Pythona 3.13.15 środowiska jakości kodu, w którym są razem vulture 2.16, SQLFluff 4.3.0, lizard 1.24.0, pydeps 3.0.8, import-linter 2.15, mutmut 3.8.0, diff-cover 10.6.0, Schemathesis 4.28.0, Atheris 3.1.0, pytest 9.1.1, Hypothesis i coverage. Używaj zawsze, gdy trzeba fuzzować funkcję Pythona (Atheris, libFuzzer), napisać skrypt łączący kilka narzędzi jakości przez ich API (wspólny raport złożoności i martwego kodu), uruchomić narzędzie tego środowiska jako moduł albo sprawdzić, czy środowisko jakości jest kompletne, także gdy użytkownik nie wymienia python-jakosc. Pojedyncze narzędzia wołaj ich własnymi poleceniami (vulture, sqlfluff, lizard, pydeps, lint-imports, mutmut, diff-cover, schemathesis)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0838
  program: python-jakosc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.13.15"
---

# python-jakosc

Interpreter środowiska `kod/python-jakosc/srodowisko`. Narzędzia jakości kodu mają w katalogu
programów własne polecenia i własne paczki; ten program służy do tego, czego one same nie dają:
fuzzingu funkcji Atherisem i skryptów, które łączą kilka narzędzi przez ich API.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/python-jakosc` → `kod/python-jakosc/srodowisko/bin/python` |
| interpreter | Python 3.13.15 (bazowy `kod/python/interpretery/cpython-3.13`) |
| pakiety | vulture 2.16, sqlfluff 4.3.0, lizard 1.24.0, pydeps 3.0.8, import-linter 2.15, mutmut 3.8.0, diff_cover 10.6.0, schemathesis 4.28.0, atheris 3.1.0, pytest 9.1.1, hypothesis 6.168.3, coverage 7.16.2 |
| brak | frameworków webowych (Flask, FastAPI, Django) i pip — środowisko tylko do odczytu |

## Kiedy python-jakosc, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| fuzzing funkcji Pythona | `python-jakosc cel.py -runs=N` |
| skrypt łączący narzędzia jakości przez API | `python-jakosc skrypt.py` |
| martwy kod, SQL, złożoność, graf, kontrakty importów | `vulture`, `sqlfluff`, `lizard`, `pydeps`, `lint-imports` |
| testy mutacyjne, pokrycie zmian, testy API z OpenAPI | `mutmut`, `diff-cover`, `schemathesis` |
| zwykły skrypt pomocniczy | `python3` |
| aplikacja projektu z jej zależnościami | środowisko projektu (`uv run`) |

## Zasady pracy

1. Kod projektu dołączaj przez `PYTHONPATH`, nie instaluj go do środowiska (należy do root).
2. Atheris mierzy pokrycie tylko kodu instrumentowanego: funkcję celu oznacz
   `@atheris.instrument_func`, importowane moduły obejmij `with atheris.instrument_imports():`.
   Bez tego fuzzer krąży na ślepo i nie znajduje nawet prostych warunków.
3. Fuzzing zawsze z limitem (`-runs=`, `-max_total_time=`), `nice -n 10` i `timeout`; pliki
   `crash-*` lądują w katalogu bieżącym albo w `-artifact_prefix=katalog/`.
4. Raport łączący narzędzia generuj skryptem paczki zamiast przepisywać wyniki ręcznie.

## Przepisy

### Kompletność środowiska

```bash przepis
python-jakosc --version
python-jakosc -c 'import vulture, sqlfluff, lizard, pydeps, importlinter, mutmut, diff_cover, schemathesis, atheris, pytest, hypothesis; print("komplet")'
# oczekiwane: Python 3.13.15
# oczekiwane: komplet
```

### Fuzzing funkcji Atherisem

```bash przepis
printf 'import sys\nimport atheris\n\n\n@atheris.instrument_func\ndef cel(dane):\n    if len(dane) > 2 and dane[0] == 66 and dane[1] == 85 and dane[2] == 71:\n        raise RuntimeError("znaleziony błąd")\n\n\natheris.Setup(sys.argv, cel)\natheris.Fuzz()\n' > cel.py
timeout 120 nice -n 10 python-jakosc cel.py -runs=200000 -seed=1 > wynik.txt 2>&1 || echo "kod=$?"
grep -m1 -o 'RuntimeError: znaleziony błąd' wynik.txt
ls crash-* | head -1 | cut -c1-6
# oczekiwane: kod=77
# oczekiwane: RuntimeError: znaleziony błąd
# oczekiwane: crash-
```

Kod 77 i plik `crash-…` z danymi, które wywołały wyjątek. Odtworzenie: `python-jakosc cel.py crash-…`.
Dane strukturalne buduj z `atheris.FuzzedDataProvider` (`ConsumeUnicodeNoSurrogates`,
`ConsumeIntInRange`) zamiast parsować surowe bajty.

### Wspólny raport złożoności i martwego kodu

```bash przepis
# opcja-spoza-pomocy: --ccn — opcja skryptu paczki scripts/raport-jakosci.py
# opcja-spoza-pomocy: --pewnosc — opcja skryptu paczki scripts/raport-jakosci.py
printf 'import os\n\n\ndef ocen(x):\n    if x > 1:\n        return 1\n    elif x > 2:\n        return 2\n    return 0\n' > m.py
python-jakosc "$SKILL_DIR/scripts/raport-jakosci.py" --ccn 2 --pewnosc 80 m.py > raport.json || echo "kod=$?"
jq -c '[.zlozone[0].funkcja, .zlozone[0].ccn, .martwy_kod[0].nazwa]' raport.json
# oczekiwane: kod=1
# oczekiwane: ["ocen",3,"os"]
```

Skrypt używa `lizard.analyze_file` i `vulture.Vulture().scavenge`; ten sam wzorzec służy do
własnych zestawień (np. złożoność tylko zmienionych plików z `git diff --name-only`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| fuzzer nie znajduje prostego warunku | funkcja nieinstrumentowana | `@atheris.instrument_func`, `atheris.instrument_imports()` |
| `ModuleNotFoundError` modułu projektu | projekt poza ścieżką | `PYTHONPATH=src python-jakosc …` |
| `ModuleNotFoundError: flask` | środowisko analizy, nie aplikacji | serwer testowy z `http.server` albo środowisko projektu |
| `No module named pip` | środowisko tylko do odczytu | potrzebny pakiet w osobnym venv (`uv`) |
| pliki `crash-*` w repozytorium | artefakty w cwd | `-artifact_prefix="$TMPDIR/fuzz/"` |

## Pliki paczki

- `scripts/raport-jakosci.py [--ccn N] [--pewnosc N] ŚCIEŻKA…` — uruchom, gdy potrzebny jest jeden
  raport JSON z funkcjami powyżej progu złożoności i martwym kodem; kod 1 przy ustaleniach.
- `references/kontrola-jakosci.md` — czytaj, gdy układasz kolejność narzędzi jakości Pythona w CI
  albo dobierasz progi dla istniejącego projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-jakosc` · danaco-id-0838 · plik `SKILL.md`
