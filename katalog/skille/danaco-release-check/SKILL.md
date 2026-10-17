---
name: danaco-release-check
description: "Kontrola wydania Danaco: program danaco-release-check sprawdza, czy projekt jest gotowy do pełnej budowy oficjalnej i publikacji (czysty git, brak otwartych pozycji - [ ] w planie, zaliczony przebieg danaco-quality-check --przed-scaleniem; kod 0 gotowy, 1 z powodami, --json), a hook hak-wydanie blokuje polecenia wydania (gh release, npm i cargo publish, goreleaser release, fastlane, autoninja na profilu oficjalnym i wzorce projektu) bez zgody właściciela /wydanie i bez gotowości. Używaj zawsze, gdy pada „czy można wydać”, „release”, „publikacja”, „pełna budowa”, „/wydanie”, gdy hook odmówił polecenia wydania albo trzeba dopisać własne polecenie wydania projektu. Szybkie testy po edycji to danaco-quality-check."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0679
  program: danaco-release-check
  dziedzina: kod
  plik: SKILL.md
---

# danaco-release-check

Zasada właściciela: pełna budowa oficjalna i publikacja dzieją się raz, na końcu, po zamknięciu
pracy — nigdy w trakcie. W trakcie pracy obowiązuje szybka pętla (`danaco-quality-check`, profil testowy,
cele dotknięte zmianą). Program mówi, czy projekt jest gotowy; hook pilnuje, żeby polecenie
wydania nie przeszło bez zgody właściciela i bez gotowości.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| program | `danaco-release-check` → `kod/release-check/danaco-release-check` (bash) |
| hook | `kod/release-check/hak-wydanie.sh prompt` (UserPromptSubmit) i `… narzedzie` (PreToolUse, Bash); wpięty w `~/.claude/settings.json` konta admin |
| znaczniki zgody | `$XDG_CACHE_HOME/danaco-wydanie/<skrót ścieżki projektu>.json`, ważne 12 h |
| konfiguracja projektu | `.danaco/wydanie.toml`: `plan`, `galaz_glowna`, `polecenia_wydania` (wyrażenia regularne) |

Kod wyjścia programu: `0` gotowy, `1` niegotowy (powody), `2` błąd użycia (zła opcja, brak katalogu).

## Szybka pętla kontra pełna kontrola

| | Szybka pętla (domyślnie) | Pełna kontrola (raz, na końcu) |
|---|---|---|
| kiedy | po każdej edycji i przed commitem | plan zamknięty i właściciel wpisał `/wydanie <wersja>` |
| kompilacja | cele dotknięte zmianą, profil testowy lub debug | profil oficjalny, wszystkie platformy |
| testy | `danaco-quality-check` | `danaco-quality-check --przed-scaleniem`, `-race`, E2E, maszyna Windows |
| pakowanie i publikacja | nigdy | raz |

## Przepisy

Przepisy pracują na repozytorium ze `scripts/repozytorium-probne.sh`: plan `PLAN.md` otwarty
albo zamknięty i `.danaco/wydanie.toml` z własnym wzorcem polecenia wydania `publiko-demo`.

### Otwarty plan blokuje wydanie

```bash przepis
bash "$SKILL_DIR/scripts/repozytorium-probne.sh" r otwarty > /dev/null && cd r
danaco-release-check . --bez-kontroli-jakosci || echo "kod=$?"
# oczekiwane: plan PLAN.md ma 1 otwartych pozycji (- [ ])
# oczekiwane: NIEGOTOWY
# oczekiwane: kod=1
```

Pozycja planu to wiersz `- [ ]` albo `* [ ]`. Plik planu: `plan` z `.danaco/wydanie.toml`,
a bez niego pierwszy istniejący z listy `PLAN.md`, `PROGRESS.md`, angielska lista zadań, `ZADANIA.md`.

### Brudne drzewo i gotowość w JSON

```bash przepis
bash "$SKILL_DIR/scripts/repozytorium-probne.sh" r zamkniety > /dev/null && cd r
echo zmiana >> PLAN.md
danaco-release-check . --bez-kontroli-jakosci --json || true
git checkout -q PLAN.md
danaco-release-check . --bez-kontroli-jakosci --json
# oczekiwane: "powody": ["git niezaczysty: 1 pozycji (git status)"]
# oczekiwane: "gotowy": true
```

Pole `kontrola_jakosci` mówi, co stało się z testem: `zielona`, `czerwona`, `pominieta` (`--bez-kontroli-jakosci`)
albo `nierozpoznany` (danaco-quality-check nie rozpoznał projektu — liczone jako gotowe, sprawdź to sam).

### Hook odmawia polecenia wydania bez zgody

```bash przepis
bash "$SKILL_DIR/scripts/repozytorium-probne.sh" r zamkniety > /dev/null && cd r
H=/danaco-nexus/danaco-programs/kod/release-check/hak-wydanie.sh
export XDG_CACHE_HOME="$PWD/../pamiec"
printf '{"tool_name":"Bash","tool_input":{"command":"./publiko-demo 1.0"},"cwd":"%s"}' "$PWD" | sh "$H" narzedzie; echo
printf '{"tool_name":"Bash","tool_input":{"command":"ls -la"},"cwd":"%s"}' "$PWD" | sh "$H" narzedzie; echo "inne polecenie: bez decyzji"
# oczekiwane: "permissionDecision": "deny"
# oczekiwane: inne polecenie: bez decyzji
```

Hook ocenia tylko polecenia pasujące do wzorców wydania; resztę przepuszcza bez decyzji. Własne
polecenie wydania projektu dopisz do `polecenia_wydania` — wtedy też wymaga zgody.

### Stan zgody

```bash przepis
bash "$SKILL_DIR/scripts/repozytorium-probne.sh" r zamkniety > /dev/null && cd r
export XDG_CACHE_HOME="$PWD/../pamiec"
printf '{"prompt":"/wydanie-stan","cwd":"%s"}' "$PWD" | sh /danaco-nexus/danaco-programs/kod/release-check/hak-wydanie.sh prompt
# oczekiwane: Brak aktywnego znacznika wydania
```

## Hook: jak działa

- `/wydanie <wersja>` wpisane przez właściciela na czacie zakłada znacznik zgody na 12 h dla
  projektu z bieżącego katalogu; `/wydanie-stop` go zdejmuje, `/wydanie-stan` pokazuje.
  Znacznik powstaje wyłącznie ze zdarzenia wpisanego przez człowieka; polecenie Bash piszące do
  katalogu `danaco-wydanie` hook odrzuca.
- Polecenie wydania bez znacznika → `deny` z prośbą o `/wydanie`. Ze znacznikiem hook uruchamia
  `danaco-release-check --bez-kontroli-jakosci --json`: gotowy → `allow`, niegotowy → `deny` z powodami.
  Test `danaco-quality-check --przed-scaleniem` uruchom sam przed publikacją — hook go pomija dla szybkości.
- Wzorce domyślne: `gh release create`, `goreleaser … release`, `npm`/`pnpm`/`yarn publish`,
  `cargo publish`, `twine upload`, `fastlane` z `supply`/`deliver`/`pilot`, `track: production`,
  `xcrun altool|notarytool … upload`, skrypty `release-*.sh`, `package.sh`, `gn gen … release`,
  `autoninja` na `out/` bez `-testing` (linux-x64, win-x64, mac-, android-).

Wpięcie w innym koncie lub projekcie należy do właściciela:

```json
{"hooks": {
  "UserPromptSubmit": [{"hooks": [{"type": "command", "command": "sh /danaco-nexus/danaco-programs/kod/release-check/hak-wydanie.sh prompt", "timeout": 15}]}],
  "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "sh /danaco-nexus/danaco-programs/kod/release-check/hak-wydanie.sh narzedzie", "timeout": 15}]}]
}}
```

## `.danaco/wydanie.toml`

```toml
plan = "PLAN.md"                  # plik z pozycjami - [ ] / - [x]
galaz_glowna = "main"             # dla danaco-quality-check --przed-scaleniem
polecenia_wydania = [             # dodatkowe wzorce (regex, bez rozróżniania wielkości liter)
  "scripts/release\\.sh",
]
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| hook odmawia `gh release create` mimo skończonej pracy | brak zgody właściciela | poproś właściciela o `/wydanie <wersja>`; nie zapisuj znacznika sam |
| odmowa „projekt NIEGOTOWY” ze zgodą | brudny git albo otwarte pozycje planu | zatwierdź zmiany, zamknij plan |
| hook odmawia polecenia, które tylko zawiera tekst wzorca (np. w `grep` albo teście) | hook dopasowuje tekst całego polecenia | przenieś tekst do pliku; nie zmieniaj wzorców, żeby przejść |
| gotowy przy projekcie bez testów | danaco-quality-check z kodem 2 (nierozpoznany projekt) liczy się jako zaliczona | upewnij się, że projekt ma testy rozpoznawane przez kontrolę |
| program pełny trwa minutami | `danaco-quality-check --przed-scaleniem` z mutacjami | w pętli `--szybko` albo `--bez-kontroli-jakosci`, pełny test raz na końcu |
| `Nie katalog: …` (kod 2) | zła ścieżka | katalog główny repozytorium |

Nie uruchamiaj pełnej budowy oficjalnej ani publikacji „żeby sprawdzić” — do sprawdzeń jest
profil testowy i szybka pętla.

## Pliki paczki

- `scripts/repozytorium-probne.sh` — repozytorium z planem otwartym albo zamkniętym i własnym
  wzorcem wydania; użyj, by sprawdzić program albo hook bez dotykania prawdziwego projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-release-check` · danaco-id-0679 · plik `SKILL.md`
