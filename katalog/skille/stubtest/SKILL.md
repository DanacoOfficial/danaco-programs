---
name: stubtest
description: "Porównuje pliki deklaracji typów .pyi z modułem zaimportowanym w czasie działania i zgłasza rozbieżności (stubtest z mypy 2.3.1): nazwy obecne w stubie, a nieistniejące w module, funkcje brakujące w stubie, różne nazwy, rodzaje i wartości domyślne parametrów; plik --allowlist na znane wyjątki, --concise do CI. Używaj zawsze, gdy pada „sprawdź stuby”, „czy .pyi zgadza się z kodem”, „stub rozjechał się z implementacją”, „kontrola stubów w CI”, po każdej zmianie publicznego API pakietu publikującego pliki .pyi."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0893
  program: stubtest
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.3.1"
---

# stubtest

Importuje moduł, wczytuje jego stub i porównuje obiekt po obiekcie. Łapie rozjazd, którego nie widać
w testach jednostkowych: testy sprawdzają zachowanie, a stub opisuje API widziane przez użytkowników
biblioteki i ich kontrolery typów.

## 1. Kiedy stubtest, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zgodność `.pyi` z modułem po zmianie kodu | `stubtest` |
| pierwszy szkic stubów | `stubgen` |
| poprawność typów wewnątrz kodu albo stubu | `mypy`, `basedpyright` |
| testy zachowania | `pytest` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/stubtest` → `kod/python/srodowiska/narzedzia/bin/stubtest` |
| wersja | `stubtest 2.3.1` (pakiet mypy, Python 3.13 środowiska `narzedzia`) |
| wyszukiwanie | moduł przez `PYTHONPATH`, stub przez `MYPYPATH` (albo obok modułu) |

## 3. Zasady pracy

1. Moduł jest naprawdę importowany przez Pythona środowiska `narzedzia`: zależności projektu muszą
   być na `PYTHONPATH`, a import nie może mieć skutków ubocznych.
2. Ustawiaj oba: `PYTHONPATH=src MYPYPATH=stubs stubtest pakiet`. Brak stubu daje
   `failed to find stubs`, a nie informację o różnicach.
3. Kod 0 — zgodność, 1 — rozbieżności. W CI `--concise` (jeden wiersz na problem).
4. stubtest porównuje nazwy, rodzaje parametrów (pozycyjne, nazwane) i wartości domyślne, **nie
   porównuje typów** w adnotacjach — `b: str` w stubie przy `b: int` w kodzie przejdzie. Typy sprawdzaj
   przeglądem albo testami typów.
5. Znane, akceptowane rozbieżności zapisz w pliku `--allowlist` (wzorzec: `--generate-allowlist`),
   nie wyłączaj całej kontroli. `--ignore-unused-allowlist` pomija ostrzeżenia o nieaktualnych wpisach.
6. `--check-typeshed` (biblioteka standardowa) i lista modułów to osobne tryby — nie łącz ich.

## 4. Przepisy

### Przepis 1: stub zgodny z modułem

```bash przepis
cp "$SKILL_DIR/assets/moj_modul.py" "$SKILL_DIR/assets/moj_modul.pyi" .
PYTHONPATH=. MYPYPATH=. stubtest moj_modul
# oczekiwane: Success: no issues found in 1 module
```

### Przepis 2: nazwa w stubie bez implementacji i funkcja bez stubu

```bash przepis
cp "$SKILL_DIR/assets/moj_modul.py" "$SKILL_DIR/assets/moj_modul.pyi" .
sed -i '/def pomnoz/d' moj_modul.pyi
printf 'def nowa() -> None: ...\n' >> moj_modul.pyi
PYTHONPATH=. MYPYPATH=. stubtest moj_modul --concise || echo "kod=$?"
# oczekiwane: moj_modul.nowa is not present at runtime
# oczekiwane: moj_modul.pomnoz is not present in stub
# oczekiwane: kod=1
```

### Przepis 3: różnica w parametrach i granica kontroli typów

```bash przepis
cp "$SKILL_DIR/assets/moj_modul.py" "$SKILL_DIR/assets/moj_modul.pyi" .
sed -i 's/def pomnoz(a: int, b: int)/def pomnoz(a: int, b: str)/' moj_modul.pyi
PYTHONPATH=. MYPYPATH=. stubtest moj_modul --concise && echo "inny typ b: bez zgloszenia"
sed -i 's/def pomnoz(a: int, b: str)/def pomnoz(x: int, b: int)/' moj_modul.pyi
PYTHONPATH=. MYPYPATH=. stubtest moj_modul --concise || true
# oczekiwane: inny typ b: bez zgloszenia
# oczekiwane: stub parameter "x" differs from runtime parameter "a"
```

### Przepis 4: plik wyjątków dla znanych rozbieżności

```bash przepis
cp "$SKILL_DIR/assets/moj_modul.py" "$SKILL_DIR/assets/moj_modul.pyi" .
sed -i '/def pomnoz/d' moj_modul.pyi
PYTHONPATH=. MYPYPATH=. stubtest moj_modul --generate-allowlist > wyjatki.txt || true
cat wyjatki.txt
PYTHONPATH=. MYPYPATH=. stubtest moj_modul --allowlist wyjatki.txt && echo "z wyjatkami kod=0"
# oczekiwane: moj_modul.pomnoz
# oczekiwane: z wyjatkami kod=0
```

Plik wyjątków trzymaj w repozytorium z komentarzem `#` przy każdym wpisie (dlaczego rozbieżność jest
akceptowana); wpisy mogą być wyrażeniami regularnymi.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `failed to find stubs` | stub poza `MYPYPATH` | `MYPYPATH=katalog_stubow` |
| `ModuleNotFoundError` przy imporcie | zależności spoza środowiska `narzedzia` | `PYTHONPATH` z zależnościami projektu |
| zła adnotacja w stubie nie jest zgłaszana | stubtest nie porównuje typów | przegląd, `mypy` na kodzie użytkownika stubu |
| `cannot pass both --check-typeshed and a list of modules` | dwa tryby w jednym wywołaniu | osobne wywołania |
| `.mypy_cache` w katalogu projektu | brak `MYPY_CACHE_DIR` | `--mypy-config-file` z `cache_dir`, wpis w `.gitignore` |
| import modułu wykonuje kod | moduł ma skutki uboczne na poziomie modułu | przenieś je do funkcji albo pod `if __name__ == "__main__"` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/moj_modul.py` | moduł próbny z klasą, funkcją i stałą (przepisy 1–4) |
| `assets/moj_modul.pyi` | zgodny z nim stub, punkt wyjścia do wprowadzania rozbieżności |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stubtest` · danaco-id-0893 · plik `SKILL.md`
