---
name: python-kod
description: "Interpreter Pythona 3.13.15 środowiska diagnostycznego python-kod z debugpy 1.8.22 (debuger DAP: punkty przerwania, zmienne, wyrażenia w zatrzymanym programie, także bez edytora przez dołączony klient) i Hypothesis 6.168.3 (testy własności z minimalizacją kontrprzykładu), wywoływany jako python-kod. Używaj zawsze, gdy trzeba zatrzymać skrypt Pythona w konkretnym wierszu i obejrzeć zmienne, podłączyć edytor przez debugpy --listen, albo napisać test, który sam wygeneruje setki przypadków i znajdzie najprostszy łamiący regułę — gdy pada „debuguj ten skrypt”, „co jest w zmiennej w tym miejscu”, „test własności”, „property-based”, „znajdź przypadek brzegowy”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0839
  program: python-kod
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.13.15"
---

# python-kod

Osobne środowisko Pythona do diagnozy kodu: debuger `debugpy` i biblioteka testów własności
`Hypothesis`. W tym samym katalogu `bin/` leży `py-spy` (polecenie `py-spy` ma własną paczkę).
Nie ma tu `pytest`, `requests`, `numpy` — środowisko jest celowo małe.

## 1. Kiedy python-kod, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zatrzymać program w wierszu, obejrzeć zmienne i stos | `python-kod -m debugpy` + klient DAP (przepis 2) |
| podłączyć edytor użytkownika (VS Code, nvim-dap) do skryptu na serwerze | `python-kod -m debugpy --listen 127.0.0.1:PORT` przez tunel SSH |
| szybki podgląd w terminalu interaktywnym | `python3 -m pdb skrypt.py` (moduł standardowy) |
| test własności uruchamiany bez frameworka | `python-kod` + Hypothesis (przepisy 3–4) |
| testy własności w pytest, z pokryciem | `python3` (środowisko narzedzia: pytest 9.1.1 i Hypothesis 6.168.3) albo `uv run --with pytest --with hypothesis` w projekcie |
| gdzie program traci czas | `py-spy`, `pyinstrument` |
| zwykłe skrypty z YAML, SQLite, CLI | `python3` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/python-kod` → nakładka `exec …/kod/python-kod/srodowisko/bin/python` |
| interpreter | CPython 3.13.15 (bazowy: `kod/python/uv/wersje/cpython-3.13…`) |
| pakiety | `debugpy` 1.8.22, `hypothesis` 6.168.3, `py-spy` 0.4.2, `sortedcontainers` 2.4.0 — i nic więcej |
| baza przykładów Hypothesis | `HYPOTHESIS_STORAGE_DIRECTORY=/danaco-nexus/danaco-cache/konta/<konto>/xdg/hypothesis` z `/etc/profile.d/51-danaco-cache.sh` |
| pamięć `__pycache__` | `PYTHONPYCACHEPREFIX` w pamięci konta; `PYTHONDONTWRITEBYTECODE=1` |

Środowisko należy do root i jest tylko do odczytu: nie ma `pip`, niczego do niego nie instaluj.
Brakujący pakiet dokładaj w osobnym venv przez `uv` albo uruchamiaj kod projektu jego interpreterem
z `debugpy` dodanym przez `uv run --with debugpy`.

## 3. Zasady pracy

1. debugpy zawsze nasłuchuje na `127.0.0.1` i porcie powyżej 20000; port z innego zakresu albo adres
   `0.0.0.0` wystawia wykonanie dowolnego kodu w procesie.
2. Uruchamiaj z `-Xfrozen_modules=off`. Bez tej flagi debugpy ostrzega, że może pominąć punkty
   przerwania w modułach zamrożonych (biblioteka standardowa).
3. `--wait-for-client` wstrzymuje program do podłączenia klienta — w zadaniach wsadowych pomiń ją,
   inaczej program wisi do końca limitu czasu. Po sesji zawsze zakończ proces celu.
4. Hypothesis: opisz regułę, która zachodzi dla każdego wejścia (suma rat równa kwocie, zapis i odczyt
   dają to samo, wynik nie zależy od kolejności), a zakresy strategii ustaw jak w danych produkcyjnych
   (grosze jako `int`, nie `float`).
5. Znaleziony kontrprzykład utrwal dekoratorem `@example(...)` albo osobnym testem — losowanie może go
   nie powtórzyć na innej maszynie.

## 4. Przepisy

### Przepis 1: co jest w środowisku

```bash przepis
python-kod -c "import sys, importlib.metadata as m; print(sys.version.split()[0]); print(sorted(d.metadata['Name'] for d in m.distributions()))"
python-kod -c "import pytest" 2>&1 | tail -1 || true
# oczekiwane: 3.13.15
# oczekiwane: ['debugpy', 'hypothesis', 'py-spy', 'sortedcontainers']
# oczekiwane: No module named 'pytest'
```

### Przepis 2: punkt przerwania i zmienne bez edytora

```bash przepis
cat > faktura.py <<'EOF'
def brutto(netto, stawka):
    vat = round(netto * stawka, 2)
    return netto + vat
pozycje = [(100.0, 0.23), (19.99, 0.08)]
print("suma", sum(brutto(n, s) for n, s in pozycje))
EOF
PORT=$((20000 + RANDOM % 20000))
# opcja-spoza-pomocy: --listen — python-kod -m debugpy --help
# opcja-spoza-pomocy: --wait-for-client — python-kod -m debugpy --help
python-kod -Xfrozen_modules=off -m debugpy --listen 127.0.0.1:$PORT --wait-for-client faktura.py > cel.log 2>&1 &
timeout 60 python3 "$SKILL_DIR/scripts/dap-punkt-przerwania.py" 127.0.0.1:$PORT faktura.py 3 --wyrazenie 'netto * stawka'
wait; cat cel.log
# oczekiwane: vat = 23.0
# oczekiwane: suma 144.59
```

Skrypt mówi protokołem DAP tak jak edytor: `initialize`, `attach`, `setBreakpoints`, po zatrzymaniu
`stackTrace`, `scopes`, `variables`, `evaluate`, na końcu `continue`. Zatrzymuje się raz i wznawia
program. Edytor użytkownika podłączysz tak samo, przekierowując port: `ssh -L 5678:127.0.0.1:PORT`.

### Przepis 3: test własności znajduje najprostszy kontrprzykład

```bash przepis
cat > raty.py <<'EOF'
from hypothesis import given, settings, strategies as st
def raty(kwota_groszy, n): return [round(kwota_groszy / n)] * n
@settings(max_examples=300, database=None)
@given(st.integers(min_value=0, max_value=10**9), st.integers(min_value=1, max_value=36))
def test_suma_rat(k, n):
    assert sum(raty(k, n)) == k
try:
    test_suma_rat()
except AssertionError as e:
    print(*getattr(e, "__notes__", []), sep="\n")
EOF
python-kod raty.py
# oczekiwane: Failing test case: test_suma_rat(
# oczekiwane: k=1,
```

Hypothesis zmniejszył przypadek do 1 grosza na 2 raty: `round(0.5)` daje 0 (zaokrąglenie
bankierskie), suma 0 zamiast 1. Funkcja z `@given` wywołana wprost działa bez pytest; opis
kontrprzykładu jest w `__notes__` wyjątku. `database=None` wyłącza zapis do bazy przykładów.

### Przepis 4: poprawka, przypadek regresji i baza przykładów

```bash przepis
cat > raty_ok.py <<'EOF'
from hypothesis import example, given, strategies as st
def raty(k, n): p, r = divmod(k, n); return [p + 1] * r + [p] * (n - r)
@example(k=1, n=2)
@given(k=st.integers(min_value=0, max_value=10**9), n=st.integers(min_value=1, max_value=36))
def test_raty(k, n):
    r = raty(k, n)
    assert sum(r) == k and max(r) - min(r) <= 1
test_raty()
print("raty poprawne")
EOF
HYPOTHESIS_STORAGE_DIRECTORY="$PWD/baza-przykladow" python-kod raty_ok.py
test -d .hypothesis || echo "brak .hypothesis w katalogu roboczym"
# oczekiwane: raty poprawne
# oczekiwane: brak .hypothesis w katalogu roboczym
```

Baza przykładów zapamiętuje znalezione błędy i powtarza je przy kolejnych uruchomieniach. Na serwerze
zmienna z profile.d kieruje ją do pamięci konta; w projekcie z CI ustaw katalog jawnie i dodaj go do
`.gitignore`.

### Przepis 5: debugpy wbudowany w program (usługa, zadanie w tle)

```bash przepis
cat > zadanie.py <<'EOF'
import os, debugpy
port = debugpy.listen(("127.0.0.1", int(os.environ["PORT"])))
print("debugpy nasłuchuje na", port[0], port[1] > 20000, flush=True)
if os.environ.get("CZEKAJ"):
    debugpy.wait_for_client()
print("praca wykonana")
EOF
PORT=$((20000 + RANDOM % 20000)) python-kod -Xfrozen_modules=off zadanie.py
# oczekiwane: debugpy nasłuchuje na 127.0.0.1 True
# oczekiwane: praca wykonana
```

`debugpy.listen` otwiera port i program działa dalej; `wait_for_client()` czeka na edytor, a
`debugpy.breakpoint()` zatrzymuje się jak `pdb.set_trace()`, gdy klient jest podłączony. Włączaj to
zmienną środowiskową, nigdy na stałe w kodzie produkcyjnym.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Debugger warning: It seems that frozen modules are being used` | domyślne zamrożone moduły CPython 3.13 | `python-kod -Xfrozen_modules=off …` |
| program „wisi” bez wyjścia | `--wait-for-client` bez podłączonego klienta | podłącz klienta albo usuń flagę; `timeout` w skryptach |
| `No module named pytest` | środowisko ma tylko debugpy i Hypothesis | `python3 -m pytest` (narzedzia) albo `uv run --with pytest --with hypothesis pytest` |
| polecenie `…/srodowisko/bin/hypothesis` wymaga `click` | brak dodatku `hypothesis[cli]` | używaj API w kodzie; CLI niepotrzebne |
| `ModuleNotFoundError` w debugowanym kodzie projektu | python-kod nie widzi pakietów projektu | `uv run --with debugpy python -Xfrozen_modules=off -m debugpy …` w projekcie |
| `debugpy --pid PID` nie dołącza się | `ptrace_scope = 1` — dołączanie do obcego procesu wymaga sudo | uruchamiaj program przez `-m debugpy` albo `debugpy.listen` w kodzie |
| `Address already in use` | port zajęty przez inną sesję | losowy port 20000–39999 jak w przepisach |
| katalog `.hypothesis/` w repozytorium | sesja bez zmiennych z profile.d (cron, `env -i`) | `HYPOTHESIS_STORAGE_DIRECTORY` jawnie albo `database=None` |
| test własności raz przechodzi, raz nie | losowanie, błąd rzadki | `@settings(max_examples=1000)`, utrwal kontrprzykład `@example` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/dap-punkt-przerwania.py` | gdy trzeba zatrzymać program uruchomiony pod `debugpy --listen` w danym wierszu i odczytać stos, zmienne i wyrażenia bez edytora (`HOST:PORT PLIK WIERSZ --wyrazenie …`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-kod` · danaco-id-0839 · plik `SKILL.md`
