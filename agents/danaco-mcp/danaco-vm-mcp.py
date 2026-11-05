#!/usr/bin/python3
# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Serwer MCP (stdio) maszyn wirtualnych Danaco: jedna pula na proces (sys.argv[1]).

Pule: windows | android | linux | design-studio. Backend: polecenie `danaco-vm [--zadanie ID] <pula> <operacja> ...`
(środowisko z listy dozwolonej, mcp_environment.py). Narzędzia (generyczne; prefiks serwera `danaco-vm-<pula>` je rozróżnia):
`info`, `start`, `status`, `stop`, `exec`, `get` oraz `screenshot` i `input` (bez linuxa: maszyna bez grafiki).
Realizowane są wyłącznie operacje, które `danaco-vm` ma naprawdę (patrz walidacja-vm.md). Tylko biblioteka standardowa.

Protokół obsługuje rdzeń `mcp_core.Server` (jak serwery programów i agentów): powiadomienia o postępie i dziennik, zasoby
(`danaco://session/status`, nadwyżki wyników), odnośniki `resource_link`, serializacja wyjścia, wątek na wywołanie, zamykanie po końcu
wejścia. Narzędzia mają postać krotek (jak w danaco-programs-mcp.py), bez pól wspólnych rdzenia: nazwy i pola wejścia są niezmienione
względem wersji 1.0.0 (nazwy są wpisane w uprawnieniach `tools.json` kont jako `mcp__danaco-vm-<pula>__<narzędzie>`). Opis każdego
narzędzia składa `tool_definitions()` z opisu podstawowego i wskazówek `GUIDES` w układzie kontraktu opisów (`# Instrukcje`, `NIE …`).
"""
import base64
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

import mcp_core as core  # noqa: E402
import mcp_environment  # noqa: E402

VERSION = "1.1.0"
POOLS = ("windows", "android", "linux", "design-studio")
CATALOG = pathlib.Path(os.environ.get("DANACO_CATALOG") or "/danaco-nexus/danaco-programs/catalog")
RESULT_LIMIT = 10000  # znaków wyniku narzędzia; reszta w pliku
IMAGE_LIMIT = 3_000_000  # bajtów zrzutu dołączanego jako obraz
SKILLS = {"windows": "maszyna-windows", "android": "android-emulator", "linux": "maszyna-linux",
          "design-studio": "vm-design-studio"}
GUI_POOLS = ("windows", "android", "design-studio")
# Nazwy publiczne (angielskie) -> wartości `--profil` klienta danaco-vm (kontrakt zewnętrzny, nazwy polskie).
STUDIO_PROFILES = {"graphics": "grafika", "web": "strony", "3d": "3d", "animation": "animacja", "video": "wideo"}
ANDROID_PROFILES = {"phone": "telefon", "tablet": "tablet"}
POOL = ""

INSTRUCTIONS_COMMON = (
    "Maszyna wirtualna Danaco, pula {pool} ({system}): jednorazowa sesja z czystego wzorca, po `stop` znika cała. "
    "Przed pierwszym `start` i `exec` w sesji odczytaj skill maszyny narzędziem `info` (include_skill=true); bez tego hook blokuje "
    "polecenie. Kolejność: `status` → `start` → `upload` → praca → `get` wyników → `stop`. Wyniki pobieraj PRZED `stop`. "
    "Pole `job` (--zadanie) wskazuje sesję; domyślnie to 8 pierwszych znaków identyfikatora sesji Code CLI."
)
INSTRUCTIONS_POOL = {
    "windows": "`exec` wykonuje PowerShell w C:\\praca (desktop=true: w oknie sesji pulpitu); `screenshot` 1280×800; `input`: mysz i klawiatura.",
    "android": "`start` przyjmuje profil phone|tablet; `exec` to powłoka urządzenia (root); `screenshot` i `input` (dotyk, przesunięcie, tekst ASCII, klawisze).",
    "linux": "Debian 13 bez grafiki, sudo bez hasła w maszynie; `exec` to bash w /home/danaco/praca; brak `screenshot` i `input`.",
    "design-studio": "Sandbox z ekranem; `start` wymaga profilu (graphics|web|3d|animation|video) i katalogu projektu; `exec` to bash w /praca; "
                     "przy kilku sandboxach podawaj `profile`.",
}
SYSTEMS = {"windows": "Windows 11", "android": "Android 15", "linux": "Debian 13", "design-studio": "sandbox projektowy"}


ArgumentError = core.ArgumentError  # rdzeń zwraca go jako „Błąd argumentów: …” (isError)


def schema(properties: dict, required: list[str] | None = None) -> dict:
    """Schemat wejścia narzędzia: jeden płaski obiekt bez pól spoza `properties`."""
    return core.schema(properties, required, required_first=False)


def clip_result(text: str, label: str) -> str:
    if len(text) <= RESULT_LIMIT:
        return text
    directory = pathlib.Path(os.environ.get("TMPDIR") or tempfile.gettempdir())
    path = directory / f"danaco-vm-{POOL}-{label}-{int(time.time())}.txt"
    try:
        path.write_text(text, encoding="utf-8")
    except OSError:
        return text[:RESULT_LIMIT] + "\n[wynik skrócony; zapis pełnego wyniku nie powiódł się]"
    return text[:RESULT_LIMIT] + f"\n[wynik skrócony do {RESULT_LIMIT} znaków; całość: {path}]"


def text_arg(arg: dict, name: str, required: bool = False, high: int = 4096) -> str:
    value = arg.get(name)
    if value is None or value == "":
        if required:
            raise ArgumentError(f"Pole {name} jest wymagane.")
        return ""
    if not isinstance(value, str):
        raise ArgumentError(f"Pole {name} musi być napisem.")
    if len(value) > high:
        raise ArgumentError(f"Pole {name} może mieć najwyżej {high} znaków; podano {len(value)}.")
    return value


def int_arg(arg: dict, name: str, default, low: int, high: int):
    value = arg.get(name, default)
    if value is None:
        return None
    if isinstance(value, str) and value.strip().lstrip("-").isdigit():
        value = int(value)
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ArgumentError(f"Pole {name} musi być liczbą całkowitą od {low} do {high}.")
    return value


def bool_arg(arg: dict, name: str, default: bool = False) -> bool:
    value = arg.get(name, default)
    if not isinstance(value, bool):
        raise ArgumentError(f"Pole {name} musi mieć wartość true albo false.")
    return value


def path_arg(value, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ArgumentError(f"Pole {name} musi zawierać niepuste napisy.")
    if value.startswith("-"):
        raise ArgumentError(f"Pole {name}: ścieżka nie może zaczynać się od „-”.")
    return value


def job_prefix(arg: dict) -> list[str]:
    job = text_arg(arg, "job", high=120)
    if not job:  # domyślnie 8 pierwszych znaków identyfikatora sesji (konwencja zadań studia)
        job = (os.environ.get("CLAUDE_CODE_SESSION_ID") or "")[:8]
    return ["--zadanie", job] if job else []


def profile_args(arg: dict) -> list[str]:
    """`--profil P` sandboxa studia (tylko design-studio)."""
    profile = text_arg(arg, "profile", high=40)
    if not profile:
        return []
    if profile not in STUDIO_PROFILES:
        raise ArgumentError(f"Pole profile przyjmuje wyłącznie wartości: {', '.join(STUDIO_PROFILES)}; podano {profile!r}.")
    return ["--profil", STUDIO_PROFILES[profile]]


def run_vm(arg: dict, operation: list[str], timeout: int) -> tuple[int, str]:
    """Wywołuje `danaco-vm [--zadanie ID] <pula> <operacja> ...`; zwraca (kod, stdout+stderr)."""
    command = ["danaco-vm", *job_prefix(arg), POOL, *operation]
    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL,
                              env=mcp_environment.command_environment())
    except subprocess.TimeoutExpired as error:
        partial = (error.stdout.decode("utf-8", "replace") if isinstance(error.stdout, bytes) else error.stdout) or ""
        return 124, f"{partial}\nPrzekroczono limit czasu klienta ({timeout} s)."
    except FileNotFoundError:
        return 127, "Nie znaleziono polecenia danaco-vm w PATH."
    out = done.stdout or ""
    if done.stderr:
        out += ("\n" if out and not out.endswith("\n") else "") + done.stderr
    return done.returncode, out


def outcome(code: int, out: str, label: str) -> tuple[str, bool]:
    body = clip_result(out.rstrip(), label)
    return (f"kod wyjścia: {code}\n{body}" if code else (body or "kod wyjścia: 0")), code != 0


# ---------------------------------------------------------------- narzędzia

def tool_info(arg: dict):
    include = bool_arg(arg, "include_skill", True)
    lines = []
    try:
        data = json.loads((CATALOG / "vms.json").read_text(encoding="utf-8"))
        pools = (data.get("groups") or {}).get(POOL) or [POOL]
        for pool in pools:
            machine = (data.get("vms") or {}).get(pool)
            if not machine:
                continue
            lines.append(f"Pula {pool}: {machine.get('system', '')}, gniazda: {machine.get('slots', '?')}, "
                         f"skill: {machine.get('skill')}")
            for key in ("description", "limits", "role_limits", "permissions"):
                if machine.get(key):
                    lines.append(f"  {key}: {machine[key]}")
            if machine.get("profiles"):
                lines.append(f"  profile: {', '.join(machine['profiles'])}")
    except (OSError, ValueError) as error:
        lines.append(f"Wykaz maszyn (vms.json) niedostępny: {error}")
    skill_path = CATALOG / "skills" / SKILLS[POOL] / "SKILL.md"
    lines.append(f"Skill maszyny: {skill_path}; zasady wspólne: skill maszyny-wirtualne.")
    if include:
        try:
            lines += ["", "--- SKILL ---", skill_path.read_text(encoding="utf-8")]
        except OSError as error:
            lines.append(f"Skill nieczytelny: {error}")
    return clip_result("\n".join(lines), "info"), False


def tool_status(arg: dict):
    return outcome(*run_vm(arg, ["stan", *profile_args(arg)] if POOL == "design-studio" else ["stan"], 60), "status")


def tool_start(arg: dict):
    wait = int_arg(arg, "wait_s", None, 0, 86400)
    operation = ["start"]
    if wait is not None:
        operation += ["--czekaj", str(wait)]
    if POOL == "android":
        profile = text_arg(arg, "profile", high=20)
        if profile:
            if profile not in ANDROID_PROFILES:
                raise ArgumentError(f"Pole profile dla android przyjmuje wyłącznie wartości: {', '.join(ANDROID_PROFILES)}.")
            operation += ["--profil", ANDROID_PROFILES[profile]]
    elif POOL == "design-studio":
        if not text_arg(arg, "profile") or not text_arg(arg, "project"):
            raise ArgumentError("Start design-studio wymaga pól profile i project.")
        operation += profile_args(arg) + ["--projekt", path_arg(text_arg(arg, "project"), "project")]
    return outcome(*run_vm(arg, operation, (wait or 0) + 300), "start")


def tool_stop(arg: dict):
    return outcome(*run_vm(arg, ["stop", *(profile_args(arg) if POOL == "design-studio" else [])], 120), "stop")


def tool_exec(arg: dict):
    command = text_arg(arg, "command", required=True, high=20000)
    seconds = int_arg(arg, "timeout_s", None, 1, 7200)
    verb = {"windows": "ssh", "android": "shell", "linux": "shell", "design-studio": "shell"}[POOL]
    operation = [verb, command]
    if seconds is not None:
        operation += ["--czas", str(seconds)]
    if POOL == "windows" and bool_arg(arg, "desktop", False):
        operation.append("--pulpit")
    if POOL == "design-studio":
        operation += profile_args(arg)
    return outcome(*run_vm(arg, operation, (seconds or 1800) + 60), "exec")


def tool_get(arg: dict):
    paths = arg.get("paths")
    if not isinstance(paths, list) or not paths or len(paths) > 100:
        raise ArgumentError("Pole paths musi być listą od 1 do 100 ścieżek.")
    target = path_arg(text_arg(arg, "target_dir", required=True), "target_dir")
    operation = ["pobierz", *[path_arg(p, "paths") for p in paths], "--do", target]
    if POOL == "design-studio":
        operation += profile_args(arg)
    return outcome(*run_vm(arg, operation, 1800), "get")


def tool_upload(arg: dict):
    source = path_arg(text_arg(arg, "source_dir", required=True), "source_dir")
    operation = ["przeslij", source]
    if bool_arg(arg, "replace", False):
        operation.append("--zastap")
    if POOL == "design-studio":
        operation += profile_args(arg)
    return outcome(*run_vm(arg, operation, 1800), "upload")


def tool_install(arg: dict):
    return outcome(*run_vm(arg, ["instaluj", path_arg(text_arg(arg, "file", required=True), "file")], 900), "install")


def tool_run(arg: dict):
    operation = ["uruchom", path_arg(text_arg(arg, "package", required=True, high=300), "package")]
    activity = text_arg(arg, "activity", high=300)
    if activity:
        operation.append(path_arg(activity, "activity"))
    return outcome(*run_vm(arg, operation, 300), "run")


def tool_ui(arg: dict):
    return outcome(*run_vm(arg, ["ui"], 120), "ui")


def tool_logcat(arg: dict):
    operation = ["logcat"]
    package = text_arg(arg, "package", high=300)
    if package:
        operation.append(path_arg(package, "package"))
    lines = int_arg(arg, "lines", None, 1, 100000)
    if lines is not None:
        operation += ["--linie", str(lines)]
    log_filter = text_arg(arg, "filter", high=500)
    if log_filter:
        operation += ["--filtr", log_filter]
    return outcome(*run_vm(arg, operation, 300), "logcat")


RENDER_FORMATS = ("png", "exr", "mp4", "webm", "mov")
RENDER_QUALITY = ("draft", "looks", "delivery")


def tool_render(arg: dict):
    """`renderuj`: render finalny (zlecenie), lista, anulowanie albo odbiór wyniku; dokładnie jeden tryb."""
    path, cancel, fetch = text_arg(arg, "path", high=4096), text_arg(arg, "cancel_id", high=120), text_arg(arg, "fetch_id", high=120)
    listing = bool_arg(arg, "list", False)
    if [bool(path), bool(cancel), bool(fetch), listing].count(True) != 1:
        raise ArgumentError("Podaj dokładnie jedno z pól: path (zlecenie renderu), list, cancel_id, fetch_id.")
    operation = ["renderuj"]
    if listing:
        operation.append("--lista")
        if bool_arg(arg, "all", False):
            operation.append("--wszystkie")
        wait = int_arg(arg, "wait_s", None, 0, 86400)
        if wait is not None:
            operation += ["--czekaj", str(wait)]
    elif cancel:
        operation += ["--anuluj", path_arg(cancel, "cancel_id")]
    elif fetch:
        operation += ["--pobierz", path_arg(fetch, "fetch_id"), "--do", path_arg(text_arg(arg, "target_dir", required=True), "target_dir")]
    else:
        operation.append(path_arg(path, "path"))
        samples, frames = int_arg(arg, "samples", None, 1, 100000), text_arg(arg, "frames", high=40)
        resolution, fmt, quality = text_arg(arg, "resolution", high=20), text_arg(arg, "format", high=10), text_arg(arg, "quality", high=20)
        fps, crf = int_arg(arg, "fps", None, 1, 240), int_arg(arg, "crf", None, 0, 63)
        if fmt and fmt not in RENDER_FORMATS:
            raise ArgumentError(f"Pole format przyjmuje wyłącznie wartości: {', '.join(RENDER_FORMATS)}.")
        if quality and quality not in RENDER_QUALITY:
            raise ArgumentError(f"Pole quality przyjmuje wyłącznie wartości: {', '.join(RENDER_QUALITY)}.")
        for flag, value in (("--probki", samples), ("--rozdzielczosc", resolution), ("--klatki", frames), ("--format", fmt),
                            ("--jakosc", quality), ("--fps", fps), ("--crf", crf)):
            if value not in (None, ""):
                operation += [flag, path_arg(str(value), flag)]
    operation += profile_args(arg)
    return outcome(*run_vm(arg, operation, 600), "render")


def tool_sheet(arg: dict):
    """`arkusz`: bieżący arkusz podglądu (do katalogu albo pliku PNG) albo sam JSON stanu (`--stan`)."""
    state, target = bool_arg(arg, "state", False), text_arg(arg, "target", high=4096)
    if state == bool(target):
        raise ArgumentError("Podaj dokładnie jedno z pól: target (zapis arkusza, --do) albo state=true (sam JSON, --stan).")
    operation = ["arkusz", "--stan"] if state else ["arkusz", "--do", path_arg(target, "target")]
    file = text_arg(arg, "file", high=4096)
    if file:
        operation += ["--plik", path_arg(file, "file")]
    wait = int_arg(arg, "wait_s", None, 0, 3600)
    if wait is not None:
        operation += ["--czekaj", str(wait)]
    operation += profile_args(arg)
    code, out = run_vm(arg, operation, (wait or 90) + 120)
    return outcome(code, out, "sheet")


def tool_preview(arg: dict):
    return outcome(*run_vm(arg, ["podglad", *profile_args(arg)], 120), "preview")


def tool_profile(arg: dict):
    new = text_arg(arg, "new_profile", required=True, high=40)
    if new not in STUDIO_PROFILES:
        raise ArgumentError(f"Pole new_profile przyjmuje wyłącznie wartości: {', '.join(STUDIO_PROFILES)}; podano {new!r}.")
    return outcome(*run_vm(arg, ["zmien-profil", STUDIO_PROFILES[new], *profile_args(arg)], 300), "profile")


def tool_screenshot(arg: dict):
    path = text_arg(arg, "path", high=4096)
    if not path:
        directory = pathlib.Path(os.environ.get("TMPDIR") or tempfile.gettempdir())
        path = str(directory / f"danaco-vm-{POOL}-{int(time.time())}.png")
    operation = ["ekran", path_arg(path, "path")]
    if POOL == "design-studio":
        operation += profile_args(arg)
    code, out = run_vm(arg, operation, 120)
    text, error = outcome(code, out, "screenshot")
    if error:
        return text, True
    content = [{"type": "text", "text": f"{text}\nzrzut: {path}"}]
    try:
        raw = pathlib.Path(path).read_bytes()
        if len(raw) <= IMAGE_LIMIT:
            content.append({"type": "image", "data": base64.b64encode(raw).decode("ascii"), "mimeType": "image/png"})
    except OSError:
        pass
    return content, False


VNC_ACTIONS = ("move", "click", "type", "paste", "key", "pause")
TOUCH_ACTIONS = ("tap", "swipe", "type", "key")


def vnc_tokens(actions: list) -> list[str]:
    tokens: list[str] = []
    for item in actions:
        kind = item.get("action") if isinstance(item, dict) else None
        if kind not in VNC_ACTIONS:
            raise ArgumentError(f"Akcja musi mieć pole action z wartością: {', '.join(VNC_ACTIONS)}.")
        if kind == "move":
            tokens += ["move", str(int_arg(item, "x", None, 0, 10000)), str(int_arg(item, "y", None, 0, 10000))]
        elif kind == "click":
            tokens += ["click", str(int_arg(item, "button", 1, 1, 3))]
        elif kind in ("type", "paste"):
            tokens += [kind, text_arg(item, "text", required=True, high=5000)]
        elif kind == "key":
            tokens += ["key", text_arg(item, "key", required=True, high=60)]
        else:
            tokens += ["pause", str(int_arg(item, "seconds", 1, 0, 60))]
    return tokens


def touch_commands(actions: list) -> list[list[str]]:
    commands = []
    for item in actions:
        kind = item.get("action") if isinstance(item, dict) else None
        if kind not in TOUCH_ACTIONS:
            raise ArgumentError(f"Akcja musi mieć pole action z wartością: {', '.join(TOUCH_ACTIONS)}.")
        if kind == "tap":
            commands.append(["dotknij", str(int_arg(item, "x", None, 0, 10000)), str(int_arg(item, "y", None, 0, 10000))])
        elif kind == "swipe":
            commands.append(["przesun"] + [str(int_arg(item, k, None, 0, 10000)) for k in ("x", "y", "x2", "y2")])
        elif kind == "type":
            commands.append(["pisz", text_arg(item, "text", required=True, high=2000)])
        else:
            commands.append(["klawisz", text_arg(item, "key", required=True, high=60)])
    return commands


def tool_input(arg: dict):
    actions = arg.get("actions")
    if not isinstance(actions, list) or not actions or len(actions) > 50:
        raise ArgumentError("Pole actions musi być listą od 1 do 50 akcji.")
    if POOL == "android":
        outputs, failed = [], False
        for command in touch_commands(actions):
            code, out = run_vm(arg, command, 60)
            outputs.append(f"{' '.join(command[:1])}: kod {code}" + (f"\n{out.rstrip()}" if out.strip() else ""))
            if code:
                failed = True
                break
        return clip_result("\n".join(outputs), "input"), failed
    operation = ["vnc", *vnc_tokens(actions)]
    if POOL == "design-studio":
        operation += profile_args(arg)
    return outcome(*run_vm(arg, operation, 300), "input")


# ---------------------------------------------------------------- definicje

READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
WRITE = {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": False}
DESTRUCTIVE = {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": False, "openWorldHint": True}

JOB = {"type": "string", "maxLength": 120,
       "description": "Identyfikator zadania (--zadanie): osobna sesja. Domyślnie 8 pierwszych znaków CLAUDE_CODE_SESSION_ID; "
                      "dla kilku sandboxów studia użyj <sesja8>-<nazwa>. Podawaj ten sam w każdym wywołaniu pracy."}
PROFILE_STUDIO = {"type": "string", "enum": list(STUDIO_PROFILES),
                  "description": "Profil sandboxa: graphics, web, 3d, animation, video. "
                                 "Wymagany przy start; przy kilku otwartych sandboxach wskazuje właściwy."}


def with_job(props: dict) -> dict:
    return {"job": JOB, **props}


def base_definitions() -> dict:
    """Nazwa -> (obsługa, tytuł, opis, schemat wejścia, adnotacje)."""
    studio = POOL == "design-studio"
    profile = {"profile": PROFILE_STUDIO} if studio else {}
    shell = {"windows": "PowerShell (ssh) w C:\\praca", "android": "powłoka urządzenia (root)",
             "linux": "bash w /home/danaco/praca", "design-studio": "bash w /praca sandboxa"}[POOL]
    start_props = {"wait_s": {"type": "integer", "minimum": 0, "maximum": 86400,
                              "description": "Najdłuższe czekanie w kolejce w sekundach (--czekaj)."}}
    start_required: list[str] = []
    if POOL == "android":
        start_props["profile"] = {"type": "string", "enum": list(ANDROID_PROFILES), "description": "Profil urządzenia (domyślnie phone)."}
    if studio:
        start_props["profile"] = PROFILE_STUDIO
        start_props["project"] = {"type": "string", "maxLength": 4096,
                                  "description": "Katalog projektu z /danaco-nexus/danaco-projects (widoczny w sandboxie jako /projekt, tylko do odczytu)."}
        start_required = ["profile", "project"]
    exec_props = {"command": {"type": "string", "minLength": 1, "maxLength": 20000, "description": f"Polecenie: {shell}."},
                  "timeout_s": {"type": "integer", "minimum": 1, "maximum": 7200, "description": "Limit czasu polecenia w maszynie w sekundach (--czas)."}}
    if POOL == "windows":
        exec_props["desktop"] = {"type": "boolean", "default": False, "description": "Wykonaj w oknie sesji pulpitu (--pulpit)."}
    tools = {
        "info": (tool_info, "Opis maszyny i skill", f"Zwraca opis puli {POOL} i skill maszyny ({SKILLS[POOL]}). Odczyt skilla jest "
                 "obowiązkowy przed start i exec w sesji.", schema({"include_skill": {"type": "boolean", "default": True,
                 "description": "Czy dołączyć treść SKILL.md. Domyślnie true."}}), READ_ONLY),
        "status": (tool_status, "Stan strefy", "Stan strefy: gniazda, sesje, kolejka, wzorzec, wolne miejsce (danaco-vm stan). "
                   "Nie uruchamia maszyny.", schema(with_job(profile)), READ_ONLY),
        "start": (tool_start, "Start sesji", "Sesja z czystego wzorca (danaco-vm start); czeka w kolejce, gdy gniazda zajęte. "
                  "Zajmuje gniazdo do stop.", schema(with_job(start_props), start_required), WRITE),
        "stop": (tool_stop, "Koniec sesji", "Kończy sesję: maszyna i wszystkie jej dane znikają. Najpierw pobierz wyniki (get).",
                 schema(with_job(profile)), DESTRUCTIVE),
        "exec": (tool_exec, "Polecenie w maszynie", f"Wykonuje polecenie w maszynie: {shell}. Zwraca kod wyjścia i wyjście.",
                 schema(with_job({**exec_props, **profile}), ["command"]), DESTRUCTIVE),
        "get": (tool_get, "Pobranie wyników", "Pobiera pliki z katalogu pracy maszyny (ścieżki względne) do katalogu docelowego "
                "(danaco-vm pobierz). Wykonaj przed stop.", schema(with_job({
                    "paths": {"type": "array", "minItems": 1, "maxItems": 100, "items": {"type": "string", "minLength": 1},
                              "description": "Ścieżki względne wobec katalogu pracy maszyny (gwiazdka dozwolona w nazwie)."},
                    "target_dir": {"type": "string", "maxLength": 4096, "description": "Katalog docelowy na serwerze (--do)."},
                    **profile}), ["paths", "target_dir"]), WRITE),
    }
    if POOL in GUI_POOLS:
        tools["screenshot"] = (tool_screenshot, "Zrzut ekranu", "Zrzut ekranu maszyny (danaco-vm ekran) zapisany do pliku PNG "
                               "i zwrócony jako obraz.", schema(with_job({"path": {"type": "string", "maxLength": 4096,
                               "description": "Plik PNG do zapisu. Domyślnie w $TMPDIR."}, **profile})), WRITE)
        if POOL == "android":
            action_desc = ("Akcje: {action: tap, x, y} | {action: swipe, x, y, x2, y2} | {action: type, text (ASCII)} | "
                           "{action: key, key: wstecz|home|enter}.")
        else:
            action_desc = ("Akcje: {action: move, x, y} | {action: click, button: 1|3} | {action: type, text} | "
                           "{action: paste, text} | {action: key, key} | {action: pause, seconds}.")
        tools["input"] = (tool_input, "Mysz, klawiatura, dotyk", "Wejście na ekran maszyny. " + action_desc,
                          schema(with_job({"actions": {"type": "array", "minItems": 1, "maxItems": 50,
                                                       "items": {"type": "object"}, "description": action_desc}, **profile}),
                                 ["actions"]), WRITE)
    tools["upload"] = (tool_upload, "Wysłanie plików do maszyny", "Wysyła zawartość katalogu serwera do katalogu pracy maszyny "
                       "(danaco-vm przeslij; bez dowiązań). Para z get.", schema(with_job({
                           "source_dir": {"type": "string", "maxLength": 4096, "description": "Katalog na serwerze do wysłania."},
                           "replace": {"type": "boolean", "default": False, "description": "Kopia lustrzana (--zastap)."},
                           **profile}), ["source_dir"]), WRITE)
    if POOL == "android":
        tools["install"] = (tool_install, "Instalacja APK/AAB", "Instaluje plik APK albo AAB z katalogu wysłanego przez upload "
                            "(danaco-vm instaluj).", schema(with_job({"file": {"type": "string", "maxLength": 4096,
                            "description": "Nazwa pliku .apk lub .aab z katalogu wysłanego przez upload."}}), ["file"]), WRITE)
        tools["run"] = (tool_run, "Uruchomienie aplikacji", "Uruchamia aplikację (danaco-vm uruchom).", schema(with_job({
            "package": {"type": "string", "maxLength": 300, "description": "Nazwa pakietu."},
            "activity": {"type": "string", "maxLength": 300, "description": "Aktywność; domyślnie startowa."}}), ["package"]), WRITE)
        tools["ui"] = (tool_ui, "Drzewo interfejsu", "Elementy interfejsu ze współrzędnymi środka do input (danaco-vm ui).",
                       schema(with_job({})), READ_ONLY)
        tools["logcat"] = (tool_logcat, "Dziennik logcat", "Dziennik i bufor awarii (danaco-vm logcat).", schema(with_job({
            "package": {"type": "string", "maxLength": 300, "description": "Zawęża do pakietu."},
            "lines": {"type": "integer", "minimum": 1, "maximum": 100000, "description": "Liczba linii (--linie)."},
            "filter": {"type": "string", "maxLength": 500, "description": "Znaczniki logcat, np. 'flutter:V *:S' (--filtr)."}})),
            READ_ONLY)
    if studio:
        tools["render"] = (tool_render, "Render finalny", "Render finalny poza gniazdem (danaco-vm renderuj): zlecenie (path), list, cancel_id "
                           "albo fetch_id z target_dir; dokładnie jeden tryb. Opcje .blend: samples, resolution WxH, frames A-B, format "
                           "png|exr, fps, crf; HyperFrames: quality draft|looks|delivery, format mp4|webm|mov, fps; .kdenlive: crf.",
                           schema(with_job({
                               "path": {"type": "string", "maxLength": 4096, "description": "Plik albo katalog w /praca do renderu."},
                               "list": {"type": "boolean", "default": False, "description": "Lista renderów konta (--lista)."},
                               "all": {"type": "boolean", "default": False, "description": "Z list: także starsze (--wszystkie)."},
                               "wait_s": {"type": "integer", "minimum": 0, "maximum": 86400, "description": "Z list: czekanie na koniec (--czekaj)."},
                               "cancel_id": {"type": "string", "maxLength": 120, "description": "Identyfikator renderu do anulowania."},
                               "fetch_id": {"type": "string", "maxLength": 120, "description": "Identyfikator renderu do odbioru (z target_dir)."},
                               "target_dir": {"type": "string", "maxLength": 4096, "description": "Katalog docelowy odbioru (--do)."},
                               "samples": {"type": "integer", "minimum": 1, "maximum": 100000, "description": "Próbki (--probki)."},
                               "resolution": {"type": "string", "maxLength": 20, "description": "Rozdzielczość WxH."},
                               "frames": {"type": "string", "maxLength": 40, "description": "Zakres klatek A-B."},
                               "format": {"type": "string", "enum": list(RENDER_FORMATS), "description": "Format wyjścia."},
                               "quality": {"type": "string", "enum": list(RENDER_QUALITY), "description": "Jakość HyperFrames (--jakosc)."},
                               "fps": {"type": "integer", "minimum": 1, "maximum": 240},
                               "crf": {"type": "integer", "minimum": 0, "maximum": 63}, **profile})), WRITE)
        tools["sheet"] = (tool_sheet, "Arkusz podglądu", "Bieżący arkusz podglądu profilu (danaco-vm arkusz): target zapisuje PNG "
                          "studio-arkusz-<id>.png do katalogu albo pliku i zwraca JSON (arkusz_id, ocena, plik); state=true zwraca sam JSON. "
                          "Obejrzenie arkusza jest wymagane przed get.", schema(with_job({
                              "target": {"type": "string", "maxLength": 4096, "description": "Katalog albo plik PNG (--do)."},
                              "state": {"type": "boolean", "default": False, "description": "Tylko JSON, bez pliku (--stan)."},
                              "file": {"type": "string", "maxLength": 4096, "description": "Ścieżka względna wobec /praca: arkusz tego pliku (--plik)."},
                              "wait_s": {"type": "integer", "minimum": 0, "maximum": 3600, "description": "Czekanie na budowę arkusza (--czekaj)."},
                              **profile})), WRITE)
        tools["preview"] = (tool_preview, "Podgląd sandboxa", "Tunel SSH i adres noVNC podglądu (danaco-vm podglad).",
                            schema(with_job(profile)), READ_ONLY)
        tools["profile"] = (tool_profile, "Zmiana profilu", "Zmienia narzędzie główne w obrębie rodzaju sandboxa; pliki w /praca zostają "
                            "(danaco-vm zmien-profil).", schema(with_job({"new_profile": PROFILE_STUDIO, **profile}), ["new_profile"]), WRITE)
    order = ["info", "status", "start", "stop", "exec", "upload", "get", "screenshot", "input", "install", "run", "ui", "logcat",
             "sheet", "render", "preview", "profile"]
    return {name: tools[name] for name in order if name in tools}


# Wskazówki do opisów: nazwa -> (pierwszy wiersz opisu, zdanie „NIE …”). Reszta opisu to opis podstawowy z `base_definitions()`.
GUIDES = {
    "info": ("Zwraca opis maszyny wirtualnej tej puli i jej skill; odczyt skilla jest obowiązkowy przed `start` i `exec`.",
             "NIE należy używać do operacji na maszynie; służą do tego pozostałe narzędzia serwera."),
    "status": ("Pokazuje stan strefy maszyn: gniazda, sesje, kolejkę, wzorzec i wolne miejsce, bez uruchamiania maszyny.",
               "NIE należy używać do uruchomienia sesji; służy do tego `start`."),
    "start": ("Uruchamia sesję maszyny z czystego wzorca; przy zajętych gniazdach czeka w kolejce.",
              "NIE należy używać, gdy sesja już działa; jej stan pokazuje `status`."),
    "stop": ("Kończy sesję: maszyna i wszystkie jej dane znikają bezpowrotnie.",
             "NIGDY nie należy używać przed pobraniem wyników narzędziem `get`."),
    "exec": ("Wykonuje polecenie w maszynie i zwraca kod wyjścia oraz wyjście polecenia.",
             "NIE należy używać do wysyłania plików; służy do tego `upload`."),
    "upload": ("Wysyła zawartość katalogu serwera do katalogu pracy maszyny.",
               "NIE należy używać do pobierania wyników; służy do tego `get`."),
    "get": ("Pobiera pliki z katalogu pracy maszyny do katalogu na serwerze; wykonywane przed `stop`.",
            "NIE należy używać po `stop`; dane maszyny już nie istnieją."),
    "screenshot": ("Zapisuje zrzut ekranu maszyny do pliku PNG i zwraca go jako obraz.",
                   "NIE należy używać do sterowania maszyną; służy do tego `input`."),
    "input": ("Wysyła na ekran maszyny ruchy myszy, klawisze albo dotyk (lista do 50 akcji).",
              "NIE należy używać do poleceń powłoki; służy do tego `exec`."),
    "install": ("Instaluje plik APK albo AAB wysłany wcześniej narzędziem `upload`.",
                "NIE należy używać do uruchomienia aplikacji; służy do tego `run`."),
    "run": ("Uruchamia zainstalowaną aplikację na urządzeniu.",
            "NIE należy używać do instalacji pliku; służy do tego `install`."),
    "ui": ("Zwraca elementy interfejsu urządzenia ze współrzędnymi środka dla narzędzia `input`.",
           "NIE należy używać do odczytu dziennika; służy do tego `logcat`."),
    "logcat": ("Zwraca dziennik logcat i bufor awarii urządzenia, opcjonalnie dla jednego pakietu.",
               "NIE należy używać do odczytu elementów interfejsu; służy do tego `ui`."),
    "sheet": ("Zwraca bieżący arkusz podglądu profilu sandboxa jako plik PNG albo sam stan w JSON.",
              "NIE należy używać do pobierania wyników; służy do tego `get`, które wymaga obejrzenia arkusza."),
    "render": ("Zleca render finalny poza gniazdem albo wypisuje, anuluje i odbiera zlecone rendery.",
               "NIE należy używać do podglądu roboczego; służy do tego `preview`."),
    "preview": ("Zwraca tunel SSH i adres noVNC podglądu sandboxa.",
                "NIE należy używać do renderu finalnego; służy do tego `render`."),
    "profile": ("Zmienia narzędzie główne sandboxa w obrębie jego rodzaju; pliki w /praca zostają.",
                "NIE należy używać do zmiany projektu; wymaga to nowego `start`."),
}
GUIDE_COMMON = ("Pole `job` wskazuje sesję; domyślnie to 8 pierwszych znaków identyfikatora sesji Code CLI, a w pracy z kilkoma "
                "sandboxami studia należy podawać to samo `job` w każdym wywołaniu.")
FIELD_TEXT = {"fps": "Liczba klatek na sekundę. Domyślnie brak (wartość projektu).",
              "crf": "Współczynnik jakości CRF od 0 do 63 (mniejszy daje lepszą jakość). Domyślnie brak (wartość projektu)."}


def describe_tool(name: str, base: str) -> str:
    """Opis w układzie kontraktu: pierwszy wiersz, `# Instrukcje` (opis podstawowy i zasady wspólne), zdanie `NIE …`."""
    summary, not_for = GUIDES[name]
    points = [base.strip(), GUIDE_COMMON]
    if name in ("start", "exec"):
        points.append("Przed pierwszym użyciem w sesji należy odczytać skill maszyny narzędziem `info` (include_skill=true).")
    return summary + "\n\n# Instrukcje\n" + "\n".join(f"- {point}" for point in points) + "\n\n" + not_for


def tool_result(handler):
    """Obsługa narzędzia w postaci rdzenia: `(tekst, dane)`; dane niosą stan błędu, a zrzut ekranu trafia do bloków po tekście."""
    def run_tool(arg: dict):
        result, failed = handler(arg)
        if isinstance(result, list):  # zrzut ekranu: tekst, potem obraz
            return result[0]["text"], {"failed": failed, "content_blocks": result[1:]}
        return result, {"failed": failed}
    run_tool.__name__ = handler.__name__
    return run_tool


def tool_definitions() -> dict:
    """Narzędzia serwera: nazwa -> (obsługa, tytuł, opis, schemat wejścia, adnotacje, schemat wyniku albo None)."""
    result = {}
    for name, (handler, title, base, input_schema, annotations) in base_definitions().items():
        for field, definition in input_schema["properties"].items():
            if not definition.get("description") and field in FIELD_TEXT:
                input_schema["properties"][field] = {**definition, "description": FIELD_TEXT[field]}
        result[name] = (tool_result(handler), title, describe_tool(name, base), input_schema, annotations, None)
    return result


def instructions() -> str:
    return f"{INSTRUCTIONS_COMMON.format(pool=POOL, system=SYSTEMS[POOL])} {INSTRUCTIONS_POOL[POOL]}"


def main():
    global POOL
    if len(sys.argv) != 2 or sys.argv[1] not in POOLS:
        sys.stderr.write(f"Użycie: danaco-vm-mcp.py {'|'.join(POOLS)}\n")
        sys.exit(2)
    POOL = sys.argv[1]
    core.Server(f"danaco-vm-{POOL}", VERSION, tool_definitions, instructions, is_error=lambda data: bool(data.get("failed"))).serve()


if __name__ == "__main__":
    main()
