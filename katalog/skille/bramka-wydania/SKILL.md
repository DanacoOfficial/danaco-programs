---
name: bramka-wydania
description: "Zasada: pelna budowa oficjalna i publikacja dopiero po skonczonej pracy, nigdy w trakcie. Szybka petla (domyslnie, po kazdej edycji): cele dotkniete zmiana, profil testing/debug, bramka - sekundy. Pelna bramka (raz, na koncu, gdy wlasciciel wpisal /wydanie): profil oficjalny, wszystkie platformy, -race, E2E, pakowanie i wydanie. Trzy elementy: program danaco-bramka-wydania sprawdza gotowosc (czysty git, zielona bramka --przed-scaleniem, brak otwartych pozycji - [ ] w planie z .danaco/wydanie.toml); hook hak-wydanie (UserPromptSubmit /wydanie zaklada znacznik 12 h, PreToolUse blokuje gh release create, npm/cargo publish, goreleaser release, fastlane supply track:production, gn gen release, autoninja na profilu oficjalnym bez znacznika i gotowosci); skill to zasady i lista gotowosci. Znacznik ustawia tylko wlasciciel na czacie - model go nie sfalszuje. Siegaj przy: wydanie, release, czy mozna wydac, pelna budowa, nie wydawaj przed koncem, bramka wydania, /wydanie, zielone testy przed publikacja."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# bramka-wydania — wydanie dopiero po skonczonej pracy

Problem wlasciciela: pelne budowy oficjalne (Chromium: 44-54 h CPU) i publikacje odbywaly sie w trakcie
pracy, przy brudnym drzewie i otwartych zadaniach. Zasada: w trakcie pracy — szybka petla; pelna budowa i
wydanie — raz, na koncu, za zgoda wlasciciela i po potwierdzonej gotowosci.

## Szybka petla kontra pelna bramka

| | Szybka petla (domyslnie) | Pelna bramka (raz, na koncu) |
|---|---|---|
| Kiedy | po kazdej edycji i przed commitem | gdy cala praca z planu zamknieta i wlasciciel wpisal `/wydanie` |
| Kompilacja | cele dotkniete zmiana, profil `testing`/debug | profil oficjalny, wszystkie platformy |
| Testy | `bramka` (dotkniete zmiana), `syntax-check` dla Chromium | `bramka --przed-scaleniem`, `-race`, E2E, maszyna Windows |
| Pakowanie i wydanie | nigdy | raz |
| Limit | sekundy-minuty | bez limitu |

Dla Chromium „profil testing” to `linux-x64-testing` (component build, `is_official_build=false`,
`dcheck_always_on=true`) albo profil kandydata wydania (bez ThinLTO/PGO) do pomiarow i E2E:
`out/linux-x64-kandydat/args.gn` = `import("//nexus/build/args/common.gni")` + plik
`nexus/build/args/release-candidate.gni` z `is_official_build = false`, `is_debug = false`,
`is_component_build = false`, `symbol_level = 0`, `blink_symbol_level = 0`, `v8_symbol_level = 0`,
`dcheck_always_on = false` + `target_os/target_cpu`. Plik profilu nie jest jeszcze wgrany do repozytorium
przegladarki (decyzja opiekuna przegladarki). Hook bramki przepuszcza `autoninja` na `out/*-kandydat`,
a blokuje `out/linux-x64` i `out/win-x64` bez `/wydanie`.

## Trzy elementy (program / hook / skill)

### Program: `danaco-bramka-wydania [katalog]`

Sprawdza gotowosc i zwraca kod 0 (gotowy) albo 1 (niegotowy, z powodami); `--json` dla hooka i CI.

- **czysty git** — `git status --porcelain` pusty;
- **plan zamkniety** — zero pozycji `- [ ]` w pliku planu (`.danaco/wydanie.toml` -> `plan`, domyslnie
  `PLAN.md`/`PROGRESS.md`/`TODO.md`);
- **zielona bramka** — `bramka --przed-scaleniem` (kod 0); pomin `--bez-bramki`, przyspiesz `--szybko`.

### Hook: `hak-wydanie` (dwa tryby, kontrakt Claude Code)

- `prompt` (UserPromptSubmit): wlasciciel wpisuje `/wydanie <wersja>` — zaklada znacznik wazny 12 h;
  `/wydanie-stop` zdejmuje; `/wydanie-stan` pokazuje. **Znacznik powstaje wylacznie ze zdarzenia wpisanego
  przez czlowieka — model go nie sfalszuje** (proba zapisu do katalogu znacznikow przez Bash jest blokowana).
- `narzedzie` (PreToolUse, Bash): polecenie wydania / pelnej budowy oficjalnej bez waznego znacznika ->
  `deny` z prosba o `/wydanie`; ze znacznikiem, ale przy niegotowym projekcie -> `deny` z powodami; ze
  znacznikiem i gotowym projektem -> `allow`. Polecenia spoza listy przechodza bez decyzji.

Domyslnie blokowane (projekt dopisuje wlasne w `.danaco/wydanie.toml` -> `polecenia_wydania`): `gh release
create`, `goreleaser release`, `npm/pnpm/yarn publish`, `cargo publish`, `twine upload`, `fastlane
supply/deliver/pilot`, `track: production`, `xcrun altool/notarytool upload`, `release-*.sh`, `package.sh`,
`gn gen ... release`, `autoninja` na `out/` bez `-testing` (profil oficjalny).

### Skill: ten plik — zasady i lista gotowosci.

## Wpiecie hooka (do wlaczenia przez wlasciciela)

Pliki programu i hooka leza w `/danaco-nexus/danaco-programs/kod/bramka-wydania/`. Aktywacja hooka zmienia zachowanie
wszystkich sesji, wiec nalezy do wlasciciela. Dwa sposoby:

1. **Settings konta** `~/.claude/settings.json` (albo projektu `.claude/settings.json`):

```json
{ "hooks": {
  "UserPromptSubmit": [ { "hooks": [ { "type": "command",
      "command": "sh /danaco-nexus/danaco-programs/kod/bramka-wydania/hak-wydanie.sh prompt", "timeout": 15 } ] } ],
  "PreToolUse": [ { "matcher": "Bash", "hooks": [ { "type": "command",
      "command": "sh /danaco-nexus/danaco-programs/kod/bramka-wydania/hak-wydanie.sh narzedzie", "timeout": 15 } ] } ]
} }
```

2. **Modul wtyczki `danaco-praca`** — dopisac wywolania `hak-wydanie.sh` do jej `hooks/hooks.json` (ta
   wtyczka juz trzyma znaczniki `/pracuj` tym samym wzorcem). Nalezy do opiekuna wtyczki.

## .danaco/wydanie.toml (opcjonalny, w projekcie)

```toml
plan = "PLAN.md"              # plik z pozycjami - [ ] / - [x]
galaz_glowna = "main"         # dla bramka --przed-scaleniem
polecenia_wydania = [         # dodatkowe wzorce (regex) blokowane bez /wydanie
  "scripts/release\\.sh",
]
```

## Czego nie robic

- Nie uruchamiaj pelnej budowy oficjalnej ani publikacji „zeby sprawdzic” — do sprawdzen jest profil testing
  i szybka petla.
- Nie obchodz hooka recznym zapisem znacznika — to zgoda wlasciciela, nie przelacznik modelu.
- Nie wydawaj przy brudnym drzewie albo otwartych pozycjach planu, nawet ze znacznikiem.
