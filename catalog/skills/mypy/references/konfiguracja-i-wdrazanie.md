---
skill: mypy
danaco-id: danaco-id-0791
program: mypy
plik: references/konfiguracja-i-wdrazanie.md
temat: "Konfiguracja [tool.mypy], opcje, wprowadzanie ścisłości do istniejącego kodu, kody błędów"
---

# Konfiguracja i wdrażanie mypy

## Kiedy czytać ten plik

Sięgnij tu, gdy zakładasz konfigurację mypy w projekcie, wprowadzasz kontrolę typów do istniejącego,
nieotypowanego kodu albo musisz zinterpretować i naprawić konkretny kod błędu.

## Wzorzec konfiguracji

```toml
[tool.mypy]
python_version = "3.13"
warn_unreachable = true
strict_equality = true
extra_checks = true
warn_unused_ignores = true
exclude = ["^build/", "^\\.venv/"]

[[tool.mypy.overrides]]
module = ["moj_projekt.rdzen.*", "moj_projekt.api"]
disallow_untyped_defs = true

[[tool.mypy.overrides]]
module = ["biblioteka_bez_typow.*"]
ignore_missing_imports = true
```

`module` w nadpisaniu to nazwa importu (`pakiet.modul`), nie ścieżka pliku. Katalog bez
`__init__.py` nie tworzy pakietu i wzorzec go nie obejmie.

## Najważniejsze opcje wiersza poleceń

| Opcja | Działanie |
|---|---|
| `--strict` | komplet ostrych flag (`disallow_untyped_defs`, `disallow_any_generics`, `warn_return_any` i in.) |
| `--check-untyped-defs` | sprawdza ciała funkcji bez adnotacji |
| `--warn-unreachable`, `--strict-equality`, `--extra-checks` | tanie dodatkowe kontrole martwych gałęzi i porównań |
| `--python-executable PY` | pakiety z innego środowiska (np. `.venv/bin/python`) |
| `--python-version X.Y` | Python docelowy |
| `--enable-error-code`, `--disable-error-code` | włącza lub wyłącza kod błędu |
| `-O json`, `--junit-xml PLIK`, `--pretty` | formaty wyniku |
| `-c KOD`, `-m MODUL`, `-p PAKIET` | fragment kodu, moduł, pakiet |
| `--exclude WZORZEC`, `--exclude-gitignore` | pomijanie plików |
| `--cache-dir DIR`, `--no-incremental` | pamięć podręczna |
| `--install-types --non-interactive` | instaluje brakujące pakiety `types-*` w środowisku, w którym działa mypy — na serwerze nie używaj (środowisko `narzedzia` jest tylko do odczytu) |

## Wprowadzanie ścisłości do istniejącego kodu (pomiar z 01.10.2026)

Kopia modułu `danaco-quality-check` (13 plików, 2797 wierszy):

| Przebieg | Czas | Błędy |
|---|---|---|
| `mypy .` — zimny | 1,42 s | 12 w 6 plikach |
| `mypy .` — z pamięcią podręczną | 0,17 s | 12 |
| `--warn-unreachable --strict-equality --extra-checks` | — | 14 |
| `mypy --strict .` | 1,27 s | 138 w 11 plikach |

W trybie ścisłym 125 z 138 zgłoszeń to braki adnotacji (`no-untyped-def` 54, `type-arg` 43,
`no-untyped-call` 28), a 12 zgłoszeń trybu domyślnego to kandydaci na realne błędy. Kolejność:

1. Napraw błędy trybu domyślnego (`arg-type`, `attr-defined`, `assignment`, `operator`).
2. Dodaj `warn_unreachable`, `strict_equality`, `extra_checks`.
3. `disallow_untyped_defs` per moduł, zaczynając od modułów rdzeniowych.
4. `disallow_any_generics` (`list` → `list[str]`), na końcu `strict = true` globalnie.
5. `warn_unused_ignores = true` — zbędne wyciszenia wychodzą same.

Postęp mierz liczbą zgłoszeń w kategoriach:
`mypy . | grep -oE '\[[a-z-]+\]$' | sort | uniq -c | sort -rn`.

## Typowe kody błędów

| Kod | Znaczenie | Typowa naprawa |
|---|---|---|
| `assignment` | przypisanie wartości złego typu | popraw typ zmiennej albo wartość |
| `arg-type` | argument złego typu | zawężenie (`if x is not None`), konwersja |
| `return-value` | zwracany typ niezgodny z adnotacją | popraw adnotację albo zwracaną wartość |
| `union-attr` | atrybut na typie `X | None` | sprawdź `None` przed użyciem |
| `attr-defined` | brak atrybutu | literówka albo brak w klasie |
| `import-not-found`, `import-untyped` | brak modułu albo jego typów | `--python-executable`, `types-*`, `ignore_missing_imports` |
| `no-untyped-def`, `type-arg` | brak adnotacji, gołe `list`/`dict` | adnotacje, `list[str]` |
| `unused-ignore` | zbędne `# type: ignore` | usuń komentarz |

Przykład realnego błędu z pomiaru: wywołanie funkcji zwracającej `str | None` dwa razy
(`if f(x): lista.append(f(x))`) daje `[arg-type]`, bo mypy nie zawęża drugiego wywołania. Naprawa:
`if (p := f(x)) is not None: lista.append(p)`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mypy` · danaco-id-0791 · plik `references/konfiguracja-i-wdrazanie.md`
