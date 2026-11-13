---
skill: pyinstaller
danaco-id: danaco-id-0829
program: pyinstaller
plik: references/production-patterns.md
temat: "Plik .spec w projekcie, ikony, test w kontenerze, diagnostyka niepełnej paczki, lista kontrolna wydania"
---

# Wzorce produkcyjne PyInstallera

## Kiedy czytać ten plik

Czytaj, gdy przygotowujesz paczkę do przekazania klientowi (nie jednorazową próbę), utrzymujesz
plik `.spec` w repozytorium, szukasz przyczyny, dla której spakowany program działa inaczej niż
`python main.py`.

## Plik `.spec` w repozytorium

Wygeneruj go raz (`pyi-makespec` albo pierwsza budowa) i od tej chwili zmieniaj tylko jego treść:

```python
a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[("szablony", "szablony"), ("config.toml", ".")],
    hiddenimports=["formaty.csv", "formaty.json"],
    excludes=["tkinter", "PySide6.QtWebEngineCore"],
)
```

- `datas` i `binaries` to pary `(źródło, katalog docelowy w paczce)`; ścieżki względne liczone są
  od katalogu pliku `.spec`, nie od katalogu bieżącego.
- `excludes` usuwa biblioteki, które analiza ciągnie „na zapas” — sprawdź efekt `du -sh` i testem.
- Budowa: `pyinstaller --noconfirm path/main.spec`; po zmianie zależności `--clean`.
- `--specpath` przy pierwszej budowie zmienia też bazę ścieżek względnych w `.spec` — trzymaj
  `.spec` w katalogu głównym projektu.

## Ikony

`--icon plik.ico` działa dla Windows, `--icon plik.icns` dla macOS (budowa na tych systemach). Na
Linuksie plik wykonywalny nie ma ikony — ikonę i nazwę w menu daje plik `.desktop` instalowany obok
(w paczce `.deb` przygotowuje go np. `briefcase`).

## Test na czystym systemie

Na serwerze są `podman` i `docker`. Uruchom paczkę w kontenerze systemu najstarszego odbiorcy, bez
sieci, z katalogiem paczki tylko do odczytu:

```bash
podman run --rm --network=none -v "$PWD/dist:/app:ro,Z" docker.io/library/debian:bookworm /app/main csv
```

Obraz, którego nie ma w lokalnym magazynie, zostanie pobrany z sieci. `--network=none` ujawnia
dodatkowo ukryte pobieranie czegoś przy starcie programu.

## Diagnostyka: skrypt działa, paczka nie

1. Uruchom paczkę z terminala i z innego katalogu niż źródła — pełny ślad wyjątku jest na stderr.
2. `ModuleNotFoundError` → `--hidden-import nazwa` (moduł własny) albo `--collect-all pakiet`
   (pakiet zainstalowany z danymi i wtyczkami).
3. `FileNotFoundError` → `--add-data` i odczyt przez `sys._MEIPASS`.
4. Śledzenie importów w czasie działania: przebuduj z `--debug imports` i porównaj z
   `build/<nazwa>/warn-<nazwa>.txt`.
5. Brak biblioteki `.so` → `pyi-bindepend dist/<nazwa>/_internal/<biblioteka>` pokazuje zależności
   binarne; dołącz brakujące `--add-binary`.
6. Qt: `Could not find the Qt platform plugin` przy braku ekranu leczy `QT_QPA_PLATFORM=offscreen`;
   u klienta z ekranem wtyczki dołącza hak `pyi_rth_pyside6` — nie wyłączaj go.

## Lista kontrolna przed przekazaniem paczki

1. Testy programu przechodzą przed pakowaniem; dla GUI test w trybie `offscreen`.
2. Paczka uruchomiona z innego katalogu daje ten sam wynik i kod wyjścia co `python main.py`.
3. Test w kontenerze najstarszego systemu odbiorcy, bez sieci.
4. Wymóg glibc (`objdump -T … | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1`) zapisany w instrukcji.
5. `pyi-archive_viewer -r -b` — brak `.env`, kluczy, danych testowych.
6. Archiwum wydania (`tar czf` katalogu `--onedir`) z sumą `sha256sum`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyinstaller` · danaco-id-0829 · plik `references/production-patterns.md`
