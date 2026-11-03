#!/usr/bin/env python3
"""Serwer MCP (stdio) danaco-tasks-mcp: zadania sesji (danaco_task_create, _get, _list, _update) i raport sesji (danaco_report).

Stan zadań: tasks_store.py, widoki: tasks_views.py, raport: report_tool.py; protokół, pola wspólne i dziennik aktywności: mcp_core.py.
"""

import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

import activity
import cache
import mcp_core as core
import mcp_environment
import report_tool as rt
import results_output
import tasks_store as ts
import tasks_views as tv

VERSION = "1.0"
AREA = "TASKS"
CURSOR_PAGE = 50
DEFAULTS = ts.SETTING_DEFAULTS
LIST_PREFERENCES = ("text", "compact", "markdown")
INSTRUCTIONS = (
    "Narzędzia prowadzą listę zadań bieżącej sesji (danaco_task_create, danaco_task_get, danaco_task_list, danaco_task_update) "
    "z zależnościami, priorytetami, tagami i historią zmian oraz składają raport sesji (danaco_report). Zadania są widoczne "
    "dla Danaco Official w oknie aplikacji jako tablica sesji. Nazwy pól wejścia zadań są zgodne z wbudowanymi narzędziami "
    "TaskCreate, TaskGet, TaskList i TaskUpdate."
)


# ---------------------------------------------------------------- magazyn i tablica -----------------------------------------

def tasks_dir() -> str:
    explicit = core.setting(AREA, "DIR")
    if explicit:
        return explicit
    if os.environ.get("DANACO_SESSION"):
        return os.path.join(os.environ["DANACO_SESSION"], "tasks")
    return os.path.join(mcp_environment.temp_dir(), "danaco-tools", "tasks")


def native_dir(session: str) -> str | None:
    """Katalog mirror w układzie Code CLI; None, gdy mirror wyłączony albo brak katalogu konfiguracji lub identyfikatora sesji."""
    if not core.setting(AREA, "NATIVE_SYNC", default=DEFAULTS["NATIVE_SYNC"], kind="bool") or not os.environ.get("CLAUDE_CODE_SESSION_ID"):
        return None
    base = core.setting(AREA, "NATIVE_DIR") or (os.path.join(os.environ["CLAUDE_CONFIG_DIR"], "tasks")
                                                if os.environ.get("CLAUDE_CONFIG_DIR") else "")
    return os.path.join(base, session) if base else None


def write_board(session: str, data: dict) -> list[str]:
    """Zapisuje tasks.md w katalogu wyników sesji; zwraca ostrzeżenia."""
    if not core.setting(AREA, "BOARD_SYNC", default=DEFAULTS["BOARD_SYNC"], kind="bool"):
        return []
    text = tv.render_board_file(data["tasks"], session, data["rev"], time.time())
    try:
        ts.atomic_write(os.path.join(results_output.session_dir(session, create=True), "tasks.md"), text)
    except OSError as error:
        return [f"tablica tasks.md nie została zapisana: {error.strerror or error.__class__.__name__}"]
    return []


def store_path(session: str) -> str:
    return os.path.join(tasks_dir(), results_output.safe_session(session) + ".json")


def make_store(session: str) -> ts.TaskStore:
    return ts.TaskStore(store_path(session), max_tasks=int(core.setting(AREA, "MAX", default=DEFAULTS["MAX"], kind="int")),
                        history_keep=int(core.setting(AREA, "HISTORY_KEEP", default=DEFAULTS["HISTORY_KEEP"], kind="int")),
                        native=native_dir(session), on_change=lambda data: write_board(session, data))


def warn_lines(warnings: list[str]) -> list[str]:
    return [f"warn: {text[:190]}" for text in warnings]


# ---------------------------------------------------------------- argumenty --------------------------------------------------

def task_ids(arg: dict) -> list[str]:
    if arg.get("taskId") in (None, ""):
        raise core.ToolError("invalid_argument", "Pole taskId jest wymagane.", 'Przykład: taskId="3".')
    extra = arg.get("ids") or []
    return ts.clean_id_list([arg["taskId"]] + (extra if isinstance(extra, list) else [extra]), "taskId")


def flag(arg: dict, name: str, default: bool = False) -> bool:
    return core.boolean_argument(arg, name, default)


def whole(arg: dict, name: str, default: int, high: int = 100000) -> int:
    return core.integer_argument(arg, name, default, 0, high)


def flatten_fields(data: dict, ctx: core.Context) -> dict:
    """Przy fields listy w danych stają się napisami rozdzielonymi przecinkami, bo tekst obejmuje tylko pola skalarne."""
    if not ctx.fields:
        return data
    return {k: ",".join(map(str, v)) if k in ctx.fields and isinstance(v, list) and all(isinstance(i, (str, int)) for i in v) else v
            for k, v in data.items()}


# ---------------------------------------------------------------- danaco_task_create -----------------------------------------

def build_create_specs(arg: dict) -> list[dict]:
    single = {k: arg[k] for k in ts.CREATE_KEYS if arg.get(k) is not None}
    batch = arg.get("tasks")
    if batch is not None:
        if single:
            raise core.ToolError("invalid_argument", f"Pole tasks wyklucza pola pojedynczego zadania ({', '.join(single)}).")
        if not isinstance(batch, list) or not batch:
            raise core.ToolError("invalid_argument", "Pole tasks musi być niepustą listą zadań.")
        return batch
    if not single.get("subject"):
        raise core.ToolError("invalid_argument", "Podaj subject albo tasks.", 'Przykład: subject="Napisz testy", description="…".')
    return [single]


def task_create(arg: dict, ctx: core.Context) -> core.ToolResult:
    specs = build_create_specs(arg)
    explicit = core.boolean_argument(arg, "dedupe", None, allow_none=True)
    store = make_store(ctx.session)
    outcome = store.create(specs, dedupe=core.setting(AREA, "DEDUPE", explicit, DEFAULTS["DEDUPE"], kind="bool"))
    ids = outcome["created"] + [d["id"] for d in outcome["duplicates"]]
    views = store.get(ids) if ids else []
    names = [{"id": v["id"], "subject": v["subject"]} for v in views]
    data = {"created": outcome["created"], "rev": outcome["rev"]}
    if len(specs) == 1 and len(names) == 1:
        data["task"] = names[0]
    else:
        data["tasks"] = names
    if outcome["refs"]:
        data["refs"] = outcome["refs"]
    if outcome["duplicates"]:
        data["duplicates"] = [d["id"] for d in outcome["duplicates"]]
    shown = ",".join(ids) if len(ids) <= 10 else str(len(ids))
    confirm = f"OK {shown}" + (f" dup={len(outcome['duplicates'])}" if outcome["duplicates"] else "")
    count = len(outcome["created"])
    digest = ("Utworzono zadanie" if count == 1 else f"Utworzono {count} {activity.plural(count, 'zadanie', 'zadania', 'zadań')}"
              ) if count else "Zadanie już istnieje"
    target = f"{names[0]['id']} {names[0]['subject']}" if len(names) == 1 else f"{len(names)} zadań"
    return core.ToolResult(data=data, confirm={"quiet": confirm, "compact": confirm}, digest=digest, target=target,
                           ref=ids[0] if ids else "", control=warn_lines(outcome["warnings"]), allow_save=False)


# ---------------------------------------------------------------- danaco_task_get --------------------------------------------

def history_slice(task: dict, mode: str, since_rev: int) -> list[dict]:
    entries = task.get("history", [])
    if since_rev:
        return [e for e in entries if e["rev"] > since_rev]
    return {"none": [], "last": entries[-1:], "full": entries}[mode]


def builtin_view(task: dict) -> dict:
    return {k: task.get(k, "" if k == "description" else []) for k in ("id", "subject", "description", "status", "blocks", "blockedBy")}


def task_get(arg: dict, ctx: core.Context) -> core.ToolResult:
    ids = task_ids(arg)
    mode = core.choice_argument(arg, "history", ("none", "last", "full"), "last")
    since_rev = whole(arg, "since_rev", 0, 10**9)
    tasks = make_store(ctx.session).snapshot()["tasks"]
    missing = [i for i in ids if i not in tasks]
    if missing:
        raise core.ToolError("not_found", f"Nie ma zadań: {', '.join(missing)}.", "Wylistuj zadania narzędziem danaco_task_list.")
    blocks = ts.blocks_map(tasks)
    views = [ts.public(tasks[i], tasks, blocks, history=None) for i in ids]
    limit = whole(arg, "description_max_chars", 0)
    with_blockers = flag(arg, "with_blockers")
    cards, entries = [], []
    for view in views:
        blockers = [{"id": b, "status": tasks[b]["status"], "subject": tasks[b]["subject"]} for b in view["blockedBy"]
                    if with_blockers and b in tasks]
        history = history_slice(view, mode, since_rev)
        cards.append((tv.render_card(view, tasks, blockers, False, history, limit), tv.render_card(view, tasks, blockers, True, history, limit)))
        entries.append({**view, "history": history, **({"blockers": blockers} if blockers else {})})
    text, markdown = "\n".join(c[0] for c in cards), "\n\n".join(c[1] for c in cards)
    if len(entries) == 1:
        data = flatten_fields({**entries[0], "task": builtin_view(views[0])}, ctx)
    else:
        data = {"tasks": entries}
    return core.ToolResult(data=data, text=text, markdown=markdown, etag=cache.etag(text), digest="Odczytano zadanie"
                           if len(views) == 1 else f"Odczytano {len(views)} zadań", target=f"{views[0]['id']} {views[0]['subject']}",
                           ref=views[0]["id"])


# ---------------------------------------------------------------- danaco_task_list -------------------------------------------

def list_filters(arg: dict, include_done: bool) -> dict:
    status = core.choice_argument(arg, "status", ("pending", "in_progress", "completed", "blocked", "cancelled", "open", "all"), "all")
    assignee = arg.get(ts.ASSIGNEE)
    changed = arg.get("changed_since")
    return {"status": status, "assignee": str(assignee) if assignee not in (None, "") else "", "tag": arg.get("tag") or "",
            "ready": flag(arg, "ready"), "search": arg.get("search") or "", "overdue": flag(arg, "overdue"),
            "include_done": include_done, "parent_id": str(arg.get("parent_id") or ""),
            "done_days": int(core.setting(AREA, "LIST_DONE_DAYS", default=DEFAULTS["LIST_DONE_DAYS"], kind="int")),
            "changed_since": core.integer_argument(arg, "changed_since", 0, 0, 10**9) if changed is not None else None}


def list_page(arg: dict, ctx: core.Context, ordered_ids: list[str]) -> tuple[list[str], str]:
    """Strona identyfikatorów (limit/offset albo cursor) i kursor następnej strony."""
    limit, offset = whole(arg, "limit", 0, 10000), whole(arg, "offset", 0, 10**6)
    if ctx.cursor:
        page, nxt, _ = ctx.snapshots.page(ctx.cursor, limit or CURSOR_PAGE, ctx.session)
        return page, nxt or ""
    remaining = ordered_ids[offset:]
    if not limit or len(remaining) <= limit:
        return remaining, ""
    page, following, _ = ctx.snapshots.page(ctx.snapshots.put(remaining, session=ctx.session), limit, ctx.session)
    return page, following or ""


def task_list(arg: dict, ctx: core.Context) -> core.ToolResult:
    view = core.choice_argument(arg, "view", tv.VIEWS, "list")
    sort = core.choice_argument(arg, "sort", tv.SORTS, "id")
    order = core.choice_argument(arg, "order", ("asc", "desc"), "asc")
    group_by = core.choice_argument(arg, "group_by", tv.GROUPS, "")
    data_in = make_store(ctx.session).snapshot()
    tasks = data_in["tasks"]
    blocks = ts.blocks_map(tasks)
    views = [ts.public(t, tasks, blocks, keep_revision=True) for t in tasks.values()]
    index = {v["id"]: v for v in views}
    filters = list_filters(arg, flag(arg, "include_done"))
    selected, hidden = tv.filter_tasks(views, tasks, now=time.time(), **filters)
    selected = tv.sort_tasks(selected, sort, order)
    ids, next_cursor = list_page(arg, ctx, [v["id"] for v in selected]) if view == "list" else ([v["id"] for v in selected], "")
    page = [index[i] for i in ids if i in index]
    preference = arg.get("format") or core.setting(AREA, "LIST_FORMAT", default=DEFAULTS["LIST_FORMAT"], choices=LIST_PREFERENCES)
    text = tv.render_view(view, page, tasks, preference == "markdown", group_by)
    markdown = tv.render_view(view, page, tasks, True, group_by)
    data: dict = {"total": len(selected), "returned": len(page), "rev": data_in["rev"]}
    if view == "summary":
        data.update(tv.summary_data(selected, tasks))
    else:
        data["tasks"] = [tv.lean(t) for t in page]
    if hidden:
        data["hidden_done"] = hidden
    noun = activity.plural(hidden, "ukończone zadanie starsze", "ukończone zadania starsze", "ukończonych zadań starszych")
    control = [f"hint: {hidden} {noun} niż {filters['done_days']} dni ukryto (include_done=true pokazuje je)"] if hidden else []
    return core.ToolResult(data=flatten_fields(data, ctx), text=markdown if preference == "markdown" else text, markdown=markdown,
                           etag=cache.etag(text + json.dumps(data.get("tasks", []), sort_keys=True)), next_cursor=next_cursor,
                           digest=f"{len(selected)} {activity.plural(len(selected), 'zadanie', 'zadania', 'zadań')}", target=view,
                           control=control, truncated=bool(next_cursor))


# ---------------------------------------------------------------- danaco_task_update -----------------------------------------

def update_digest(outcome: dict, changes: dict) -> str:
    if outcome["deleted"] and not outcome["updated"]:
        return "Usunięto zadanie" if len(outcome["deleted"]) == 1 else f"Usunięto {len(outcome['deleted'])} zadań"
    first = outcome["updated"][0]
    if (first.get("statusChange") or {}).get("to") == "completed":
        text = "Zakończone" + (f": {changes['done_summary']}" if changes.get("done_summary") else "")
    elif first.get("statusChange"):
        text = f"Status: {first['statusChange']['from']} → {first['statusChange']['to']}"
    elif first["fields"]:
        text = "Zmieniono: " + ", ".join(first["fields"])
    else:
        text = "Bez zmian"
    if outcome["unblocked"]:
        text += f" (odblokowano {len(outcome['unblocked'])})"
    return text


def task_update(arg: dict, ctx: core.Context) -> core.ToolResult:
    ids = task_ids(arg)
    changes = {k: arg[k] for k in ts.UPDATE_KEYS if arg.get(k) is not None}
    expect = core.integer_argument(arg, "expect_rev", 0, 0, 10**9) if arg.get("expect_rev") is not None else None
    outcome = make_store(ctx.session).update(ids, changes, expect_rev=expect)
    data = {"success": True, "taskId": ids[0], "updatedFields": [], "updated": outcome["updated"], "deleted": outcome["deleted"],
            "rev": outcome["rev"]}
    if outcome["updated"]:
        data["updatedFields"] = outcome["updated"][0]["fields"]
        if outcome["updated"][0].get("statusChange"):
            data["statusChange"] = outcome["updated"][0]["statusChange"]
    control = warn_lines(outcome["warnings"])
    if outcome["unblocked"] and core.setting(AREA, "AUTO_UNBLOCK", default=DEFAULTS["AUTO_UNBLOCK"], kind="bool"):
        data["unblocked"] = outcome["unblocked"]
        control.insert(0, "unblocked: " + ",".join(outcome["unblocked"]))
    if len(ids) > 1:
        confirm = f"OK {len(ids)}"
    elif outcome["deleted"]:
        confirm = f"OK {ids[0]} deleted"
    else:
        confirm = f"OK {ids[0]} r{outcome['updated'][0]['rev']}"
    subject = outcome["updated"][0].get("subject", "") if outcome["updated"] else ""
    return core.ToolResult(data=data, confirm={"quiet": confirm, "compact": confirm}, digest=update_digest(outcome, changes),
                           target=f"{ids[0]} {subject}".strip() if len(ids) == 1 else f"{len(ids)} zadań", ref=ids[0], control=control,
                           allow_save=False)


# ---------------------------------------------------------------- danaco_report ---------------------------------------------

def report_tasks(sessions: list[str], start: str) -> tuple[list[dict], list[str]]:
    """Zadania sesji z podanej listy (jeden plik magazynu na sesję) zmienione od `start` i wiersz o pominiętych sesjach.

    Plik nieczytelny albo z niepoprawnym JSON jest pomijany; powód trafia do zwracanej listy."""
    found, skipped = [], []
    for name in sessions:
        if not os.path.exists(store_path(name)):
            continue
        try:
            tasks = ts.TaskStore(store_path(name)).snapshot()["tasks"]
        except ts.StoreError as error:
            skipped.append(f"{name} ({error.message.rstrip('.')})")
            continue
        blocks = ts.blocks_map(tasks)
        found += [ts.public(t, tasks, blocks) for t in tasks.values()]
    notes = [f"Pominięto zadania sesji: {', '.join(skipped)}"] if skipped else []
    return [t for t in found if t.get("updated_at", "") >= start], notes


def report_add(arg: dict, ctx: core.Context) -> core.ToolResult:
    items = rt.clean_items(arg.get("items"))
    title = core.text_argument(arg, "title", low=1, high=rt.TITLE_MAX)
    summary = core.text_argument(arg, "summary", low=1, high=rt.SUMMARY_MAX)
    log = rt.ReportLog(rt.reports_dir(ctx.session))
    added = log.add(items, time.time())
    log.set_meta(title, summary)
    confirm = f"OK {added}"
    return core.ToolResult(data={"added": added, "total": len(log.items())}, confirm={"quiet": confirm, "compact": confirm},
                           digest=f"Dodano {added} {activity.plural(added, 'wpis', 'wpisy', 'wpisów')} raportu", target="add",
                           allow_save=False)


def report_show(ctx: core.Context, sessions: list[str], start: str) -> core.ToolResult:
    items = rt.collect_items(sessions, start)
    meta = rt.ReportLog(rt.reports_dir(ctx.session)).meta()
    text = rt.render_items_text(items, meta)
    return core.ToolResult(data={**meta, "items": items, "total": len(items)}, text=text, etag=cache.etag(text),
                           digest=f"{len(items)} {activity.plural(len(items), 'wpis', 'wpisy', 'wpisów')} raportu", target="show")


def report_render(ctx: core.Context, sessions: list[str], start: str, scope: str) -> core.ToolResult:
    tasks, notes = report_tasks(sessions, start)
    report = rt.build_report(rt.collect_events(sessions, start), tasks, rt.collect_items(sessions, start),
                             rt.ReportLog(rt.reports_dir(ctx.session)).meta(),
                             int(core.setting("CORE", "REPORT_MAX_LINES", default=rt.DEFAULT_MAX_LINES, kind="int")), notes)
    text = rt.render_report_text(report)
    markdown = rt.render_report_markdown(report, ts.iso(time.time()))
    data = dict(report)
    control = []
    if scope == "session" and core.setting("CORE", "REPORT_AUTOSAVE", default=rt.CORE_SETTING_DEFAULTS["REPORT_AUTOSAVE"], kind="bool"):
        path = os.path.join(rt.reports_dir(ctx.session), "report.md")
        try:
            ts.atomic_write(path, markdown)
            data["report_file"] = path
        except OSError as error:
            control = [f"warn: raport nie został zapisany: {error.strerror or error.__class__.__name__}"]
    count = sum(len(v) for v in report["sections"].values())
    return core.ToolResult(data=data, text=text, markdown=markdown, etag=cache.etag(text), target="render", control=control,
                           digest=f"Raport: {count} {activity.plural(count, 'pozycja', 'pozycje', 'pozycji')}")


def report_stats(sessions: list[str], start: str) -> core.ToolResult:
    tasks, notes = report_tasks(sessions, start)
    stats = rt.build_stats(rt.collect_events(sessions, start), tasks, rt.collect_items(sessions, start))
    text = rt.render_stats_text(stats)
    if notes:
        stats["notes"] = notes
        text = "\n".join(([] if text == "0" else [text]) + notes)
    return core.ToolResult(data={"stats": stats}, text=text, etag=cache.etag(text), target="stats",
                           digest=f"{stats['events']} {activity.plural(stats['events'], 'zdarzenie', 'zdarzenia', 'zdarzeń')}")


def report_config() -> core.ToolResult:
    rows = rt.config_rows(dict(os.environ))
    return core.ToolResult(data={"config": rows}, text=rt.render_config_text(rows), target="config",
                           digest=f"{len(rows)} {activity.plural(len(rows), 'zmienna', 'zmienne', 'zmiennych')}")


def report_enabled() -> bool:
    return core.area_enabled("CORE") and core.setting("CORE", "REPORT_ENABLED", default=rt.CORE_SETTING_DEFAULTS["REPORT_ENABLED"],
                                                       kind="bool")


def report(arg: dict, ctx: core.Context) -> core.ToolResult:
    if not report_enabled():
        raise core.ToolError("disabled", "Raport jest wyłączony (DCC_TOOLS_CORE_REPORT_ENABLED=0 albo DANACO_CODE_CLI_TOOLS_CORE_ENABLED=0).")
    action = core.choice_argument(arg, "action", ("add", "show", "render", "stats", "config"), "", blank_default=False)
    scope = core.choice_argument(arg, "scope", rt.SCOPES, "session")
    if action == "add":
        return report_add(arg, ctx)
    if action == "config":
        return report_config()
    start = rt.scope_start(scope, arg.get("since") or "", time.time())
    sessions = rt.scope_sessions(scope, ctx.session)
    if action == "show":
        return report_show(ctx, sessions, start)
    return report_render(ctx, sessions, start, scope) if action == "render" else report_stats(sessions, start)


# ---------------------------------------------------------------- definicje narzędzi ---------------------------------------

def text_property(description: str, **extra) -> dict:
    return {"type": "string", "description": description, **extra}


def id_list_property(description: str) -> dict:
    return {"type": "array", "items": {"type": "string"}, "description": description}


TASK_ITEM = {"type": "object", "additionalProperties": False, "properties": {
    "ref": {"type": "string"}, "subject": {"type": "string"}, "description": {"type": "string"}, "activeForm": {"type": "string"},
    "status": {"type": "string", "enum": list(ts.STATUSES)}, "priority": {"type": "string", "enum": list(ts.PRIORITIES)},
    "tags": {"type": "array", "items": {"type": "string"}}, "blockedBy": {"type": "array", "items": {"type": "string"}},
    "blocks": {"type": "array", "items": {"type": "string"}}, ts.ASSIGNEE: {"type": "string"}, "metadata": {"type": "object"},
    "done_when": {"type": "string"}, "due": {"type": "string"}, "estimate_min": {"type": "integer"}, "parent_id": {"type": "string"}}}

SHARED_FIELDS = {
    "description": text_property("Opis zadania: zakres i kryterium wykonania. Domyślnie brak.", maxLength=ts.DESCRIPTION_MAX),
    "activeForm": text_property("Forma czynna do paska postępu, na przykład Piszę testy. Domyślnie brak.", maxLength=ts.SHORT_MAX),
    "priority": {"type": "string", "enum": list(ts.PRIORITIES), "description": "Priorytet: low, normal, high albo urgent. Domyślnie normal."},
    "tags": id_list_property(f"Tagi zadania, najwyżej {ts.TAGS_MAX} (litery, cyfry, . : / # + @ -). Domyślnie brak."),
    ts.ASSIGNEE: text_property("Osoba odpowiedzialna za zadanie: numer agenta albo nazwa; pusty napis zdejmuje przypisanie. Domyślnie brak.",
                               maxLength=ts.ASSIGNEE_MAX),
    "metadata": {"type": "object",
                 "description": f"Dane dodatkowe do {ts.METADATA_MAX_CHARS} znaków; w zmianie null usuwa klucz. Domyślnie brak."},
    "done_when": text_property("Kryterium ukończenia widoczne w karcie zadania. Domyślnie brak.", maxLength=ts.SHORT_MAX),
    "due": text_property("Termin w postaci RRRR-MM-DD albo RRRR-MM-DDTGG:MM. Domyślnie brak."),
    "estimate_min": {"type": "integer", "minimum": 0, "description": "Szacunek pracy w minutach. Domyślnie brak."},
    "parent_id": text_property("Numer zadania nadrzędnego (widok tree). Domyślnie brak."),
}

CREATE_DESCRIPTION = (
    "Tworzy zadanie albo wsad zadań na liście sesji z zależnościami, priorytetem, tagami i przypisaniem.\n\n"
    "# Instrukcje\n"
    "- Jedno zadanie: pola subject i description. Wsad: pole tasks; każdy element może mieć ref, a blockedBy, blocks i parent_id "
    "wskazują ref z tego wsadu albo numer istniejącego zadania.\n"
    "- Wsad jest atomowy: błąd w jednym zadaniu nie tworzy żadnego. Zależność tworząca cykl jest odrzucana.\n"
    "- dedupe=true zwraca istniejące otwarte zadanie o tym samym temacie zamiast kopii.\n"
    "- Wynik to numer zadania (OK 3) albo lista numerów.\n"
    "- Przykład: subject=\"Dodać test kontraktu\", priority=\"high\", tags=[\"testy\"].\n\n"
    "NIE należy tworzyć zadań dla pojedynczych oczywistych kroków ani umieszczać w metadata treści poufnych.")
GET_DESCRIPTION = (
    "Zwraca kartę zadania: pola, opis, blokady i ostatnie wpisy historii zmian.\n\n"
    "# Instrukcje\n"
    "- taskId wskazuje zadanie; ids dokłada kolejne. history: none, last (domyślnie) albo full; since_rev zwraca wpisy nowsze "
    "niż rewizja.\n"
    "- with_blockers=true dopisuje stan zadań blokujących.\n"
    "- unchanged_since z poprzednim etagiem zwraca samo potwierdzenie braku zmian.\n"
    "- Przykład: taskId=\"3\", history=\"full\".\n\n"
    "NIE należy odczytywać wszystkich zadań pojedynczo; do przeglądu służy danaco_task_list.")
LIST_DESCRIPTION = (
    "Wypisuje zadania sesji z filtrami oraz widokami list, summary, board i tree.\n\n"
    "# Instrukcje\n"
    "- Filtry: status (open obejmuje pending, in_progress i blocked), przypisanie, tag, ready (pending bez niezakończonych blokad), "
    "search, overdue, changed_since (rewizja z poprzedniej odpowiedzi).\n"
    "- Zakończone starsze niż DCC_TOOLS_TASKS_LIST_DONE_DAYS dni są ukryte, chyba że include_done=true albo podano status.\n"
    "- Wiersz: numer, status, priorytet, temat oraz pary klucz=wartość: przypisanie, wait (blokady), due i tags. Pusty wynik to 0.\n"
    "- limit i offset dotyczą widoku list; kolejna strona: cursor z odpowiedzi.\n"
    "- Przykład: status=\"open\", ready=true, sort=\"priority\".\n\n"
    "NIE należy wywoływać tego narzędzia po każdej zmianie; wynik zmiany zawiera potrzebne potwierdzenie.")
UPDATE_DESCRIPTION = (
    "Zmienia status, pola i zależności jednego lub wielu zadań albo usuwa zadanie.\n\n"
    "# Instrukcje\n"
    "- taskId wskazuje zadanie; ids dokłada kolejne (masowo zmienia się tylko status, priorytet, przypisanie, tagi i zależności).\n"
    "- status: pending, in_progress, completed, blocked, cancelled albo deleted (usuwa zadanie i zdejmuje je z zależności).\n"
    "- Zależności: addBlockedBy, removeBlockedBy, addBlocks, removeBlocks; cykl jest odrzucany. Zadania, które po zmianie "
    "mogą ruszyć, wracają w linii unblocked.\n"
    "- done_summary przy completed trafia do tablicy i raportu; expect_rev odrzuca zmianę, gdy zadanie zmieniono w międzyczasie.\n"
    "- Przykład: taskId=\"3\", status=\"completed\", done_summary=\"Test dodany\".\n\n"
    "NIE należy zamykać zadania bez wykonania jego kryterium ani zmieniać zadań cudzych agentów bez potrzeby.")
REPORT_DESCRIPTION = (
    "Składa raport sesji (wykonane, problemy, decyzje, następne) z dziennika aktywności i zadań bez udziału modelu.\n\n"
    "# Instrukcje\n"
    "- add: dopisuje wpisy items (kind: done, problem, decision, next) oraz title i summary.\n"
    "- show: wpisy ręczne; render: raport z dziennika, zadań i wpisów (zapisuje też plik reports/report.md sesji); stats: liczby "
    "zdarzeń: errors (błędy narzędzi i limity), denied (odmowy), exited (zadania z kodem wyjścia ≠ 0), stopped (zatrzymane) oraz unchanged "
    "(wyniki bez zmian); config: efektywne zmienne DCC_TOOLS_*.\n"
    "- scope: session, today albo all; since zawęża od czasu UTC. Zadania pochodzą z katalogu DCC_TOOLS_TASKS_DIR: przy domyślnym "
    "katalogu sesji raport obejmuje zadania tylko bieżącej sesji, a zdarzenia wszystkich sesji z zakresu.\n"
    "- Raport po kompaktowaniu kontekstu pozwala odtworzyć, co już wykonano.\n"
    "- Przykład: action=\"add\", items=[{\"kind\": \"done\", \"text\": \"Testy przechodzą\"}].\n\n"
    "NIE należy przepisywać raportu ręcznie do odpowiedzi ani wpisywać do niego treści poufnych.")


def create_spec() -> core.ToolSpec:
    """Definicja narzędzia danaco_task_create."""
    return (
        core.ToolSpec(
            "danaco_task_create", task_create, "Utworzenie zadania", CREATE_DESCRIPTION,
            {"subject": text_property("Temat zadania w trybie pojedynczym. Domyślnie brak (wtedy wymagane jest pole tasks).",
                                      maxLength=ts.SUBJECT_MAX),
             "description": SHARED_FIELDS["description"], "activeForm": SHARED_FIELDS["activeForm"],
             "status": {"type": "string", "enum": list(ts.STATUSES), "description": "Stan początkowy zadania. Domyślnie pending."},
             "priority": SHARED_FIELDS["priority"], "tags": SHARED_FIELDS["tags"],
             "blockedBy": id_list_property("Numery zadań, na które to zadanie czeka. Domyślnie brak."),
             "blocks": id_list_property("Numery zadań, które czekają na to zadanie. Domyślnie brak."),
             ts.ASSIGNEE: SHARED_FIELDS[ts.ASSIGNEE], "metadata": SHARED_FIELDS["metadata"],
             "ref": text_property("Lokalna nazwa zadania we wsadzie, zaczyna się literą. Domyślnie brak.", maxLength=31),
             "tasks": {"type": "array", "items": TASK_ITEM, "maxItems": 200,
                       "description": "Wsad zadań z polami jak w trybie pojedynczym. Domyślnie brak."},
             "dedupe": {"type": "boolean", "description": "Czy zwrócić istniejące otwarte zadanie o tym samym temacie. Domyślnie false."},
             "done_when": SHARED_FIELDS["done_when"], "due": SHARED_FIELDS["due"], "estimate_min": SHARED_FIELDS["estimate_min"],
             "parent_id": SHARED_FIELDS["parent_id"]},
            [], {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": False},
            {"task": {"type": "object"}, "tasks": {"type": "array"}, "created": {"type": "array"}, "refs": {"type": "object"},
             "duplicates": {"type": "array"}, "rev": {"type": "integer"}},
            "task", levels={"tasks": "S", "ref": "S", "dedupe": "S", "done_when": "S", "due": "S", "estimate_min": "S", "parent_id": "S"},
            target=lambda a: str(a.get("subject") or "wsad")))


def get_spec() -> core.ToolSpec:
    """Definicja narzędzia danaco_task_get."""
    return (
        core.ToolSpec(
            "danaco_task_get", task_get, "Odczyt zadania", GET_DESCRIPTION,
            {"taskId": text_property("Numer zadania."),
             "ids": id_list_property("Dodatkowe numery zadań w tym samym wywołaniu. Domyślnie brak."),
             "history": {"type": "string", "enum": ["none", "last", "full"], "description": "Zakres historii: none, last albo full. Domyślnie last."},
             "since_rev": {"type": "integer", "minimum": 0, "description": "Zwraca wpisy historii nowsze niż ta rewizja. Domyślnie 0."},
             "with_blockers": {"type": "boolean", "description": "Czy dopisać stan zadań blokujących. Domyślnie false."},
             "description_max_chars": {"type": "integer", "minimum": 0, "description": "Ucina opis do tylu znaków; 0 nie ucina. Domyślnie 0."}},
            ["taskId"], {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
            {"id": {"type": "string"}, "subject": {"type": "string"}, "description": {"type": "string"}, "status": {"type": "string"},
             "priority": {"type": "string"}, ts.ASSIGNEE: {"type": "string"}, "tags": {"type": ["array", "string"]},
             "blockedBy": {"type": ["array", "string"]}, "blocks": {"type": ["array", "string"]}, "rev": {"type": "integer"},
             "history": {"type": ["array", "string"]}, "blockers": {"type": "array"}, "task": {"type": "object"},
             "tasks": {"type": "array"}, "activeForm": {"type": "string"}, "due": {"type": "string"}, "done_when": {"type": "string"},
             "done_summary": {"type": "string"}, "parent_id": {"type": "string"}, "estimate_min": {"type": "integer"},
             "metadata": {"type": "object"}, "created_at": {"type": "string"}, "updated_at": {"type": "string"},
             "closed_at": {"type": "string"}}, "task",
            levels={"ids": "S", "history": "S", "since_rev": "S", "with_blockers": "S", "description_max_chars": "F"},
            target=lambda a: str(a.get("taskId") or "-")))


def list_spec() -> core.ToolSpec:
    """Definicja narzędzia danaco_task_list."""
    return (
        core.ToolSpec(
            "danaco_task_list", task_list, "Lista zadań", LIST_DESCRIPTION,
            {"status": {"type": "string", "enum": ["pending", "in_progress", "completed", "blocked", "cancelled", "open", "all"],
                        "description": "Filtr statusu; open to pending, in_progress i blocked. Domyślnie all."},
             ts.ASSIGNEE: text_property("Filtr przypisania: numer agenta albo nazwa. Domyślnie brak."),
             "tag": text_property("Filtr tagu. Domyślnie brak."),
             "view": {"type": "string", "enum": list(tv.VIEWS), "description": "Widok: list, summary, board albo tree. Domyślnie list."},
             "ready": {"type": "boolean", "description": "Czy tylko zadania pending bez niezakończonych blokad. Domyślnie false."},
             "include_done": {"type": "boolean", "description": "Czy pokazać także dawno zakończone zadania. Domyślnie false."},
             "sort": {"type": "string", "enum": list(tv.SORTS), "description": "Sortowanie: priority, updated, created albo id. Domyślnie id."},
             "order": {"type": "string", "enum": ["asc", "desc"], "description": "Kierunek sortowania. Domyślnie asc."},
             "group_by": {"type": "string", "enum": list(tv.GROUPS), "description": "Grupowanie widoku list. Domyślnie brak."},
             "search": text_property("Fragment tematu, opisu albo tagu. Domyślnie brak."),
             "overdue": {"type": "boolean", "description": "Czy tylko otwarte zadania po terminie. Domyślnie false."},
             "changed_since": {"type": "integer", "minimum": 0, "description": "Tylko zadania zmienione po tej rewizji magazynu. Domyślnie brak."},
             "limit": {"type": "integer", "minimum": 0, "description": "Rozmiar strony widoku list; 0 oznacza całość. Domyślnie 0."},
             "offset": {"type": "integer", "minimum": 0, "description": "Liczba pominiętych zadań widoku list. Domyślnie 0."},
             "parent_id": text_property("Tylko dzieci tego zadania. Domyślnie brak.")},
            [], {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
            {"tasks": {"type": ["array", "string"]}, "total": {"type": "integer"}, "returned": {"type": "integer"}, "rev": {"type": "integer"},
             "counts": {"type": "object"}, "progress": {"type": "integer"}, "ready": {"type": ["array", "string"]},
             "hidden_done": {"type": "integer"}}, "task",
            common=["verbosity", "fields", "format", "meta", "budget_tokens", "unchanged_since", "cursor", "save_to"],
            levels={"view": "S", "ready": "S", "include_done": "S", "sort": "S", "order": "S", "group_by": "S", "search": "S",
                    "overdue": "S", "changed_since": "S", "limit": "S", "offset": "S", "parent_id": "F"},
            target=lambda a: str(a.get("view") or "list")))


def update_spec() -> core.ToolSpec:
    """Definicja narzędzia danaco_task_update."""
    return (
        core.ToolSpec(
            "danaco_task_update", task_update, "Zmiana zadania", UPDATE_DESCRIPTION,
            {"taskId": text_property("Numer zmienianego zadania."),
             "ids": id_list_property("Dodatkowe numery zadań zmienianych tak samo. Domyślnie brak."),
             "status": {"type": "string", "enum": [*ts.STATUSES, "deleted"], "description": "Nowy status; deleted usuwa zadanie. Domyślnie bez zmiany."},
             "subject": text_property("Nowy temat. Domyślnie bez zmiany.", maxLength=ts.SUBJECT_MAX),
             "description": SHARED_FIELDS["description"], "activeForm": SHARED_FIELDS["activeForm"],
             "priority": {**SHARED_FIELDS["priority"], "description": "Priorytet: low, normal, high albo urgent. Domyślnie bez zmiany."},
             ts.ASSIGNEE: SHARED_FIELDS[ts.ASSIGNEE], "metadata": SHARED_FIELDS["metadata"],
             "tags": SHARED_FIELDS["tags"], "add_tags": id_list_property("Tagi do dopisania. Domyślnie brak."),
             "remove_tags": id_list_property("Tagi do usunięcia. Domyślnie brak."),
             "addBlockedBy": id_list_property("Numery zadań, na które zadanie ma czekać. Domyślnie brak."),
             "removeBlockedBy": id_list_property("Numery blokad do zdjęcia. Domyślnie brak."),
             "addBlocks": id_list_property("Numery zadań, które mają czekać na to zadanie. Domyślnie brak."),
             "removeBlocks": id_list_property("Numery zadań, które przestają czekać na to zadanie. Domyślnie brak."),
             "comment": text_property("Uzasadnienie zmiany do historii zadania. Domyślnie brak.", maxLength=ts.SHORT_MAX),
             "done_summary": text_property(f"Podsumowanie ukończenia do {ts.DONE_SUMMARY_MAX} znaków. Domyślnie brak.",
                                           maxLength=ts.DONE_SUMMARY_MAX),
             "expect_rev": {"type": "integer", "minimum": 0, "description": "Oczekiwana rewizja zadania; inna odrzuca zmianę. Domyślnie brak."},
             "done_when": SHARED_FIELDS["done_when"], "due": SHARED_FIELDS["due"], "estimate_min": SHARED_FIELDS["estimate_min"],
             "parent_id": SHARED_FIELDS["parent_id"]},
            ["taskId"], {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": False, "openWorldHint": False},
            {"success": {"type": "boolean"}, "taskId": {"type": "string"}, "updatedFields": {"type": "array"}, "statusChange": {"type": "object"},
             "updated": {"type": "array"}, "deleted": {"type": "array"}, "unblocked": {"type": "array"}, "rev": {"type": "integer"}},
            "task", levels={"ids": "S", "tags": "B", "add_tags": "S", "remove_tags": "S", "removeBlockedBy": "S", "removeBlocks": "S",
                            "comment": "S", "done_summary": "S", "expect_rev": "S", "done_when": "F", "due": "F", "estimate_min": "F",
                            "parent_id": "S", "priority": "S"},
            target=lambda a: str(a.get("taskId") or "-")))


def report_spec() -> core.ToolSpec:
    """Definicja narzędzia danaco_report."""
    return (
        core.ToolSpec(
            "danaco_report", report, "Raport sesji", REPORT_DESCRIPTION,
            {"action": {"type": "string", "enum": ["add", "show", "render", "stats", "config"], "description": "Operacja raportu."},
             "title": text_property("Tytuł raportu zapisywany przy add. Domyślnie bez zmiany.", maxLength=rt.TITLE_MAX),
             "summary": text_property("Streszczenie raportu do 600 znaków zapisywane przy add. Domyślnie bez zmiany.", maxLength=rt.SUMMARY_MAX),
             "items": {"type": "array", "maxItems": rt.ITEMS_PER_CALL, "items": {"type": "object", "additionalProperties": False, "properties": {
                 "kind": {"type": "string", "enum": list(rt.KINDS)}, "text": {"type": "string", "maxLength": rt.ITEM_TEXT_MAX},
                 "ref": {"type": "string"}}, "required": ["kind", "text"]},
                 "description": "Wpisy dla add: kind (done, problem, decision, next), text i opcjonalnie ref. Domyślnie brak."},
             "scope": {"type": "string", "enum": list(rt.SCOPES), "description": "Zakres danych: session, today albo all. Domyślnie session."},
             "since": text_property("Dolna granica czasu UTC (RRRR-MM-DD lub RRRR-MM-DDTGG:MM:SSZ). Domyślnie bez granicy.")},
            ["action"], {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": False},
            {"added": {"type": "integer"}, "total": {"type": "integer"}, "title": {"type": "string"}, "summary": {"type": "string"},
             "items": {"type": "array"}, "sections": {"type": "object"}, "sources": {"type": "object"}, "report_file": {"type": "string"},
             "stats": {"type": "object"}, "config": {"type": "array"}},
            "report", common=["verbosity", "fields", "format", "meta", "budget_tokens", "unchanged_since", "save_to"],
            levels={"scope": "S", "since": "S", "title": "S", "summary": "S"},
            target=lambda a: str(a.get("action") or "-")))


def tool_definitions() -> dict:
    """Narzędzia serwera; raport tylko przy włączonej funkcji raportu."""
    tools = {"danaco_task_create": create_spec(), "danaco_task_get": get_spec(), "danaco_task_list": list_spec(),
             "danaco_task_update": update_spec()}
    if report_enabled():
        tools["danaco_report"] = report_spec()
    return tools


SERVER = core.Server("danaco-tasks-mcp", VERSION, tool_definitions, INSTRUCTIONS, area=AREA)


def main() -> None:
    SERVER.serve()


if __name__ == "__main__":
    main()
