---
name: jinfo
description: "Odczytuje flagi i właściwości systemowe działającej JVM (rzeczywiste -Xmx, wybrany GC, -D aplikacji, katalog roboczy, kodowanie) i zmienia w locie flagi zarządzalne, np. włącza zrzut sterty przy OutOfMemoryError bez restartu (jinfo z JDK 21.0.12.1 Temurin, Attach API). Używaj zawsze, gdy pada „z jakimi flagami działa ta JVM”, „ile ma -Xmx”, „jaki GC”, „jaka właściwość -D jest ustawiona”, „włącz HeapDumpOnOutOfMemoryError bez restartu”, także gdy użytkownik nie wymienia jinfo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jinfo, JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0749
  program: jinfo
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1+1"
---

# jinfo — flagi i właściwości działającej JVM

`jinfo` pokazuje, z czym JVM **faktycznie** działa: także wartości wyliczone przez ergonomię
(sterta, liczba wątków GC), których nie ma w wierszu poleceń. Dołącza się przez Attach API do
JVM tego samego konta (PID z `jps -l`).

## Opcje

| Wywołanie | Co robi |
|---|---|
| `jinfo -flags <PID>` | wszystkie flagi różne od domyślnych + wiersz poleceń |
| `jinfo -flag MaxHeapSize <PID>` | jedna flaga (`-XX:MaxHeapSize=67108864`, w bajtach) |
| `jinfo -flag +HeapDumpOnOutOfMemoryError <PID>` | włączenie flagi logicznej (`-` wyłącza) |
| `jinfo -flag HeapDumpPath=/ścieżka <PID>` | ustawienie wartości flagi |
| `jinfo -sysprops <PID>` | właściwości systemowe (`-D…`, `user.dir`, `file.encoding`) |
| `jinfo <PID>` | flagi i właściwości razem |

## Co można zmienić w locie

Tylko flagi oznaczone `{manageable}`. Listę daje `jcmd <PID> VM.flags -all | grep manageable`;
w JDK 21 m.in. `HeapDumpOnOutOfMemoryError`, `HeapDumpPath`, `HeapDumpGzipLevel`,
`HeapDumpBeforeFullGC`, `HeapDumpAfterFullGC`, `PrintConcurrentLocks`, `MinHeapFreeRatio`,
`MaxHeapFreeRatio`, `SoftMaxHeapSize`. Sterty (`MaxHeapSize`), GC ani `-D` nie zmienisz —
wymagają restartu.

## Przepisy

Przepisy uruchamiają aplikację testową `pl.danaco.Magazyn` (`assets/Magazyn.java`) przez
`scripts/jvm-testowa.sh` i kończą ją przez `trap … EXIT`.

Rzeczywista sterta, wybrany GC i właściwości `-D` — tak sprawdzisz, czy usługa wystartowała
z oczekiwaną konfiguracją:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60 -Ddanaco.rola=magazyn)
trap 'kill $P 2>/dev/null || true' EXIT
jinfo -flag MaxHeapSize "$P"
jinfo -flag UseG1GC "$P"
jinfo -sysprops "$P" | grep -E '^(danaco.rola|file.encoding)='
# oczekiwane: -XX:MaxHeapSize=67108864
# oczekiwane: UseG1GC
# oczekiwane: danaco.rola=magazyn
# oczekiwane: file.encoding=UTF-8
```

Włączenie zrzutu sterty przy `OutOfMemoryError` w działającej usłudze, z katalogiem zrzutu poza
`~`. Ustawienie znika po restarcie — na stałe dopisz flagi do opcji startowych:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60)
trap 'kill $P 2>/dev/null || true' EXIT
jinfo -flag HeapDumpOnOutOfMemoryError "$P"
jinfo -flag +HeapDumpOnOutOfMemoryError "$P"
jinfo -flag HeapDumpPath="$PWD" "$P"
jinfo -flag HeapDumpOnOutOfMemoryError "$P"
jcmd "$P" VM.flags -all | grep -E '^ *bool HeapDumpOnOutOfMemoryError'
# oczekiwane: -XX:-HeapDumpOnOutOfMemoryError
# oczekiwane: -XX:+HeapDumpOnOutOfMemoryError
# oczekiwane: {manageable} {attach}
```

Flaga niezarządzalna (np. sterta) jest odrzucana wyjątkiem i kodem 1 — nie da się „podnieść
-Xmx” bez restartu:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60)
trap 'kill $P 2>/dev/null || true' EXIT
jinfo -flag MaxHeapSize=134217728 "$P" 2>&1 | head -1 || true
jinfo -flag MaxHeapSize=134217728 "$P" >/dev/null 2>&1 || echo "kod=$?"
# oczekiwane: flag 'MaxHeapSize' cannot be changed
# oczekiwane: kod=1
```

## Pułapki

- **Wartości w bajtach**: `MaxHeapSize=67108864` to 64 MB; przy zmianie podawaj liczbę bajtów.
- **Zmiana w locie nie przetrwa restartu** — dopisz flagę do jednostki usługi albo `JAVA_TOOL_OPTIONS`.
- **`HeapDumpPath`** wskazuj do `$TMPDIR` albo katalogu projektu; domyślnie zrzut trafia do
  katalogu roboczego procesu (`user.dir`), a `~` jest zamknięty do zapisu.
- Tylko JVM własnego konta; `-XX:+DisableAttachMechanism` blokuje jinfo.
- `-sysprops` pokazuje też wartości poufne przekazane przez `-D` (hasła, tokeny) — nie wklejaj
  wyniku w całości do raportu.

## Kiedy nie jinfo

- Te same dane i więcej — `jcmd <PID> VM.flags -all` (z pochodzeniem wartości: `{default}`,
  `{ergonomic}`, `{command line}`), `VM.system_properties`, `VM.command_line`.
- Wiersz poleceń bez dołączania do procesu — `jps -lmv`.
- Statystyki pamięci na żywo — `jstat`; zawartość sterty — `jmap`.

## Pliki paczki

- `scripts/jvm-testowa.sh` — kompiluje i uruchamia w tle aplikację testową z dodatkowymi opcjami
  JVM, wypisuje PID; użyj w przepisach i do ćwiczeń bez dotykania usług.
- `assets/Magazyn.java` — źródło aplikacji testowej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jinfo` · danaco-id-0749 · plik `SKILL.md`
