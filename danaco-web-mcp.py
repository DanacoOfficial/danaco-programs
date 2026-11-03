#!/usr/bin/env python3
"""Serwer MCP `danaco-web-mcp` (stdio): `danaco_web_fetch` i szkielet `danaco_web_search`.

Logika sieciowa (HTTP, SSRF, pamięć podręczna, HTML na markdown) leży w `web_ops.py`; ten plik zawiera schematy narzędzi
i obsługę wywołań na rdzeniu `mcp_core`. Miejsca zależne od rdzenia P0 mają znacznik `P0-INTEGRACJA`.

Zmienne `DCC_TOOLS_WEB_*`: FETCH_MAX_BYTES, FETCH_TIMEOUT_S, FETCH_CACHE_TTL_S, FETCH_MAIN_ONLY, FETCH_LINKS, FETCH_IMAGES,
FETCH_OUTLINE_THRESHOLD, FETCH_REVALIDATE, FETCH_BATCH, FETCH_BATCH_MAX, FETCH_RETRIES, FETCH_COMPRESSION, FETCH_USER_AGENT,
FETCH_PAGE_BYTES, LOCAL_ALLOWED, HOSTS_DENIED, SEARCH_BACKEND, SEARCH_ENDPOINT, SEARCH_KEY_FILE, SEARCH_LIMIT_MAX.
Głowa grupy `DANACO_CODE_CLI_TOOLS_WEB_ENABLED` jest obsługiwana przez rdzeń. Klucz wyszukiwarki nie jest zmienną:
SEARCH_KEY_FILE wskazuje plik o prawach 0600.
"""
from __future__ import annotations

import os
import stat
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

import web_ops  # noqa: E402
import mcp_core as core  # noqa: E402  P0-INTEGRACJA
import mcp_guard  # noqa: E402  P0-INTEGRACJA

try:  # P0-INTEGRACJA: pamięć podręczna rdzenia (etag i katalog); bez niej własny skrót
    import cache as core_cache  # noqa: E402
except ImportError:  # pragma: no cover
    core_cache = None

VERSION = "1.0.0"
AREA = "WEB"
FETCH = "danaco_web_fetch"
SEARCH = "danaco_web_search"
DEFAULT_PAGE_BYTES = 9500
MAX_PAGE_BYTES = 9700  # strona wraz z linią sterującą mieści się w limicie wyniku rdzenia (10000 znaków)
NO_BYPASS_HINT = "Nie należy szukać obejścia."
READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": True}

#: Rejestr backendów wyszukiwarki: nazwa -> funkcja(request, config) -> lista słowników (title, url, snippet, date, source).
#: Pusty do czasu wyboru backendu przez Danaco Official. `config`: `endpoint`, `key` (z pliku 0600) i `fetch` (pobieranie
#: bez kontroli adresów IP, tylko dla endpointu z konfiguracji).
SEARCH_BACKENDS: dict = {}


# ------------------------------------------------------------------------------------------------------ ustawienia ----------

def _setting(param: str, default, kind: str = "str", call_value=None):
    return core.setting(AREA, param, call_value, default, kind)


def search_backend_name() -> str:
    return str(_setting("SEARCH_BACKEND", "") or "").strip().lower()


def search_enabled() -> bool:
    return bool(search_backend_name())


def batch_enabled() -> bool:
    return bool(_setting("FETCH_BATCH", False, "bool"))


def fetch_config(trusted: bool = False) -> web_ops.FetchConfig:
    directory = ""
    if core_cache is not None:
        directory = os.path.join(core_cache.cache_dir(), "web")
    else:  # pragma: no cover
        directory = os.path.join(os.environ.get("TMPDIR") or "/tmp", "danaco-tools", "cache", "web")
    return web_ops.FetchConfig(
        max_bytes=int(_setting("FETCH_MAX_BYTES", 2097152, "int")),
        timeout_s=float(_setting("FETCH_TIMEOUT_S", 30, "float")),
        cache_ttl_s=int(_setting("FETCH_CACHE_TTL_S", 900, "int")),
        allow_local=bool(_setting("LOCAL_ALLOWED", False, "bool")),
        hosts_denied=web_ops.parse_denied(str(_setting("HOSTS_DENIED", ""))),
        revalidate=bool(_setting("FETCH_REVALIDATE", True, "bool")),
        retries=int(_setting("FETCH_RETRIES", 1, "int")),
        compression=bool(_setting("FETCH_COMPRESSION", True, "bool")),
        user_agent=str(_setting("FETCH_USER_AGENT", web_ops.DEFAULT_USER_AGENT)),
        cache_dir=directory, trusted=trusted)


def etag_of(text: str) -> str:
    return core_cache.etag(text) if core_cache is not None else web_ops.etag_of(text)


def to_tool_error(error: web_ops.WebError) -> core.ToolError:
    return core.ToolError(error.code, error.message, error.hint)


def http_error(resp: web_ops.Response) -> core.ToolError | None:
    """Błąd narzędzia dla odpowiedzi HTTP >= 400 (kody zamkniętej listy rdzenia); None dla pozostałych."""
    status = resp.status
    if status < 400:
        return None
    reason = f"HTTP {status} {resp.reason}".strip()
    if status in (404, 410):
        return core.ToolError("not_found", reason + ".", "Sprawdź adres albo użyj result_format=headers.")
    if status in (408, 504, 524):
        return core.ToolError("timeout", reason + ".", "Spróbuj ponownie później.")
    if status in (429, 503):
        return core.ToolError("limit", reason + ".", "Serwer ogranicza żądania; ponów później.")
    return core.ToolError("internal", reason + ".", "Treść odpowiedzi można zobaczyć z result_format=raw tylko dla kodów 2xx.")


# ------------------------------------------------------------------------------------------------------ pobieranie ----------

def _options(arg: dict, fmt: str, main_only: bool) -> web_ops.RenderOptions:
    return web_ops.RenderOptions(
        result_format=fmt, main_only=main_only,
        links=core.choice_argument(arg, "links", ("inline", "list", "none"), str(_setting("FETCH_LINKS", "inline"))),
        images=core.choice_argument(arg, "images", ("drop", "alt"), str(_setting("FETCH_IMAGES", "alt"))),
        section=core.text_argument(arg, "section", high=300), find=core.text_argument(arg, "find", high=300),
        find_context=core.integer_argument(arg, "find_context", 1, 0, 10), json_path=core.text_argument(arg, "json_path", high=300),
        links_filter=core.text_argument(arg, "links_filter", high=300), same_host=core.boolean_argument(arg, "same_host", False),
        outline_first=core.boolean_argument(arg, "outline_first", False),
        outline_threshold=int(_setting("FETCH_OUTLINE_THRESHOLD", 0, "int")),
        charset=core.text_argument(arg, "charset", high=40))


def _fetch_one(url: str, arg: dict, cfg: web_ops.FetchConfig, method: str, fmt: str, main_only: bool, timeout: float | None,
               follow: bool, cache_mode: str, retries: int | None) -> tuple:
    """(odpowiedź, wynik renderowania) jednego adresu; błędy sieciowe jako core.ToolError."""
    options = _options(arg, fmt, main_only)
    try:
        resp = web_ops.fetch(url, method=method, headers=arg.get("headers"), cfg=cfg, cache_mode=cache_mode,
                             follow_redirects=follow, timeout=timeout, retries=retries)
        redirect_only = resp.status in web_ops.REDIRECT_STATUSES and not follow
        if fmt not in ("headers", "meta"):
            failure = http_error(resp)
            if failure:
                raise failure
        if redirect_only and fmt not in ("headers", "meta"):
            rendered = web_ops.Rendered(f"{resp.status} {resp.headers.get('location', '')}".strip(), kind="redirect")
        else:
            rendered = web_ops.render_response(resp, options)
        return resp, rendered
    except web_ops.WebError as error:
        raise to_tool_error(error) from None


def fetch_handler(arg: dict, ctx) -> core.ToolResult:
    url = core.text_argument(arg, "url", required=True, high=8192)
    method = core.choice_argument(arg, "method", ("GET", "HEAD"), "GET")
    fmt = core.choice_argument(arg, "result_format", web_ops.RESULT_FORMATS, "headers" if method == "HEAD" else "markdown")
    if method == "HEAD" and fmt not in ("headers", "meta"):
        raise core.ToolError("invalid_argument", "Metoda HEAD nie ma treści.", 'Użyj result_format="headers" albo "meta".')
    main_only = core.boolean_argument(arg, "main_only", None, allow_none=True)
    if main_only is None:
        main_only = bool(_setting("FETCH_MAIN_ONLY", True, "bool"))
    cfg = fetch_config()
    page_default = min(MAX_PAGE_BYTES, int(_setting("FETCH_PAGE_BYTES", DEFAULT_PAGE_BYTES, "int")))
    max_bytes = core.integer_argument(arg, "max_bytes", page_default, 200, MAX_PAGE_BYTES)
    offset = core.integer_argument(arg, "offset", 0, 0, 10**9)
    timeout = core.number_argument(arg, "timeout_s", cfg.timeout_s, 1, 300, integer=False) if "timeout_s" in arg else None
    follow = core.boolean_argument(arg, "follow_redirects", True)
    cache_mode = core.choice_argument(arg, "cache", ("use", "revalidate", "bypass", "only"), "use")
    retries = core.integer_argument(arg, "retries", cfg.retries, 0, 5) if "retries" in arg else None
    extra = arg.get("urls")
    if extra is not None:
        if not batch_enabled():
            raise core.ToolError("disabled", "Pobieranie wsadowe jest wyłączone (DCC_TOOLS_WEB_FETCH_BATCH=0).")
        return _batch(url, extra, arg, cfg, method, fmt, main_only, timeout, follow, cache_mode, retries, max_bytes, ctx)
    resp, rendered = _fetch_one(url, arg, cfg, method, fmt, main_only, timeout, follow, cache_mode, retries)
    text = full_text = rendered.text
    if fmt in ("headers", "raw"):
        text = full_text = mcp_guard.mask(text)
    control: list = []
    next_offset = omitted = 0
    size = len(text.encode("utf-8"))
    if not ctx.save_to:  # przy save_to zapisywana jest cała treść, strona nie jest ucinana
        text, next_offset, omitted, size = web_ops.paginate(text, offset, max_bytes)
        if next_offset:
            overflow_path = core.store_overflow("web", full_text) if offset == 0 else ""
            control.append(f"…[+{omitted}L, offset={next_offset}" + (f", plik={overflow_path}" if overflow_path else "") + "]")
    if resp.truncated:
        control.append(f"warn: pobrano tylko pierwsze {len(resp.body)} B treści (limit DCC_TOOLS_WEB_FETCH_MAX_BYTES)")
    data = {"http_status": resp.status, "content_type": resp.headers.get("content-type", "").split(";")[0].strip(),
            "charset": rendered.charset, "title": rendered.title, "bytes": len(resp.body), "size": size, "offset": offset,
            "next_offset": next_offset, "redirects": len(resp.redirects), "cache": resp.cache,
            "truncated_download": resp.truncated, "outlined": rendered.outlined, "matches": rendered.matches}
    if resp.redirects:
        data["final_url"] = resp.url
    return core.ToolResult(data=data, text=text, etag=etag_of(text), control=control, truncated=bool(next_offset) or resp.truncated,
                           cached=resp.cache in ("hit", "revalidated"), target=url, hint="")


def _batch(first: str, extra, arg: dict, cfg, method, fmt, main_only, timeout, follow, cache_mode, retries, max_bytes, ctx):
    if not isinstance(extra, list) or not all(isinstance(item, str) and item.strip() for item in extra):
        raise core.ArgumentError("Pole urls musi być listą niepustych adresów.")
    limit = int(_setting("FETCH_BATCH_MAX", 8, "int"))
    urls = [first] + extra
    if len(urls) > limit:
        raise core.ToolError("limit", f"Zbyt wiele adresów ({len(urls)}); dopuszczalnie {limit}.")
    per = max(200, max_bytes // len(urls))

    def run(address: str):
        try:
            resp, rendered = _fetch_one(address, arg, cfg, method, fmt, main_only, timeout, follow, cache_mode, retries)
            text = mcp_guard.mask(rendered.text) if fmt in ("headers", "raw") else rendered.text
            chunk, next_offset, omitted, _ = web_ops.paginate(text, 0, per)
            suffix = f"\n…[+{omitted}L]" if next_offset else ""
            return address, resp.status, chunk + suffix, ""
        except core.ToolError as error:
            return address, 0, f"ERR {error.code}: {error.message}", error.code

    with ThreadPoolExecutor(max_workers=min(4, len(urls))) as pool:
        outcomes = list(pool.map(run, urls))
    text = "\n\n".join(f"{address}\n{body}" for address, _, body, _ in outcomes)
    rows = [{"url": address, "http_status": status, **({"error": code} if code else {})} for address, status, _, code in outcomes]
    return core.ToolResult(data={"results": rows, "count": len(rows)}, text=text, etag=etag_of(text), target=first)


# ------------------------------------------------------------------------------------------------------ wyszukiwanie ---------

def read_key_file(path: str) -> str:
    """Klucz wyszukiwarki z pliku 0600 (zwykły plik, nie dowiązanie, konto pliku = konto procesu); pusty napis dla pustej ścieżki."""
    if not path:
        return ""
    try:
        info = os.lstat(path)
    except OSError:
        raise core.ToolError("disabled", "Plik klucza wyszukiwarki nie istnieje albo jest nieczytelny.", NO_BYPASS_HINT) from None
    if not stat.S_ISREG(info.st_mode):
        raise core.ToolError("disabled", "Plik klucza wyszukiwarki musi być zwykłym plikiem.", NO_BYPASS_HINT)
    if info.st_mode & 0o077:
        raise core.ToolError("disabled", "Plik klucza wyszukiwarki musi mieć prawa 0600.", "Ustaw prawa poleceniem chmod 600.")
    if info.st_uid != os.geteuid():
        raise core.ToolError("disabled", "Plik klucza wyszukiwarki musi należeć do użytkownika procesu.", NO_BYPASS_HINT)
    try:
        with open(path, encoding="utf-8") as stream:
            return stream.read(4096).strip()
    except (OSError, UnicodeDecodeError):
        raise core.ToolError("disabled", "Plik klucza wyszukiwarki jest nieczytelny.", NO_BYPASS_HINT) from None


def _domain_match(url: str, domains: list) -> bool:
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in domains)


def _domain_list(arg: dict, name: str) -> list:
    value = arg.get(name)
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise core.ArgumentError(f"Pole {name} musi być listą domen.")
    return [item.strip().lower().lstrip(".") for item in value if item.strip()]


def search_handler(arg: dict, ctx) -> core.ToolResult:
    query = core.text_argument(arg, "query", required=True, high=500)
    limit_max = int(ctx.setting("SEARCH_LIMIT_MAX", None, 10, "int"))
    limit = core.integer_argument(arg, "limit", min(5, limit_max), 1, limit_max)
    allowed, blocked = _domain_list(arg, "allowed_domains"), _domain_list(arg, "blocked_domains")
    recency = core.integer_argument(arg, "recency", 0, 0, 3650)
    region, language = core.text_argument(arg, "region", high=20), core.text_argument(arg, "language", high=20)
    fetch_top = core.integer_argument(arg, "fetch_top", 0, 0, 5)
    backend = search_backend_name()
    function = SEARCH_BACKENDS.get(backend)
    if function is None:
        raise core.ToolError("disabled", f"Backend wyszukiwarki {backend or '(brak)'} nie jest zaimplementowany.",
                             "Backend wskazuje Danaco Official (DCC_TOOLS_WEB_SEARCH_BACKEND).")
    trusted = fetch_config(trusted=True)

    def trusted_fetch(url: str, **kwargs):
        try:
            return web_ops.fetch(url, cfg=trusted, **kwargs)
        except web_ops.WebError as error:
            raise to_tool_error(error) from None

    config = {"endpoint": str(ctx.setting("SEARCH_ENDPOINT", None, "") or ""), "fetch": trusted_fetch,
              "key": read_key_file(str(ctx.setting("SEARCH_KEY_FILE", None, "") or ""))}
    request = {"query": query, "limit": min(limit_max, limit * 3), "recency": recency, "region": region, "language": language}
    try:
        raw = function(request, config) or []
    except web_ops.WebError as error:
        raise to_tool_error(error) from None
    results = []
    for item in raw:
        url = str(item.get("url", "")).strip()
        if not url or (allowed and not _domain_match(url, allowed)) or (blocked and _domain_match(url, blocked)):
            continue
        results.append({key: str(item.get(key, "")).strip() for key in ("title", "url", "snippet", "date", "source")})
        if len(results) >= limit:
            break
    rows = [f"{r['title']}\t{r['url']}\t{' '.join(r['snippet'].split())[:300]}" for r in results]
    parts = ["\n".join(rows) if rows else "0"]
    cfg = fetch_config()
    for item in results[:fetch_top]:
        try:
            _, rendered = _fetch_one(item["url"], {}, cfg, "GET", "markdown", True, None, True, "use", None)
            chunk, _, omitted, _ = web_ops.paginate(rendered.text, 0, 2000)
            parts.append(f"{item['url']}\n{chunk}" + (f"\n…[+{omitted}L]" if omitted else ""))
        except core.ToolError as error:
            parts.append(f"{item['url']}\nERR {error.code}: {error.message}")
    text = "\n\n".join(parts)
    return core.ToolResult(data={"results": results, "count": len(results)}, text=text, etag=etag_of(text), target=query)


# ------------------------------------------------------------------------------------------------------ definicje narzędzi --

def _string(description: str) -> dict:
    return {"type": "string", "description": description}


def _fetch_properties() -> tuple:
    props = {
        "url": _string("Adres http lub https do pobrania."),
        "method": {"type": "string", "enum": ["GET", "HEAD"], "description": "Metoda żądania. Domyślnie GET."},
        "result_format": {"type": "string", "enum": list(web_ops.RESULT_FORMATS),
                          "description": "Postać wyniku, np. text albo meta. Domyślnie markdown."},
        "main_only": {"type": "boolean", "description": "Tylko treść główna bez nawigacji, stopek i skryptów. Domyślnie true."},
        "links": {"type": "string", "enum": ["inline", "list", "none"],
                  "description": "Odnośniki w treści: w tekście, jako przypisy albo usunięte. Domyślnie inline."},
        "images": {"type": "string", "enum": ["drop", "alt"], "description": "Obrazy: pominięte albo jako tekst alternatywny. Domyślnie alt."},
        "section": _string("Tekst nagłówka sekcji do zwrócenia; reszta strony jest pomijana. Domyślnie cała strona."),
        "find": _string("Wyrażenie regularne; wynik zawiera tylko pasujące akapity z kontekstem. Domyślnie brak."),
        "find_context": {"type": "integer", "minimum": 0, "maximum": 10,
                         "description": "Liczba akapitów kontekstu wokół trafienia find. Domyślnie 1."},
        "json_path": _string("Wycinek odpowiedzi JSON, np. items[0].name albo data[*].id. Domyślnie cała odpowiedź."),
        "outline_first": {"type": "boolean", "description": "Dla długiej strony zwraca zarys z nagłówkami zamiast treści. Domyślnie false."},
        "max_bytes": {"type": "integer", "minimum": 200, "maximum": MAX_PAGE_BYTES,
                      "description": "Największy fragment wyniku w bajtach UTF-8; resztę czyta się przez offset. Domyślnie 9500."},
        "offset": {"type": "integer", "minimum": 0, "description": "Początek fragmentu wyniku w bajtach UTF-8. Domyślnie 0."},
        "timeout_s": {"type": "number", "minimum": 1, "maximum": 300,
                      "description": "Limit czasu pobrania w sekundach. Domyślnie 30 (DCC_TOOLS_WEB_FETCH_TIMEOUT_S)."},
        "follow_redirects": {"type": "boolean", "description": "Podążanie za przekierowaniami z ponowną kontrolą hosta. Domyślnie true."},
        "cache": {"type": "string", "enum": ["use", "revalidate", "bypass", "only"],
                  "description": "Pamięć podręczna: use, revalidate (zawsze warunkowe GET), bypass albo only. Domyślnie use."},
        "retries": {"type": "integer", "minimum": 0, "maximum": 5,
                    "description": "Liczba powtórzeń po błędzie sieci, 429 i 5xx. Domyślnie 1."},
        "links_filter": _string("Wyrażenie regularne zawężające odnośniki przy result_format=links. Domyślnie brak."),
        "same_host": {"type": "boolean", "description": "Przy result_format=links tylko odnośniki do tego samego hosta. Domyślnie false."},
        "charset": _string("Wymuszone kodowanie znaków odpowiedzi, np. iso-8859-2. Domyślnie wykrywane."),
        "headers": {"type": "object", "additionalProperties": {"type": "string"},
                    "description": "Dodatkowe nagłówki żądania z listy dozwolonej (Accept, Accept-Language, Referer...). Domyślnie brak."},
    }
    levels = {"links": "S", "images": "S", "section": "S", "find": "S", "find_context": "S", "json_path": "S", "outline_first": "S",
              "cache": "S", "retries": "S", "links_filter": "S", "same_host": "S", "charset": "F", "headers": "S"}
    if batch_enabled():
        props["urls"] = {"type": "array", "items": {"type": "string"},
                         "description": "Dodatkowe adresy pobierane równolegle razem z url, w jednym wyniku. Domyślnie brak."}
        levels["urls"] = "F"
    return props, levels


FETCH_DESCRIPTION = """Pobiera stronę lub dane spod adresu http/https i zwraca treść jako markdown, tekst, nagłówki HTTP, odnośniki albo metadane.

# Instrukcje
- Podaj pełny adres w polu url; wynik to sama treść strony, bez streszczenia modelem.
- Artykuły czytaj z main_only (usuwa nawigację, stopki i skrypty); długą stronę czytaj fragmentami przez offset i max_bytes albo zawęź polem section lub find.
- Odpowiedzi JSON zawężaj polem json_path; informację o stronie bez treści dają result_format=headers, meta albo method=HEAD.
- Adresy prywatne, lokalne i metadane chmury są zablokowane, a host jest sprawdzany ponownie po każdym przekierowaniu.
- Powtórne pobranie tego samego adresu korzysta z pamięci podręcznej (ETag, If-Modified-Since); cache=bypass wymusza pobranie.
- Całą treść do pliku zapisuje save_to.

NIE należy próbować obejść blokady adresów ani przesyłać haseł i tokenów w polu headers; dozwolone są tylko nagłówki Accept, Accept-Language, Cache-Control, If-None-Match, If-Modified-Since, Range, Referer i User-Agent.
NIGDY nie pobiera plików binarnych (obrazy, PDF, archiwa); dla nich dostępne są tylko result_format=headers i meta."""

SEARCH_DESCRIPTION = """Wyszukuje w sieci i zwraca listę wyników: tytuł, adres i fragment, opcjonalnie z treścią pierwszych stron.

# Instrukcje
- Podaj zapytanie w polu query; limit wyników ogranicza zmienna DCC_TOOLS_WEB_SEARCH_LIMIT_MAX.
- Domeny zawężaj polami allowed_domains i blocked_domains; świeżość wyników określa recency w dniach.
- Treść pierwszych wyników dołącza fetch_top; resztę stron czyta się narzędziem danaco_web_fetch.

NIE należy podawać w zapytaniu haseł, kluczy ani danych poufnych.
NIGDY nie służy do pobierania adresów podanych przez użytkownika; do tego jest danaco_web_fetch."""


def _search_properties() -> tuple:
    props = {
        "query": _string("Zapytanie do wyszukiwarki."),
        "limit": {"type": "integer", "minimum": 1, "description": "Najwyższa liczba wyników. Domyślnie 5."},
        "allowed_domains": {"type": "array", "items": {"type": "string"}, "description": "Tylko wyniki z tych domen. Domyślnie brak."},
        "blocked_domains": {"type": "array", "items": {"type": "string"}, "description": "Wyniki z tych domen są pomijane. Domyślnie brak."},
        "recency": {"type": "integer", "minimum": 0, "description": "Najstarsze wyniki w dniach; 0 wyłącza. Domyślnie 0."},
        "region": _string("Kod regionu wyników, np. pl. Domyślnie ustalany przez wyszukiwarkę."),
        "language": _string("Kod języka wyników, np. pl. Domyślnie ustalany przez wyszukiwarkę."),
        "fetch_top": {"type": "integer", "minimum": 0, "maximum": 5,
                      "description": "Liczba pierwszych wyników, których treść zostanie dołączona. Domyślnie 0."},
    }
    return props, {k: "S" for k in ("allowed_domains", "blocked_domains", "recency", "region", "language", "fetch_top")}


def tool_definitions() -> dict:
    """Narzędzia serwera; `danaco_web_search` tylko przy niepustym DCC_TOOLS_WEB_SEARCH_BACKEND (rejestr warunkowy)."""
    props, levels = _fetch_properties()
    tools = {FETCH: core.ToolSpec(
        FETCH, fetch_handler, "Pobranie strony", FETCH_DESCRIPTION, props, ["url"], dict(READ_ONLY),
        {"http_status": {"type": "integer"}, "content_type": {"type": "string"}, "charset": {"type": "string"},
         "title": {"type": "string"}, "bytes": {"type": "integer"}, "size": {"type": "integer"}, "offset": {"type": "integer"},
         "next_offset": {"type": "integer"}, "redirects": {"type": "integer"}, "final_url": {"type": "string"},
         "cache": {"type": "string"}, "truncated_download": {"type": "boolean"}, "outlined": {"type": "boolean"},
         "matches": {"type": "integer"}, "results": {"type": "array"}, "count": {"type": "integer"}},
        "net", levels=levels, target=lambda a: str(a.get("url") or "-"))}
    if search_enabled():
        search_props, search_levels = _search_properties()
        tools[SEARCH] = core.ToolSpec(
            SEARCH, search_handler, "Wyszukiwanie w sieci", SEARCH_DESCRIPTION, search_props, ["query"], dict(READ_ONLY),
            {"results": {"type": "array"}, "count": {"type": "integer"}}, "net", levels=search_levels,
            target=lambda a: str(a.get("query") or "-"))
    return tools


def instructions() -> str:
    lines = ["Serwer sieci Danaco: danaco_web_fetch pobiera strony i dane spod adresów http/https z ochroną przed SSRF "
             "(adresy prywatne, lokalne i metadane chmury są zablokowane) i zwraca treść w postaci markdown, tekstu, "
             "nagłówków, odnośników lub metadanych."]
    if search_enabled():
        lines.append("danaco_web_search wyszukuje w sieci przez skonfigurowany backend.")
    return " ".join(lines)


SERVER = core.Server("danaco-web-mcp", VERSION, tool_definitions, instructions, area=AREA)


def main() -> None:
    SERVER.serve()


if __name__ == "__main__":
    main()
