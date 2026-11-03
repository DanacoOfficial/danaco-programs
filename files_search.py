"""Wyszukiwanie plików i treści dla `danaco_glob`, `danaco_grep` i `danaco_stat` (czysta logika, tylko biblioteka standardowa
oraz `rg` jako podproces; bez `mcp_core` i bez `mcp_guard`).

Ochrona ścieżek jest wstrzykiwana: funkcje przyjmują wywołanie `protected(path) -> bool` (w serwerze `mcp_guard.is_protected`) i
liczą wpisy ukryte przez politykę. Wpisy chronione są pomijane już w trakcie przeszukiwania (przycinanie katalogów, wzorce
`--glob '!…'` dla `rg`), a dodatkowo odfiltrowywane z wyniku — druga linia obrony.
"""
from __future__ import annotations

import base64
import json
import os
import re
import stat as stat_module
import subprocess
import threading
import time
from dataclasses import dataclass, field
from collections.abc import Callable

import files_ops

EXCLUDE_PRESETS = {
    "vcs": (".git", ".hg", ".svn", ".bzr"),
    "deps": ("node_modules", "bower_components", ".venv", "venv", "site-packages", ".tox"),
    "build": ("dist", "build", "target", "out", ".next", ".nuxt"),
    "cache": ("__pycache__", ".cache", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".gradle", ".parcel-cache"),
}


# ---------------------------------------------------------------- wartości pomocnicze -------------------------------------

def parse_time_spec(spec: str, now: float | None = None) -> float:
    """Moment graniczny: data ISO (`2026-11-01`, `2026-11-01T10:00:00Z`), względny (`30m`, `2h`, `7d`, `2w`) albo plik wzorcowy."""
    spec = spec.strip()
    now = time.time() if now is None else now
    match = re.fullmatch(r"(\d+)\s*([smhdw])", spec)
    if match:
        return now - int(match.group(1)) * {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}[match.group(2)]
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            import calendar
            return float(calendar.timegm(time.strptime(spec, fmt)))
        except ValueError:
            continue
    if os.path.exists(spec):
        return os.stat(spec).st_mtime
    raise ValueError(f"Nieczytelny czas {spec!r}: użyj daty ISO (2026-11-01), czasu względnego (2h, 7d) albo ścieżki pliku wzorcowego.")


def parse_size(spec: str) -> int:
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([kKmMgG]?)[bB]?", spec.strip())
    if not match:
        raise ValueError(f"Nieczytelny rozmiar {spec!r}: użyj liczby z przyrostkiem k, M albo G, np. 10k.")
    return int(float(match.group(1)) * {"": 1, "k": 1024, "m": 1024 ** 2, "g": 1024 ** 3}[match.group(2).lower()])


def expand_braces(pattern: str) -> list[str]:
    """`a.{py,js}` → [`a.py`, `a.js`]; zagnieżdżenia rozwijane rekurencyjnie."""
    start = pattern.find("{")
    if start < 0:
        return [pattern]
    depth, parts, begin = 0, [], start + 1
    for index in range(start, len(pattern)):
        char = pattern[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                parts.append(pattern[begin:index])
                head, tail = pattern[:start], pattern[index + 1:]
                return [item for part in parts for item in expand_braces(head + part + tail)]
        elif char == "," and depth == 1:
            parts.append(pattern[begin:index])
            begin = index + 1
    return [pattern]


def glob_to_regex(pattern: str) -> re.Pattern:
    """Wzorzec glob (`*`, `?`, `[ ]`, `**`, `{a,b}`) → wyrażenie dla ścieżki względnej z `/`."""
    alternatives = []
    for item in expand_braces(pattern.strip("/") if pattern.strip("/") else pattern):
        out, index = [], 0
        while index < len(item):
            char = item[index]
            if item.startswith("**/", index):
                out.append("(?:.*/)?")
                index += 3
            elif item.startswith("**", index):
                out.append(".*")
                index += 2
            elif char == "*":
                out.append("[^/]*")
                index += 1
            elif char == "?":
                out.append("[^/]")
                index += 1
            elif char == "[":
                end = item.find("]", index + 2)
                if end < 0:
                    out.append(re.escape(char))
                    index += 1
                else:
                    body = item[index + 1:end]
                    body = "^" + body[1:] if body.startswith("!") else body
                    out.append("[" + body.replace("\\", "\\\\") + "]")
                    index = end + 1
            else:
                out.append(re.escape(char))
                index += 1
        alternatives.append("".join(out))
    return re.compile("^(?:" + "|".join(alternatives) + ")$")


def exclude_to_regex(pattern: str) -> re.Pattern:
    """Wykluczenie w stylu gitignore: bez `/` pasuje do dowolnego członu ścieżki, ze `/` — od korzenia; obejmuje podkatalogi."""
    body = glob_to_regex(pattern.rstrip("/")).pattern[4:-2]  # bez „^(?:” na początku i „)$” na końcu
    if "/" in pattern.strip("/"):
        return re.compile(f"^(?:{body})(?:/.*)?$")
    return re.compile(f"^(?:.*/)?(?:{body})(?:/.*)?$")


def static_prefix(pattern: str) -> str:
    """Początkowe człony wzorca bez znaków specjalnych (od nich zaczyna się przeszukiwanie)."""
    kept = []
    for segment in pattern.split("/"):
        if re.search(r"[*?\[{]", segment):
            break
        kept.append(segment)
    return "/".join(kept[:-1]) if kept and len(kept) == len(pattern.split("/")) else "/".join(kept)


# ---------------------------------------------------------------- glob -----------------------------------------------------

@dataclass
class GlobOptions:
    pattern: str
    root: str
    sort: str = "mtime"
    order: str = ""
    types: str = "f"
    max_depth: int = 0
    newer_than: float | None = None
    older_than: float | None = None
    include_hidden: bool = False
    respect_gitignore: bool = False
    exclude: list = field(default_factory=list)
    presets: list = field(default_factory=lambda: ["vcs"])
    min_size: int | None = None
    max_size: int | None = None
    name_regex: str = ""
    time_budget_s: float = 30.0
    scan_max: int = 3_000_000


@dataclass
class GlobResult:
    entries: list = field(default_factory=list)
    hidden_by_policy: int = 0
    excluded_by_preset: int = 0
    scanned: int = 0
    timed_out: bool = False


def _entry_record(path: str, kind: str) -> dict | None:
    try:
        info = os.lstat(path)
    except OSError:
        return None
    return {"path": path, "type": kind, "size": info.st_size, "mtime": info.st_mtime, "mode": oct(stat_module.S_IMODE(info.st_mode))[2:]}


def glob_search(options: GlobOptions, protected: Callable[[str], bool], file_list: list[str] | None = None) -> GlobResult:
    """Wpisy pasujące do wzorca. `file_list` (np. z `rg --files`) zastępuje przechodzenie po drzewie (tryb respect_gitignore)."""
    result = GlobResult()
    pattern = options.pattern
    regex = glob_to_regex(pattern)
    name_filter = re.compile(options.name_regex) if options.name_regex else None
    allow_hidden = options.include_hidden or any(seg.startswith(".") and seg not in (".", "..") for seg in pattern.split("/"))
    blocked_names = {name for preset in options.presets for name in EXCLUDE_PRESETS.get(preset, ())}
    excludes = [exclude_to_regex(item) for item in options.exclude]
    deadline = time.monotonic() + options.time_budget_s
    protected_cache: dict[str, bool] = {}

    def is_protected(path: str) -> bool:
        if path not in protected_cache:
            protected_cache[path] = protected(path)
        return protected_cache[path]

    def consider(path: str, relative: str, kind: str) -> None:
        if options.types and kind not in options.types:
            return
        if not regex.match(relative):
            return
        if excludes and any(item.match(relative) for item in excludes):
            return
        if name_filter and not name_filter.search(os.path.basename(path)):
            return
        record = _entry_record(path, kind)
        if record is None:
            return
        if options.newer_than is not None and record["mtime"] <= options.newer_than:
            return
        if options.older_than is not None and record["mtime"] >= options.older_than:
            return
        if kind == "f" and ((options.min_size is not None and record["size"] < options.min_size)
                            or (options.max_size is not None and record["size"] > options.max_size)):
            return
        if is_protected(path):
            result.hidden_by_policy += 1
            return
        result.entries.append(record)

    root = options.root
    if file_list is not None:
        for path in file_list:
            result.scanned += 1
            relative = os.path.relpath(path, root).replace(os.sep, "/")
            consider(path, relative, "f")
        return result

    start = os.path.join(root, static_prefix(pattern)) if static_prefix(pattern) else root
    if not os.path.isdir(start):
        return result
    stack = [(start, os.path.relpath(start, root).replace(os.sep, "/") if start != root else "", 0)]
    while stack:
        directory, relative_dir, depth = stack.pop()
        if time.monotonic() > deadline or result.scanned > options.scan_max:
            result.timed_out = True
            break
        try:
            entries = list(os.scandir(directory))
        except OSError:
            continue
        for entry in entries:
            result.scanned += 1
            name = entry.name
            relative = f"{relative_dir}/{name}" if relative_dir and relative_dir != "." else name
            try:
                is_link = entry.is_symlink()
                is_dir = entry.is_dir(follow_symlinks=False)
            except OSError:
                continue
            if name.startswith(".") and not allow_hidden:
                continue
            if name in blocked_names and is_dir:
                result.excluded_by_preset += 1
                continue
            kind = "l" if is_link else "d" if is_dir else "f"
            consider(entry.path, relative, kind)
            if is_dir and not is_link and (not options.max_depth or depth + 1 < options.max_depth):
                if any(item.match(relative) for item in excludes):
                    continue
                if is_protected(entry.path):
                    result.hidden_by_policy += 1
                    continue
                stack.append((entry.path, relative, depth + 1))
    return result


def sort_entries(entries: list[dict], key: str, order: str) -> list[dict]:
    """Sortowanie wpisów; domyślnie mtime malejąco (najnowsze pierwsze), nazwa i rozmiar: nazwa rosnąco, rozmiar malejąco."""
    order = order or ("asc" if key == "name" else "desc")
    reverse = order == "desc"
    selector = {"mtime": lambda e: (e["mtime"], e["path"]), "size": lambda e: (e["size"], e["path"]), "name": lambda e: e["path"]}[key]
    return sorted(entries, key=selector, reverse=reverse)


def factor_paths(paths: list[str]) -> tuple[str, list[str]]:
    """(wspólny prefiks katalogu, ścieżki względne) — styl `factored`."""
    if not paths:
        return "", []
    prefix = os.path.commonpath(paths) if len(paths) > 1 else os.path.dirname(paths[0])
    prefix = prefix if os.path.isdir(prefix) or len(paths) > 1 else os.path.dirname(paths[0])
    prefix = prefix.rstrip("/")
    return prefix, [os.path.relpath(p, prefix or "/") for p in paths]


def tree_lines(paths: list[str], root: str, with_counts: bool = True) -> list[str]:
    """Drzewo z wcięciami i licznikami plików w katalogach."""
    counts: dict[str, int] = {}
    structure: dict = {}
    for path in paths:
        relative = os.path.relpath(path, root)
        parts = relative.split(os.sep)
        node = structure
        for index, part in enumerate(parts):
            node = node.setdefault(part, {})
            counts["/".join(parts[:index + 1])] = counts.get("/".join(parts[:index + 1]), 0) + 1
    lines: list[str] = []

    def walk(node: dict, prefix: str, depth: int) -> None:
        for name in sorted(node, key=lambda n: (not node[n], n)):
            key = f"{prefix}/{name}" if prefix else name
            is_dir = bool(node[name])
            label = name + ("/" if is_dir else "")
            if is_dir and with_counts:
                label += f"\t{counts[key]}"
            lines.append("  " * depth + label)
            if is_dir:
                walk(node[name], key, depth + 1)

    walk(structure, "", 0)
    return lines


def group_counts(paths: list[str], root: str, mode: str, depth: int = 1) -> list[tuple[str, int]]:
    """Liczniki plików wg katalogu (do `depth` członów względem korzenia) albo rozszerzenia."""
    counter: dict[str, int] = {}
    for path in paths:
        relative = os.path.relpath(path, root)
        if mode == "ext":
            key = os.path.splitext(relative)[1].lower() or "(brak)"
        else:
            parts = relative.split(os.sep)[:-1]
            key = "/".join(parts[:max(depth, 1)]) or "."
        counter[key] = counter.get(key, 0) + 1
    return sorted(counter.items(), key=lambda item: (-item[1], item[0]))


# ---------------------------------------------------------------- grep (rg) ------------------------------------------------

@dataclass
class GrepOptions:
    pattern: str
    paths: list
    glob: str = ""
    type: str = ""
    ignore_case: bool = False
    before: int = 0
    after: int = 0
    multiline: bool = False
    fixed: bool = False
    max_count: int = 0
    threads: int = 0
    max_filesize: str = ""
    files_without_match: bool = False
    exclusion_globs: list = field(default_factory=list)
    backend: str = "rg"
    timeout_s: float = 60.0
    store_max: int = 20000
    only_matching: bool = False


@dataclass
class GrepResult:
    files: dict = field(default_factory=dict)   # ścieżka → {"count": n, "items": [(rodzaj, numer, tekst, offset)]}
    order: list = field(default_factory=list)
    files_searched: int = 0
    matches_total: int = 0
    elapsed_ms: int = 0
    stored: int = 0
    timed_out: bool = False
    without_match: list = field(default_factory=list)
    hidden_by_policy: int = 0
    error: str = ""


def build_rg_args(options: GrepOptions) -> list[str]:
    args = ["--no-messages", "--no-config", "--color", "never"]
    if options.files_without_match:
        args.append("--files-without-match")
    else:
        args.append("--json")
    args += ["-F"] if options.fixed else []
    args += ["-i"] if options.ignore_case else []
    if options.multiline:
        args += ["-U", "--multiline-dotall"]
    if options.before and not options.files_without_match:
        args += ["-B", str(options.before)]
    if options.after and not options.files_without_match:
        args += ["-A", str(options.after)]
    if options.max_count:
        args += ["-m", str(options.max_count)]
    if options.threads:
        args += ["--threads", str(options.threads)]
    if options.max_filesize:
        args += ["--max-filesize", options.max_filesize]
    if options.type:
        args += ["-t", options.type]
    if options.glob:
        for item in re.split(r"\s+", options.glob.strip()):
            if item:
                args += ["--glob", item]
    for item in options.exclusion_globs:
        args += ["--glob", item]
    args += ["-e", options.pattern, "--", *options.paths]
    return args


def _text_of(node: dict | None) -> str:
    if not node:
        return ""
    if "text" in node:
        return node["text"]
    if "bytes" in node:
        return base64.b64decode(node["bytes"]).decode("utf-8", "replace")
    return ""


def run_grep(options: GrepOptions, protected: Callable[[str], bool]) -> GrepResult:
    """Uruchamia `rg` (JSON) i składa wynik; wpisy ścieżek chronionych są odrzucane (pas i szelki obok `--glob '!…'`)."""
    result = GrepResult()
    program = files_ops.find_program(options.backend)
    if not program:
        raise FileNotFoundError(f"Program wyszukiwania {options.backend} jest niedostępny.")
    environment = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C.UTF-8", "HOME": os.environ.get("HOME", "/tmp")}
    started = time.monotonic()
    process = subprocess.Popen([program, *build_rg_args(options)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=environment,
                               stdin=subprocess.DEVNULL, text=False)
    timer = threading.Timer(options.timeout_s, lambda: (setattr(result, "timed_out", True), process.kill()))
    timer.daemon = True
    timer.start()
    protected_cache: dict[str, bool] = {}
    hidden: set[str] = set()

    def blocked(path: str) -> bool:
        if path not in protected_cache:
            protected_cache[path] = protected(path)
            if protected_cache[path]:
                hidden.add(path)
        return protected_cache[path]

    try:
        if options.files_without_match:
            for raw in process.stdout:
                path = raw.decode("utf-8", "replace").rstrip("\n")
                if path and not blocked(path):
                    result.without_match.append(path)
        else:
            for raw in process.stdout:
                try:
                    event = json.loads(raw)
                except ValueError:
                    continue
                kind, data = event.get("type"), event.get("data", {})
                if kind in ("match", "context"):
                    path = _text_of(data.get("path"))
                    if blocked(path):
                        continue
                    entry = result.files.get(path)
                    if entry is None:
                        entry = result.files[path] = {"count": 0, "items": []}
                        result.order.append(path)
                    number = data.get("line_number") or 0
                    text = _text_of(data.get("lines")).rstrip("\n")
                    if kind == "match":
                        submatches = data.get("submatches", [])
                        entry["count"] += max(len(submatches), 1)
                        result.matches_total += max(len(submatches), 1)
                    if result.stored < options.store_max:
                        if kind == "match" and options.only_matching:
                            for sub in data.get("submatches", []):
                                entry["items"].append(("m", number, _text_of(sub.get("match")), data.get("absolute_offset", 0) + sub.get("start", 0)))
                                result.stored += 1
                        else:
                            for index, line in enumerate(text.split("\n") if "\n" in text else [text]):
                                entry["items"].append(("m" if kind == "match" else "c", number + index, line, data.get("absolute_offset", 0)))
                                result.stored += 1
                elif kind == "summary":
                    stats = data.get("stats", {})
                    result.files_searched = stats.get("searches", 0)
                    result.elapsed_ms = int(stats.get("elapsed", {}).get("nanos", 0) / 1e6 + stats.get("elapsed", {}).get("secs", 0) * 1000)
        process.stdout.close()
        error_text = process.stderr.read().decode("utf-8", "replace").strip()
        code = process.wait()
    finally:
        timer.cancel()
        if process.poll() is None:
            process.kill()
    if code == 2 and error_text and not result.matches_total and not result.without_match:
        result.error = error_text.split("\n")[0][:300]
    if not result.elapsed_ms:
        result.elapsed_ms = int((time.monotonic() - started) * 1000)
    result.hidden_by_policy = len(hidden)
    return result


def collapse_blocks(items: list[tuple], context: bool) -> list[tuple]:
    """Elementy jednego pliku z separatorem `--` między nieciągłymi blokami kontekstu."""
    if not context:
        return items
    result, previous = [], None
    for item in items:
        if previous is not None and item[1] > previous + 1:
            result.append(("s", 0, "--", 0))
        result.append(item)
        previous = item[1]
    return result


def grep_lines(result: GrepResult, mode: str, style: str, numbers: bool = True, max_columns: int = 0, context: bool = False,
               dedupe: bool = False, count_by: str = "", enclosing: Callable[[str, int], str] | None = None,
               sort: str = "") -> list[str]:
    """Wiersze wyniku wg `output_mode` (content|files_with_matches|count) i stylu (`text`: plik:wiersz:tekst; `compact`: grupy)."""
    order = list(result.order)
    if sort == "mtime":
        order.sort(key=lambda p: -(os.stat(p).st_mtime if os.path.exists(p) else 0))
    elif sort == "path":
        order.sort()
    if count_by:
        counter: dict[str, int] = {}
        for path in order:
            key = (os.path.splitext(path)[1].lower() or "(brak)") if count_by == "ext" else os.path.dirname(path) if count_by == "dir" else path
            counter[key] = counter.get(key, 0) + result.files[path]["count"]
        return [f"{key}\t{count}" if style == "compact" else f"{key}:{count}" for key, count in sorted(counter.items(), key=lambda i: (-i[1], i[0]))]
    if mode == "files_with_matches":
        return [path for path in order if result.files[path]["count"]]
    if mode == "count":
        return [f"{path}\t{result.files[path]['count']}" if style == "compact" else f"{path}:{result.files[path]['count']}"
                for path in order if result.files[path]["count"]]
    lines: list[str] = []
    if dedupe:
        groups: dict[str, list[str]] = {}
        for path in order:
            for kind, number, text, _ in result.files[path]["items"]:
                if kind == "m":
                    groups.setdefault(text.strip(), []).append(f"{path}:{number}")
        for text, where in sorted(groups.items(), key=lambda i: (-len(i[1]), i[0])):
            shown = ",".join(where[:5]) + (f",+{len(where) - 5}" if len(where) > 5 else "")
            lines.append(f"{files_ops.truncate_line(text, max_columns)}\t×{len(where)}\t{shown}")
        return lines
    for path in order:
        items = collapse_blocks(result.files[path]["items"], context)
        if style == "compact":
            lines.append(path)
        for kind, number, text, _ in items:
            if kind == "s":
                lines.append("--")
                continue
            body = files_ops.truncate_line(text, max_columns)
            if enclosing is not None and kind == "m":
                symbol = enclosing(path, number)
                if symbol:
                    body = f"{body}\t@{symbol}"
            sep = ":" if kind == "m" else "-"
            if style == "compact":
                lines.append(f"  {number}{sep}{body}" if numbers else f"  {body}")
            else:
                lines.append(f"{path}{sep}{number}{sep}{body}" if numbers else f"{path}{sep}{body}")
    return lines


def python_enclosing(cache: dict) -> Callable[[str, int], str]:
    """Funkcja (ścieżka, wiersz) → nazwa kwalifikowana najgłębszej klasy/funkcji Pythona obejmującej wiersz."""
    import ast

    def lookup(file: str, line: int) -> str:
        if not file.endswith((".py", ".pyi")):
            return ""
        if file not in cache:
            try:
                with open(file, encoding="utf-8", errors="replace") as stream:
                    cache[file] = [(s, e, q) for s, e, _, _, _, q in files_ops._python_nodes(ast.parse(stream.read()))]
            except (OSError, SyntaxError, ValueError):
                cache[file] = []
        best = ""
        for start, end, qualified in cache[file]:
            if start <= line <= end and len(qualified) >= len(best):
                best = qualified
        return best

    return lookup


# ---------------------------------------------------------------- stat -----------------------------------------------------

STAT_COLUMNS = ("exists", "type", "size", "mtime", "mode", "account", "symlink", "sha256", "lines", "encoding", "eol", "protected")


def stat_entry(path: str, columns: list[str], want_hash: bool = False) -> dict:
    """Metadane jednej ścieżki (bez treści). Pola nieistniejącej ścieżki: tylko `exists: false`."""
    entry: dict = {"path": path}
    try:
        info = os.lstat(path)
    except OSError:
        entry["exists"] = False
        return entry
    entry["exists"] = True
    kind = "l" if stat_module.S_ISLNK(info.st_mode) else "d" if stat_module.S_ISDIR(info.st_mode) else "f" if stat_module.S_ISREG(info.st_mode) else "o"
    entry["type"] = kind
    entry["size"] = info.st_size
    entry["mtime"] = files_ops.iso_utc(info.st_mtime)
    entry["mode"] = oct(stat_module.S_IMODE(info.st_mode))[2:]
    if "account" in columns:
        try:
            import pwd
            entry["account"] = pwd.getpwuid(info.st_uid).pw_name
        except (ImportError, KeyError):
            entry["account"] = str(info.st_uid)
    if "symlink" in columns and kind == "l":
        entry["symlink"] = os.readlink(path)
    if kind == "f" and ({"sha256", "lines", "encoding", "eol"} & set(columns) or want_hash):
        try:
            scan = files_ops.scan_file(path)
        except OSError:
            return entry
        entry["sha256"] = scan["sha256"]
        entry["lines"] = scan["lines"]
        entry["eol"] = scan["eol"]
        file_kind, _ = files_ops.classify(path, scan["head"])
        entry["encoding"] = files_ops.guess_encoding(scan["head"]) if file_kind in ("text", "notebook") else file_kind
    return entry
