#!/usr/bin/python3
"""Serwer MCP (stdio) katalogu programów Danaco: /danaco-nexus/danaco-programs na danaco-nexus.

Źródła: registry/<kategoria>.json (wpisy narzędzi) i skills/<nazwa>/SKILL.md (pełne instrukcje); do zamknięcia zmiany
nazw serwer czyta też dawne `rejestr/` i `skille/` (nowa nazwa ma pierwszeństwo). Model dostaje krótką listę przy
wyszukiwaniu, a pełny opis dopiero przez `describe`.

Narzędzia: `search`, `describe`, `run`, `categories`, `list`, `vms`, `vm`. Dawne nazwy (`szukaj`, `opis`, `uruchom`,
`dzialy`, `lista`, `maszyny`, `maszyna`) i dawne parametry (`zapytanie`, `dzial`, `nazwa`, `pelny`, `polecenie`, `pliki`,
`wyniki_do`, `limit_s`, `zostaw`, `strefa`) są nadal wystawiane i przyjmowane jako aliasy, bo działające sesje mają je
w ustawieniach; alias zostaje do zamknięcia zmiany nazw.

Tryby (DANACO_PROGRAMS_MODE: local | remote, dawniej DANACO_PROGRAMY_TRYB: lokalny | zdalny; domyślnie po nazwie hosta):
- local (danaco-nexus): katalog z dysku, programy w PATH, `run` liczy lokalnie;
- remote (pozostałe serwery): katalog kopiowany z nexusa (rsync), `run` wysyła pliki na nexusa,
  liczy TAM jako to samo konto (klucz techniczny, Host danaco-nexus w ~/.ssh/config) i ściąga wyniki.
Przydział programów (DANACO_ASSIGNMENT, dawniej DANACO_PRZYDZIAL, patrz assignment.py): serwer pokazuje i uruchamia
tylko programy z przydziału miejsca; bez tej zmiennej widzi cały katalog.
Tylko biblioteka standardowa - działa na każdym serwerze z /usr/bin/python3.
"""
import json
import os
import pathlib
import re
import secrets
import shlex
import shutil
import socket
import subprocess
import sys
import threading
import time

import assignment
from assignment import category_key, fold

NEXUS = os.environ.get("DANACO_NEXUS_HOST", "danaco-nexus")
MODE_NAMES = {"lokalny": "local", "zdalny": "remote"}
_declared_mode = (os.environ.get("DANACO_PROGRAMS_MODE") or os.environ.get("DANACO_PROGRAMY_TRYB") or "").lower()
MODE = MODE_NAMES.get(_declared_mode, _declared_mode) or ("local" if socket.gethostname() == NEXUS else "remote")
LOCAL = MODE == "local"
NEXUS_CATALOG = "/danaco-nexus/danaco-programs/katalog"
_catalog_override = os.environ.get("DANACO_CATALOG") or os.environ.get("DANACO_KATALOG")
if LOCAL:
    CATALOG = pathlib.Path(_catalog_override or NEXUS_CATALOG)
else:
    _home_cache = pathlib.Path.home() / ".cache"
    # Konta usługowe mają katalog domowy tylko do odczytu: pamięć podręczna idzie wtedy do danaco-cache konta.
    _default_cache = _home_cache if (_home_cache.is_dir() or os.access(pathlib.Path.home(), os.W_OK)) \
        else pathlib.Path("/danaco-server/danaco-cache/accounts") / pathlib.Path.home().name / "cache"
    CATALOG = pathlib.Path(_catalog_override or
                           pathlib.Path(os.environ.get("XDG_CACHE_HOME", _default_cache)) / "danaco-programs" / "katalog")
# Nazwy w katalogu: pierwsza to obecna, druga to dawna (czytana, gdy obecnej jeszcze nie ma).
REGISTRY_NAMES = ("registry", "rejestr")
SKILLS_NAMES = ("skills", "skille")
VMS_NAMES = ("vms.json", "maszyny.json")  # generuje build_index.py z konfiguracji stref, WZORZEC-NARZEDZIA.md i skilli maszyn
CATEGORIES_NAMES = ("categories.json", "dzialy.json")
ALIASES_NAMES = ("aliases.json", "aliasy.json")
EXCHANGE = os.environ.get("DANACO_EXCHANGE_DIR", "/danaco-nexus/danaco-cache/system/programs-jobs")  # inna wartość tylko do prób; na nexusie: /danaco-nexus/danaco-cache/system/programs-jobs/<konto>/<serwer>/<zadanie>/{input,output} (pliki maszynowe, poza skrzynką danaco-cloud)
MAX_SKILL = 60000  # znaków SKILL.md zwracanych przez `describe`
MAX_OUTPUT = 4000  # znaków stdout/stderr zwracanych przez `run` (reszta w plikach wyjscie-*.txt katalogu wyników)
# Przy niskim MAX_MCP_OUTPUT_TOKENS sesji główną odpowiedź pozostałych narzędzi (wykaz kategorii, karta, skill) chroni własny
# limit wyniku narzędzia (anthropic/maxResultSizeChars); samo `run` zostaje pod globalnym limitem klienta.
RESULT_SIZE_CHARS = 100000
UNLIMITED_RESULT_TOOLS = {"search", "describe", "categories", "list", "vms", "vm",
                          "szukaj", "opis", "dzialy", "lista", "maszyny", "maszyna"}
# Każdy podproces dostaje stdin=DEVNULL: odziedziczone stdin to kanał JSON-RPC, a ssh czytałby z niego
# żądania nadchodzące w trakcie `run`, które nigdy nie dostałyby odpowiedzi.
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", "-o", "ServerAliveInterval=30"]
VERSION = "2.0.0"
ASSIGNMENT = assignment.from_environment()

# Dawne nazwy poleceń, skilli i stref -> obecne (i odwrotnie). Wpis katalogu `aliases.json` ma pierwszeństwo; ta tabela
# pozwala `describe` i `vm` przyjąć dawną nazwę, zanim katalog zostanie przemianowany (ten sam zestaw ma hook obowiązku opisu).
EQUIVALENT_NAMES = (
    ("design-studio", "studio-projektowe"),
    ("design-studio-graphics", "studio-projektowe-grafika"),
    ("design-studio-3d", "studio-projektowe-3d"),
    ("design-studio-video", "studio-projektowe-film"),
    ("vm-windows", "maszyna-windows"),
    ("vm-linux", "maszyna-linux"),
    ("vm-design-studio", "maszyna-studio-projektowe"),
    ("vm-common", "maszyny-wirtualne"),
    ("danaco-vm", "danaco-srodowisko"),
    ("danaco-release-check", "danaco-bramka-wydania"),
    ("danaco-trash-fuse", "danaco-kosz-fuse"),
)
EQUIVALENTS = {a: b for a, b in EQUIVALENT_NAMES} | {b: a for a, b in EQUIVALENT_NAMES}


def equivalents(name: str) -> list[str]:
    """Nazwa i jej odpowiednik z drugiego zestawu nazw (obecnego albo dawnego), jeśli istnieje."""
    return [name, EQUIVALENTS[name]] if name in EQUIVALENTS else [name]


def param(arg: dict, new: str, old: str, default=None):
    """Wartość parametru narzędzia pod nową nazwą albo, gdy jej brak, pod dawną."""
    if new in arg:
        return arg[new]
    return arg.get(old, default)


def catalog_path(names: tuple[str, ...]) -> pathlib.Path:
    """Pierwsza istniejąca ścieżka z listy nazw w katalogu (obecna przed dawną); gdy żadnej nie ma, obecna."""
    return next((CATALOG / n for n in names if (CATALOG / n).exists()), CATALOG / names[0])


def display_category(name: str) -> str:
    """Obecna nazwa kategorii: dawna polska nazwa (np. `kod`) jest pokazywana jako `code`."""
    return assignment.CATEGORY_RENAMES.get(fold(name), name)


WHERE_PROGRAMS = (
    "Na tym serwerze (nexus) polecenia uruchamiasz po nazwie w Bash albo przez `run`."
    if LOCAL else
    "Ten serwer NIE ma programów: uruchamiaj je narzędziem `run` - pliki wejściowe trafiają na nexusa "
    "do $INPUT_DIR, polecenie liczy się na nexusie w katalogu $OUTPUT_DIR, a wszystko z $OUTPUT_DIR wraca do `results_dir`."
)
INSTRUCTIONS_INTRO = (
    "Programy Danaco działają WYŁĄCZNIE na danaco-nexus (/danaco-nexus/danaco-programs). Katalog to drzewo: poniżej są wszystkie "
    "kategorie z opisem zawartości. Gdy zadanie dotyczy kategorii, otwórz ją narzędziem `list` (programy kategorii "
    "z krótkim opisem). Przed pierwszym użyciem programu w sesji obowiązkowo przeczytaj `describe` (opis szczegółowy "
    "i skill) - bez tego uruchomienie programu jest blokowane; dotyczy to każdego programu w poleceniu, także "
    "podstawowych z pułapkami tego serwera (grep, sed, find, rm, git, ssh), więc sprawdź polecenie przed wysłaniem. "
    "Wyjątek: proste narzędzia o oczywistym działaniu (ls, cat, wc, sort i podobne) mają skill opcjonalny - "
    "`list` i `describe` oznaczają je „[skill opcjonalny]”, a ich `describe` czytasz tylko w razie potrzeby. Skill wspólny dla kilku "
    "programów czytasz raz: dla kolejnych programów z tym samym skillem wystarczy `describe` z full=false. "
    "Zanim cokolwiek zainstalujesz albo uznasz, że narzędzia brak, otwórz właściwą kategorię. "
    + WHERE_PROGRAMS +
    " Dawne nazwy narzędzi (`szukaj`, `opis`, `uruchom`, `dzialy`, `lista`, `maszyny`, `maszyna`) i parametrów są "
    "nadal przyjmowane do zamknięcia zmiany nazw; używaj nowych."
)


def sync_catalog(force: bool = False) -> str:
    """Tryb remote: kopia katalogu z nexusa (co najwyżej raz na 10 minut); kopiuje obecne i dawne nazwy plików."""
    if LOCAL:
        return ""
    stamp = CATALOG / ".synced"
    try:
        if not force and time.time() - stamp.stat().st_mtime < 600:
            return ""
    except OSError:
        pass
    CATALOG.mkdir(parents=True, exist_ok=True)
    includes = []
    for name in REGISTRY_NAMES:
        includes.append(f"--include=/{name}/***")
    for name in (*VMS_NAMES, *CATEGORIES_NAMES, *ALIASES_NAMES):
        includes.append(f"--include=/{name}")
    for name in SKILLS_NAMES:
        includes += [f"--include=/{name}/", f"--include=/{name}/*/", f"--include=/{name}/*/SKILL.md",
                     f"--include=/{name}/*/references/***"]
    result = subprocess.run(
        ["rsync", "-a", "--delete", "-e", " ".join(SSH), *includes, "--exclude=*",
         f"{NEXUS}:{NEXUS_CATALOG}/", f"{CATALOG}/"],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300)
    if result.returncode != 0:
        return f"(uwaga: nie udało się odświeżyć katalogu z {NEXUS}: {result.stderr.strip()[-300:]})"
    stamp.touch()
    return ""


def frontmatter(path: pathlib.Path) -> dict:
    try:
        text = path.read_text(errors="replace")
    except OSError:
        return {}
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    result = {}
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if m:
            result[m.group(1)] = m.group(2).strip().strip('"')
    return result


INDEX_LOCK = threading.RLock()
OUTPUT_LOCK = threading.Lock()
TOOL_THREADS: list[threading.Thread] = []


def entry_name(entry: dict) -> str:
    return entry.get("command") or entry.get("polecenie") or ""


def entry_category(entry: dict, data: dict) -> str:
    return (entry.get("category") or entry.get("kategoria") or entry.get("dzial") or data.get("category")
            or data.get("kategoria") or data.get("dzial") or "inne")


class Index:
    def __init__(self):
        self.stamp = 0.0
        self.full_entries: dict[str, dict] = {}  # cały katalog; `entries` to część objęta przydziałem
        self.aliases: dict[str, str] = {}  # nazwa wrappera -> pozycja główna katalogu
        self.entries: dict[str, dict] = {}
        self.skills: dict[str, dict] = {}
        self.categories: dict[str, dict] = {}
        self.warning = ""
        self.linked_skills: set[str] = set()
        self.hidden_skills: set[str] = set()

    def current_stamp(self) -> float:
        # Czas katalogów nie zmienia się przy edycji istniejących plików (rsync -a przenosi go z nexusa),
        # więc liczy się najnowszy z: katalogi, pliki rejestru *.json i SKILL.md skilli.
        newest = 0.0
        registry, skills = catalog_path(REGISTRY_NAMES), catalog_path(SKILLS_NAMES)
        for path in (registry, skills, catalog_path(ALIASES_NAMES), catalog_path(CATEGORIES_NAMES),
                     *registry.glob("*.json"), *skills.glob("*/SKILL.md")):
            try:
                newest = max(newest, path.stat().st_mtime)
            except OSError:
                pass
        return newest

    def refresh(self):
        with INDEX_LOCK:
            self._refresh()

    def _refresh(self):
        self.warning = sync_catalog()
        if self.full_entries and self.current_stamp() <= self.stamp:
            return
        full_entries, entries, categories = {}, {}, {}
        for file in sorted(catalog_path(REGISTRY_NAMES).glob("*.json")):
            try:
                data = json.loads(file.read_text())
            except (OSError, ValueError):
                continue
            for entry in data.get("tools") or data.get("narzedzia") or []:
                name = entry_name(entry)
                if not name:
                    continue
                category = display_category(entry_category(entry, data))
                entry = dict(entry, _category=category)
                full_entries[name] = entry
                if not ASSIGNMENT.allows(name, category):
                    continue
                entries[name] = entry
                item = categories.setdefault(category, {"description": data.get("category_description") or data.get("opis_dzialu", ""),
                                                        "count": 0})
                item["count"] += 1
        descriptions_file = catalog_path(CATEGORIES_NAMES)
        if descriptions_file.exists():
            try:
                for name, description in json.loads(descriptions_file.read_text()).items():
                    name = display_category(name)
                    if ASSIGNMENT.restricts and name not in categories:
                        continue
                    categories.setdefault(name, {"count": 0})["description"] = description
            except ValueError:
                pass
        aliases = {alias: name for name, e in full_entries.items() for alias in (e.get("aliases") or e.get("aliasy") or [])}
        try:
            data = json.loads(catalog_path(ALIASES_NAMES).read_text())
            for alias, alias_data in (data.get("aliases") or data.get("aliasy") or {}).items():
                if alias_data.get("alias_of") in full_entries:
                    aliases[alias] = alias_data["alias_of"]
        except (OSError, ValueError, AttributeError):
            pass
        skills = {}
        skills_dir = catalog_path(SKILLS_NAMES)
        if skills_dir.is_dir():
            for directory in sorted(skills_dir.iterdir()):
                file = directory / "SKILL.md"
                if file.is_file():
                    meta = frontmatter(file)
                    skills[directory.name] = {"name": directory.name, "description": meta.get("description", ""), "file": str(file)}
        self.full_entries, self.entries, self.skills, self.categories, self.aliases = full_entries, entries, skills, categories, aliases
        self.linked_skills = {self.entry_skill(n) for n in full_entries} - {None}
        available = {self.entry_skill(n) for n in entries} - {None}
        self.hidden_skills = self.linked_skills - available
        self.stamp = self.current_stamp()

    def entry_skill(self, name: str) -> str | None:
        entry = self.full_entries.get(name, {})
        for candidate in (entry.get("skill"), name):
            if candidate and candidate in self.skills:
                return candidate
        return None

    def resolve_name(self, name: str) -> str:
        """Nazwa pozycji katalogu: dokładna, wrapper (alias) albo odpowiednik z drugiego zestawu nazw."""
        for candidate in equivalents(name):
            if candidate in self.entries:
                return candidate
            if self.aliases.get(candidate) in self.entries:
                return self.aliases[candidate]
        return name

    def resolve_skill(self, name: str) -> str:
        return next((c for c in equivalents(name) if c in self.skills), name)

    def search(self, query: str, category: str | None, limit: int) -> list[tuple[int, str, str, str, str]]:
        self.refresh()
        words = [w for w in re.split(r"\s+", fold(query)) if w]
        results = []
        for name, entry in self.entries.items():
            if category and category_key(entry["_category"]) != category_key(category):
                continue
            n = fold(name)
            fields = {
                "when": fold(" ".join(entry.get("kiedy_uzywac") or entry.get("when_to_use") or [])),
                "purpose": fold(entry.get("do_czego", "") or entry.get("purpose", "")),
                "category": fold(entry["_category"]),
                "skill": fold(self.skills.get(self.entry_skill(name) or "", {}).get("description", "")),
            }
            points = 0
            for w in words:
                if w == n:
                    points += 100
                elif n.startswith(w):
                    points += 40
                elif w in n:
                    points += 20
                points += (8 * (w in fields["when"]) + 5 * (w in fields["purpose"]) + 5 * (w in fields["category"])
                           + 3 * (w in fields["skill"]))
            if words and all(w in n or any(w in v for v in fields.values()) for w in words):
                points += 15
            if points:
                results.append((points, name, entry["_category"], entry.get("do_czego", "") or entry.get("purpose", ""), "command"))
        if not category:
            for name, skill in self.skills.items():
                if name in self.full_entries or name in self.linked_skills:
                    continue
                n, description = fold(name), fold(skill["description"])
                points = sum(30 * (w in n) + 4 * (w in description) for w in words)
                if points:
                    results.append((points, name, "skill", skill["description"][:300], "skill"))
        results.sort(key=lambda r: (-r[0], r[1]))
        return results[:limit]


INDEX = Index()


def with_warning(text: str) -> str:
    """Dokleja ostrzeżenie o nieudanej synchronizacji katalogu z nexusem (tryb remote)."""
    return f"{INDEX.warning}\n{text}" if INDEX.warning else text


def tool_search(arg: dict) -> str:
    query = str(param(arg, "query", "zapytanie", "")).strip()
    if not query:
        return "Podaj `query` (np. „wideo av1”, „pdf ocr”, „sprawdz dostępność wcag”)."
    limit = max(1, min(int(arg.get("limit", 15)), 60))
    results = INDEX.search(query, param(arg, "category", "dzial"), limit)
    if not results:
        return with_warning(f"Brak wyników dla „{query}”. Spróbuj synonimu albo `categories` i `list`.")
    lines = [f"Wyniki dla „{query}” ({len(results)}); szczegóły: narzędzie `describe`."]
    for _, name, category, description, kind in results:
        if kind == "skill":
            lines.append(f"- {name} [skill]: {description}")
        else:
            mark = " (+skill)" if INDEX.entry_skill(name) else ""
            if INDEX.entries[name].get("skill_opcjonalny", INDEX.entries[name].get("skill_optional")) is True:
                mark += " [skill opcjonalny]"
            lines.append(f"- {name}{mark} [{category}]: {description}")
    return with_warning("\n".join(lines))


def tool_describe(arg: dict) -> str:
    INDEX.refresh()
    requested = str(param(arg, "name", "nazwa", "")).strip()
    name = INDEX.resolve_name(requested)
    entry = INDEX.entries.get(name)
    skill = INDEX.skills.get(INDEX.entry_skill(name) or name) if entry else INDEX.skills.get(INDEX.resolve_skill(requested))
    if skill and skill["name"] in INDEX.hidden_skills:
        skill = None
    if not entry and not skill:
        similar = [r[1] for r in INDEX.search(requested, None, 8)]
        return f"Nie znam „{requested}”. Podobne: {', '.join(similar) or 'brak'}."
    parts = []
    if name != requested and entry:
        parts.append(f"„{requested}” to dawna nazwa albo wrapper; opisuję „{name}”.")
    if entry and entry.get("skill_opcjonalny", entry.get("skill_optional")) is True:
        parts.append(f"[skill opcjonalny] {name} to proste narzędzie o oczywistym działaniu: przeczytanie opisu "
                     "i skilla nie jest warunkiem użycia programu.")
    if entry:
        shown = {k: v for k, v in entry.items() if k != "_category"}
        for key in ("category", "kategoria", "dzial"):
            if key in shown:
                shown[key] = entry["_category"]
        parts.append(json.dumps(shown, ensure_ascii=False, indent=2))
    if skill and param(arg, "full", "pelny", True):
        text = pathlib.Path(skill["file"]).read_text(errors="replace")
        if len(text) > MAX_SKILL:
            text = text[:MAX_SKILL] + f"\n\n[… ucięto; całość: {skill['file']}]"
        parts.append(f"--- SKILL: {skill['file']} ---\n{text}")
        references = pathlib.Path(skill["file"]).parent / "references"
        if references.is_dir():
            files = sorted(p.name for p in references.iterdir())
            if files:
                parts.append(f"Materiały dodatkowe ({references}): " + ", ".join(files))
    return "\n\n".join(parts)


def tool_categories(arg: dict) -> str:
    INDEX.refresh()
    lines = [f"Kategorie katalogu ({len(INDEX.entries)} poleceń, {len(INDEX.skills) - len(INDEX.hidden_skills)} skilli):"]
    for name, category in sorted(INDEX.categories.items(), key=lambda x: -x[1]["count"]):
        lines.append(f"- {name} ({category['count']}): {category.get('description', '')}".rstrip(": "))
    return "\n".join(lines)


def truncate(text: str, full_path: str = "") -> str:
    """Wyjście polecenia w odpowiedzi `run`: do MAX_OUTPUT znaków (początek i koniec), z ścieżką pliku z pełnym wyjściem."""
    if len(text) <= MAX_OUTPUT:
        return text
    head = MAX_OUTPUT * 3 // 8
    tail = MAX_OUTPUT - head
    where = f"; pełne wyjście: {full_path}" if full_path else ""
    return f"{text[:head]}\n[… ucięto {len(text) - MAX_OUTPUT} znaków{where}]\n{text[-tail:]}"


def save_output(results_dir: str, name: str, text: str) -> str:
    """Zapisuje pełne wyjście polecenia w katalogu wyników, gdy przekracza limit odpowiedzi; zwraca ścieżkę albo pusty napis."""
    if len(text) <= MAX_OUTPUT:
        return ""
    path = os.path.join(results_dir, name)
    try:
        with open(path, "w", encoding="utf-8", errors="replace") as file:
            file.write(text)
    except OSError:
        return ""
    return path


_NEXUS_ACCOUNT: str | None = None


def nexus_account() -> str | None:
    """Nazwa konta, jako które pracujemy na nexusie (katalog wymiany należy do niego); lokalnie - bieżące konto."""
    global _NEXUS_ACCOUNT
    if _NEXUS_ACCOUNT:
        return _NEXUS_ACCOUNT
    if LOCAL:
        import pwd
        _NEXUS_ACCOUNT = pwd.getpwuid(os.getuid()).pw_name
        return _NEXUS_ACCOUNT
    try:
        result = subprocess.run(SSH + [NEXUS, "id -un"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        if result.returncode == 0 and result.stdout.strip():
            _NEXUS_ACCOUNT = result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        pass
    return _NEXUS_ACCOUNT


def tool_run(arg: dict) -> str:
    command = str(param(arg, "command", "polecenie", "")).strip()
    if not command:
        return "Podaj `command` (np. „ffmpeg9 -i \"$INPUT_DIR/film.mov\" -c:v libsvtav1 film.mkv”)."
    INDEX.refresh()
    outside = ASSIGNMENT.outside_assignment(command, {n: e["_category"] for n, e in INDEX.full_entries.items()}, INDEX.aliases)
    if outside:
        return ("Polecenie używa programów spoza przydziału tego miejsca: " + ", ".join(outside) +
                ". Użyj programów z wykazu (`categories`, `list`, `search`).")
    files = [os.path.abspath(os.path.expanduser(p)) for p in (param(arg, "files", "pliki") or [])]
    missing = [p for p in files if not os.path.exists(p)]
    if missing:
        return "Nie ma plików: " + ", ".join(missing)
    timeout = max(10, min(int(param(arg, "timeout_s", "limit_s", 3600)), 86400))
    account = nexus_account()
    if not account:
        return f"Nie mogę połączyć się z {NEXUS} (ssh {NEXUS} id -un). Sprawdź klucz techniczny konta i ~/.ssh/config."
    job = time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(3)
    job_dir = f"{EXCHANGE}/{account}/{socket.gethostname()}/{job}"
    results_dir = os.path.abspath(os.path.expanduser(
        param(arg, "results_dir", "wyniki_do") or os.path.join(os.getcwd(), "nexus-results", job)))
    remote = not LOCAL
    start = time.time()

    def on_nexus(script: str, limit_s: int) -> subprocess.CompletedProcess:
        if remote:
            return subprocess.run(SSH + [NEXUS, "bash -lc " + shlex.quote(script)], stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, timeout=limit_s, errors="replace")
        return subprocess.run(["bash", "-lc", script], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              timeout=limit_s, errors="replace")

    # umask 077: katalogi konta i zadania zakłada to konto w wspólnym korzeniu (sticky), bez wglądu dla innych kont.
    prepared = on_nexus(f"umask 077 && mkdir -p {shlex.quote(job_dir)}/input {shlex.quote(job_dir)}/output", 60)
    if prepared.returncode != 0:
        return f"Nie mogę założyć katalogu zadania na {NEXUS}: {prepared.stderr.strip()[-500:]}"
    if files:
        if remote:
            sent = subprocess.run(["rsync", "-a", "-e", " ".join(SSH)] + files + [f"{NEXUS}:{job_dir}/input/"],
                                  stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
            if sent.returncode != 0:
                return f"Wysyłanie plików na {NEXUS} nie powiodło się: {sent.stderr.strip()[-800:]}"
        else:  # na nexusie wystarczą dowiązania - bez kopiowania dużych plików
            for p in files:
                os.symlink(p, os.path.join(job_dir, "input", os.path.basename(p.rstrip("/"))))
    # Do zamknięcia zmiany nazw ustawiane są oba zestawy zmiennych: skille katalogu używają jeszcze $WE i $WY.
    inp, out = f"{shlex.quote(job_dir)}/input", f"{shlex.quote(job_dir)}/output"
    script = (f"cd {out} && export INPUT_DIR={inp} OUTPUT_DIR={out} WE={inp} WY={out} "
              f"&& timeout {timeout} bash -c {shlex.quote(command)}")
    try:
        result = on_nexus(script, timeout + 120)
        code, stdout, stderr = result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        code, stdout, stderr = 124, "", f"przekroczono limit {timeout} s"
    os.makedirs(results_dir, exist_ok=True)
    if remote:
        fetched = subprocess.run(["rsync", "-a", "-e", " ".join(SSH), f"{NEXUS}:{job_dir}/output/", results_dir + "/"],
                                 stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=max(600, timeout))
    else:
        fetched = subprocess.run(["cp", "-a", f"{job_dir}/output/.", results_dir + "/"], stdin=subprocess.DEVNULL,
                                 capture_output=True, text=True)
    fetch_error = fetched.stderr.strip()[-500:] if fetched.returncode != 0 else ""
    if not param(arg, "keep", "zostaw") and not fetch_error:
        on_nexus(f"/usr/bin/rm -rf -- {shlex.quote(job_dir)}", 300)  # /usr/bin/rm: sprzątanie z pominięciem kosza
    stdout_path = save_output(results_dir, "wyjscie-stdout.txt", stdout)
    stderr_path = save_output(results_dir, "wyjscie-stderr.txt", stderr)
    fetched_files = sorted(p for p in pathlib.Path(results_dir).rglob("*") if p.is_file())
    size = sum(p.stat().st_size for p in fetched_files)
    parts = [f"Zadanie {job} na {NEXUS} ({'lokalnie' if not remote else 'zdalnie'}): kod wyjścia {code}, "
             f"czas {time.time() - start:.1f} s."]
    if stdout.strip():
        parts.append("--- stdout ---\n" + truncate(stdout, stdout_path))
    if stderr.strip():
        parts.append("--- stderr ---\n" + truncate(stderr, stderr_path))
    if fetch_error:
        parts.append(f"UWAGA: pobieranie wyników nie powiodło się ({fetch_error}); katalog zadania zostaje na {NEXUS}: {job_dir}")
    parts.append(f"Wyniki: {len(fetched_files)} plików, {size / 1e6:.1f} MB w {results_dir}" +
                 ("".join(f"\n- {p}" for p in fetched_files[:50])) + ("\n- …" if len(fetched_files) > 50 else ""))
    return "\n\n".join(parts)


def tool_list(arg: dict) -> str:
    INDEX.refresh()
    requested = param(arg, "category", "dzial", "")
    key = category_key(str(requested))
    entries = sorted((n, e) for n, e in INDEX.entries.items() if category_key(e["_category"]) == key)
    if not entries:
        return f"Nie ma kategorii „{requested}”. Dostępne: {', '.join(sorted(INDEX.categories))}."
    header = (f"Kategoria {display_category(str(requested))} ({len(entries)}); pełny opis i skill programu: narzędzie `describe` "
              "(obowiązkowy przed użyciem, poza programami oznaczonymi „[skill opcjonalny]”).")
    return "\n".join([header] + [f"- {n}{' [skill opcjonalny]' if e.get('skill_opcjonalny', e.get('skill_optional')) is True else ''}: "
                                 f"{e.get('opis_wykaz') or e.get('krotki_opis') or e.get('do_czego', '') or e.get('purpose', '')}"
                                 for n, e in entries])


VMS_INTRO = (
    "Maszyny wirtualne (pule vm-pool, polecenie `{command} <pula> <operacja>`): każda sesja startuje "
    "z czystego wzorca i po `stop` znika cała — wyniki pobierasz wcześniej; gniazda i kolejka z priorytetami "
    "({queue}). Szczegóły maszyny (programy we wzorcu i braki, dostęp, limity) daje narzędzie `vm`. "
    "Przed wejściem na maszynę (start i każda operacja poza `status`) obowiązkowo przeczytaj w tej sesji jej "
    "skill: `vm` (domyślnie ze skillem) albo `describe <skill>` — bez tego polecenie jest blokowane. "
    "Zasady wspólne wszystkich maszyn: skill `{common}`."
)


def vm_command(data: dict) -> str:
    """Polecenie klienta stref: `danaco-vm`, gdy jest zainstalowane (nowa nazwa), inaczej nazwa z wykazu maszyn."""
    declared = data.get("polecenie") or data.get("command") or "danaco-vm"
    if declared == "danaco-srodowisko" and (shutil.which("danaco-vm") or os.path.exists("/usr/local/bin/danaco-vm")):
        return "danaco-vm"
    return declared


def load_vms() -> dict:
    """Wykaz maszyn z vms.json (dawniej maszyny.json); klucze nowego zestawu (`vms`, `command`, `groups`, `wrapper`,
    `common_skill`, `queue`) są sprowadzane do dawnych. Pusty słownik, gdy katalog go nie ma."""
    try:
        data = json.loads(catalog_path(VMS_NAMES).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    machines = data.get("vms") if isinstance(data.get("vms"), dict) else data.get("maszyny")
    if not isinstance(machines, dict):
        return {}
    result = dict(data)
    result["maszyny"] = {z: dict(m, nakladka=param(m, "wrapper", "nakladka")) if isinstance(m, dict) else m
                         for z, m in machines.items()}
    result["polecenie"] = vm_command(data)
    result["grupy"] = data.get("groups") or data.get("grupy") or {}
    result["kolejka"] = data.get("queue") or data.get("kolejka") or []
    result["skill_ogolny"] = data.get("common_skill") or data.get("skill_ogolny", "")
    return result


def seconds_text(seconds) -> str:
    if not isinstance(seconds, int):
        return "?"
    if seconds % 3600 == 0:
        return f"{seconds // 3600} h"
    return f"{seconds // 60} min" if seconds % 60 == 0 else f"{seconds} s"


def vm_line(zone: str, m: dict) -> str:
    wrapper = f", wrapper `{m['nakladka']}`" if m.get("nakladka") else ""
    profiles = f", profile {', '.join(m['profile'])}" if m.get("profile") else ""
    return (f"- {zone} — {m.get('system', '')}, {m.get('gniazda', '?')} gniazda{profiles}, "
            f"skill `{m.get('skill')}`{wrapper}: {m.get('opis', '')}")


def group_line(name: str, zones: list[str], machines: dict) -> str:
    """Jeden wiersz dla stref wspólnej nazwy (np. design-studio): strefy z profilami, wspólny skill i opis."""
    m = machines[zones[0]]
    listing = "; ".join(f"{z}" + (f" (profile {', '.join(machines[z]['profile'])})" if machines[z].get("profile") else "")
                        for z in zones)
    return (f"- {name} — {m.get('system', '')}, pule: {listing}, po {m.get('gniazda', '?')} gniazda, "
            f"skill `{m.get('skill')}`: {m.get('opis', '')}")


def vms_listing(data: dict) -> str:
    """Zasady i wszystkie maszyny z jednym zdaniem opisu (instrukcje serwera i narzędzie `vms`); strefy
    wspólnej nazwy (pole `grupy`) tworzą jeden wiersz."""
    machines = data.get("maszyny") or {}
    if not machines:
        return ""
    in_group = {z: g for g, zones in (data.get("grupy") or {}).items() for z in zones if z in machines}
    lines, shown = [], set()
    for zone, m in machines.items():
        group = in_group.get(zone)
        if group is None:
            lines.append(vm_line(zone, m))
        elif group not in shown:
            shown.add(group)
            lines.append(group_line(group, [z for z in data["grupy"][group] if z in machines], machines))
    head = [VMS_INTRO.format(command=data.get("polecenie", "danaco-vm"), queue=" > ".join(data.get("kolejka") or []),
                             common=data.get("skill_ogolny", "")),
            "", f"Maszyny ({len(lines)}):"]
    return "\n".join(head + lines)


def vm_details(data: dict, zone: str) -> str:
    """Szczegółowy wykaz jednej maszyny: dostęp, zasoby, limity ról, programy we wzorcu i braki."""
    m = data["maszyny"][zone]
    command = data.get("polecenie", "danaco-vm")
    limits = m.get("limity") or {}
    lines = [f"Maszyna {zone} — {m.get('system', '')}", m.get("opis", ""), "",
             f"Dostęp (konta serwera): `{command} {zone} <operacja>`"
             + (f" albo wrapper `{m['nakladka']} <operacja>`" if m.get("nakladka") else "")
             + f"; Nexus: narzędzie `srodowisko` (strefa {zone}). Operacje i przebieg: skill `{m.get('skill')}`.",
             f"Gniazda: {m.get('gniazda')} ({'każde to jeden sandbox jednego projektu' if m.get('profile') else 'każde to osobna maszyna na warstwie nad wspólnym wzorcem'}; "
             f"rezerwa dla produkcji i admina: {limits.get('rezerwa', 0)}).",
             f"Zasoby maszyny: CPU {m.get('zasoby', {}).get('cpu')}"
             + (f", RAM do {m['zasoby']['ram']}" if m.get("zasoby", {}).get("ram") else "") + ".",
             f"Uprawnienia w maszynie (administrator, kończą się na granicy maszyny): {m.get('uprawnienia') or '?'}.",
             f"Limity: polecenie do {seconds_text(limits.get('polecenie_maks_s'))}, przesłanie do "
             f"{limits.get('przeslanie_maks_mb', '?')} MB, wyniki do {limits.get('wyniki_maks_mb', '?')} MB"
             + (f", program (przeslij-program) do {limits['program_maks_mb']} MB." if limits.get("program_maks_mb") else "."),
             "Role (kolejność w kolejce; gniazd naraz, sesja / bezczynność):"]
    for role, r in (m.get("limity_rol") or {}).items():
        lines.append(f"- {role}: {r.get('gniazda_maks')} gn., {seconds_text(r.get('sesja_maks_s'))} / "
                     f"{seconds_text(r.get('bezczynnosc_s'))}")
    template = m.get("wzorzec") or {}
    if template.get("narzedzia"):
        lines += ["", f"Programy we wzorcu i braki — {template.get('naglowek', '')}:", template["narzedzia"]]
    return "\n".join(lines)


def tool_vms(arg: dict) -> str:
    INDEX.refresh()
    text = vms_listing(load_vms())
    return with_warning(text or "Katalog nie ma wykazu maszyn (vms.json) — pule nie są tu opisane.")


def zones_named(data: dict, name: str) -> tuple[str, list[str]]:
    """Strefa o podanej nazwie albo strefy wspólnej nazwy (grupa, np. design-studio); nazwę można podać w obecnym
    albo dawnym brzmieniu. Zwraca nazwę zgodną z wykazem i listę stref (pusta, gdy nazwa nieznana)."""
    machines = data.get("maszyny") or {}
    for candidate in equivalents(name):
        if candidate in machines:
            return candidate, [candidate]
        zones = [z for z in (data.get("grupy") or {}).get(candidate, []) if z in machines]
        if zones:
            return candidate, zones
    return name, []


def group_details(data: dict, name: str, zones: list[str]) -> str:
    """Wspólna nazwa stref: wiersz każdej strefy (rodzaj, profile, gniazda), potem pełny wykaz pierwszej z nich."""
    machines = data["maszyny"]
    lines = [f"Wspólna nazwa `{name}` obejmuje pule:"]
    lines += [f"- {z}: {machines[z].get('rodzaj') or machines[z].get('system', '')}"
              + (f", profile {', '.join(machines[z]['profile'])}" if machines[z].get("profile") else "")
              + f", {machines[z].get('gniazda', '?')} gniazda" for z in zones]
    return "\n".join(lines + ["", vm_details(data, zones[0])])


def tool_vm(arg: dict) -> str:
    INDEX.refresh()
    data = load_vms()
    requested = str(arg.get("pool") or arg.get("zone") or arg.get("strefa") or "").strip().lower()
    name, zones = zones_named(data, requested)
    if not zones:
        available = [*(data.get("maszyny") or {}), *(data.get("grupy") or {})]
        return f"Nie ma maszyny „{requested}”. Dostępne: {', '.join(available) or 'brak'}."
    parts = [vm_details(data, name) if name in data["maszyny"] else group_details(data, name, zones)]
    skill = data["maszyny"][zones[0]].get("skill")
    file = INDEX.skills.get(INDEX.resolve_skill(str(skill)), {}).get("file") if skill else None
    path = pathlib.Path(file) if file else catalog_path(SKILLS_NAMES) / str(skill) / "SKILL.md"
    full = param(arg, "full", "pelny", True)
    if full and skill and path.is_file():
        parts.append(f"--- SKILL: {path} ---\n{path.read_text(errors='replace')[:MAX_SKILL]}")
    elif full:
        parts.append(f"(skill maszyny `{skill}` niedostępny w katalogu)")
    return with_warning("\n\n".join(parts))


# Dawne nazwy narzędzi (aliasy) mają dawny zestaw nazw parametrów w schemacie, żeby działające sesje wołały je tak jak dotąd.
def schema(properties: dict, required: list[str] | None = None) -> dict:
    result: dict = {"type": "object", "properties": properties}
    if required:
        result["required"] = required
    return result


SEARCH_TEXT = "Wyszukuje programy i skille serwera po temacie, zadaniu albo nazwie (np. „usuń tło ze zdjęcia”, „kodowanie av1”, „audyt wcag”). Zwraca krótką listę: polecenie, kategoria, do czego służy."
DESCRIBE_TEXT = "Opis szczegółowy programu i jego skill (SKILL.md z przykładami i pułapkami). Obowiązkowy przed pierwszym użyciem programu w sesji - bez niego uruchomienie programu jest blokowane; wyjątek: programy ze skillem opcjonalnym (oznaczenie „[skill opcjonalny]” w `list`)."
RUN_TEXT = "Uruchamia polecenie z programami Danaco NA danaco-nexus (tam jest cała moc obliczeniowa i wszystkie programy). Pliki z `files` trafiają do katalogu $INPUT_DIR, polecenie wykonuje się w katalogu $OUTPUT_DIR, a cała zawartość $OUTPUT_DIR wraca do `results_dir`. Przykład: command „ffmpeg9 -i \"$INPUT_DIR/film.mov\" -c:v libsvtav1 film.mkv”, files [\"/sciezka/film.mov\"]."
RUN_OLD_TEXT = "Uruchamia polecenie z programami Danaco NA danaco-nexus (tam jest cała moc obliczeniowa i wszystkie programy). Pliki z `pliki` trafiają do katalogu $WE, polecenie wykonuje się w katalogu $WY, a cała zawartość $WY wraca do `wyniki_do`. Przykład: polecenie „ffmpeg9 -i \"$WE/film.mov\" -c:v libsvtav1 film.mkv”, pliki [\"/sciezka/film.mov\"]."
CATEGORIES_TEXT = "Lista kategorii katalogu programów z liczbą poleceń i opisem kategorii."
LIST_TEXT = "Otwiera kategorię katalogu: wszystkie jej programy z krótkim opisem. Kategorie są w instrukcji tego serwera."
VMS_TEXT = "Wykaz maszyn wirtualnych (strefy: system, gniazda, skill maszyny, jedno zdanie opisu) i zasady wejścia na maszynę."
VM_TEXT = "Szczegółowy wykaz maszyny (programy we wzorcu i czego brakuje, dostęp, zasoby, limity ról) i jej skill (domyślnie). Skill maszyny jest obowiązkowy przed wejściem na nią - bez niego start i inne operacje poza `status` są blokowane."


def alias_text(new_name: str) -> str:
    return f"Dawna nazwa narzędzia `{new_name}` (alias do zamknięcia zmiany nazw; używaj `{new_name}`). "


TOOLS = {
    "search": (tool_search, SEARCH_TEXT, schema({
        "query": {"type": "string", "description": "Słowa kluczowe po polsku lub angielsku"},
        "category": {"type": "string", "description": "Opcjonalnie: zawęź do kategorii (patrz `categories`)"},
        "limit": {"type": "integer", "description": "Liczba wyników (domyślnie 15, maks. 60)"}}, ["query"])),
    "describe": (tool_describe, DESCRIBE_TEXT, schema({
        "name": {"type": "string", "description": "Dokładna nazwa polecenia albo skilla"},
        "full": {"type": "boolean", "description": "Dołącz SKILL.md (domyślnie tak)"}}, ["name"])),
    "run": (tool_run, RUN_TEXT, schema({
        "command": {"type": "string", "description": "Polecenie powłoki (bash) wykonywane na nexusie w $OUTPUT_DIR; wejście czytaj z $INPUT_DIR"},
        "files": {"type": "array", "items": {"type": "string"}, "description": "Lokalne pliki lub katalogi do wysłania do $INPUT_DIR"},
        "results_dir": {"type": "string", "description": "Lokalny katalog na wyniki (domyślnie ./nexus-results/<zadanie>)"},
        "timeout_s": {"type": "integer", "description": "Limit czasu w sekundach (domyślnie 3600, maks. 86400)"},
        "keep": {"type": "boolean", "description": "Nie usuwaj katalogu zadania na nexusie po pobraniu wyników"}}, ["command"])),
    "categories": (tool_categories, CATEGORIES_TEXT, schema({})),
    "list": (tool_list, LIST_TEXT, schema({
        "category": {"type": "string", "description": "Nazwa kategorii z `categories`"}}, ["category"])),
    "vms": (tool_vms, VMS_TEXT, schema({})),
    "vm": (tool_vm, VM_TEXT, schema({
        "pool": {"type": "string", "description": "Pula z wykazu maszyn (np. windows, android, linux) albo wspólna nazwa stref (design-studio)"},
        "full": {"type": "boolean", "description": "Dołącz skill maszyny (domyślnie tak; false = sam wykaz)"}}, ["pool"])),
    # Aliasy: dawne nazwy narzędzi i dawne nazwy parametrów (do zamknięcia zmiany nazw).
    "szukaj": (tool_search, alias_text("search") + SEARCH_TEXT, schema({
        "zapytanie": {"type": "string", "description": "Słowa kluczowe po polsku lub angielsku"},
        "dzial": {"type": "string", "description": "Opcjonalnie: zawęź do kategorii (patrz `dzialy`)"},
        "limit": {"type": "integer", "description": "Liczba wyników (domyślnie 15, maks. 60)"}}, ["zapytanie"])),
    "opis": (tool_describe, alias_text("describe") + DESCRIBE_TEXT, schema({
        "nazwa": {"type": "string", "description": "Dokładna nazwa polecenia albo skilla"},
        "pelny": {"type": "boolean", "description": "Dołącz SKILL.md (domyślnie tak)"}}, ["nazwa"])),
    "uruchom": (tool_run, alias_text("run") + RUN_OLD_TEXT, schema({
        "polecenie": {"type": "string", "description": "Polecenie powłoki (bash) wykonywane na nexusie w $WY; wejście czytaj z $WE"},
        "pliki": {"type": "array", "items": {"type": "string"}, "description": "Lokalne pliki lub katalogi do wysłania do $WE"},
        "wyniki_do": {"type": "string", "description": "Lokalny katalog na wyniki (domyślnie ./nexus-results/<zadanie>)"},
        "limit_s": {"type": "integer", "description": "Limit czasu w sekundach (domyślnie 3600, maks. 86400)"},
        "zostaw": {"type": "boolean", "description": "Nie usuwaj katalogu zadania na nexusie po pobraniu wyników"}}, ["polecenie"])),
    "dzialy": (tool_categories, alias_text("categories") + CATEGORIES_TEXT, schema({})),
    "lista": (tool_list, alias_text("list") + LIST_TEXT, schema({
        "dzial": {"type": "string", "description": "Nazwa kategorii z `dzialy`"}}, ["dzial"])),
    "maszyny": (tool_vms, alias_text("vms") + VMS_TEXT, schema({})),
    "maszyna": (tool_vm, alias_text("vm") + VM_TEXT, schema({
        "strefa": {"type": "string", "description": "Strefa z wykazu maszyn (np. windows, android, linux) albo wspólna nazwa stref (studio-projektowe)"},
        "pelny": {"type": "boolean", "description": "Dołącz skill maszyny (domyślnie tak; false = sam wykaz)"}}, ["strefa"])),
}


def instructions() -> str:
    """Zasady, kategorie objęte przydziałem i wszystkie maszyny z jednym zdaniem opisu; szczegóły niosą narzędzia."""
    INDEX.refresh()
    lines = [INSTRUCTIONS_INTRO]
    if ASSIGNMENT.error:
        lines += ["", f"UWAGA: przydział programów tego miejsca jest nieczytelny ({ASSIGNMENT.error}), więc katalog jest pusty."]
    elif ASSIGNMENT.restricts:
        lines += ["", "Katalog jest ograniczony przydziałem programów tego miejsca: poniższy wykaz zawiera tylko programy "
                  "z przydziału, a `run` nie wykona innych."]
    lines += ["", f"Kategorie ({len(INDEX.categories)}, razem {len(INDEX.entries)} programów):"]
    for name, category in sorted(INDEX.categories.items()):
        lines.append(f"- {name} ({category['count']}): {category.get('description', '')}".rstrip(": "))
    vms = vms_listing(load_vms())
    if vms:
        lines += ["", vms]
    return "\n".join(lines)


def respond(id_, result=None, error=None):
    message = {"jsonrpc": "2.0", "id": id_}
    if error:
        message["error"] = error
    else:
        message["result"] = result
    with OUTPUT_LOCK:
        sys.stdout.write(json.dumps(message, ensure_ascii=False) + "\n")
        sys.stdout.flush()


def call_tool(id_, name: str, arg: dict):
    try:
        text = TOOLS[name][0](arg)
        respond(id_, {"content": [{"type": "text", "text": text}], "isError": False})
    except Exception as error:  # błąd narzędzia wraca do modelu, serwer działa dalej
        respond(id_, {"content": [{"type": "text", "text": f"Błąd: {error}"}], "isError": True})


def handle(message: dict):
    method, id_ = message.get("method"), message.get("id")
    if id_ is None:
        return  # powiadomienia (notifications/initialized, cancelled) nie mają odpowiedzi
    if method == "initialize":
        version = (message.get("params") or {}).get("protocolVersion") or "2025-06-18"
        respond(id_, {
            "protocolVersion": version,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "danaco-programs", "version": VERSION},
            "instructions": instructions(),
        })
    elif method == "ping":
        respond(id_, {})
    elif method == "tools/list":
        respond(id_, {"tools": [
            dict({"name": n, "description": d, "inputSchema": s},
                 **({"_meta": {"anthropic/maxResultSizeChars": RESULT_SIZE_CHARS}} if n in UNLIMITED_RESULT_TOOLS else {}))
            for n, (_, d, s) in TOOLS.items()
        ]})
    elif method == "tools/call":
        params = message.get("params") or {}
        name = params.get("name")
        if name not in TOOLS:
            respond(id_, error={"code": -32602, "message": f"Nieznane narzędzie: {name}"})
            return
        # Osobny wątek: jedna sesja z kilkoma agentami nie czeka na cudzy długi `run`.
        thread = threading.Thread(target=call_tool, args=(id_, name, params.get("arguments") or {}), daemon=True)
        TOOL_THREADS[:] = [t for t in TOOL_THREADS if t.is_alive()]
        TOOL_THREADS.append(thread)
        thread.start()
    else:
        respond(id_, error={"code": -32601, "message": f"Nieobsługiwana metoda: {method}"})


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except ValueError:
            respond(None, error={"code": -32700, "message": "Niepoprawny JSON"})
            continue
        for item in (message if isinstance(message, list) else [message]):
            handle(item)
    # Koniec wejścia nie gubi odpowiedzi narzędzi: wątki demoniczne zginęłyby razem z procesem.
    for thread in list(TOOL_THREADS):
        thread.join()


if __name__ == "__main__":
    main()
