---
name: bazelisk
description: "Bazelisk 1.29 uruchamia Bazel w wersji przypiętej w .bazelversion (tu Bazel 9.2) i pobiera ją sam: przyrostowa, hermetyczna budowa i testy monorepo wielojęzycznego z MODULE.bazel i BUILD.bazel, pamięć wyników testów, query grafu zależności. W Bazelu 9 reguły sh_*, cc_*, java_*, py_* wymagają bazel_dep na moduły rules_*. Używaj zawsze, gdy projekt ma MODULE.bazel, WORKSPACE albo BUILD.bazel, gdy pada „bazel build”, „bazel test kod 3”, „test Bazela nie widzi pliku”, „name 'sh_test' is not defined”, „jakiej wersji Bazela używa projekt”. Pojedynczy projekt jednego języka buduj jego narzędziem: cargo, go, gradle, cmake."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (bazelisk albo bazel); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0639
  program: bazelisk
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.29.0"
---

# bazelisk

Bazelisk czyta `.bazelversion`, w razie potrzeby pobiera tę wersję Bazela i przekazuje jej
wszystkie argumenty. `bazel` na serwerze to ta sama nakładka, więc polecenia projektu z `bazel`
działają bez zmian. Ten plik opisuje Bazel 9 tak, jak zachowuje się tutaj.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `bazelisk` i `bazel` → nakładka z JDK 21 i `BAZELISK_HOME=/danaco-nexus/danaco-cache/build/bazelisk` (wspólne pobrane wersje) |
| wersje | Bazelisk v1.29.0, Bazel 9.2.0 (w pamięci; inne wersje pobiera z `releases.bazel.build`) |
| wyniki budowy | `output_base` w `/danaco-nexus/danaco-cache/konta/<konto>/xdg/bazel/_bazel_<konto>/<skrót katalogu>` |
| czasy | pierwsza budowa projektu próbnego 6–7 s (17 akcji), ponowna — ułamek sekundy |
| serwer | każdy katalog projektu startuje proces serwera Bazela, który zostaje w pamięci — kończ pracę `shutdown` |

Kiedy co innego: projekt jednego języka bez Bazela — `cargo`, `go`, `gradle`, `mvn`, `cmake`;
zadania projektu (lint, format, uruchomienie) — `just` albo `make`.

## Model w pięciu zdaniach

- `.bazelversion` przypina wersję Bazela; `USE_BAZEL_VERSION` ją nadpisuje.
- `MODULE.bazel` (Bzlmod) to nazwa modułu i zależności `bazel_dep` z Bazel Central Registry;
  `MODULE.bazel.lock` trzymaj w repozytorium.
- Bazel 9 nie ma wbudowanych reguł językowych: `sh_*` z `rules_shell`, `cc_*` z `rules_cc`,
  `java_*` z `rules_java`, `py_*` z `rules_python` — `bazel_dep` w module i `load(…)` w BUILD.
- Pakiet to katalog z `BUILD.bazel`; etykieta `//ścieżka:cel`, `//...` — wszystko.
- Akcja widzi tylko zadeklarowane wejścia: plik czytany przez test musi być w `data`.

## Przepisy

Przepisy budują `assets/projekt/` z `--output_base` obok projektu, żeby nie zostawiać wyników
w pamięci konta, i kończą się `shutdown`. W pracy na projekcie klienta `--output_base` pomiń.
Katalog `output_base` nie może leżeć wewnątrz projektu („infinite symlink expansion”).

### Budowa, testy i kod wyjścia 3

```bash przepis
# limit: 300
cp -r "$SKILL_DIR/assets/projekt" . && cd projekt && echo 9.2.0 > .bazelversion
O="--output_base=$PWD/../wynik"
# opcja-spoza-pomocy: --jobs — bazel help build
bazelisk $O build --jobs=4 //... 2>&1 | grep -o 'Build completed successfully'
bazelisk $O test --jobs=4 //... > ../t.log 2>&1 || echo "kod=$?"
grep -o -E '//:test_(z|bez)_data +(PASSED|FAILED)' ../t.log | tr -s ' '
bazelisk $O shutdown
# oczekiwane: Build completed successfully
# oczekiwane: kod=3
# oczekiwane: //:test_z_data PASSED
# oczekiwane: //:test_bez_data FAILED
```

Oba testy uruchamiają ten sam skrypt czytający `powitanie.txt`; przechodzi tylko ten, który ma
`data = [":powitanie"]`. Kody wyjścia: 0 sukces, 1 błąd budowy, 3 budowa się udała, a test nie,
4 brak testów do uruchomienia, 8 przerwanie. W CI odróżniaj 1 od 3.

### Wynik testu z pamięci i uruchomienie programu

```bash przepis
# limit: 300
cp -r "$SKILL_DIR/assets/projekt" . && cd projekt && echo 9.2.0 > .bazelversion
O="--output_base=$PWD/../wynik"
# opcja-spoza-pomocy: --jobs — bazel help build
bazelisk $O test --jobs=4 //:test_z_data > /dev/null 2>&1
bazelisk $O test --jobs=4 //:test_z_data 2>&1 | grep -o '(cached) PASSED'
bazelisk $O run //:aplikacja -- raport 2025 2>/dev/null
bazelisk $O shutdown
# oczekiwane: (cached) PASSED
# oczekiwane: aplikacja: raport 2025
```

Niezmieniony test nie uruchamia się drugi raz. Wymuszenie: `--nocache_test_results`. Argumenty
programu podawaj po `--`.

### Graf zależności i błędne cele

```bash przepis
# limit: 300
cp -r "$SKILL_DIR/assets/projekt" . && cd projekt && echo 9.2.0 > .bazelversion
O="--output_base=$PWD/../wynik"
# opcja-spoza-pomocy: --jobs — bazel help build
bazelisk $O query 'deps(//:aplikacja)' 2>/dev/null > deps.txt && grep -x '//:aplikacja' deps.txt
bazelisk $O test //:aplikacja > /dev/null 2>&1 || echo "test na programie: kod=$?"
bazelisk $O build //:nie_ma > /dev/null 2>&1 || echo "brak celu: kod=$?"
bazelisk $O shutdown
# oczekiwane: //:aplikacja
# oczekiwane: test na programie: kod=4
# oczekiwane: brak celu: kod=1
```

`query 'rdeps(//..., //:cel)'` pokazuje, co zależy od celu — zasięg zmiany przed edycją.

### Wersja Bazela

```bash przepis
USE_BAZEL_VERSION=9.2.0 bazelisk version 2>/dev/null | grep -E 'Bazelisk version|Build label'
# oczekiwane: Bazelisk version: v1.29.0
# oczekiwane: Build label: 9.2.0
```

`bazelisk version` poza projektem nie startuje serwera, więc nie wymaga `shutdown`.

## Ograniczanie zasobów

| Opcja | Działanie |
|---|---|
| `--jobs=4` | najwyżej 4 równoległe akcje |
| `--local_resources=cpu=4` | Bazel 9: limit rdzeni dla planisty (`--local_cpu_resources` usunięto — „Unrecognized option”) |
| `--test_output=errors` | log tylko z testów, które padły; pełny log w `bazel-testlogs/…/test.log` |
| `shutdown` | kończy serwer projektu |
| `clean --expunge` | usuwa cały `output_base` projektu |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `name 'sh_test' is not defined` | Bazel 9 bez wbudowanych reguł | `bazel_dep(name = "rules_shell", …)` i `load(…)` |
| test nie widzi pliku obok | brak `data` | `data = [":cel"]` |
| `kod=3` | co najmniej jeden test FAILED | `--test_output=errors` |
| test „przechodzi” natychmiast | `(cached) PASSED` | zamierzone; `--nocache_test_results` |
| `could not download Bazel … not found` | błędna wersja w `.bazelversion` | istniejąca wersja (sprawdzona: 9.2.0) |
| po pracy w tle zostaje proces Javy | serwer Bazela | `bazelisk shutdown` w katalogu projektu |
| `infinite symlink expansion` | `--output_base` wewnątrz projektu | katalog poza projektem |
| dysk konta rośnie | `output_base` każdego katalogu | `clean --expunge` po pracy |

Formatowanie i lint plików BUILD robi `buildifier` — nie ma go w katalogu serwera; projekt może
go dostać jako moduł `buildifier_prebuilt` w `MODULE.bazel`.

## Pliki paczki

- `assets/projekt/MODULE.bazel`, `assets/projekt/BUILD.bazel`, `assets/projekt/test_plik.sh`,
  `assets/projekt/aplikacja.sh` — projekt próbny z `genrule`, dwoma testami i programem; kopiuj go
  jako wzór Bzlmod dla Bazela 9 albo do sprawdzenia, czy Bazel działa.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bazelisk` · danaco-id-0639 · plik `SKILL.md`
