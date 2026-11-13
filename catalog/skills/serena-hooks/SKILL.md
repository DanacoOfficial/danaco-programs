---
name: serena-hooks
description: "serena-hooks (Serena 1.7) to cztery polecenia do hooków sesji agenta, czytające zdarzenie hooka jako JSON ze stdin i zwracające decyzję w formacie Danaco Code CLI: activate (SessionStart — przypomnienie o aktywacji projektu i instrukcji Sereny), remind (PreToolUse — trzecie z rzędu Grep albo Read bez narzędzia symbolicznego dostaje odmowę z radą), auto-approve (PreToolUse — zgoda na narzędzia Sereny w trybie acceptEdits lub auto), cleanup (SessionEnd — usuwa licznik sesji). Używaj zawsze, gdy pada „hooki Sereny”, „agent ma częściej używać symboli zamiast grep”, „auto-zgoda na narzędzia Sereny”, „serena-hooks remind odmawia Grep”. Samo podłączenie narzędzi to serena."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0878
  program: serena-hooks
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.7.0"
---

# serena-hooks

Hooki nie dają agentowi żadnych narzędzi — robi to serwer MCP `serena`. Polecenia `serena-hooks`
pilnują nawyków: na starcie sesji przypominają o aktywacji projektu, w trakcie przerywają serię
`Grep` i `Read` radą, żeby użyć narzędzi symbolicznych, i mogą same zatwierdzać wywołania Sereny.
Każde polecenie czyta zdarzenie hooka (JSON) ze stdin i wypisuje odpowiedź JSON albo nic.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `serena-hooks` → nakładka z `SERENA_HOME=/danaco-nexus/danaco-cache/accounts/<konto>/serena` |
| wersja | Serena 1.7.0 |
| stan sesji | `$SERENA_HOME/hook_data/<session_id>/tool_use_counter.pkl` (licznik wywołań) |
| klienci | `--client claude-code` (domyślnie), `codebuddy`, `vscode`, `codex`, `grok` |
| wpięcie | ustawienia Claude kont zmienia wyłącznie właściciel — przekaż mu wzorzec niżej |

| Polecenie | Zdarzenie | Działanie |
|---|---|---|
| `activate` | `SessionStart` | `additionalContext`: aktywuj projekt narzędziem `activate_project` i przeczytaj instrukcję Sereny |
| `remind` | `PreToolUse` | trzecie z rzędu `Grep` albo `Read` bez narzędzia symbolicznego → `deny` z radą; licznik się zeruje, czwarte przechodzi |
| `auto-approve` | `PreToolUse` | narzędzie `mcp__serena__*` w trybie `acceptEdits` albo `auto` → `allow`; w innych trybach brak decyzji |
| `cleanup` | `SessionEnd` | usuwa `hook_data/<session_id>` |

## Przepisy

Przepisy izolują stan w `$PWD/serena-home` i podają zdarzenia jak Danaco Code CLI.

### Przypomnienie na starcie sesji

```bash przepis
export SERENA_HOME="$PWD/serena-home"
printf '{"session_id":"s1","hook_event_name":"SessionStart","cwd":"%s"}' "$PWD" | serena-hooks activate | grep -o "activate it using Serena's activate_project tool"
# oczekiwane: activate it using Serena's activate_project tool
```

### Seria Grep przerwana odmową

```bash przepis
export SERENA_HOME="$PWD/serena-home"
for i in 1 2 3 4; do
  printf 'grep %s: ' "$i"
  printf '{"session_id":"s2","hook_event_name":"PreToolUse","tool_name":"Grep","tool_input":{"pattern":"brutto"},"cwd":"%s"}' "$PWD" | serena-hooks remind | grep -o '"permissionDecision": "deny"' || echo "bez decyzji"
done
# oczekiwane: grep 2: bez decyzji
# oczekiwane: grep 3: "permissionDecision": "deny"
# oczekiwane: grep 4: bez decyzji
```

Odmowa ma powód „Too many consecutive grep calls without using symbolic tools” i radę w
`additionalContext`. Ten sam próg dotyczy `Read`. Wywołanie narzędzia Sereny między nimi zeruje
licznik. Odmowa nie blokuje pracy na stałe — następne wywołanie przechodzi.

### Auto-zgoda tylko w trybie pozwalającym na edycje

```bash przepis
export SERENA_HOME="$PWD/serena-home"
z='{"session_id":"s3","hook_event_name":"PreToolUse","tool_name":"mcp__serena__find_symbol","tool_input":{},"permission_mode":"%s","cwd":"%s"}'
printf "$z" acceptEdits "$PWD" | serena-hooks auto-approve | grep -o '"permissionDecision": "allow"'
printf "$z" default "$PWD" | serena-hooks auto-approve | wc -c
# oczekiwane: "permissionDecision": "allow"
# oczekiwane: 0
```

### Sprzątanie stanu sesji i zdarzenie bez danych

```bash przepis
export SERENA_HOME="$PWD/serena-home"
printf '{"session_id":"s4","hook_event_name":"PreToolUse","tool_name":"Grep","tool_input":{},"cwd":"%s"}' "$PWD" | serena-hooks remind
ls serena-home/hook_data
printf '{"session_id":"s4","hook_event_name":"SessionEnd"}' | serena-hooks cleanup
ls serena-home/hook_data | wc -l
echo '' | serena-hooks remind > blad.txt 2>&1 || grep -o 'JSONDecodeError' blad.txt
# oczekiwane: s4
# oczekiwane: 0
# oczekiwane: JSONDecodeError
```

Bez zdarzenia na stdin polecenie kończy się wyjątkiem — w ustawieniach hooka zawsze przekazuj
zdarzenie (Danaco Code CLI robi to sam).

## Wzorzec wpięcia (dla właściciela)

```json
{"hooks": {
  "SessionStart": [{"hooks": [{"type": "command", "command": "/danaco-nexus/danaco-programs/bin/serena-hooks activate"}]}],
  "PreToolUse": [
    {"matcher": "Grep|Read", "hooks": [{"type": "command", "command": "/danaco-nexus/danaco-programs/bin/serena-hooks remind"}]},
    {"matcher": "mcp__serena__.*", "hooks": [{"type": "command", "command": "/danaco-nexus/danaco-programs/bin/serena-hooks auto-approve"}]}
  ],
  "SessionEnd": [{"hooks": [{"type": "command", "command": "/danaco-nexus/danaco-programs/bin/serena-hooks cleanup"}]}]
}}
```

Używaj ścieżki nakładki: tylko ona ustawia `SERENA_HOME` poza zamkniętym katalogiem domowym.
Hooki mają sens tylko w sesji, w której serwer MCP Sereny jest podłączony — inaczej `remind`
odmawia `Grep`, a agent nie ma czym go zastąpić.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| co trzecie `Grep` albo `Read` odrzucone | `remind` liczy serię bez narzędzi symbolicznych | użyj `find_symbol` lub `find_referencing_symbols`; albo ponów — licznik się wyzerował |
| `JSONDecodeError` albo `ValueError` | brak zdarzenia albo `session_id` na stdin | uruchamiaj tylko jako hook albo z pełnym JSON |
| `auto-approve` nic nie wypisuje | tryb uprawnień inny niż `acceptEdits` lub `auto` | zamierzone — wtedy decyduje użytkownik |
| `Permission denied` w `~/.serena` | binarka ze środowiska zamiast nakładki | `/danaco-nexus/danaco-programs/bin/serena-hooks` |
| pliki `hook_data/<sesja>` rosną | brak hooka `cleanup` | dodaj `SessionEnd` → `cleanup` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `serena-hooks` · danaco-id-0878 · plik `SKILL.md`
