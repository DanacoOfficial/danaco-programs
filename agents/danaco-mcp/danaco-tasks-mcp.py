#!/usr/bin/env python3
# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Serwer MCP (stdio) danaco-tasks-mcp: zadania sesji (danaco_task_create, _get, _list, _update) i raport sesji (danaco_report) i pulpit sesji (danaco_status).

Stan zadań: tasks_store.py, widoki: tasks_views.py, raport: report_tool.py, pulpit: status_tool.py; protokół, pola wspólne i dziennik aktywności: mcp_core.py.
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
import mcp_resources
import report_tool as rt
import results_output
import session_summary
import status_tool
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
    "dla Danaco Official w oknie aplikacji jako tablica sesji."
)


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


def progress_bar_enabled() -> bool:
    """`DANACO_CODE_CLI_TOOLS_TASKS_PROGRESS_BAR` (domyślnie 1): widoki zadań i tablica tasks.md pokazują pasek postępu przy zadaniach z polem progress."""
    return bool(core.setting(AREA, "PROGRESS_BAR", default=True, kind="bool"))


def write_board(session: str, data: dict) -> list[str]:
    """Zapisuje tasks.md w katalogu wyników sesji; zwraca ostrzeżenia."""
    if not core.setting(AREA, "BOARD_SYNC", default=DEFAULTS["BOARD_SYNC"], kind="bool"):
        return []
    text = tv.render_board_file(data["tasks"], session, data["rev"], time.time(), progress_bar_enabled())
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
                        native=native_dir(session), on_change=lambda data: write_board(session, data),
                        notify=lambda reason: session_summary.refresh(reason, session=session),
                        on_saved=notify_tasks_changed)


def warn_lines(warnings: list[str]) -> list[str]:
    return [f"warn: {text[:190]}" for text in warnings]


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


def create_progress_specs(specs: list) -> list:
    """Pole progress zadań (tryb pojedynczy i elementy wsadu) jako liczba 0–100; napis z cyframi akceptowany, reszta to błąd argumentów."""
    return [{**spec, "progress": core.integer_argument(spec, "progress", 0, 0, 100)} if isinstance(spec, dict) and spec.get("progress") is not None
            else spec for spec in specs]


def create_links(result: core.ToolResult, created: list[str]) -> None:
    """Odnośniki wyniku: karta każdego utworzonego zadania i tablica sesji (przy BOARD_SYNC=1)."""
    for tid in created:
        result.add_link(TASK_PREFIX + tid, f"Zadanie {tid}.", "text/markdown", f"zadanie {tid}")
    if created and core.setting(AREA, "BOARD_SYNC", default=DEFAULTS["BOARD_SYNC"], kind="bool"):
        result.add_link(BOARD_URI, "Tablica zadań sesji.", "text/markdown", "tasks.md")


def task_create(arg: dict, ctx: core.Context) -> core.ToolResult:
    specs = create_progress_specs(build_create_specs(arg))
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
    result = core.ToolResult(data=data, confirm={"quiet": confirm, "compact": confirm}, digest=digest, target=target,
                             ref=ids[0] if ids else "", control=warn_lines(outcome["warnings"]), allow_save=False)
    create_links(result, outcome["created"])
    return result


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
        blockers = [{"id": b, "status": tasks[b]["status"], "subject": tasks[b]["subject"], **get_progress_item(tasks[b])}
                    for b in view["blockedBy"] if with_blockers and b in tasks]
        history = history_slice(view, mode, since_rev)
        cards.append((tv.render_card(view, tasks, blockers, False, history, limit), tv.render_card(view, tasks, blockers, True, history, limit)))
        entries.append({**view, "history": history, **({"blockers": blockers} if blockers else {})})
    text, markdown = "\n".join(c[0] for c in cards), "\n\n".join(c[1] for c in cards)
    if len(entries) == 1:
        data = flatten_fields({**entries[0], "task": builtin_view(views[0])}, ctx)
    else:
        data = {"tasks": entries}
    result = core.ToolResult(data=data, text=text, markdown=markdown, etag=cache.etag(text), digest="Odczytano zadanie"
                             if len(views) == 1 else f"Odczytano {len(views)} zadań", target=f"{views[0]['id']} {views[0]['subject']}",
                             ref=views[0]["id"])
    get_add_links(result, views)
    return result


def get_progress_item(task: dict) -> dict:
    """Pole `progress` zadania blokującego w danych wyniku, tylko gdy zadanie ma poprawny postęp."""
    percent = tv.get_progress_value(task)
    return {} if percent is None else {"progress": percent}


def get_add_links(result: core.ToolResult, views: list[dict]) -> None:
    """Odnośniki `resource_link` `danaco://task/<id>` do kart zadań wyniku (taskId i ids); liczbę ogranicza rdzeń (RESULT_LINKS_MAX)."""
    for view in views:
        result.add_link(f"{TASK_PREFIX}{view['id']}", f"{view['id']} {view['subject']}", "text/markdown", f"task-{view['id']}")


def list_filters(arg: dict, include_done: bool) -> dict:
    status = core.choice_argument(arg, "status", ("pending", "in_progress", "completed", "blocked", "cancelled", "open", "all"), "all")
    assignee = arg.get(ts.ASSIGNEE)
    changed = arg.get("changed_since")
    return {"status": status, "assignee": str(assignee) if assignee not in (None, "") else "", "tag": core.text_argument(arg, "tag"),
            "ready": flag(arg, "ready"), "search": core.text_argument(arg, "search"), "overdue": flag(arg, "overdue"),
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


def list_timeline_footer(ctx: core.Context, next_cursor: str) -> str:
    """Wiersz `…[+<liczba pozostałych wierszy zadań>L, cursor=<kursor>]` pod stroną widoku timeline."""
    _items, _following, total = ctx.snapshots.page(next_cursor, 1, ctx.session)
    return f"…[+{max(0, total - int(next_cursor.rsplit('.', 1)[1]))}L, cursor={next_cursor}]"


def task_list(arg: dict, ctx: core.Context) -> core.ToolResult:
    view = core.choice_argument(arg, "view", tv.VIEWS, "list")
    sort = core.choice_argument(arg, "sort", tv.SORTS, "id")
    order = core.choice_argument(arg, "order", ("asc", "desc"), "asc")
    group_by = core.choice_argument(arg, "group_by", tv.GROUPS, "")
    if view == "timeline" and group_by:
        raise core.ArgumentError("group_by nie łączy się z view=timeline")
    data_in = make_store(ctx.session).snapshot()
    tasks = data_in["tasks"]
    blocks = ts.blocks_map(tasks)
    views = [ts.public(t, tasks, blocks, keep_revision=True) for t in tasks.values()]
    index = {v["id"]: v for v in views}
    filters = list_filters(arg, flag(arg, "include_done"))
    selected, hidden = tv.filter_tasks(views, tasks, now=time.time(), **filters)
    selected = tv.sort_tasks(selected, sort, order)
    moment = time.time()
    if view == "timeline":
        selected = tv.timeline_sorted(selected, moment)
    ids, next_cursor = list_page(arg, ctx, [v["id"] for v in selected]) if view in ("list", "timeline") else ([v["id"] for v in selected], "")
    page = [index[i] for i in ids if i in index]
    preference = arg.get("format") or core.setting(AREA, "LIST_FORMAT", default=DEFAULTS["LIST_FORMAT"], choices=LIST_PREFERENCES)
    bar = progress_bar_enabled()
    text = tv.render_view(view, page, tasks, preference == "markdown", group_by, bar, moment)
    markdown = tv.render_view(view, page, tasks, True, group_by, bar, moment)
    if view == "timeline" and next_cursor:
        footer = list_timeline_footer(ctx, next_cursor)
        text, markdown = f"{text}\n{footer}", f"{markdown}\n{footer}"
    data: dict = {"total": len(selected), "returned": len(page), "rev": data_in["rev"]}
    if view == "summary":
        data.update(tv.summary_data(selected, tasks))
    elif view == "timeline":
        data["groups"] = [{**g, "tasks": [tv.lean(t) for t in g["tasks"]]} for g in tv.timeline_groups(page, moment)]
    else:
        data["tasks"] = [tv.lean(t) for t in page]
    if hidden:
        data["hidden_done"] = hidden
    noun = activity.plural(hidden, "ukończone zadanie starsze", "ukończone zadania starsze", "ukończonych zadań starszych")
    control = [f"hint: {hidden} {noun} niż {filters['done_days']} dni ukryto (include_done=true pokazuje je)"] if hidden else []
    result = core.ToolResult(data=flatten_fields(data, ctx), text=markdown if preference == "markdown" else text, markdown=markdown,
                             etag=cache.etag(text + json.dumps(data.get("tasks", []), sort_keys=True)
                                             + (json.dumps(data["groups"], sort_keys=True) if "groups" in data else "")),
                             next_cursor=next_cursor, digest=f"{len(selected)} {activity.plural(len(selected), 'zadanie', 'zadania', 'zadań')}",
                             target=view, control=control, truncated=bool(next_cursor))
    list_add_links(result, ctx.session, page)
    return result


def list_add_links(result: core.ToolResult, session: str, page: list[dict]) -> None:
    """Odnośniki wyniku listy: `danaco://tasks`, `danaco://session/tasks.md` (gdy plik istnieje) i `danaco://task/<id>` zadań strony wyniku;
    adres `danaco://` tylko wtedy, gdy ten proces obsługuje go w `resources/read`."""
    if core._resource_registered(TASKS_URI):  # noqa: SLF001 — rdzeń rozstrzyga, czy adres danaco:// jest obsługiwany w tym procesie
        result.add_link(TASKS_URI, "wykaz zadań", "text/plain")
    board = os.path.join(results_output.session_dir(session), "tasks.md")
    if core._resource_registered(BOARD_URI):  # noqa: SLF001
        if os.path.isfile(board):
            item = core.link_item(BOARD_URI, "tablica zadań sesji", "text/markdown")
            item["path"] = board
            result.links.append(item)
    elif os.path.isfile(board):
        result.add_link(board, "tablica zadań sesji", "text/markdown")
    for task in page:
        uri = TASK_PREFIX + task["id"]
        if core._resource_registered(uri):  # noqa: SLF001
            result.add_link(uri, f"zadanie {task['id']}: {task['subject']}"[:200], "text/markdown", f"{task['id']} {task['subject']}")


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
    result = core.ToolResult(data=data, confirm={"quiet": confirm, "compact": confirm}, digest=update_digest(outcome, changes),
                             target=f"{ids[0]} {subject}".strip() if len(ids) == 1 else f"{len(ids)} zadań", ref=ids[0], control=control,
                             allow_save=False)
    update_add_links(result, [item["id"] for item in outcome["updated"]])
    return result


def update_add_links(result: core.ToolResult, changed: list[str]) -> None:
    """Odnośniki `resource_link` zmienionych zadań (`danaco://task/<id>`) i tablicy `danaco://session/tasks.md`; po usunięciu tylko tablica."""
    for tid in changed:
        result.add_link(TASK_PREFIX + tid, f"zadanie {tid}", "text/markdown")
    result.add_link(BOARD_URI, "tablica zadań sesji", "text/markdown")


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
    if core.setting("CORE", "REPORT_AUTOSAVE", default=rt.CORE_SETTING_DEFAULTS["REPORT_AUTOSAVE"], kind="bool"):
        rt.saved()  # raport sesji zmienił treść (wpisy ręczne): `updated` dla danaco://session/report.md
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


def report_max_lines() -> int:
    return int(core.setting("CORE", "REPORT_MAX_LINES", default=rt.DEFAULT_MAX_LINES, kind="int"))


def report_link(result: core.ToolResult, session: str, name: str = "report.md") -> core.ToolResult:
    """Dokłada odnośnik do pliku raportu sesji (`danaco://session/report.md`), gdy plik istnieje; bez zarejestrowanego zasobu odnośnik jest `file://`."""
    path = os.path.join(rt.reports_dir(session), name)
    if os.path.isfile(path):
        result.add_link(REPORT_URI if mcp_resources.is_registered(REPORT_URI) else path, "raport sesji")
    return result


def report_link_status(result: core.ToolResult) -> core.ToolResult:
    """Odnośnik do stanu sesji (`danaco://session/status`) dla wyniku `stats`."""
    uri = mcp_resources.SESSION_PREFIX + "status"
    if mcp_resources.is_registered(uri):
        result.add_link(uri, "stan sesji")
    return result


def report_activity_arguments(arg: dict) -> tuple[list[str], list[str], int]:
    """Pola action=activity: stany, narzędzia i liczba zdarzeń (domyślnie 50, 1–500)."""
    statuses, tools = rt.report_clean_statuses(arg.get("statuses")), rt.report_clean_tools(arg.get("tools"))
    try:
        limit = core.integer_argument({"limit": arg["limit"]} if arg.get("limit") is not None else {}, "limit", rt.ACTIVITY_LIMIT_DEFAULT,
                                      1, rt.ACTIVITY_LIMIT_MAX)
    except core.ArgumentError as error:
        raise rt.report_argument_error(str(error)) from None
    return statuses, tools, limit


def report_activity(arg: dict, ctx: core.Context, sessions: list[str], start: str) -> core.ToolResult:
    statuses, tools, limit = report_activity_arguments(arg)
    events = rt.collect_events(sessions, start)
    shown, older = rt.report_select_events(events, statuses, tools, limit)
    shown = [rt.report_mask_event(e) for e in shown]
    next_cursor = ctx.snapshots.put(older, {"view": rt.ACTIVITY_VIEW, "total": len(events)}, session=ctx.session) if older else ""
    text = rt.report_activity_text(shown, len(events))
    return core.ToolResult(data={"events": shown, "total": len(events), "returned": len(shown)}, text=text, etag=cache.etag(text),
                           next_cursor=next_cursor, target="activity",
                           digest=f"{len(shown)} {activity.plural(len(shown), 'zdarzenie', 'zdarzenia', 'zdarzeń')} dziennika")


def report_activity_page(arg: dict, ctx: core.Context) -> core.ToolResult:
    """Starsze zdarzenia dziennika z migawki `cursor` (strona = `limit`, domyślnie 50), w kolejności czasu."""
    _statuses, _tools, limit = report_activity_arguments({"limit": arg.get("limit")})
    meta = ctx.snapshots.get(ctx.cursor, ctx.session).get("meta", {})
    if meta.get("view") != rt.ACTIVITY_VIEW:
        raise core.ToolError("invalid_argument", "Kursor pochodzi z innej akcji raportu niż activity.", 'Przykład: action="render", cursor="<next_cursor>".')
    page, following, _count = ctx.snapshots.page(ctx.cursor, limit, ctx.session)
    shown = [rt.report_mask_event(e) for e in reversed(page)]
    text = rt.report_activity_text(shown, int(meta.get("total", len(shown))))
    return core.ToolResult(data={"events": shown, "total": int(meta.get("total", len(shown))), "returned": len(shown)}, text=text,
                           etag=cache.etag(text), next_cursor=following or "", target="activity",
                           digest=f"Starsze zdarzenia dziennika: {len(shown)}")


def report_export_format(arg: dict) -> str:
    value = arg.get("export_format")
    if value is not None and value not in rt.EXPORT_FORMATS:
        raise rt.report_argument_error(f"export_format przyjmuje wyłącznie wartości: {', '.join(rt.EXPORT_FORMATS)}; podano {value!r}.")
    return str(core.setting("CORE", "REPORT_EXPORT_FORMAT", value, default=rt.EXPORT_DEFAULT_FORMAT, choices=rt.EXPORT_FORMATS))


def report_export(arg: dict, ctx: core.Context, sessions: list[str], start: str) -> core.ToolResult:
    """Zapisuje raport do `reports/report.<md|html|json>` (atomowo, 0660; nadpisuje poprzedni eksport tej postaci) i zwraca odnośnik."""
    export_format = report_export_format(arg)
    tasks, notes = report_tasks(sessions, start)
    events, items = rt.collect_events(sessions, start), rt.collect_items(sessions, start)
    meta = rt.ReportLog(rt.reports_dir(ctx.session)).meta()
    report = rt.build_report(events, tasks, items, meta, report_max_lines(), notes)
    generated = ts.iso(time.time())
    if export_format == "html":
        content = rt.report_render_html(report, tasks, events, generated, ctx.session)
    elif export_format == "json":
        content = rt.report_render_json(report, generated, ctx.session)
    else:
        content = rt.mark_markdown(rt.render_report_markdown(report, generated))
    path = rt.report_export_path(ctx.session, export_format)
    try:
        ts.atomic_write(path, content)
    except OSError as error:
        raise core.ToolError("internal", f"Eksport raportu nie został zapisany: {error.strerror or error.__class__.__name__}.") from None
    size = os.path.getsize(path)
    if export_format == "md":
        rt.saved()
    confirm = f"OK export {path} ({size} B)"
    result = core.ToolResult(data={"export_file": path, "export_format": export_format, "export_bytes": size},
                             confirm={"quiet": confirm, "compact": confirm}, target="export", allow_save=False,
                             digest=f"Wyeksportowano raport ({export_format}, {size} B)")
    if export_format == "md":
        return report_link(result, ctx.session)
    result.add_link(path, f"raport sesji ({export_format})")
    return result


def report_page(ctx: core.Context) -> core.ToolResult:
    """Kolejna strona pozycji raportu ponad `REPORT_MAX_LINES` z migawki wskazanej przez `cursor` (wielkość strony = REPORT_MAX_LINES)."""
    if ctx.snapshots.get(ctx.cursor, ctx.session).get("meta", {}).get("view") == rt.ACTIVITY_VIEW:
        raise core.ToolError("invalid_argument", "Kursor pochodzi z action=activity.", 'Przykład: action="activity", cursor="<next_cursor>".')
    page, following, total = ctx.snapshots.page(ctx.cursor, report_max_lines() or rt.DEFAULT_MAX_LINES, ctx.session)
    sections = rt.page_sections(page)
    text = rt.render_report_text({"sections": sections})
    return core.ToolResult(data={"sections": sections, "total": total}, text=text, etag=cache.etag(text), next_cursor=following or "",
                           target="render", digest=f"Dalszy ciąg raportu: {len(page)} {activity.plural(len(page), 'pozycja', 'pozycje', 'pozycji')}")


def report_render(ctx: core.Context, sessions: list[str], start: str, scope: str) -> core.ToolResult:
    tasks, notes = report_tasks(sessions, start)
    events, items, meta = rt.collect_events(sessions, start), rt.collect_items(sessions, start), rt.ReportLog(rt.reports_dir(ctx.session)).meta()
    max_lines = report_max_lines()
    report = rt.build_report(events, tasks, items, meta, max_lines, notes)
    overflow = rt.overflow_lines(rt.build_report(events, tasks, items, meta, 0, notes)["sections"], max_lines)
    next_cursor = ctx.snapshots.put(overflow, session=ctx.session) if overflow else ""
    text = rt.render_report_text(report)
    markdown = rt.render_report_markdown(report, ts.iso(time.time()))
    data = dict(report)
    control = []
    if scope == "session" and core.setting("CORE", "REPORT_AUTOSAVE", default=rt.CORE_SETTING_DEFAULTS["REPORT_AUTOSAVE"], kind="bool"):
        path = os.path.join(rt.reports_dir(ctx.session), "report.md")
        try:
            ts.atomic_write(path, rt.mark_markdown(markdown))
            data["report_file"] = path
            rt.saved()
        except OSError as error:
            control = [f"warn: raport nie został zapisany: {error.strerror or error.__class__.__name__}"]
    count = sum(len(v) for v in report["sections"].values())
    return core.ToolResult(data=data, text=text, markdown=markdown, etag=cache.etag(text), target="render", control=control,
                           next_cursor=next_cursor, digest=f"Raport: {count} {activity.plural(count, 'pozycja', 'pozycje', 'pozycji')}")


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
        raise core.ToolError("disabled", "Raport jest wyłączony (DANACO_CODE_CLI_TOOLS_CORE_REPORT_ENABLED=0 albo DANACO_CODE_CLI_TOOLS_CORE_ENABLED=0).")
    if arg.get("action") in (None, ""):
        core.choice_argument(arg, "action", rt.ACTIONS_BASE, "", blank_default=False)  # brak action: komunikat z pięcioma pierwotnymi wartościami
    action = core.choice_argument(arg, "action", rt.ACTIONS, "", blank_default=False)
    scope = core.choice_argument(arg, "scope", rt.SCOPES, "session")
    rt.report_check_scope_of_fields(arg, action)
    if ctx.cursor:
        if action not in ("render", "activity"):
            raise core.ToolError("invalid_argument", "Pole cursor dotyczy wyłącznie action=render.", 'Przykład: action="render", cursor="<next_cursor>".')
        return report_page(ctx) if action == "render" else report_activity_page(arg, ctx)
    if action == "add":
        return report_link(report_add(arg, ctx), ctx.session)
    if action == "config":
        return report_config()
    start = rt.scope_start(scope, arg.get("since") or "", time.time())
    sessions = rt.scope_sessions(scope, ctx.session)
    if action == "show":
        return report_link(report_show(ctx, sessions, start), ctx.session)
    if action == "activity":
        return report_activity(arg, ctx, sessions, start)
    if action == "export":
        return report_export(arg, ctx, sessions, start)
    if action == "render":
        return report_link(report_render(ctx, sessions, start, scope), ctx.session)
    return report_link_status(report_stats(sessions, start))


def text_property(description: str, **extra) -> dict:
    return {"type": "string", "description": description, **extra}


def id_list_property(description: str) -> dict:
    return {"type": "array", "items": {"type": "string"}, "description": description}


TASK_ITEM = {"type": "object", "additionalProperties": False, "properties": {
    "ref": {"type": "string"}, "subject": {"type": "string"}, "description": {"type": "string"}, "activeForm": {"type": "string"},
    "status": {"type": "string", "enum": list(ts.STATUSES)}, "priority": {"type": "string", "enum": list(ts.PRIORITIES)},
    "tags": {"type": "array", "items": {"type": "string"}}, "blockedBy": {"type": "array", "items": {"type": "string"}},
    "blocks": {"type": "array", "items": {"type": "string"}}, ts.ASSIGNEE: {"type": "string"}, "metadata": {"type": "object"},
    "done_when": {"type": "string"}, "due": {"type": "string"}, "estimate_min": {"type": "integer"}, "parent_id": {"type": "string"},
    "progress": {"type": "integer", "minimum": 0, "maximum": 100}}}

SHARED_FIELDS = {
    "description": text_property("Opis zadania: zakres i kryterium wykonania. Domyślnie brak.", maxLength=ts.DESCRIPTION_MAX),
    "activeForm": text_property("Forma czynna tematu do paska postępu (Piszę testy). Domyślnie brak.", maxLength=ts.SHORT_MAX),
    "priority": {"type": "string", "enum": list(ts.PRIORITIES), "description": "Priorytet: low, normal, high albo urgent. Domyślnie normal."},
    "tags": id_list_property(f"Tagi zadania (najwyżej {ts.TAGS_MAX}; litery, cyfry, . : / # + @ -). Domyślnie brak."),
    ts.ASSIGNEE: text_property("Przypisanie zadania: numer agenta albo nazwa adresata; pusty napis usuwa przypisanie. Domyślnie brak.",
                               maxLength=ts.ASSIGNEE_MAX),
    "metadata": {"type": "object",
                 "description": f"Dane dodatkowe (obiekt JSON) do {ts.METADATA_MAX_CHARS} znaków; w zmianie null usuwa klucz. Domyślnie brak."},
    "done_when": text_property("Kryterium ukończenia widoczne w karcie zadania. Domyślnie brak.", maxLength=ts.SHORT_MAX),
    "due": text_property("Termin RRRR-MM-DD albo RRRR-MM-DDTGG:MM. Domyślnie brak."),
    "estimate_min": {"type": "integer", "minimum": 0, "description": "Szacunek pracy w minutach. Domyślnie brak."},
    "parent_id": text_property("Numer zadania nadrzędnego (widok tree). Domyślnie brak."),
}

CREATE_DESCRIPTION = (
    "Tworzy zadanie albo wsad zadań na liście sesji z zależnościami, priorytetem, tagami i przypisaniem; zwraca numer zadania albo listę numerów.\n\n"
    "# Instrukcje\n"
    "- Jedno zadanie: subject (z opcjonalnym description). Wsad: tasks; blockedBy, blocks i parent_id elementu wskazują ref z wsadu "
    "albo numer istniejącego zadania.\n"
    "- Wsad jest atomowy: błąd w jednym zadaniu nie tworzy żadnego; zależność tworząca cykl jest odrzucana.\n\n"
    "NIE należy używać do zmiany istniejącego zadania; służy do tego danaco_task_update. "
    "NIE należy tworzyć zadań dla czynności wykonywanych jednym wywołaniem ani umieszczać w metadata treści poufnych.\n\n"
    "Przykład: subject „Dodać test kontraktu”, priority „high”, tags [„testy”].")
GET_DESCRIPTION = (
    "Zwraca kartę zadania: pola, opis, zadania blokujące i wpisy historii zmian.\n\n"
    "# Instrukcje\n"
    "- ids dodaje kolejne zadania w tym samym wywołaniu; history i since_rev wybierają wpisy historii.\n"
    "- unchanged_since o wartości etag poprzedniego wyniku zwraca samo potwierdzenie braku zmian.\n\n"
    "NIE należy odczytywać wszystkich zadań pojedynczo; do przeglądu służy danaco_task_list.\n\n"
    "Przykład: taskId „3”, history „full”.")
LIST_DESCRIPTION = (
    "Wypisuje zadania sesji z filtrami oraz widokami list, summary, board i tree; zwraca wiersze zadań albo liczniki.\n\n"
    "# Instrukcje\n"
    "- Zadania zamknięte (completed, cancelled) starsze niż DANACO_CODE_CLI_TOOLS_TASKS_LIST_DONE_DAYS dni (domyślnie 7) są ukryte; "
    "include_done=true albo jawny status pokazuje je.\n"
    "- Wiersz: numer, status, priorytet, temat, potem pary klucz=wartość: przypisanie, wait (zadania blokujące), due i tags. Pusty wynik to 0.\n"
    "- Kolejną stronę widoku list wskazuje offset albo cursor (pole next_cursor danych strukturalnych).\n"
    "- Widok timeline grupuje zadania według terminu due (po terminie, dziś, ten tydzień, później, bez terminu) z sumą estimate_min "
    "na grupę; nie łączy się z group_by.\n\n"
    "NIE należy wywoływać po każdej zmianie; wynik danaco_task_create i danaco_task_update zawiera potwierdzenie. "
    "NIE należy używać do odczytu karty zadania; służy do tego danaco_task_get.\n\n"
    "Przykład: status „open”, ready true, sort „priority”.")
UPDATE_DESCRIPTION = (
    "Zmienia status, pola i zależności jednego lub wielu zadań albo usuwa zadanie; zwraca potwierdzenie ze zmienionymi polami.\n\n"
    "# Instrukcje\n"
    "- ids dodaje kolejne zadania zmieniane tak samo (bez subject, description i expect_rev); status=deleted usuwa zadanie "
    "i zdejmuje je z zależności.\n"
    "- Zależności: addBlockedBy, removeBlockedBy, addBlocks, removeBlocks; cykl jest odrzucany. Zadania odblokowane przez zmianę "
    "zwraca wiersz unblocked.\n"
    "- done_summary przy completed trafia do tablicy i raportu.\n\n"
    "NIE należy używać do tworzenia zadań; służy do tego danaco_task_create. "
    "NIE należy zamykać zadania bez wykonania jego kryterium ani zmieniać zadań innych agentów.\n\n"
    "Przykład: taskId „3”, status „completed”, done_summary „Test dodany”.")
REPORT_DESCRIPTION = (
    "Składa raport sesji (wykonane, problemy, decyzje, następne) z dziennika aktywności, zadań i wpisów ręcznych bez udziału modelu.\n\n"
    "# Instrukcje\n"
    "- add dopisuje items, title i summary; show zwraca wpisy ręczne; config zwraca zmienne DANACO_CODE_CLI_TOOLS_*; "
    "render zwraca raport i przy scope=session zapisuje plik report.md w katalogu wyników sesji.\n"
    "- stats zwraca liczniki zdarzeń: errors (błędy narzędzi i limity), denied (odmowy), exited (polecenia z kodem wyjścia różnym od 0), "
    "stopped (zatrzymane), unchanged (wyniki bez zmian).\n"
    "- activity wypisuje zdarzenia dziennika aktywności (filtry statuses, tools, limit; starsze zdarzenia przez cursor); "
    "export zapisuje raport do reports/report.<md|html|json> (export_format) i zwraca odnośnik.\n"
    "- Zadania pochodzą z katalogu DANACO_CODE_CLI_TOOLS_TASKS_DIR; przy domyślnym katalogu raport obejmuje zadania bieżącej sesji, "
    "a zdarzenia wszystkich sesji z zakresu.\n\n"
    "NIE należy przepisywać raportu ręcznie do wyniku ani wpisywać do niego treści poufnych. "
    "NIE należy używać do zarządzania zadaniami; służy do tego danaco_task_update.\n\n"
    "Przykład: action „add”, items [{„kind”: „done”, „text”: „Testy przechodzą”}].")


def create_spec() -> core.ToolSpec:
    """Definicja narzędzia danaco_task_create."""
    return (
        core.ToolSpec(
            "danaco_task_create", task_create, "Utworzenie zadania", CREATE_DESCRIPTION,
            {"subject": text_property("Temat zadania w trybie pojedynczym. Domyślnie brak (wymagany, gdy tasks jest pominięty).",
                                      maxLength=ts.SUBJECT_MAX),
             "description": SHARED_FIELDS["description"], "activeForm": SHARED_FIELDS["activeForm"],
             "status": {"type": "string", "enum": list(ts.STATUSES),
                        "description": "Status początkowy zadania. Domyślnie pending."},
             "priority": SHARED_FIELDS["priority"], "tags": SHARED_FIELDS["tags"],
             "blockedBy": id_list_property("Numery zadań blokujących (to zadanie czeka na ich zamknięcie). Domyślnie brak."),
             "blocks": id_list_property("Numery zadań czekających na zamknięcie tego zadania. Domyślnie brak."),
             ts.ASSIGNEE: SHARED_FIELDS[ts.ASSIGNEE], "metadata": SHARED_FIELDS["metadata"],
             "ref": text_property("Lokalna nazwa zadania we wsadzie (litera, potem litery, cyfry, _ . -). Domyślnie brak.",
                                  maxLength=31),
             "tasks": {"type": "array", "items": TASK_ITEM, "maxItems": 200,
                       "description": "Wsad do 200 zadań z polami jak w trybie pojedynczym. Domyślnie brak."},
             "dedupe": {"type": "boolean", "description": "Zwraca istniejące otwarte zadanie o tym samym temacie zamiast kopii. Domyślnie false."},
             "done_when": SHARED_FIELDS["done_when"], "due": SHARED_FIELDS["due"], "estimate_min": SHARED_FIELDS["estimate_min"],
             "parent_id": SHARED_FIELDS["parent_id"],
             "progress": {"type": "integer", "minimum": 0, "maximum": 100,
                          "description": "Postęp zadania w procentach (0–100); 100 nie zmienia statusu. Widoczny w tablicy tasks.md "
                                         "i w widokach list, board, tree jako pasek. Domyślnie brak."}},
            [], {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": False},
            {"task": {"type": "object"}, "tasks": {"type": "array"}, "created": {"type": "array"}, "refs": {"type": "object"},
             "duplicates": {"type": "array"}, "rev": {"type": "integer"}},
            "task", levels={"tasks": "S", "ref": "S", "dedupe": "S", "done_when": "S", "due": "S", "estimate_min": "S", "parent_id": "S",
                            "progress": "S"},
            target=lambda a: str(a.get("subject") or "wsad")))


def get_spec() -> core.ToolSpec:
    """Definicja narzędzia danaco_task_get."""
    return (
        core.ToolSpec(
            "danaco_task_get", task_get, "Odczyt zadania", GET_DESCRIPTION,
            {"taskId": text_property("Numer zadania (do 9 cyfr). Domyślnie brak (wymagany)."),
             "ids": id_list_property("Dodatkowe numery zadań w tym samym wywołaniu. Domyślnie brak."),
             "history": {"type": "string", "enum": ["none", "last", "full"],
                         "description": "Zakres historii: none, last (ostatni wpis) albo full. Domyślnie last."},
             "since_rev": {"type": "integer", "minimum": 0,
                           "description": "Zwraca wpisy historii nowsze niż podana rewizja zadania; 0 wyłącza filtr. Domyślnie 0."},
             "with_blockers": {"type": "boolean", "description": "Dopisuje status i temat zadań blokujących. Domyślnie false."},
             "description_max_chars": {"type": "integer", "minimum": 0,
                                       "description": "Ucina opis do podanej liczby znaków; 0 oznacza brak ucięcia. Domyślnie 0."}},
            ["taskId"], {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
            {"id": {"type": "string"}, "subject": {"type": "string"}, "description": {"type": "string"}, "status": {"type": "string"},
             "priority": {"type": "string"}, ts.ASSIGNEE: {"type": "string"}, "tags": {"type": ["array", "string"]},
             "blockedBy": {"type": ["array", "string"]}, "blocks": {"type": ["array", "string"]}, "rev": {"type": "integer"},
             "history": {"type": ["array", "string"]}, "blockers": {"type": "array"}, "task": {"type": "object"},
             "tasks": {"type": "array"}, "activeForm": {"type": "string"}, "due": {"type": "string"}, "done_when": {"type": "string"},
             "done_summary": {"type": "string"}, "parent_id": {"type": "string"}, "estimate_min": {"type": "integer"},
             "metadata": {"type": "object"}, "created_at": {"type": "string"}, "updated_at": {"type": "string"},
             "closed_at": {"type": "string"}, "progress": {"type": "integer"}}, "task",
            levels={"ids": "S", "history": "S", "since_rev": "S", "with_blockers": "S", "description_max_chars": "F"},
            target=lambda a: str(a.get("taskId") or "-")))


def list_spec() -> core.ToolSpec:
    """Definicja narzędzia danaco_task_list."""
    return (
        core.ToolSpec(
            "danaco_task_list", task_list, "Lista zadań", LIST_DESCRIPTION,
            {"status": {"type": "string", "enum": ["pending", "in_progress", "completed", "blocked", "cancelled", "open", "all"],
                        "description": "Filtr statusu: wartość statusu, open (pending, in_progress, blocked) albo all. Domyślnie all."},
             ts.ASSIGNEE: text_property("Filtr po przypisaniu zadania: numer agenta albo nazwa adresata. Domyślnie brak."),
             "tag": text_property("Filtr tagu: dokładna nazwa tagu. Domyślnie brak."),
             "view": {"type": "string", "enum": list(tv.VIEWS), "description": "Widok: list, summary, board, tree albo timeline (zadania według terminu due: po terminie, dziś, ten tydzień, później, bez terminu, z sumą estimate_min na grupę). Domyślnie list."},
             "ready": {"type": "boolean", "description": "Zwraca tylko zadania pending bez otwartych zadań blokujących. Domyślnie false."},
             "include_done": {"type": "boolean", "description": "Pokazuje także zadania zamknięte ponad 7 dni temu. Domyślnie false."},
             "sort": {"type": "string", "enum": list(tv.SORTS), "description": "Sortowanie: priority, updated, created albo id. Domyślnie id."},
             "order": {"type": "string", "enum": ["asc", "desc"], "description": "Kierunek sortowania: asc albo desc. Domyślnie asc."},
             "group_by": {"type": "string", "enum": list(tv.GROUPS), "description": "Grupowanie widoku list: status, przypisanie, tag albo priority. Domyślnie brak."},
             "search": text_property("Tekst szukany w temacie, opisie i tagach (bez wielkości liter). Domyślnie brak."),
             "overdue": {"type": "boolean", "description": "Zwraca tylko otwarte zadania po terminie due. Domyślnie false."},
             "changed_since": {"type": "integer", "minimum": 0, "description": "Zwraca zadania zmienione po rewizji magazynu (pole rev wyniku). Domyślnie brak."},
             "limit": {"type": "integer", "minimum": 0, "description": "Rozmiar strony widoku list, 0–10000; 0 oznacza brak podziału. Domyślnie 0."},
             "offset": {"type": "integer", "minimum": 0, "description": "Liczba pominiętych zadań widoku list. Domyślnie 0."},
             "parent_id": text_property("Tylko podzadania podanego zadania. Domyślnie brak.")},
            [], {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
            {"tasks": {"type": ["array", "string"]}, "total": {"type": "integer"}, "returned": {"type": "integer"}, "rev": {"type": "integer"},
             "counts": {"type": "object"}, "progress": {"type": "integer"}, "ready": {"type": ["array", "string"]},
             "hidden_done": {"type": "integer"}, "groups": {"type": "array"}}, "task",
            common=["verbosity", "fields", "format", "meta", "budget_tokens", "unchanged_since", "cursor", "save_to"],
            levels={"view": "S", "ready": "S", "include_done": "S", "sort": "S", "order": "S", "group_by": "S", "search": "S",
                    "overdue": "S", "changed_since": "S", "limit": "S", "offset": "S", "parent_id": "F"},
            target=lambda a: str(a.get("view") or "list")))


def update_spec() -> core.ToolSpec:
    """Definicja narzędzia danaco_task_update."""
    unchanged = "Domyślnie bez zmiany."
    return (
        core.ToolSpec(
            "danaco_task_update", task_update, "Zmiana zadania", UPDATE_DESCRIPTION,
            {"taskId": text_property("Numer zmienianego zadania (do 9 cyfr). Domyślnie brak (wymagany)."),
             "ids": id_list_property("Dodatkowe numery zadań zmienianych tak samo. Domyślnie brak."),
             "status": {"type": "string", "enum": [*ts.STATUSES, "deleted"],
                        "description": f"Nowy status; deleted usuwa zadanie. {unchanged}"},
             "subject": text_property(f"Nowy temat (jedno zadanie). {unchanged}", maxLength=ts.SUBJECT_MAX),
             "description": {**SHARED_FIELDS["description"], "description": f"Nowy opis (jedno zadanie). {unchanged}"},
             "activeForm": {**SHARED_FIELDS["activeForm"], "description": f"Nowa forma czynna tematu. {unchanged}"},
             "priority": {**SHARED_FIELDS["priority"], "description": f"Priorytet: low, normal, high albo urgent. {unchanged}"},
             ts.ASSIGNEE: {**SHARED_FIELDS[ts.ASSIGNEE], "description": f"Nowe przypisanie zadania; pusty napis usuwa przypisanie. {unchanged}"},
             "metadata": {**SHARED_FIELDS["metadata"], "description": f"Dane dodatkowe (obiekt JSON) do {ts.METADATA_MAX_CHARS} znaków; null usuwa klucz. {unchanged}"},
             "tags": {**SHARED_FIELDS["tags"], "description": f"Nowa pełna lista tagów. {unchanged}"},
             "add_tags": id_list_property("Tagi do dopisania. Domyślnie brak."),
             "remove_tags": id_list_property("Tagi do usunięcia. Domyślnie brak."),
             "addBlockedBy": id_list_property("Numery zadań blokujących do dodania. Domyślnie brak."),
             "removeBlockedBy": id_list_property("Numery zadań blokujących do usunięcia. Domyślnie brak."),
             "addBlocks": id_list_property("Numery zadań czekających na to zadanie, do dodania. Domyślnie brak."),
             "removeBlocks": id_list_property("Numery zadań czekających na to zadanie, do usunięcia. Domyślnie brak."),
             "comment": text_property("Komentarz do historii zadania. Domyślnie brak.", maxLength=ts.SHORT_MAX),
             "done_summary": text_property(f"Podsumowanie ukończenia do {ts.DONE_SUMMARY_MAX} znaków. Domyślnie brak.",
                                           maxLength=ts.DONE_SUMMARY_MAX),
             "expect_rev": {"type": "integer", "minimum": 0, "description": "Oczekiwana rewizja zadania (jedno zadanie); inna rewizja odrzuca zmianę. Domyślnie brak."},
             "done_when": {**SHARED_FIELDS["done_when"], "description": f"Nowe kryterium ukończenia. {unchanged}"},
             "due": {**SHARED_FIELDS["due"], "description": f"Termin RRRR-MM-DD albo RRRR-MM-DDTGG:MM. {unchanged}"},
             "estimate_min": {**SHARED_FIELDS["estimate_min"], "description": f"Szacunek pracy w minutach, od 0. {unchanged}"},
             "parent_id": {**SHARED_FIELDS["parent_id"], "description": f"Numer zadania nadrzędnego (widok tree). {unchanged}"},
             "progress": {"type": "integer", "minimum": 0, "maximum": 100,
                          "description": "Nowy postęp zadania w procentach, 0–100; 100 nie zmienia statusu, a status completed nie zmienia postępu. "
                                         + unchanged}},
            ["taskId"], {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": False, "openWorldHint": False},
            {"success": {"type": "boolean"}, "taskId": {"type": "string"}, "updatedFields": {"type": "array"}, "statusChange": {"type": "object"},
             "updated": {"type": "array"}, "deleted": {"type": "array"}, "unblocked": {"type": "array"}, "rev": {"type": "integer"}},
            "task", levels={"ids": "S", "tags": "B", "add_tags": "S", "remove_tags": "S", "removeBlockedBy": "S", "removeBlocks": "S",
                            "comment": "S", "done_summary": "S", "expect_rev": "S", "done_when": "F", "due": "F", "estimate_min": "F",
                            "parent_id": "S", "priority": "S", "progress": "S"},
            target=lambda a: str(a.get("taskId") or "-")))


def report_spec() -> core.ToolSpec:
    """Definicja narzędzia danaco_report."""
    return (
        core.ToolSpec(
            "danaco_report", report, "Raport sesji", REPORT_DESCRIPTION,
            {"action": {"type": "string", "enum": list(rt.ACTIONS),
                        "description": "Operacja raportu: add, show, render, stats, config, activity (zdarzenia dziennika) albo export "
                                       "(zapis raportu do pliku w reports/ i odnośnik). Domyślnie brak (wymagany)."},
             "title": text_property("Tytuł raportu zapisywany przy add. Domyślnie bez zmiany.", maxLength=rt.TITLE_MAX),
             "summary": text_property("Streszczenie raportu zapisywane przy add. Domyślnie bez zmiany.", maxLength=rt.SUMMARY_MAX),
             "items": {"type": "array", "maxItems": rt.ITEMS_PER_CALL, "items": {"type": "object", "additionalProperties": False, "properties": {
                 "kind": {"type": "string", "enum": list(rt.KINDS)}, "text": {"type": "string", "maxLength": rt.ITEM_TEXT_MAX},
                 "ref": {"type": "string"}}, "required": ["kind", "text"]},
                 "description": "Wpisy dla add {kind: done, problem, decision albo next; text; ref opcjonalny}. Domyślnie brak."},
             "scope": {"type": "string", "enum": list(rt.SCOPES), "description": "Zakres danych: session, today albo all. Domyślnie session."},
             "since": text_property("Dolna granica czasu UTC w formacie RRRR-MM-DD albo RRRR-MM-DDTGG:MM:SSZ. Domyślnie bez granicy."),
             "statuses": {"type": "array", "maxItems": rt.ACTIVITY_STATUSES_MAX, "items": {"type": "string"},
                          "description": "Dla activity: stany dziennika do pokazania (ok, unchanged, error, denied, limit, running, exited, "
                                         "stopped); najwyżej 8. Domyślnie wszystkie."},
             "tools": {"type": "array", "maxItems": rt.ACTIVITY_TOOLS_MAX, "items": {"type": "string"},
                       "description": "Dla activity: nazwy narzędzi z przedrostkiem danaco_ albo bez; najwyżej 30. Domyślnie wszystkie."},
             "limit": {"type": "integer", "minimum": 1, "maximum": rt.ACTIVITY_LIMIT_MAX,
                       "description": "Dla activity: liczba ostatnich zdarzeń, 1–500. Domyślnie 50."},
             "export_format": {"type": "string", "enum": list(rt.EXPORT_FORMATS),
                               "description": "Dla export: postać pliku raportu (md, html albo json). Domyślnie wartość "
                                              "DANACO_CODE_CLI_TOOLS_CORE_REPORT_EXPORT_FORMAT (md)."}},
            ["action"], {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": False},
            {"added": {"type": "integer"}, "total": {"type": "integer"}, "title": {"type": "string"}, "summary": {"type": "string"},
             "items": {"type": "array"}, "sections": {"type": "object"}, "sources": {"type": "object"}, "report_file": {"type": "string"},
             "stats": {"type": "object"}, "config": {"type": "array"}, "events": {"type": "array"}, "returned": {"type": "integer"},
             "export_file": {"type": "string"}, "export_format": {"type": "string"}, "export_bytes": {"type": "integer"}},
            "report", common=["verbosity", "fields", "format", "meta", "budget_tokens", "unchanged_since", "cursor", "save_to"],
            levels={"scope": "S", "since": "S", "title": "S", "summary": "S", "statuses": "S", "tools": "S", "limit": "S",
                    "export_format": "S"},
            target=lambda a: str(a.get("action") or "-")))


TASKS_URI = "danaco://tasks"
TASK_PREFIX = "danaco://task/"
REPORT_URI = mcp_resources.SESSION_PREFIX + "report.md"
BOARD_URI = mcp_resources.SESSION_PREFIX + "tasks.md"


def notify_tasks_changed(ids: list[str]) -> None:
    """Hak magazynu po zapisie (ten proces zna zmianę wcześniej niż obserwator mtime): `updated` dla `danaco://tasks`, zmienionych
    `danaco://task/<id>` i — gdy tablica jest zapisywana — `danaco://session/tasks.md`."""
    mcp_resources.notify_updated(TASKS_URI)
    for tid in ids:
        mcp_resources.notify_updated(TASK_PREFIX + tid)
    if core.setting(AREA, "BOARD_SYNC", default=DEFAULTS["BOARD_SYNC"], kind="bool"):
        mcp_resources.session_changed("tasks.md")


def notify_report_changed() -> None:
    """Hak raportu po zapisie (autosave, wpisy ręczne): `updated` dla `danaco://session/report.md` (plik raportu uznany za znany obserwatorowi)."""
    mcp_resources.session_changed(os.path.basename(mcp_resources.watched_path(REPORT_URI)))


def resource_text(spec: core.ToolSpec, arg: dict) -> str:
    """Tekst wyniku narzędzia dla zasobu (kontekst jak `tools/call` bez pól wspólnych); błędy narzędzia i magazynu wracają jako błędy
    zasobu (`not_found` → brak zasobu)."""
    ctx = core.Context(SERVER, spec, core.session_id(), "resource", "normal", "text", "min", None, 0, "", "", "", "")
    try:
        result = spec.handler(arg, ctx)
    except core.ToolError as error:
        if error.code == "not_found":
            raise FileNotFoundError(error.message) from None
        raise mcp_resources.ResourceError(mcp_resources.CODE_INTERNAL, f"ERR {error.code}: {error.message}") from None
    except ts.StoreError as error:
        raise mcp_resources.ResourceError(mcp_resources.CODE_INTERNAL, f"ERR {error.code}: {error.message}") from None
    return result.text or ""


def list_task_resources() -> list[dict]:
    """Zadania otwarte i zamknięte w ciągu LIST_DONE_DAYS (jak domyślna lista `danaco_task_list`), rosnąco wg numeru."""
    try:
        tasks = make_store(core.session_id()).snapshot()["tasks"]
    except ts.StoreError:
        return []
    blocks = ts.blocks_map(tasks)
    views = [ts.public(t, tasks, blocks, keep_revision=True) for t in tasks.values()]
    done_days = int(core.setting(AREA, "LIST_DONE_DAYS", default=DEFAULTS["LIST_DONE_DAYS"], kind="int"))
    shown, _hidden = tv.filter_tasks(views, tasks, now=time.time(), status="all", include_done=False, done_days=done_days)
    return [{"uri": TASK_PREFIX + t["id"], "name": f"{t['id']} {t['subject']}", "description": f"Zadanie {t['id']} ({t['status']})."}
            for t in sorted(shown, key=lambda item: int(item["id"]))]


def read_task_resource(uri: str, params: dict[str, str]) -> str:
    task_id = params.get("id", "")
    if not ts.ID_RE.match(task_id):
        raise ValueError("numer zadania w adresie danaco://task/{id} to od 1 do 9 cyfr.")
    return resource_text(get_spec(), {"taskId": task_id, "history": "last"})


def read_tasks_resource(uri: str, params: dict[str, str]) -> str:
    return resource_text(list_spec(), {})


def register_resources() -> None:
    """Rejestruje zasoby obszaru zadań (`danaco://task/{id}`, `danaco://tasks`) i haki powiadomień; zasoby katalogu wyników sesji rejestruje rdzeń."""
    mcp_resources.register(mcp_resources.Provider(TASK_PREFIX + "{id}", "task", "Karta zadania sesji (jak danaco_task_get, historia: last).",
                                                  "text/markdown", list_task_resources, read_task_resource, True))
    mcp_resources.register(mcp_resources.Provider(TASKS_URI, "tasks", "Lista zadań sesji (jak danaco_task_list, format compact).", "text/plain",
                                                  lambda: [{"uri": TASKS_URI, "name": "tasks"}], read_tasks_resource, True))
    rt.on_saved(notify_report_changed)


def tool_definitions() -> dict:
    """Narzędzia serwera; raport tylko przy włączonej funkcji raportu."""
    tools = {"danaco_task_create": create_spec(), "danaco_task_get": get_spec(), "danaco_task_list": list_spec(),
             "danaco_task_update": update_spec()}
    if report_enabled():
        tools["danaco_report"] = report_spec()
    if status_tool.enabled():
        tools[status_tool.TOOL_NAME] = status_tool.spec()
    return tools


SERVER = core.Server("danaco-tasks-mcp", VERSION, tool_definitions, INSTRUCTIONS, area=AREA)


def main() -> None:
    register_resources()
    SERVER.serve()


if __name__ == "__main__":
    main()
