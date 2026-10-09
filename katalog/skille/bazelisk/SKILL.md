---
name: bazelisk
description: "Bazelisk/Bazel 9.2: odtwarzalna, przyrostowa budowa monorepo wielojęzycznego — wersja Bazela z .bazelversion, zależności w MODULE.bazel (Bzlmod; w Bazelu 9 reguły sh_*, cc_*, java_* wymagają bazel_dep na moduły rules_*), cele w BUILD.bazel, hermetyczne testy (data, size), pamięć wyników i testów, query grafu, shutdown serwera. Sięgaj przy „zbuduj/przetestuj projekt z MODULE.bazel”, „dlaczego test Bazela nie widzi pliku”, „bazel test kod 3”, „wersja Bazela dla projektu”."
---

# Bazelisk i Bazel — budowa monorepo

## 1. Kiedy Bazel, a kiedy nie

| Sytuacja | Wybór |
|---|---|
| Projekt ma `MODULE.bazel`/`WORKSPACE` | `bazelisk` (albo `bazel` — ta sama nakładka) |
| Duże monorepo wielojęzyczne, potrzebna budowa przyrostowa i cache wyników między maszynami | Bazel |
| Pojedynczy projekt jednego języka | natywne narzędzie: `cargo`, `go`, `gradle`/`mvn`, `cmake` — Bazel to duży narzut |
| Proste zadania projektu | `just`/`make` (skill `automatyzacja-zadan-repo`) |

Wersje (02.10.2026): Bazelisk 1.29.0 uruchamia Bazel 9.2.0 (JDK 21). Pamięć Bazela:
`/danaco-nexus/danaco-cache/konta/<konto>/xdg/bazel` (na koncie admin 636 MB) , pobrane wersje Bazela
— wspólne `/danaco-nexus/danaco-cache/bazelisk` (`BAZELISK_HOME` z nakładki, zapis grupy `programy-zapis`; sprawdzone
02.10.2026 `sh -x bazelisk version` → Bazel 9.2.0); stary katalog `…/xdg/bazelisk` (125 MB) nie jest już
używany. Gdy wspólny katalog nie przyjmuje zapisu (piaskownica Nexusa), pomocnik `bin/.zapis-konta.sh`
przestawia `BAZELISK_HOME` na `$DANACO_KONTO/bazelisk` w katalogu zadania (bez sieci nowej wersji tam nie pobierzesz). Sieć bezpośrednia: pierwsze użycie wersji z `.bazelversion`
pobiera ją z `releases.bazel.build`, zależności z Bazel Central Registry.

## 2. Model, który trzeba rozumieć

- **`.bazelversion`** przypina wersję Bazela (bazelisk ją pobiera); bez pliku — najnowsza (zmienna
  `USE_BAZEL_VERSION` nadpisuje). W repozytorium klienta zawsze przypięta.
- **`MODULE.bazel`** — nazwa modułu i zależności (`bazel_dep`). **Bazel 9 nie ma już wbudowanych
  reguł językowych**: `sh_binary`, `sh_test` → `bazel_dep(name = "rules_shell", …)` i `load(...)` w
  BUILD; podobnie `rules_cc`, `rules_java`, `rules_python`.
- **`BUILD.bazel`** w każdym pakiecie (katalogu) — cele; etykieta `//ścieżka:nazwa`, `//...` = wszystko.
- **Hermetyczność:** akcja (budowa, test) widzi tylko zadeklarowane wejścia. Plik, który test czyta,
  musi być w `data`; inaczej test nie ma go w swoim katalogu roboczym.
- **Serwer:** pierwszy `bazel …` w katalogu uruchamia proces serwera, który zostaje w pamięci —
  po pracy `bazelisk shutdown`.

## 3. Przepis: build, test, query (sprawdzone 02.10.2026)

```python
# MODULE.bazel
module(name = "nexus_demo", version = "1.0")
bazel_dep(name = "rules_shell", version = "0.5.0")
```

```python
# BUILD.bazel
load("@rules_shell//shell:sh_test.bzl", "sh_test")
load("@rules_shell//shell:sh_binary.bzl", "sh_binary")

genrule(name = "powitanie", outs = ["powitanie.txt"], cmd = "echo Czesc_z_Bazela > $@")
sh_test(name = "test_ok", srcs = ["test_ok.sh"], data = [":powitanie"], size = "small")
sh_test(name = "test_zly", srcs = ["test_zly.sh"])
sh_binary(name = "aplikacja", srcs = ["aplikacja.sh"])
```

```bash
echo 9.2.0 > .bazelversion
nice -n 19 bazelisk build //...      # zimno 6,3 s (17 akcji), ponownie 0,18 s (nic do zrobienia)
bazelisk test //... --test_output=errors   # 1 pass, 1 fail → kod wyjścia 3
bazelisk test //:test_ok             # drugi raz: „(cached) PASSED” — test nie uruchamia się ponownie
bazelisk query 'deps(//:aplikacja)'  # //:aplikacja, //:aplikacja.sh, @rules_shell//…, @@platforms//…
bazelisk info output_base            # /danaco-nexus/danaco-cache/konta/admin/xdg/bazel/_bazel_admin/<skrót>
bazelisk shutdown
```

Hermetyczność w praktyce: `test_ok.sh` szuka `powitanie.txt`. **Bez `data = [":powitanie"]` test
padł (FAILED), z nim przeszedł** — Bazel udostępnia testowi tylko zadeklarowane pliki.

Kody wyjścia: 0 sukces, **1 błąd budowy**, **3 testy nie przeszły** (budowa się udała), 4 brak testów (sprawdzone: `test` na celu `sh_binary`)
do uruchomienia, 8 przerwanie. W CI odróżniaj 1 od 3.

## 4. Dobre praktyki BUILD

- **Małe cele, jawne zależności** — każdy pakiet ma `visibility` ograniczone do tego, kto naprawdę
  go używa; szerokie `//visibility:public` to dziura w architekturze.
- **`size`/`timeout` testów** — bez nich Bazel zakłada `medium` i ostrzega „tests whose specified
  size is too big”; prawidłowy rozmiar przyspiesza harmonogram i łapie zawieszone testy.
- **Bez sieci i stanu w testach** — test, który czyta coś spoza `data` albo z internetu, jest
  niehermetyczny: raz przechodzi, raz nie, a wynik trafia do cache.
- **Przypięte wersje** w `MODULE.bazel` + `MODULE.bazel.lock` w repozytorium.
- Formatowanie i lint plików BUILD: `buildifier` (jeśli projekt go używa — nie ma go w katalogu
  serwera; uruchom przez Bazel z modułu `buildifier_prebuilt`).

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ERROR: name 'sh_test' is not defined (did you mean 'cc_test'?)` (Bazel 9, sprawdzone 28.09.2026) | reguła usunięta z rdzenia | `bazel_dep` na `rules_shell` + `load(...)` |
| test nie widzi pliku, choć obok leży | brak `data` | `data = [":cel"]` |
| `bazel test` kod 3 | co najmniej jeden test FAILED | `--test_output=errors`, log w `bazel-testlogs/…/test.log` |
| test „przechodzi” bez uruchamiania | wynik z cache (`(cached) PASSED`) | to zamierzone; wymuszenie: `--nocache_test_results` |
| `Downloading …/99.99.99… not found` | błędna wersja w `.bazelversion` | poprawna wersja |
| po pracy w tle zostaje proces `bazel` | serwer Bazela | `bazelisk shutdown` |
| dysk rośnie | `output_base` i cache repozytoriów | `bazelisk clean --expunge` w projekcie |

## 6. Łączenie z innymi programami

- `cmake`, `go`, `cargo-*`, `jdk-21` — natywne systemy budowy, gdy Bazel to przesada.
- `automatyzacja-zadan-repo` — `just build` jako jedno wejście niezależne od systemu budowy.
- `bramka` — szybkie testy w pętli pracy agenta.

Pliki projektu próbnego: `proby/` (MODULE.bazel, BUILD.bazel, aplikacja.sh, log).

Licencje: Bazel, Bazelisk — Apache-2.0.
