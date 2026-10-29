#!/usr/bin/python3
"""Serwer MCP (stdio) katalogu programów Danaco: /danaco-nexus/danaco-programs na danaco-nexus.

Źródła: registry/<kategoria>.json (wpisy narzędzi), skills/<nazwa>/SKILL.md (pełne instrukcje), categories.json, aliases.json,
vms.json. Narzędzia (nazwy w TOOL_NAMES): `danaco_programs_search`, `danaco_programs_catalog`, `danaco_programs_describe`,
`danaco_programs_run`, `danaco_vm_catalog`. Schematy wejścia są płaskie i nie dopuszczają pól spoza schematu; `run` zwraca
też `structuredContent` zgodny z RUN_OUTPUT_SCHEMA.

Ujawnianie katalogu w trzech etapach:
1. instrukcja serwera: wykaz kategorii, najwyżej GROUP_LIMIT znaków opisu na kategorię;
2. katalog z polem category: programy kategorii, najwyżej LIST_LIMIT znaków na program;
3. karta programu: opis najwyżej DESCRIBE_LIMIT znaków i skill.
Wynik narzędzia nie przekracza RESULT_LIMIT znaków; nadwyżka leży w pliku, którego ścieżkę podaje odpowiedź.

Tryby (DANACO_PROGRAMS_MODE: local | remote; domyślnie po nazwie hosta):
- local (danaco-nexus): katalog z dysku, programy w PATH, `run` liczy lokalnie;
- remote (pozostałe serwery): katalog kopiowany z nexusa (rsync), `run` wysyła pliki na nexusa i liczy tam jako to samo konto.
Przydział programów (DANACO_ASSIGNMENT, patrz assignment.py): serwer pokazuje i uruchamia tylko programy z przydziału profilu.
Środowisko procesu i poleceń pochodzi z listy dozwolonej (mcp_environment.py). Tylko biblioteka standardowa.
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

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

import assignment  # noqa: E402
import mcp_environment  # noqa: E402
from assignment import category_key, fold  # noqa: E402

NEXUS = os.environ.get("DANACO_NEXUS_HOST", "danaco-nexus")
MODE = (os.environ.get("DANACO_PROGRAMS_MODE") or "").lower() or ("local" if socket.gethostname() == NEXUS else "remote")
LOCAL = MODE == "local"
NEXUS_CATALOG = "/danaco-nexus/danaco-programs/catalog"
_catalog_override = os.environ.get("DANACO_CATALOG")
if LOCAL:
    CATALOG = pathlib.Path(_catalog_override or NEXUS_CATALOG)
else:
    _home_cache = pathlib.Path.home() / ".cache"
    _default_cache = _home_cache if (_home_cache.is_dir() or os.access(pathlib.Path.home(), os.W_OK)) \
        else pathlib.Path("/danaco-server/danaco-cache/accounts") / pathlib.Path.home().name / "cache"
    CATALOG = pathlib.Path(_catalog_override or
                           pathlib.Path(os.environ.get("XDG_CACHE_HOME", _default_cache)) / "danaco-programs" / "catalog")
REGISTRY_DIR, SKILLS_DIR = "registry", "skills"
VMS_FILE, CATEGORIES_FILE, ALIASES_FILE = "vms.json", "categories.json", "aliases.json"
EXCHANGE = os.environ.get("DANACO_EXCHANGE_DIR", "/danaco-nexus/danaco-cache/system/programs-jobs")
GROUP_LIMIT = 500  # etap 1: znaków opisu kategorii w instrukcji serwera
LIST_LIMIT = 250  # etap 2: znaków opisu programu w `list` i `search`
DESCRIBE_LIMIT = 1500  # etap 3: znaków opisu programu w `describe`
RESULT_LIMIT = 10000  # znaków wyniku narzędzia (MAX_MCP_OUTPUT_TOKENS=4000); reszta w pliku
MAX_OUTPUT = 4000  # znaków stdout i stderr w odpowiedzi `run` (reszta w plikach output-*.txt katalogu wyników)
SKILL_MARGIN = 700  # znaków zapasu na nagłówek skilla, wskazanie pliku i wykaz materiałów dodatkowych
MAX_RESULT_FILES = 20  # plików wyszczególnionych w odpowiedzi `run`
OVERFLOW_KEEP_S = 2 * 86400
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", "-o", "ServerAliveInterval=30"]
VERSION = "3.0.0"
ASSIGNMENT = assignment.from_environment()
INDEX_LOCK = threading.RLock()
OUTPUT_LOCK = threading.Lock()
TOOL_THREADS: list[threading.Thread] = []


def command_env(**extra: str) -> dict[str, str]:
    """Środowisko podprocesów: lista dozwolona, bez zmiennych niosących poświadczenia."""
    return mcp_environment.command_environment(**extra)


def catalog_path(name: str) -> pathlib.Path:
    return CATALOG / name


def clip(text: str, limit: int) -> str:
    """Tekst w jednym wierszu, najwyżej `limit` znaków (ucięcie na granicy słowa, z wielokropkiem)."""
    flat = " ".join(str(text or "").split())
    if len(flat) <= limit:
        return flat
    cut = flat[: max(limit - 1, 1)]
    return cut[: cut.rfind(" ")].rstrip(" ,;:—-") + "…" if " " in cut[limit // 2:] else cut + "…"


def overflow_dir() -> pathlib.Path:
    base = os.environ.get("TMPDIR") or str(pathlib.Path.home() / ".cache")
    directory = pathlib.Path(base) / "danaco-programs-results"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    return directory


def store_overflow(label: str, text: str) -> str:
    """Zapisuje pełną treść wyniku w pliku (0600) i zwraca jego ścieżkę; pusty napis, gdy zapis się nie powiódł."""
    try:
        directory = overflow_dir()
        now = time.time()
        for old in directory.glob("*.txt"):
            if now - old.stat().st_mtime > OVERFLOW_KEEP_S:
                old.unlink(missing_ok=True)
        path = directory / f"{label}-{time.strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(2)}.txt"
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(text)
        return str(path)
    except OSError:
        return ""


def deliver(text: str, label: str) -> str:
    """Wynik narzędzia w granicach RESULT_LIMIT; dłuższy zapisany w całości w pliku, odpowiedź podaje jego ścieżkę."""
    if len(text) <= RESULT_LIMIT:
        return text
    cut = text[:RESULT_LIMIT]
    cut = cut[: cut.rfind("\n")] if "\n" in cut[RESULT_LIMIT // 2:] else cut
    path = store_overflow(label, text)
    where = f"pełna treść: {path} (odczytaj plik narzędziem Read)" if path else "pełnej treści nie zapisano"
    return f"{cut}\n[… pokazano {len(cut)} z {len(text)} znaków; {where}]"


WHERE_PROGRAMS = (
    "Na tym serwerze (danaco-nexus) programy uruchamia się po nazwie w Bash albo narzędziem {run}."
    if LOCAL else
    "Ten serwer nie ma programów: uruchamia je narzędzie {run}. Pliki wejściowe trafiają na danaco-nexus do $INPUT_DIR, "
    "polecenie wykonuje się tam w katalogu $OUTPUT_DIR, a zawartość $OUTPUT_DIR wraca do `results_dir`."
)
INSTRUCTIONS_INTRO = (
    "Programy Danaco działają wyłącznie na danaco-nexus (/danaco-nexus/danaco-programs). Katalog ma trzy poziomy: poniżej są "
    "kategorie z opisem zawartości; {catalog} z polem category otwiera kategorię (programy z krótkim opisem); {describe} daje "
    "kartę programu i skill. Przed pierwszym użyciem programu w sesji obowiązkowo należy odczytać {describe} (karta i skill); "
    "bez tego uruchomienie programu jest blokowane. Dotyczy to każdego programu w poleceniu, także podstawowych z pułapkami "
    "tego serwera (grep, sed, find, rm, git, ssh), dlatego polecenie należy sprawdzić przed wysłaniem. Wyjątek: proste "
    "narzędzia o oczywistym działaniu (ls, cat, wc, sort i podobne) mają skill opcjonalny; {catalog} i {describe} oznaczają je "
    "„[skill opcjonalny]”, a ich kartę odczytuje się tylko w razie potrzeby. Skill wspólny kilku programów odczytuje się raz: "
    "dla kolejnych programów z tym skillem wystarczy {describe} z include_skill równym false. Przed instalacją albo uznaniem, "
    "że programu brak, należy otworzyć właściwą kategorię. " + WHERE_PROGRAMS
)


def sync_catalog(force: bool = False) -> str:
    """Tryb remote: kopia katalogu z nexusa (co najwyżej raz na 10 minut)."""
    if LOCAL:
        return ""
    stamp = CATALOG / ".synced"
    try:
        if not force and time.time() - stamp.stat().st_mtime < 600:
            return ""
    except OSError:
        pass
    CATALOG.mkdir(parents=True, exist_ok=True)
    includes = [f"--include=/{REGISTRY_DIR}/***", f"--include=/{VMS_FILE}", f"--include=/{CATEGORIES_FILE}",
                f"--include=/{ALIASES_FILE}", f"--include=/{SKILLS_DIR}/", f"--include=/{SKILLS_DIR}/*/",
                f"--include=/{SKILLS_DIR}/*/SKILL.md", f"--include=/{SKILLS_DIR}/*/references/***"]
    result = subprocess.run(
        ["rsync", "-a", "--delete", "-e", " ".join(SSH), *includes, "--exclude=*", f"{NEXUS}:{NEXUS_CATALOG}/", f"{CATALOG}/"],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300, env=command_env())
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


def optional_skill(entry: dict) -> bool:
    return entry.get("skill_optional") is True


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
        newest = 0.0
        registry, skills = catalog_path(REGISTRY_DIR), catalog_path(SKILLS_DIR)
        for path in (registry, skills, catalog_path(ALIASES_FILE), catalog_path(CATEGORIES_FILE),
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
        for file in sorted(catalog_path(REGISTRY_DIR).glob("*.json")):
            try:
                data = json.loads(file.read_text())
            except (OSError, ValueError):
                continue
            for entry in data.get("tools") or []:
                name = entry.get("command") or ""
                if not name:
                    continue
                category = entry.get("category") or data.get("category") or "other"
                entry = dict(entry, _category=category, _file=str(file))
                full_entries[name] = entry
                if not ASSIGNMENT.allows(name, category):
                    continue
                entries[name] = entry
                item = categories.setdefault(category, {"description": "", "count": 0})
                item["count"] += 1
        try:
            for name, description in json.loads(catalog_path(CATEGORIES_FILE).read_text()).items():
                if ASSIGNMENT.restricts and name not in categories:
                    continue
                categories.setdefault(name, {"count": 0})["description"] = description
        except (OSError, ValueError):
            pass
        aliases = {alias: name for name, e in full_entries.items() for alias in (e.get("aliases") or [])}
        try:
            data = json.loads(catalog_path(ALIASES_FILE).read_text())
            for alias, alias_data in (data.get("aliases") or {}).items():
                if alias_data.get("alias_of") in full_entries:
                    aliases[alias] = alias_data["alias_of"]
        except (OSError, ValueError, AttributeError):
            pass
        skills = {}
        skills_dir = catalog_path(SKILLS_DIR)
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
        """Nazwa pozycji katalogu: dokładna albo wrapper (alias)."""
        if name in self.entries:
            return name
        return self.aliases[name] if self.aliases.get(name) in self.entries else name

    def search(self, query: str, category: str | None, limit: int) -> list[tuple[int, str, str, str, str]]:
        self.refresh()
        words = [w for w in re.split(r"\s+", fold(query)) if w]
        results = []
        for name, entry in self.entries.items():
            if category and category_key(entry["_category"]) != category_key(category):
                continue
            n = fold(name)
            fields = {
                "when": fold(" ".join(entry.get("when_to_use") or [])),
                "purpose": fold(entry.get("purpose", "")),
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
                results.append((points, name, entry["_category"], entry.get("purpose", ""), "command"))
        if not category:
            for name, skill in self.skills.items():
                if name in self.full_entries or name in self.linked_skills:
                    continue
                n, description = fold(name), fold(skill["description"])
                points = sum(30 * (w in n) + 4 * (w in description) for w in words)
                if points:
                    results.append((points, name, "skill", skill["description"], "skill"))
        results.sort(key=lambda r: (-r[0], r[1]))
        return results[:limit]


INDEX = Index()


def with_warning(text: str) -> str:
    """Dokleja ostrzeżenie o nieudanej synchronizacji katalogu z nexusem (tryb remote)."""
    return f"{INDEX.warning}\n{text}" if INDEX.warning else text


TOOL_NAMES = {"search": "danaco_programs_search", "catalog": "danaco_programs_catalog", "describe": "danaco_programs_describe",
              "run": "danaco_programs_run", "vm_catalog": "danaco_vm_catalog"}


def tool_ref(key: str) -> str:
    """Nazwa narzędzia tego serwera do opisów i komunikatów, z jednej tabeli TOOL_NAMES."""
    return f"`{TOOL_NAMES[key]}`"


class ArgumentError(ValueError):
    """Argument narzędzia jest nieprawidłowy; komunikat jest pełnym zdaniem z poprawną postacią."""


def text_argument(arg: dict, name: str, required: bool = False, low: int = 1, high: int = 1000) -> str:
    value = arg.get(name)
    if value is None or (isinstance(value, str) and not value.strip() and not required):
        if required:
            raise ArgumentError(f"Pole {name} jest wymagane.")
        return ""
    if not isinstance(value, str):
        raise ArgumentError(f"Pole {name} musi być napisem.")
    value = value.strip()
    if not low <= len(value) <= high:
        raise ArgumentError(f"Pole {name} musi mieć od {low} do {high} znaków; podano {len(value)}.")
    return value


def integer_argument(arg: dict, name: str, default: int, low: int, high: int) -> int:
    value = arg.get(name, default)
    if isinstance(value, str) and value.strip().lstrip("-").isdigit():
        value = int(value.strip())
    if isinstance(value, bool) or not isinstance(value, int):
        raise ArgumentError(f"Pole {name} musi być liczbą całkowitą od {low} do {high}.")
    if not low <= value <= high:
        raise ArgumentError(f"Pole {name} musi mieścić się w zakresie od {low} do {high}; podano {value}.")
    return value


def boolean_argument(arg: dict, name: str, default: bool) -> bool:
    value = arg.get(name, default)
    if isinstance(value, str) and value.strip().lower() in ("true", "false"):
        return value.strip().lower() == "true"
    if not isinstance(value, bool):
        raise ArgumentError(f"Pole {name} musi mieć wartość true albo false.")
    return value


def choice_argument(arg: dict, name: str, default: str, allowed: tuple[str, ...]) -> str:
    value = arg.get(name, default)
    if value not in allowed:
        raise ArgumentError(f"Pole {name} przyjmuje wyłącznie wartości: {', '.join(allowed)}; podano {value!r}.")
    return value


def tool_search(arg: dict) -> str:
    query = text_argument(arg, "query", required=True, low=2, high=200)
    limit = integer_argument(arg, "limit", 15, 1, 60)
    kind_filter = choice_argument(arg, "kind", "all", ("all", "programs", "skills"))
    category = text_argument(arg, "category", high=60) or None
    if category and not any(category_key(c) == category_key(category) for c in INDEX.categories):
        raise ArgumentError(f"Kategoria „{category}” nie istnieje. Dostępne kategorie: {', '.join(sorted(INDEX.categories))}.")
    results = INDEX.search(query, category, 60 if kind_filter != "all" else limit)
    if kind_filter != "all":
        results = [r for r in results if (r[4] == "skill") == (kind_filter == "skills")][:limit]
    if not results:
        return with_warning(f"Brak wyników dla „{query}”. Należy spróbować synonimu albo przejrzeć katalog narzędziem "
                            f"{tool_ref('catalog')}.")
    lines = [f"Wyniki dla „{query}” ({len(results)}); opis i skill programu: narzędzie {tool_ref('describe')}."]
    for _, name, category, description, kind in results:
        if kind == "skill":
            lines.append(f"- {name} [skill]: {clip(description, LIST_LIMIT)}")
        else:
            mark = " (+skill)" if INDEX.entry_skill(name) else ""
            if optional_skill(INDEX.entries[name]):
                mark += " [skill opcjonalny]"
            lines.append(f"- {name}{mark} [{category}]: {clip(description, LIST_LIMIT)}")
    return deliver(with_warning("\n".join(lines)), "search")


def trim_description(text: str, limit: int) -> str:
    """Opis programu do `limit` znaków: najpierw odpadają sekcje pomocnicze, potem tekst jest ucinany na granicy wiersza."""
    if len(text) <= limit:
        return text
    sections: list[list[str]] = []
    for line in text.splitlines():
        if re.match(r"^[A-ZĄĆĘŁŃÓŚŹŻ][^:\n]{2,40}:", line) or not sections:
            sections.append([line])
        else:
            sections[-1].append(line)
    for prefix in ("Test działania:", "Powiązane programy:", "Pełna instrukcja:", "Wejście i wyjście:"):
        if len("\n".join("\n".join(s) for s in sections)) <= limit:
            break
        sections = [s for s in sections if not s[0].startswith(prefix)]
    joined = "\n".join("\n".join(s) for s in sections)
    if len(joined) <= limit:
        return joined
    cut = joined[:limit]
    return cut[: cut.rfind("\n")] if "\n" in cut[limit // 2:] else cut


def describe_card(name: str, entry: dict) -> str:
    """Karta programu (etap 3): nagłówek i opis szczegółowy w granicach DESCRIBE_LIMIT; pełny wpis w pliku rejestru."""
    header = [f"{name} — kategoria {entry['_category']}" + (" [skill opcjonalny]" if optional_skill(entry) else ""),
              f"ścieżka: {entry.get('path', '-')}" + (f" | wersja: {entry['version']}" if entry.get("version") else "")
              + (f" | zweryfikowano: {entry['verified']}" if entry.get("verified") else "")]
    body = str(entry.get("detailed_description") or entry.get("short_description") or entry.get("purpose") or "")
    trimmed = trim_description(body, DESCRIBE_LIMIT)
    suffix = f"\n[opis skrócony do {DESCRIBE_LIMIT} znaków; pełny wpis: {entry['_file']}]" if trimmed != body else ""
    return "\n".join(header) + "\n" + trimmed + suffix


def tool_describe(arg: dict) -> str:
    INDEX.refresh()
    requested = text_argument(arg, "name", required=True, high=120)
    include_skill = boolean_argument(arg, "include_skill", True)
    name = INDEX.resolve_name(requested)
    entry = INDEX.entries.get(name)
    skill = INDEX.skills.get(INDEX.entry_skill(name) or name) if entry else INDEX.skills.get(requested)
    if skill and skill["name"] in INDEX.hidden_skills:
        skill = None
    if not entry and not skill:
        similar = [r[1] for r in INDEX.search(requested, None, 8)]
        return (f"Nie znam „{requested}”. Podobne: {', '.join(similar) or 'brak'}. Należy podać dokładną nazwę z wyniku "
                f"{tool_ref('search')} albo {tool_ref('catalog')}.")
    parts = []
    if name != requested and entry:
        parts.append(f"„{requested}” to wrapper; opisuję „{name}”.")
    if entry:
        if optional_skill(entry):
            parts.append(f"[skill opcjonalny] {name} to proste narzędzie o oczywistym działaniu: przeczytanie opisu "
                         "i skilla nie jest warunkiem użycia programu.")
        parts.append(describe_card(name, entry))
    if skill and include_skill:
        text = pathlib.Path(skill["file"]).read_text(errors="replace")
        room = max(RESULT_LIMIT - sum(len(p) for p in parts) - SKILL_MARGIN, 1000)
        if len(text) > room:
            cut = text[:room]
            text = cut[: cut.rfind("\n")] + f"\n\n[… pokazano {room} z {len(text)} znaków skilla; całość: {skill['file']} (odczytaj plik narzędziem Read)]"
        parts.append(f"--- SKILL: {skill['file']} ---\n{text}")
        references = pathlib.Path(skill["file"]).parent / "references"
        if references.is_dir():
            files = sorted(p.name for p in references.iterdir())
            if files:
                parts.append(f"Materiały dodatkowe ({references}): " + ", ".join(files))
    return deliver("\n\n".join(parts), "describe")


def category_line(name: str, category: dict) -> str:
    return f"- {name} ({category['count']}): {clip(category.get('description', ''), GROUP_LIMIT)}".rstrip(": ")


def tool_categories(arg: dict) -> str:
    INDEX.refresh()
    lines = [f"Kategorie katalogu ({len(INDEX.entries)} poleceń, {len(INDEX.skills) - len(INDEX.hidden_skills)} skilli):"]
    lines += [category_line(n, c) for n, c in sorted(INDEX.categories.items(), key=lambda x: -x[1]["count"])]
    return deliver("\n".join(lines), "categories")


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
        result = subprocess.run(SSH + [NEXUS, "id -un"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30,
                                env=command_env())
        if result.returncode == 0 and result.stdout.strip():
            _NEXUS_ACCOUNT = result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        pass
    return _NEXUS_ACCOUNT


def run_outcome(kind: str, message: str, **fields) -> tuple[str, dict]:
    """Wynik `run` jako para: tekst dla modelu i obiekt `structuredContent` zgodny z RUN_OUTPUT_SCHEMA."""
    data = {"type": kind, "message": message, "exitCode": None, "durationMs": 0, "bytes": 0, "truncated": False,
            "stdoutPath": None, "stderrPath": None, "resultsDir": None, "files": [], "job": None}
    data.update(fields)
    return message, data


def tool_run(arg: dict) -> tuple[str, dict]:
    command = text_argument(arg, "command", required=True, high=20000)
    INDEX.refresh()
    outside = ASSIGNMENT.outside_assignment(command, {n: e["_category"] for n, e in INDEX.full_entries.items()}, INDEX.aliases)
    if outside:
        return run_outcome("blocked", "Polecenie używa programów spoza przydziału tego profilu: " + ", ".join(outside) +
                           f". Należy użyć programów z wykazu narzędzia {tool_ref('catalog')} albo {tool_ref('search')}.")
    raw_files = arg.get("files") or []
    if not isinstance(raw_files, list) or not all(isinstance(p, str) and p.strip() for p in raw_files) or len(raw_files) > 100:
        raise ArgumentError("Pole files musi być listą najwyżej 100 niepustych ścieżek.")
    files = [os.path.abspath(os.path.expanduser(p)) for p in raw_files]
    missing = [p for p in files if not os.path.exists(p)]
    if missing:
        return run_outcome("error", "Nie ma plików wejściowych: " + ", ".join(missing) + ".")
    timeout = integer_argument(arg, "timeout_s", 3600, 10, 86400)
    keep_job = boolean_argument(arg, "keep_job", False)
    requested_results = text_argument(arg, "results_dir", high=4096)
    account = nexus_account()
    if not account:
        return run_outcome("error", f"Nie można połączyć się z {NEXUS} (ssh {NEXUS} id -un). Należy sprawdzić klucz techniczny "
                                    "konta i plik ~/.ssh/config.")
    job = time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(3)
    job_dir = f"{EXCHANGE}/{account}/{socket.gethostname()}/{job}"
    results_dir = os.path.abspath(os.path.expanduser(requested_results or os.path.join(os.getcwd(), "nexus-results", job)))
    remote = not LOCAL
    start = time.time()
    environment = command_env()

    def on_nexus(script: str, limit_s: int) -> subprocess.CompletedProcess:
        if remote:
            return subprocess.run(SSH + [NEXUS, "bash -lc " + shlex.quote(script)], stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, timeout=limit_s, errors="replace", env=environment)
        return subprocess.run(["bash", "-lc", script], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              timeout=limit_s, errors="replace", env=environment)

    # umask 077: katalogi konta i zadania zakłada to konto we wspólnym korzeniu (sticky), bez wglądu dla innych kont.
    prepared = on_nexus(f"umask 077 && mkdir -p {shlex.quote(job_dir)}/input {shlex.quote(job_dir)}/output", 60)
    if prepared.returncode != 0:
        return run_outcome("error", f"Nie można założyć katalogu zadania na {NEXUS}: {prepared.stderr.strip()[-500:]}", job=job)
    if files:
        if remote:
            sent = subprocess.run(["rsync", "-a", "-e", " ".join(SSH)] + files + [f"{NEXUS}:{job_dir}/input/"],
                                  stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout, env=environment)
            if sent.returncode != 0:
                return run_outcome("error", f"Wysyłanie plików na {NEXUS} nie powiodło się: {sent.stderr.strip()[-800:]}", job=job)
        else:  # na nexusie wystarczą dowiązania - bez kopiowania dużych plików
            for p in files:
                os.symlink(p, os.path.join(job_dir, "input", os.path.basename(p.rstrip("/"))))
    inp, out = f"{shlex.quote(job_dir)}/input", f"{shlex.quote(job_dir)}/output"
    script = f"cd {out} && export INPUT_DIR={inp} OUTPUT_DIR={out} && timeout {timeout} bash -c {shlex.quote(command)}"
    try:
        result = on_nexus(script, timeout + 120)
        code, stdout, stderr = result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        code, stdout, stderr = 124, "", f"przekroczono limit {timeout} s"
    os.makedirs(results_dir, exist_ok=True)
    if remote:
        fetched = subprocess.run(["rsync", "-a", "-e", " ".join(SSH), f"{NEXUS}:{job_dir}/output/", results_dir + "/"],
                                 stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=max(600, timeout), env=environment)
    else:
        fetched = subprocess.run(["cp", "-a", f"{job_dir}/output/.", results_dir + "/"], stdin=subprocess.DEVNULL,
                                 capture_output=True, text=True, env=environment)
    fetch_error = fetched.stderr.strip()[-500:] if fetched.returncode != 0 else ""
    if not keep_job and not fetch_error:
        on_nexus(f"/usr/bin/rm -rf -- {shlex.quote(job_dir)}", 300)  # /usr/bin/rm: sprzątanie z pominięciem kosza
    stdout_path = save_output(results_dir, "output-stdout.txt", stdout)
    stderr_path = save_output(results_dir, "output-stderr.txt", stderr)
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
                 ("".join(f"\n- {p}" for p in fetched_files[:MAX_RESULT_FILES])) +
                 ("\n- …" if len(fetched_files) > MAX_RESULT_FILES else ""))
    kind = "timeout" if code == 124 else ("success" if code == 0 and not fetch_error else "error")
    return run_outcome(kind, deliver("\n\n".join(parts), "run"), exitCode=code, durationMs=int((time.time() - start) * 1000),
                       bytes=size, truncated=bool(stdout_path or stderr_path), stdoutPath=stdout_path or None,
                       stderrPath=stderr_path or None, resultsDir=results_dir,
                       files=[str(p) for p in fetched_files[:MAX_RESULT_FILES]], job=job)


def tool_list(arg: dict) -> str:
    INDEX.refresh()
    requested = str(arg.get("category", ""))
    key = category_key(requested)
    entries = sorted((n, e) for n, e in INDEX.entries.items() if category_key(e["_category"]) == key)
    if not entries:
        raise ArgumentError(f"Kategoria „{requested}” nie istnieje. Dostępne kategorie: {', '.join(sorted(INDEX.categories))}.")
    header = (f"Kategoria {requested} ({len(entries)}); opis i skill programu: narzędzie {tool_ref('describe')} "
              "(obowiązkowe przed użyciem, poza programami oznaczonymi „[skill opcjonalny]”).")
    lines = [f"- {n}{' [skill opcjonalny]' if optional_skill(e) else ''}: "
             f"{clip(e.get('short_description') or e.get('purpose', ''), LIST_LIMIT)}" for n, e in entries]
    return deliver("\n".join([header] + lines), f"list-{key}")


VMS_INTRO = (
    "Maszyny wirtualne (pule vm-pool, polecenie `{command} <pula> <operacja>`): każda sesja startuje "
    "z czystego wzorca i po `stop` znika cała — wyniki pobierasz wcześniej; gniazda i kolejka z priorytetami "
    "({queue}). Szczegóły maszyny (programy we wzorcu i braki, dostęp, limity) daje narzędzie {vm_tool} z polem pool. "
    "Przed wejściem na maszynę (start i każda operacja poza `status`) obowiązkowo przeczytaj w tej sesji jej "
    "skill: {vm_tool} z polem pool (domyślnie ze skillem) albo {describe_tool} ze skillem — bez tego polecenie jest blokowane. "
    "Zasady wspólne wszystkich maszyn: skill `{common}`."
)


def vm_command(data: dict) -> str:
    """Polecenie klienta pul: `danaco-vm`, gdy jest zainstalowane, inaczej nazwa z wykazu maszyn."""
    declared = data.get("command") or "danaco-vm"
    if declared == "danaco-vm" and (shutil.which("danaco-vm") or os.path.exists("/usr/local/bin/danaco-vm")):
        return "danaco-vm"
    return declared


def load_vms() -> dict:
    """Wykaz maszyn z vms.json; pusty słownik, gdy katalog go nie ma."""
    try:
        data = json.loads(catalog_path(VMS_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict) or not isinstance(data.get("vms"), dict):
        return {}
    return dict(data, command=vm_command(data), groups=data.get("groups") or {}, queue=data.get("queue") or [],
                common_skill=data.get("common_skill", ""))


def seconds_text(seconds) -> str:
    if not isinstance(seconds, int):
        return "?"
    if seconds % 3600 == 0:
        return f"{seconds // 3600} h"
    return f"{seconds // 60} min" if seconds % 60 == 0 else f"{seconds} s"


def vm_line(pool: str, m: dict) -> str:
    wrapper = f", wrapper `{m['wrapper']}`" if m.get("wrapper") else ""
    profiles = f", profile {', '.join(m['profiles'])}" if m.get("profiles") else ""
    return (f"- {pool} — {m.get('system', '')}, {m.get('slots', '?')} gniazda{profiles}, "
            f"skill `{m.get('skill')}`{wrapper}: {clip(m.get('description', ''), GROUP_LIMIT)}")


def group_line(name: str, pools: list[str], machines: dict) -> str:
    """Jeden wiersz dla pul wspólnej nazwy (np. design-studio): pule z profilami, wspólny skill i opis."""
    m = machines[pools[0]]
    listing = "; ".join(f"{p}" + (f" (profile {', '.join(machines[p]['profiles'])})" if machines[p].get("profiles") else "")
                        for p in pools)
    return (f"- {name} — {m.get('system', '')}, pule: {listing}, po {m.get('slots', '?')} gniazda, "
            f"skill `{m.get('skill')}`: {clip(m.get('description', ''), GROUP_LIMIT)}")


def vms_listing(data: dict) -> str:
    """Zasady i wszystkie maszyny z jednym zdaniem opisu; pule wspólnej nazwy (pole `groups`) tworzą jeden wiersz."""
    machines = data.get("vms") or {}
    if not machines:
        return ""
    in_group = {p: g for g, pools in data["groups"].items() for p in pools if p in machines}
    lines, shown = [], set()
    for pool, m in machines.items():
        group = in_group.get(pool)
        if group is None:
            lines.append(vm_line(pool, m))
        elif group not in shown:
            shown.add(group)
            lines.append(group_line(group, [p for p in data["groups"][group] if p in machines], machines))
    head = [VMS_INTRO.format(command=data.get("command", "danaco-vm"), queue=" > ".join(data.get("queue") or []),
                             common=data.get("common_skill", ""), vm_tool=tool_ref("vm_catalog"),
                             describe_tool=tool_ref("describe")),
            "", f"Maszyny ({len(lines)}):"]
    return "\n".join(head + lines)


def vm_details(data: dict, pool: str) -> str:
    """Szczegółowy wykaz jednej maszyny: dostęp, zasoby, limity ról, programy we wzorcu i braki."""
    m = data["vms"][pool]
    command = data.get("command", "danaco-vm")
    limits = m.get("limits") or {}
    resources = m.get("resources") or {}
    lines = [f"Maszyna {pool} — {m.get('system', '')}", m.get("description", ""), "",
             f"Dostęp (konta serwera): `{command} {pool} <operacja>`"
             + (f" albo wrapper `{m['wrapper']} <operacja>`" if m.get("wrapper") else "")
             + f". Operacje i przebieg: skill `{m.get('skill')}`.",
             f"Gniazda: {m.get('slots')} ({'każde to jeden sandbox jednego projektu' if m.get('profiles') else 'każde to osobna maszyna na warstwie nad wspólnym wzorcem'}; "
             f"rezerwa: {limits.get('reserve', 0)}).",
             f"Zasoby maszyny: CPU {resources.get('cpu')}" + (f", RAM do {resources['ram']}" if resources.get("ram") else "") + ".",
             f"Uprawnienia w maszynie (administrator, kończą się na granicy maszyny): {m.get('permissions') or '?'}.",
             f"Limity: polecenie do {seconds_text(limits.get('command_max_s'))}, przesłanie do "
             f"{limits.get('upload_max_mb', '?')} MB, wyniki do {limits.get('results_max_mb', '?')} MB"
             + (f", program (przeslij-program) do {limits['program_max_mb']} MB." if limits.get("program_max_mb") else "."),
             "Role (kolejność w kolejce; gniazd naraz, sesja / bezczynność):"]
    for role, r in (m.get("role_limits") or {}).items():
        lines.append(f"- {role}: {r.get('slots_max')} gn., {seconds_text(r.get('session_max_s'))} / {seconds_text(r.get('idle_s'))}")
    template = m.get("template") or {}
    if template.get("tools"):
        lines += ["", f"Programy we wzorcu i braki — {template.get('header', '')}:", template["tools"]]
    return "\n".join(lines)


def tool_vms(arg: dict) -> str:
    INDEX.refresh()
    text = vms_listing(load_vms())
    return with_warning(text or "Katalog nie ma wykazu maszyn (vms.json) — pule nie są tu opisane.")


def pools_named(data: dict, name: str) -> list[str]:
    """Pula o podanej nazwie albo pule wspólnej nazwy (grupa, np. design-studio); pusta lista, gdy nazwa nieznana."""
    machines = data.get("vms") or {}
    if name in machines:
        return [name]
    return [p for p in data["groups"].get(name, []) if p in machines]


def group_details(data: dict, name: str, pools: list[str]) -> str:
    """Wspólna nazwa pul: wiersz każdej puli (rodzaj, profile, gniazda), potem pełny wykaz pierwszej z nich."""
    machines = data["vms"]
    lines = [f"Wspólna nazwa `{name}` obejmuje pule:"]
    lines += [f"- {p}: {machines[p].get('kind') or machines[p].get('system', '')}"
              + (f", profile {', '.join(machines[p]['profiles'])}" if machines[p].get("profiles") else "")
              + f", {machines[p].get('slots', '?')} gniazda" for p in pools]
    return "\n".join(lines + ["", vm_details(data, pools[0])])


def tool_vm(arg: dict) -> str:
    INDEX.refresh()
    data = load_vms()
    requested = str(arg.get("pool") or "").strip().lower()
    include_skill = boolean_argument(arg, "include_skill", True)
    pools = pools_named(data, requested) if data else []
    if not pools:
        available = [*(data.get("vms") or {}), *(data.get("groups") or {})]
        raise ArgumentError(f"Maszyna „{requested}” nie istnieje. Dostępne pule: {', '.join(available) or 'brak'}.")
    parts = [vm_details(data, requested) if requested in data["vms"] else group_details(data, requested, pools)]
    skill = data["vms"][pools[0]].get("skill")
    file = INDEX.skills.get(str(skill), {}).get("file") if skill else None
    path = pathlib.Path(file) if file else catalog_path(SKILLS_DIR) / str(skill) / "SKILL.md"
    if include_skill and skill and path.is_file():
        text = path.read_text(errors="replace")
        room = max(RESULT_LIMIT - sum(len(p) for p in parts) - SKILL_MARGIN, 1000)
        if len(text) > room:
            text = text[:room] + f"\n\n[… pokazano {room} znaków skilla; całość: {path} (odczytaj plik narzędziem Read)]"
        parts.append(f"--- SKILL: {path} ---\n{text}")
    elif include_skill:
        parts.append(f"(skill maszyny `{skill}` niedostępny w katalogu)")
    return deliver(with_warning("\n\n".join(parts)), "vm")


def schema(properties: dict, required: list[str] | None = None) -> dict:
    """Schemat wejścia narzędzia: jeden płaski obiekt bez pól spoza `properties`."""
    result: dict = {"type": "object", "properties": properties, "additionalProperties": False}
    if required:
        result["required"] = required
    return result


def tool_catalog(arg: dict) -> str:
    """Bez `category` wykaz kategorii, z `category` programy tej kategorii."""
    category = text_argument(arg, "category", high=60)
    return tool_list({"category": category}) if category else tool_categories({})


def tool_vm_catalog(arg: dict) -> str:
    """Bez `pool` wykaz maszyn, z `pool` szczegóły puli i jej skill."""
    pool = text_argument(arg, "pool", high=60)
    if not pool:
        if "include_skill" in arg:
            raise ArgumentError("Pole include_skill działa wyłącznie razem z polem pool.")
        return tool_vms({})
    return tool_vm({"pool": pool, "include_skill": arg.get("include_skill", True)})


SEARCH_TEXT = """Wyszukuje programy i skille katalogu Danaco według zadania, tematu albo nazwy; obejmuje wyłącznie programy z przydziału profilu.

# Instrukcje
- Należy użyć, gdy nie wiadomo, którym programem wykonać zadanie, np. „usuń tło ze zdjęcia”, „kodowanie av1”, „audyt wcag”.
- Wynik to lista do `limit` pozycji od najlepiej dopasowanej: nazwa, kategoria, oznaczenie „[skill opcjonalny]” i jedno zdanie przeznaczenia.
- Pole `category` zawęża wyszukiwanie do jednej kategorii, a pole `kind` do programów albo skilli.
- Przed użyciem znalezionego programu należy odczytać jego kartę narzędziem {describe}.

NIE należy używać tego narzędzia, gdy nazwa programu jest znana; wtedy właściwe jest {describe}. Przegląd całej dziedziny daje {catalog} z polem `category`.

Przykłady: query „ocr pdf”; query „wideo av1”, kind „programs”; query „ikony”, category „graphics”."""

CATALOG_TEXT = """Przegląda katalog programów Danaco: bez pola `category` zwraca wykaz kategorii, z polem `category` wszystkie programy tej kategorii.

# Instrukcje
- Wykaz kategorii podaje nazwę, liczbę programów i opis każdej kategorii objętej przydziałem profilu.
- Wykaz kategorii programów podaje nazwę programu, oznaczenie „[skill opcjonalny]” i jedno zdanie przeznaczenia.
- Należy użyć przed wyborem programu w nieznanej dziedzinie oraz przed uznaniem, że programu brak albo że trzeba go zainstalować.
- Wykaz dłuższy niż granica odpowiedzi trafia do pliku, a odpowiedź podaje jego ścieżkę.

NIE należy używać tego narzędzia do wyszukiwania programu według zadania; służy do tego {search}.

Przykłady: bez argumentów (wykaz kategorii); category „video”."""

DESCRIBE_TEXT = """Zwraca kartę programu katalogu Danaco i jego skill: ścieżkę, wersję, opis szczegółowy oraz SKILL.md z przykładami i pułapkami.

# Instrukcje
- Odczytanie karty ze skillem jest obowiązkowe przed pierwszym użyciem programu w sesji, w Bash i w {run}; bez tego hook blokuje polecenie.
- Programy oznaczone „[skill opcjonalny]” nie wymagają karty.
- Skill wspólny kilku programów wystarczy odczytać raz; dla kolejnych programów z tym skillem wystarczy `include_skill` równe false.
- Nazwa wrappera jest rozwijana do programu docelowego, co odpowiedź zaznacza.
- Nazwa samego skilla (np. skilla maszyny) zwraca ten skill.
- Treść dłuższa niż granica odpowiedzi trafia do pliku, a odpowiedź podaje ścieżkę do odczytu narzędziem Read.

NIE należy używać tego narzędzia do szukania programu; służy do tego {search}.

Przykłady: name „ffmpeg9”; name „rg”, include_skill false."""

RUN_TEXT = """Wykonuje polecenie bash z programami katalogu Danaco na danaco-nexus; z danaco-server przesyła pliki i liczy na danaco-nexus.

# Instrukcje
- Pliki z `files` trafiają do $INPUT_DIR, polecenie wykonuje się w $OUTPUT_DIR, a zawartość $OUTPUT_DIR wraca do `results_dir`.
- Należy użyć do programów katalogu, w szczególności do obliczeń długich i ciężkich: render, kodowanie, OCR, modele.
- Przed użyciem każdego programu z polecenia należy odczytać jego kartę narzędziem {describe}.
- Wynik podaje kod wyjścia, czas, stdout i stderr skrócone do granicy odpowiedzi oraz wykaz pobranych plików; pełne wyjście leży w plikach output-stdout.txt i output-stderr.txt w `results_dir`.
- Wynik strukturalny ma pole `type`: success, timeout, blocked (program spoza przydziału profilu) albo error.

NIGDY nie należy używać tego narzędzia do zwykłych poleceń systemu sesji (ls, git, edycja plików); służy do tego narzędzie Bash. NIE należy wysyłać programów spoza przydziału profilu, ponieważ narzędzie je odrzuci.

Przykład: command „ffmpeg9 -i "$INPUT_DIR/film.mov" -c:v libsvtav1 film.mkv”, files [„/ścieżka/film.mov”]."""

VM_CATALOG_TEXT = """Zwraca wykaz maszyn wirtualnych Danaco albo, z polem `pool`, szczegóły jednej puli wraz ze skillem maszyny.

# Instrukcje
- Bez `pool`: zasady wspólne (czysty wzorzec, zniknięcie po stop, kolejka priorytetów) i jeden wiersz na pulę: system, gniazda, skill.
- Z `pool`: dostęp, zasoby, uprawnienia, limity ról, programy we wzorcu i braki oraz skill maszyny.
- Odczytanie skilla maszyny jest obowiązkowe przed startem i każdą operacją poza status; bez tego hook blokuje polecenie.
- Należy użyć przed pracą na Windows, Androidzie, Linuksie z rootem albo w sandboksie design-studio.

NIE należy używać tego narzędzia do operacji na maszynie; służy do tego polecenie danaco-vm <pula> <operacja> w Bash.

Przykłady: bez argumentów; pool „windows”; pool „design-studio”, include_skill false."""

READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
RUN_ANNOTATIONS = {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": False, "openWorldHint": True}
RUN_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "type": {"type": "string", "enum": ["success", "timeout", "blocked", "error"]},
        "message": {"type": "string"},
        "exitCode": {"type": ["integer", "null"]},
        "durationMs": {"type": "integer"},
        "bytes": {"type": "integer"},
        "truncated": {"type": "boolean"},
        "stdoutPath": {"type": ["string", "null"]},
        "stderrPath": {"type": ["string", "null"]},
        "resultsDir": {"type": ["string", "null"]},
        "files": {"type": "array", "items": {"type": "string"}},
        "job": {"type": ["string", "null"]},
    },
    "required": ["type", "message", "durationMs", "truncated"],
}


def tool_definitions() -> dict:
    """Narzędzia serwera: nazwa -> (obsługa, tytuł, opis, schemat wejścia, adnotacje, schemat wyniku albo None)."""
    INDEX.refresh()
    refs = {key: tool_ref(key) for key in TOOL_NAMES}
    categories = sorted(INDEX.categories)
    vms = load_vms()
    pools = [*(vms.get("vms") or {}), *(vms.get("groups") or {})]
    category_field = {"type": "string", "description": "Kategoria katalogu, do której należy zawęzić wynik. Domyślnie wszystkie "
                                                       "kategorie przydziału profilu.", "examples": ["video"]}
    if categories:
        category_field["enum"] = categories
    pool_field = {"type": "string", "description": "Pula maszyn albo wspólna nazwa pul do szczegółowego opisu. Domyślnie brak; "
                                                   "wtedy narzędzie zwraca wykaz wszystkich maszyn.", "examples": ["windows"]}
    if pools:
        pool_field["enum"] = pools
    return {
        TOOL_NAMES["search"]: (tool_search, "Wyszukiwanie programów Danaco", SEARCH_TEXT.format(**refs), schema({
            "query": {"type": "string", "minLength": 2, "maxLength": 200,
                      "description": "Słowa kluczowe zadania, tematu albo nazwy po polsku lub angielsku.",
                      "examples": ["usuń tło ze zdjęcia"]},
            "category": category_field,
            "kind": {"type": "string", "enum": ["all", "programs", "skills"], "default": "all",
                     "description": "Rodzaj wyników: wszystkie, tylko programy albo tylko skille. Domyślnie all."},
            "limit": {"type": "integer", "minimum": 1, "maximum": 60, "default": 15,
                      "description": "Najwyższa liczba pozycji wyniku. Domyślnie 15."}}, ["query"]), READ_ONLY, None),
        TOOL_NAMES["catalog"]: (tool_catalog, "Katalog programów Danaco", CATALOG_TEXT.format(**refs), schema({
            "category": {**category_field, "description": "Kategoria do otwarcia. Domyślnie brak; wtedy narzędzie zwraca "
                                                          "wykaz kategorii."}}), READ_ONLY, None),
        TOOL_NAMES["describe"]: (tool_describe, "Karta programu i skill", DESCRIBE_TEXT.format(**refs), schema({
            "name": {"type": "string", "minLength": 1, "maxLength": 120,
                     "description": "Dokładna nazwa programu, wrappera albo skilla z wyniku wyszukiwania albo katalogu.",
                     "examples": ["ffmpeg9"]},
            "include_skill": {"type": "boolean", "default": True,
                              "description": "Czy dołączyć treść SKILL.md. Domyślnie true; wartość false wystarcza, gdy skill "
                                             "wspólny został odczytany wcześniej w tej sesji."}}, ["name"]), READ_ONLY, None),
        TOOL_NAMES["run"]: (tool_run, "Uruchomienie programów na danaco-nexus", RUN_TEXT.format(**refs), schema({
            "command": {"type": "string", "minLength": 1, "maxLength": 20000,
                        "description": "Polecenie bash wykonywane w $OUTPUT_DIR; pliki wejściowe są w $INPUT_DIR.",
                        "examples": ["ffmpeg9 -i \"$INPUT_DIR/film.mov\" -c:v libsvtav1 film.mkv"]},
            "files": {"type": "array", "maxItems": 100, "items": {"type": "string", "minLength": 1},
                      "description": "Ścieżki plików albo katalogów wysyłanych do $INPUT_DIR. Domyślnie brak plików."},
            "results_dir": {"type": "string", "maxLength": 4096,
                            "description": "Katalog, do którego wraca zawartość $OUTPUT_DIR. Domyślnie "
                                           "nexus-results/<zadanie> w bieżącym katalogu roboczym."},
            "timeout_s": {"type": "integer", "minimum": 10, "maximum": 86400, "default": 3600,
                          "description": "Limit czasu polecenia w sekundach. Domyślnie 3600."},
            "keep_job": {"type": "boolean", "default": False,
                         "description": "Czy zostawić katalog zadania na danaco-nexus po pobraniu wyników. Domyślnie false."}},
            ["command"]), RUN_ANNOTATIONS, RUN_OUTPUT_SCHEMA),
        TOOL_NAMES["vm_catalog"]: (tool_vm_catalog, "Maszyny wirtualne Danaco", VM_CATALOG_TEXT.format(**refs), schema({
            "pool": pool_field,
            "include_skill": {"type": "boolean", "default": True,
                              "description": "Czy dołączyć skill maszyny. Domyślnie true. Działa tylko z polem pool."}}),
            READ_ONLY, None),
    }


def tools_list() -> list[dict]:
    """Odpowiedź `tools/list`: narzędzia z tytułem, opisem, schematami i adnotacjami."""
    result = []
    for name, (_, title, description, input_schema, annotations, output_schema) in tool_definitions().items():
        tool = {"name": name, "title": title, "description": description, "inputSchema": input_schema,
                "annotations": {"title": title, **annotations}}
        if output_schema:
            tool["outputSchema"] = output_schema
        result.append(tool)
    return result


def resolve_handler(name: str):
    """Funkcja obsługi narzędzia i jego schemat wejścia albo (None, None) dla nazwy spoza TOOL_NAMES."""
    if name not in TOOL_NAMES.values():
        return None, None
    handler, _, _, input_schema, _, _ = tool_definitions()[name]
    return handler, input_schema


def instructions() -> str:
    """Etap 1: zasady, kategorie objęte przydziałem (najwyżej GROUP_LIMIT znaków opisu każdej) i maszyny wirtualne."""
    INDEX.refresh()
    lines = [INSTRUCTIONS_INTRO.format(**{key: tool_ref(key) for key in TOOL_NAMES})]
    if ASSIGNMENT.error:
        lines += ["", f"UWAGA: przydział programów tego profilu jest nieczytelny ({ASSIGNMENT.error}), więc katalog jest pusty."]
    elif ASSIGNMENT.restricts:
        lines += ["", "Katalog jest ograniczony przydziałem programów tego profilu: poniższy wykaz zawiera tylko programy "
                  f"z przydziału, a {tool_ref('run')} nie wykona innych."]
    lines += ["", f"Kategorie ({len(INDEX.categories)}, razem {len(INDEX.entries)} programów):"]
    lines += [category_line(n, c) for n, c in sorted(INDEX.categories.items())]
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


def call_tool(id_, handler, input_schema: dict, arg: dict):
    try:
        if not isinstance(arg, dict):
            raise ArgumentError("Argumenty narzędzia muszą być obiektem JSON.")
        unknown = sorted(set(arg) - set(input_schema["properties"]))
        if unknown:
            raise ArgumentError(f"Pola {', '.join(unknown)} nie należą do narzędzia. Dozwolone pola: "
                                f"{', '.join(input_schema['properties']) or 'brak'}.")
        result = handler(arg)
        if isinstance(result, tuple):
            text, data = result
            respond(id_, {"content": [{"type": "text", "text": text}], "structuredContent": data,
                          "isError": data["type"] in ("blocked", "error")})
        else:
            respond(id_, {"content": [{"type": "text", "text": result}], "isError": False})
    except ArgumentError as error:
        respond(id_, {"content": [{"type": "text", "text": f"Błąd argumentów: {error}"}], "isError": True})
    except Exception as error:  # błąd narzędzia wraca do modelu, serwer działa dalej
        respond(id_, {"content": [{"type": "text", "text": f"Błąd: {error.__class__.__name__}: {error}"}], "isError": True})


def handle(message: dict):
    method, id_ = message.get("method"), message.get("id")
    if id_ is None:
        return  # powiadomienia (notifications/initialized, cancelled) nie mają odpowiedzi
    if method == "initialize":
        version = (message.get("params") or {}).get("protocolVersion") or "2025-06-18"
        respond(id_, {
            "protocolVersion": version,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "danaco-programs-mcp", "version": VERSION},
            "instructions": instructions(),
        })
    elif method == "ping":
        respond(id_, {})
    elif method == "tools/list":
        respond(id_, {"tools": tools_list()})
    elif method == "tools/call":
        params = message.get("params") or {}
        name = params.get("name")
        handler, input_schema = resolve_handler(name)
        if handler is None:
            respond(id_, error={"code": -32602, "message": f"Nieznane narzędzie: {name}. Narzędzia serwera: "
                                                          f"{', '.join(TOOL_NAMES.values())}."})
            return
        # Osobny wątek: jedna sesja z kilkoma agentami nie czeka na cudzy długi `run`.
        thread = threading.Thread(target=call_tool, args=(id_, handler, input_schema, params.get("arguments") or {}),
                                  daemon=True)
        TOOL_THREADS[:] = [t for t in TOOL_THREADS if t.is_alive()]
        TOOL_THREADS.append(thread)
        thread.start()
    else:
        respond(id_, error={"code": -32601, "message": f"Nieobsługiwana metoda: {method}"})


def main():
    mcp_environment.restart_with_allowed_environment()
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
