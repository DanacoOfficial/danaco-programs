"""Operacje sieciowe narzędzi `danaco_web_fetch` i `danaco_web_search` (pakiet P5): HTTP, ochrona SSRF, pamięć podręczna
z warunkowym GET, zamiana HTML na markdown albo tekst.

Moduł używa wyłącznie biblioteki standardowej i NIE importuje `mcp_core`, więc jego testy jednostkowe działają bez rdzenia.
Serwer (`danaco-web-mcp.py`) rozwiązuje ustawienia (`mcp_core.setting`) i przekazuje je w `FetchConfig`.

Ochrona SSRF (kolejność działania dla KAŻDEGO adresu: pierwszego i po każdym przekierowaniu):
1. adres musi mieć schemat http albo https, nazwę hosta i nie może zawierać danych uwierzytelniających;
2. host jest sprawdzany względem listy `hosts_denied`;
3. nazwa jest rozwiązywana RAZ; każdy uzyskany adres IP (także osadzony w IPv6: mapowany IPv4, 6to4, Teredo, NAT64) musi być
   publiczny — prywatne, pętla zwrotna, link-local, CGNAT, multicast, zarezerwowane i metadane chmury są odrzucane;
4. połączenie TCP nawiązuje się z tym adresem IP (`Pinned*Connection`), nigdy z ponownie rozwiązaną nazwą; nazwa hosta służy
   tylko do nagłówka `Host` i do SNI/weryfikacji certyfikatu;
5. `DCC_TOOLS_WEB_LOCAL_ALLOWED=1` (`FetchConfig.allow_local`) zdejmuje kontrolę adresów; lista `hosts_denied` działa nadal.
"""
from __future__ import annotations

import contextlib
import dataclasses
import hashlib
import html.parser
import http.client
import ipaddress
import json
import os
import re
import secrets
import socket
import ssl
import threading
import time
import urllib.parse
import zlib

DEFAULT_USER_AGENT = "DanacoAgent/1.0"
DEFAULT_ACCEPT = "text/html,application/xhtml+xml,application/json;q=0.9,text/plain;q=0.8,*/*;q=0.5"
REDIRECT_STATUSES = (301, 302, 303, 307, 308)
RETRY_STATUSES = (429, 502, 503, 504)
#: Nagłówki żądania, które wolno przekazać w polu `headers` (bez Authorization, Cookie i podobnych).
ALLOWED_HEADERS = ("accept", "accept-language", "cache-control", "if-none-match", "if-modified-since", "range", "referer",
                   "user-agent")
RESULT_FORMATS = ("markdown", "text", "raw", "headers", "links", "headings", "meta")
METADATA_HOSTS = ("metadata.google.internal", "metadata.goog", "metadata", "instance-data", "instance-data.ec2.internal",
                  "metadata.azure.internal")
METADATA_NETWORKS = tuple(ipaddress.ip_network(n) for n in (
    "169.254.169.254/32", "169.254.170.2/32", "169.254.169.123/32", "100.100.100.200/32", "192.0.0.192/32", "168.63.129.16/32",
    "fd00:ec2::254/128", "fd00:ec2::23/128"))
NAT64_NETWORK = ipaddress.ip_network("64:ff9b::/96")
MAX_DEPTH = 120          # głębokość drzewa HTML; głębsze elementy są spłaszczane
MAX_NODES = 150000       # liczba elementów drzewa HTML
MAX_MATCH_CHARS = 50000  # część bloku przeszukiwana wyrażeniem find


class WebError(Exception):
    """Błąd operacji sieciowej: `code` z zamkniętej listy rdzenia (invalid_argument, ssrf_blocked, not_found, timeout, too_large,
    binary, no_match, limit, internal), komunikat i podpowiedź."""

    def __init__(self, code: str, message: str, hint: str = "", retryable: bool = False):
        super().__init__(message)
        self.code, self.message, self.hint, self.retryable = code, message, hint, retryable


# ------------------------------------------------------------------------------------------------------ konfiguracja ----------

@dataclasses.dataclass
class FetchConfig:
    max_bytes: int = 2097152                 # DCC_TOOLS_WEB_FETCH_MAX_BYTES: pobieranie z jednego adresu (po dekompresji)
    timeout_s: float = 30.0                  # DCC_TOOLS_WEB_FETCH_TIMEOUT_S
    cache_ttl_s: int = 900                   # DCC_TOOLS_WEB_FETCH_CACHE_TTL_S (0 = bez pamięci podręcznej)
    allow_local: bool = False                # DCC_TOOLS_WEB_LOCAL_ALLOWED
    hosts_denied: tuple = ()                 # DCC_TOOLS_WEB_HOSTS_DENIED (nazwy, domeny z kropką z przodu, adresy i sieci CIDR)
    revalidate: bool = True                  # DCC_TOOLS_WEB_FETCH_REVALIDATE
    retries: int = 1                         # DCC_TOOLS_WEB_FETCH_RETRIES
    compression: bool = True                 # DCC_TOOLS_WEB_FETCH_COMPRESSION
    user_agent: str = DEFAULT_USER_AGENT     # DCC_TOOLS_WEB_FETCH_USER_AGENT
    max_redirects: int = 5
    cache_dir: str = ""                      # pusty = pamięć podręczna wyłączona
    cache_max_bytes: int = 64 * 1024 * 1024
    trusted: bool = False                    # adres z konfiguracji operatora (backend wyszukiwarki): bez kontroli adresów IP


@dataclasses.dataclass
class Response:
    status: int
    reason: str
    url: str                                  # adres końcowy (po przekierowaniach)
    headers: dict                             # nazwy małymi literami; powtórzone łączone przecinkiem
    raw_headers: list
    body: bytes
    truncated: bool = False                   # pobieranie przerwane limitem max_bytes
    redirects: list = dataclasses.field(default_factory=list)   # [(status, adres)] w kolejności
    cache: str = "miss"                       # miss | hit | revalidated | bypass
    elapsed_ms: int = 0
    version: str = "1.1"


# ------------------------------------------------------------------------------------------------------ adres URL ------------

@dataclasses.dataclass(frozen=True)
class Target:
    scheme: str
    host: str          # ASCII (IDNA), małe litery, bez nawiasów IPv6
    port: int
    path_query: str
    url: str           # postać znormalizowana bez fragmentu

    @property
    def host_header(self) -> str:
        return f"[{self.host}]" if ":" in self.host else self.host


_QUOTE_SAFE = "/%:@!$&'()*+,;=~-._[]"


def parse_url(url: str) -> Target:
    if not isinstance(url, str) or not url.strip():
        raise WebError("invalid_argument", "Pole url jest wymagane.", 'Podaj pełny adres, np. url="https://example.org/".')
    url = url.strip()
    if len(url) > 8192:
        raise WebError("invalid_argument", "Adres jest dłuższy niż 8192 znaki.")
    if re.search(r"[\x00-\x1f\x7f]", url):
        raise WebError("invalid_argument", "Adres zawiera znaki sterujące.")
    url = url.replace(" ", "%20")
    try:
        parts = urllib.parse.urlsplit(url)
        port = parts.port
    except ValueError:
        raise WebError("invalid_argument", "Adres jest niepoprawny.") from None
    if parts.scheme.lower() not in ("http", "https"):
        raise WebError("invalid_argument", "Dozwolone są wyłącznie adresy http i https.")
    if not parts.hostname:
        raise WebError("invalid_argument", "Adres nie zawiera nazwy hosta.")
    if parts.username is not None or parts.password is not None:
        raise WebError("invalid_argument", "Adres z danymi uwierzytelniającymi jest niedozwolony.")
    scheme = parts.scheme.lower()
    host = parts.hostname.rstrip(".").lower()
    if not host:
        raise WebError("invalid_argument", "Adres nie zawiera nazwy hosta.")
    try:
        host = host.encode("idna").decode("ascii")
    except UnicodeError:
        raise WebError("invalid_argument", "Nazwa hosta jest niepoprawna.") from None
    if port is None:
        port = 443 if scheme == "https" else 80
    path = urllib.parse.quote(parts.path or "/", safe=_QUOTE_SAFE)
    query = urllib.parse.quote(parts.query, safe=_QUOTE_SAFE + "?") if parts.query else ""
    path_query = path + ("?" + query if query else "")
    default = 443 if scheme == "https" else 80
    shown_host = f"[{host}]" if ":" in host else host
    normal = f"{scheme}://{shown_host}{'' if port == default else ':' + str(port)}{path_query}"
    return Target(scheme, host, port, path_query, normal)


# ------------------------------------------------------------------------------------------------------ SSRF ----------------

def _embedded_addresses(ip) -> list:
    """Adresy IPv4 ukryte w IPv6 (mapowany IPv4, 6to4, Teredo, NAT64, zgodny z IPv4)."""
    found = []
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.ipv4_mapped:
            found.append(ip.ipv4_mapped)
        if ip.sixtofour:
            found.append(ip.sixtofour)
        if ip.teredo:
            found.extend(ip.teredo)
        if ip in NAT64_NETWORK or int(ip) >> 32 == 0:
            found.append(ipaddress.IPv4Address(int(ip) & 0xFFFFFFFF))
    return found


def blocked_reason(ip) -> str:
    """Powód odrzucenia adresu IP albo pusty napis, gdy adres jest publiczny."""
    if isinstance(ip, str):
        ip = ipaddress.ip_address(ip)
    for candidate in [ip, *_embedded_addresses(ip)]:
        if any(candidate in net for net in METADATA_NETWORKS):
            return "adres metadanych chmury"
        if candidate.is_loopback:
            return "adres pętli zwrotnej"
        if candidate.is_link_local:
            return "adres link-local"
        if candidate.is_unspecified:
            return "adres nieokreślony"
        if candidate.is_multicast:
            return "adres multicast"
        if candidate.is_private:
            return "adres prywatny"
        if candidate.is_reserved:
            return "adres zarezerwowany"
        if not candidate.is_global:
            return "adres niepubliczny"
    return ""


def parse_denied(raw) -> tuple:
    """Lista odrzucanych hostów z napisu rozdzielonego przecinkami, dwukropkami (nie dla IPv6), białymi znakami albo z listy."""
    if isinstance(raw, str):
        raw = [item for item in re.split(r"[,\s]+", raw) if item]
    return tuple(str(item).strip().lower() for item in raw or () if str(item).strip())


def _denied_match(host: str, ips: list, denied: tuple) -> bool:
    for entry in denied:
        entry = entry.lstrip("*")
        try:
            network = ipaddress.ip_network(entry, strict=False)
        except ValueError:
            network = None
        if network is not None:
            if any(ipaddress.ip_address(ip) in network for ip in ips if ipaddress.ip_address(ip).version == network.version):
                return True
            continue
        bare = entry.strip(".")
        if bare and (host == bare or host.endswith("." + bare)):
            return True
    return False


def _getaddrinfo(host: str, port: int, timeout: float) -> list:
    """Rozwiązanie nazwy z limitem czasu (getaddrinfo nie ma własnego)."""
    box: dict = {}

    def run():
        try:
            box["v"] = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        except Exception as error:  # noqa: BLE001 — każdy błąd rozwiązywania to to samo dla wywołującego
            box["e"] = error

    worker = threading.Thread(target=run, daemon=True)
    worker.start()
    worker.join(timeout)
    if worker.is_alive():
        raise WebError("timeout", "Przekroczono czas rozwiązywania nazwy hosta.", retryable=True)
    if "e" in box:
        raise WebError("not_found", "Nie rozwiązano nazwy hosta.", retryable=False)
    ips: list = []
    for info in box["v"]:
        ip = info[4][0].split("%")[0]
        if ip not in ips:
            ips.append(ip)
    return ips


def resolve_host(host: str, port: int, cfg: FetchConfig, timeout: float | None = None) -> list:
    """Adresy IP hosta zatwierdzone przez politykę sieci (lista niepusta) albo WebError."""
    host = host.rstrip(".").lower()
    denied = cfg.hosts_denied
    if denied and _denied_match(host, [], tuple(d for d in denied if not _is_network(d))):
        raise WebError("ssrf_blocked", "Host jest na liście odrzuconych (DCC_TOOLS_WEB_HOSTS_DENIED).",
                       "Nie należy szukać obejścia.")
    unrestricted = cfg.allow_local or cfg.trusted
    if not unrestricted and (host in METADATA_HOSTS or host == "localhost" or host.endswith(".localhost")):
        raise WebError("ssrf_blocked", "Adres docelowy jest zablokowany przez politykę sieci.", "Nie należy szukać obejścia.")
    try:
        ipaddress.ip_address(host)
        ips = [host]
    except ValueError:
        ips = _getaddrinfo(host, port, timeout if timeout is not None else cfg.timeout_s)
    if not ips:
        raise WebError("not_found", "Nie rozwiązano nazwy hosta.")
    if denied and _denied_match(host, ips, tuple(d for d in denied if _is_network(d))):
        raise WebError("ssrf_blocked", "Adres hosta jest na liście odrzuconych (DCC_TOOLS_WEB_HOSTS_DENIED).",
                       "Nie należy szukać obejścia.")
    if not unrestricted:
        for ip in ips:
            reason = blocked_reason(ip)
            if reason:
                raise WebError("ssrf_blocked", f"Adres docelowy jest zablokowany przez politykę sieci ({reason}).",
                               "Nie należy szukać obejścia.")
    return ips


def _is_network(entry: str) -> bool:
    try:
        ipaddress.ip_network(entry.lstrip("*"), strict=False)
        return True
    except ValueError:
        return False


# ------------------------------------------------------------------------------------------------------ połączenia ----------

_SSL_CONTEXT: ssl.SSLContext | None = None
_SSL_LOCK = threading.Lock()


def ssl_context() -> ssl.SSLContext:
    global _SSL_CONTEXT
    with _SSL_LOCK:
        if _SSL_CONTEXT is None:
            _SSL_CONTEXT = ssl.create_default_context()
        return _SSL_CONTEXT


def _connect_any(ips: list, port: int, timeout: float) -> socket.socket:
    last: Exception | None = None
    for ip in ips:
        try:
            sock = socket.create_connection((ip, port), timeout=timeout)
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            return sock
        except TimeoutError as error:
            last = error
        except OSError as error:
            last = error
    if isinstance(last, TimeoutError):
        raise WebError("timeout", "Przekroczono czas nawiązywania połączenia.", retryable=True)
    raise WebError("not_found", f"Brak połączenia z hostem ({getattr(last, 'strerror', None) or 'błąd sieci'}).", retryable=True)


class PinnedHTTPConnection(http.client.HTTPConnection):
    """Połączenie z zatwierdzonym adresem IP; nazwa hosta zostaje tylko w nagłówku Host."""

    def __init__(self, host, port, ips, timeout):
        super().__init__(host, port, timeout=timeout)
        self._ips = list(ips)

    def connect(self):
        self.sock = _connect_any(self._ips, self.port, self.timeout)


class PinnedHTTPSConnection(http.client.HTTPSConnection):
    """Jak wyżej, z TLS: SNI i weryfikacja certyfikatu względem nazwy hosta, nie adresu IP."""

    def __init__(self, host, port, ips, timeout, context):
        super().__init__(host, port, timeout=timeout, context=context)
        self._ips = list(ips)

    def connect(self):
        sock = _connect_any(self._ips, self.port, self.timeout)
        try:
            self.sock = self._context.wrap_socket(sock, server_hostname=self.host)
        except ssl.SSLError as error:
            sock.close()
            raise WebError("not_found", f"Błąd TLS ({error.reason or 'nieudane uzgadnianie'}).") from None
        except OSError:
            sock.close()
            raise


# ------------------------------------------------------------------------------------------------------ pamięć podręczna ----

class DiskCache:
    """Pamięć podręczna na dysku (0600 w katalogu 0700): dla klucza plik metadanych JSON i plik treści."""

    def __init__(self, directory: str, max_bytes: int = 64 * 1024 * 1024):
        self.directory, self.max_bytes = directory, max_bytes
        self.usable = bool(directory)
        if self.usable:
            try:
                os.makedirs(directory, mode=0o700, exist_ok=True)
                info = os.lstat(directory)
                self.usable = os.path.isdir(directory) and not os.path.islink(directory) and info.st_uid == os.geteuid()
            except OSError:
                self.usable = False

    def _paths(self, key: str) -> tuple:
        base = os.path.join(self.directory, key)
        return base + ".json", base + ".bin"

    def get(self, key: str):
        if not self.usable:
            return None
        meta_path, body_path = self._paths(key)
        try:
            with open(meta_path, encoding="utf-8") as stream:
                meta = json.load(stream)
            with open(body_path, "rb") as stream:
                body = stream.read()
        except (OSError, ValueError):
            return None
        if not isinstance(meta, dict) or meta.get("size") != len(body):
            return None
        return meta, body

    def put(self, key: str, meta: dict, body: bytes) -> None:
        if not self.usable:
            return
        meta = dict(meta, size=len(body))
        meta_path, body_path = self._paths(key)
        try:
            for path, data in ((body_path, body), (meta_path, json.dumps(meta).encode("utf-8"))):
                temp = f"{path}.{secrets.token_hex(3)}.tmp"
                fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                with os.fdopen(fd, "wb") as stream:
                    stream.write(data)
                os.replace(temp, path)
            self.prune()
        except OSError:
            return

    def touch(self, key: str, meta: dict) -> None:
        if not self.usable:
            return
        meta_path = self._paths(key)[0]
        try:
            temp = f"{meta_path}.{secrets.token_hex(3)}.tmp"
            fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as stream:
                stream.write(json.dumps(meta).encode("utf-8"))
            os.replace(temp, meta_path)
        except OSError:
            return

    def prune(self) -> None:
        try:
            entries = []
            total = 0
            for name in os.listdir(self.directory):
                path = os.path.join(self.directory, name)
                info = os.lstat(path)
                total += info.st_size
                entries.append((info.st_mtime, info.st_size, path))
            if total <= self.max_bytes:
                return
            for _, size, path in sorted(entries):
                os.unlink(path)
                total -= size
                if total <= self.max_bytes * 0.8:
                    break
        except OSError:
            return


def cache_key(method: str, url: str, allow_local: bool) -> str:
    return hashlib.sha256(f"{method}\0{url}\0{int(allow_local)}\0{DEFAULT_ACCEPT}".encode()).hexdigest()[:40]


def _cache_control(headers: dict) -> dict:
    result = {}
    for part in headers.get("cache-control", "").lower().split(","):
        name, _, value = part.strip().partition("=")
        if name:
            result[name] = value.strip('" ')
    return result


# ------------------------------------------------------------------------------------------------------ żądania -------------

def sanitize_headers(headers) -> dict:
    """Nagłówki żądania z listy dozwolonej (nazwa małymi literami); inne powodują błąd, nie ciche pominięcie."""
    clean: dict = {}
    if headers in (None, {}):
        return clean
    if not isinstance(headers, dict):
        raise WebError("invalid_argument", "Pole headers musi być obiektem nazwa: wartość.")
    for name, value in headers.items():
        lowered = str(name).strip().lower()
        if lowered not in ALLOWED_HEADERS:
            raise WebError("invalid_argument", f"Nagłówek {name} nie jest dozwolony. Dozwolone: {', '.join(ALLOWED_HEADERS)}.")
        text = str(value)
        if re.search(r"[\x00-\x1f\x7f]", text) or len(text) > 1024:
            raise WebError("invalid_argument", f"Wartość nagłówka {name} jest niepoprawna.")
        clean[lowered] = text
    return clean


def _decoder(encoding: str):
    encoding = (encoding or "").strip().lower()
    if encoding in ("gzip", "x-gzip"):
        return zlib.decompressobj(zlib.MAX_WBITS | 16)
    if encoding == "deflate":
        return zlib.decompressobj(zlib.MAX_WBITS)
    if encoding in ("", "identity"):
        return None
    raise WebError("binary", f"Nieobsługiwane kodowanie treści ({encoding}).")


def _read_body(resp: http.client.HTTPResponse, encoding: str, limit: int, deadline: float) -> tuple:
    """(treść po dekompresji, czy ucięto limitem). Limit dotyczy bajtów po dekompresji (ochrona przed bombą kompresji)."""
    decoder = _decoder(encoding)
    out = bytearray()
    truncated = False
    while True:
        if time.monotonic() > deadline:
            raise WebError("timeout", "Przekroczono czas pobierania.", retryable=True)
        try:
            chunk = resp.read(65536)
        except TimeoutError:
            raise WebError("timeout", "Przekroczono czas pobierania.", retryable=True) from None
        except (http.client.HTTPException, OSError) as error:
            if isinstance(error, http.client.IncompleteRead) and error.partial:
                chunk = error.partial
                if decoder is None:
                    out += chunk[: limit + 1 - len(out)]
                break
            raise WebError("not_found", "Połączenie przerwane w trakcie pobierania.", retryable=True) from None
        if not chunk:
            break
        if decoder is None:
            out += chunk[: limit + 1 - len(out)]
        else:
            data = chunk
            try:
                while data and len(out) <= limit:
                    out += decoder.decompress(data, limit - len(out) + 1)
                    data = decoder.unconsumed_tail
            except zlib.error:
                if out:
                    break
                raise WebError("binary", "Treść ma niepoprawną kompresję.") from None
        if len(out) > limit:
            break
    if decoder is not None and len(out) <= limit:
        with contextlib.suppress(zlib.error):
            out += decoder.flush()[: limit + 1 - len(out)]
    if len(out) > limit:
        truncated = True
        del out[limit:]
    return bytes(out), truncated


def _single_request(target: Target, ips: list, method: str, headers: dict, cfg: FetchConfig, timeout: float, deadline: float,
                    max_bytes: int, read_redirect_body: bool) -> Response:
    if target.scheme == "https":
        conn = PinnedHTTPSConnection(target.host, target.port, ips, timeout, ssl_context())
    else:
        conn = PinnedHTTPConnection(target.host, target.port, ips, timeout)
    started = time.monotonic()
    try:
        try:
            conn.request(method, target.path_query, headers=headers)
            resp = conn.getresponse()
        except WebError:
            raise
        except TimeoutError:
            raise WebError("timeout", "Przekroczono czas oczekiwania na odpowiedź.", retryable=True) from None
        except ssl.SSLError as error:
            raise WebError("not_found", f"Błąd TLS ({error.reason or 'połączenie przerwane'}).") from None
        except (http.client.HTTPException, OSError) as error:
            raise WebError("not_found", f"Błąd połączenia ({error.__class__.__name__}).", retryable=True) from None
        raw = resp.getheaders()
        merged: dict = {}
        for name, value in raw:
            lowered = name.lower()
            merged[lowered] = value if lowered not in merged else (merged[lowered] + (", " if lowered != "set-cookie" else "\n") + value)
        body, truncated = b"", False
        redirecting = resp.status in REDIRECT_STATUSES and "location" in merged
        has_body = method != "HEAD" and resp.status not in (204, 304) and not (redirecting and not read_redirect_body)
        if has_body:
            body, truncated = _read_body(resp, merged.get("content-encoding", ""), max_bytes, deadline)
        return Response(resp.status, resp.reason or "", target.url, merged, raw, body, truncated, [], "miss",
                        int((time.monotonic() - started) * 1000), {10: "1.0", 11: "1.1"}.get(resp.version, "1.1"))
    finally:
        conn.close()


def _request_chain(url: str, method: str, headers: dict, cfg: FetchConfig, follow: bool, timeout: float, max_bytes: int,
                   conditional: dict, first_ips: list | None = None) -> Response:
    """Żądanie z ręcznym przekierowywaniem; adres i host są sprawdzane od nowa po każdym przekierowaniu."""
    deadline = time.monotonic() + timeout
    current = parse_url(url)
    redirects: list = []
    base_headers = dict(headers)
    for hop in range(cfg.max_redirects + 1):
        ips = first_ips if (hop == 0 and first_ips) else resolve_host(current.host, current.port, cfg, timeout)
        request_headers = {
            "User-Agent": cfg.user_agent, "Accept": DEFAULT_ACCEPT, "Connection": "close",
            "Accept-Encoding": "gzip, deflate" if cfg.compression else "identity"}
        for name, value in base_headers.items():
            request_headers["-".join(part.capitalize() for part in name.split("-"))] = value
        if hop == 0:
            request_headers.update(conditional)
        resp = _single_request(current, ips, method, request_headers, cfg, timeout, deadline, max_bytes, not follow)
        if resp.status in REDIRECT_STATUSES and resp.headers.get("location"):
            if not follow:
                resp.redirects = redirects
                return resp
            if hop >= cfg.max_redirects:
                raise WebError("limit", f"Przekroczono limit przekierowań ({cfg.max_redirects}).")
            nxt = parse_url(urllib.parse.urljoin(current.url, resp.headers["location"].strip()))
            redirects.append((resp.status, nxt.url))
            if (nxt.host, nxt.scheme) != (current.host, current.scheme):
                base_headers = {k: v for k, v in base_headers.items() if k not in ("referer", "range")}
            current = nxt
            continue
        resp.redirects = redirects
        resp.url = current.url
        return resp
    raise WebError("limit", f"Przekroczono limit przekierowań ({cfg.max_redirects}).")


def fetch(url: str, *, method: str = "GET", headers=None, cfg: FetchConfig | None = None, cache_mode: str = "use",
          follow_redirects: bool = True, timeout: float | None = None, max_bytes: int | None = None,
          retries: int | None = None) -> Response:
    """Pobiera adres z ochroną SSRF, pamięcią podręczną (TTL, warunkowy GET) i powtórzeniami."""
    cfg = cfg or FetchConfig()
    if method not in ("GET", "HEAD"):
        raise WebError("invalid_argument", "Metoda musi być GET albo HEAD.")
    if cache_mode not in ("use", "revalidate", "bypass", "only"):
        raise WebError("invalid_argument", "Pole cache przyjmuje wartości: use, revalidate, bypass, only.")
    custom = sanitize_headers(headers)
    timeout = float(timeout if timeout is not None else cfg.timeout_s)
    limit = int(max_bytes if max_bytes is not None else cfg.max_bytes)
    limit = max(1, min(limit, cfg.max_bytes))
    target = parse_url(url)
    first_ips = resolve_host(target.host, target.port, cfg, timeout)   # polityka sieci także dla trafień z pamięci podręcznej
    store = DiskCache(cfg.cache_dir, cfg.cache_max_bytes) if cfg.cache_dir and cfg.cache_ttl_s > 0 else None
    use_cache = bool(store and store.usable and method == "GET" and not custom and cache_mode != "bypass")
    key = cache_key(method, target.url, cfg.allow_local or cfg.trusted)
    entry = store.get(key) if use_cache else None
    conditional: dict = {}
    now = time.time()
    if entry:
        meta, body = entry
        usable_size = not meta.get("truncated") or int(meta.get("limit", 0)) >= limit
        if usable_size:
            age = now - float(meta.get("fetched_at", 0))
            if cache_mode == "only" or (cache_mode == "use" and age <= float(meta.get("ttl", cfg.cache_ttl_s))):
                return _from_cache(meta, body, "hit")
            if cfg.revalidate:
                if meta.get("etag"):
                    conditional["If-None-Match"] = meta["etag"]
                if meta.get("last_modified"):
                    conditional["If-Modified-Since"] = meta["last_modified"]
        else:
            entry = None
    if cache_mode == "only" and not entry:
        raise WebError("not_found", "Brak adresu w pamięci podręcznej.", 'Użyj cache="use" albo cache="bypass".')
    attempts = 1 + max(0, int(cfg.retries if retries is None else retries))
    resp: Response | None = None
    for attempt in range(attempts):
        try:
            resp = _request_chain(url, method, custom, cfg, follow_redirects, timeout, limit, conditional,
                                  first_ips if attempt == 0 else None)
        except WebError as error:
            if error.retryable and attempt + 1 < attempts:
                time.sleep(min(2.0, 0.5 * (2 ** attempt)))
                continue
            raise
        if resp.status in RETRY_STATUSES and attempt + 1 < attempts:
            wait = resp.headers.get("retry-after", "")
            time.sleep(min(5.0, float(wait)) if wait.isdigit() else min(2.0, 0.5 * (2 ** attempt)))
            continue
        break
    assert resp is not None
    if resp.status == 304 and entry:
        meta, body = entry
        meta = dict(meta, fetched_at=now)
        store.touch(key, meta)
        return _from_cache(meta, body, "revalidated", resp.redirects)
    resp.cache = "bypass" if not use_cache else "miss"
    if use_cache and resp.status == 200 and method == "GET":
        control = _cache_control(resp.headers)
        if "no-store" not in control:
            ttl = cfg.cache_ttl_s
            if "no-cache" in control:
                ttl = 0
            elif control.get("max-age", "").isdigit():
                ttl = min(ttl, int(control["max-age"]))
            store.put(key, {"fetched_at": now, "ttl": ttl, "status": resp.status, "reason": resp.reason, "url": resp.url,
                            "headers": {k: v for k, v in resp.headers.items() if k != "set-cookie"},
                            "raw_headers": [list(h) for h in resp.raw_headers if h[0].lower() != "set-cookie"],
                            "etag": resp.headers.get("etag", ""), "last_modified": resp.headers.get("last-modified", ""),
                            "truncated": resp.truncated, "limit": limit, "version": resp.version}, resp.body)
    return resp


def _from_cache(meta: dict, body: bytes, state: str, redirects: list | None = None) -> Response:
    return Response(int(meta.get("status", 200)), meta.get("reason", ""), meta.get("url", ""), dict(meta.get("headers", {})),
                    [tuple(h) for h in meta.get("raw_headers", [])], body, bool(meta.get("truncated")), redirects or [], state, 0,
                    meta.get("version", "1.1"))


# ------------------------------------------------------------------------------------------------------ dekodowanie ---------

_META_CHARSET = re.compile(rb"""<meta[^>]+charset\s*=\s*["']?\s*([A-Za-z0-9_.:-]+)|<\?xml[^>]+encoding\s*=\s*["']([A-Za-z0-9_.:-]+)""", re.I)


def decode_body(body: bytes, content_type: str = "", forced: str = "") -> tuple:
    """(tekst, nazwa kodowania). Kolejność: pole charset, BOM, nagłówek Content-Type, znacznik w treści, UTF-8, cp1250."""
    candidates: list = []
    if forced:
        candidates.append(forced)
    if body.startswith(b"\xef\xbb\xbf"):
        candidates.append("utf-8-sig")
    elif body.startswith((b"\xff\xfe", b"\xfe\xff")):
        candidates.append("utf-16")
    match = re.search(r"charset\s*=\s*[\"']?([A-Za-z0-9_.:-]+)", content_type or "", re.I)
    if match:
        candidates.append(match.group(1))
    found = _META_CHARSET.search(body[:4096])
    if found:
        candidates.append((found.group(1) or found.group(2)).decode("ascii", "ignore"))
    for name in candidates:
        try:
            return body.decode(name), name.lower()
        except (LookupError, UnicodeDecodeError):
            continue
    try:
        return body.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        pass
    try:
        return body.decode("cp1250"), "cp1250"
    except UnicodeDecodeError:
        return body.decode("utf-8", "replace"), "utf-8"


def classify(content_type: str, body: bytes) -> str:
    """html | json | xml | text | binary."""
    ctype = (content_type or "").split(";")[0].strip().lower()
    if ctype in ("text/html", "application/xhtml+xml"):
        return "html"
    if ctype == "application/json" or ctype.endswith("+json") or ctype in ("text/json", "application/ld+json"):
        return "json"
    if ctype in ("application/xml", "text/xml") or ctype.endswith("+xml") and ctype != "image/svg+xml":
        return "xml"
    if ctype.startswith("text/") or ctype in ("application/javascript", "application/x-javascript", "application/yaml",
                                              "application/x-yaml", "application/toml", "application/x-ndjson"):
        return "text"
    if not ctype:
        head = body[:2048]
        if b"\x00" in head:
            return "binary"
        lowered = head.lstrip().lower()
        if lowered.startswith((b"<!doctype html", b"<html")):
            return "html"
        return "text"
    return "binary"


# ------------------------------------------------------------------------------------------------------ HTML -> drzewo ------

VOID_TAGS = frozenset("area base br col embed hr img input link meta param source track wbr".split())
SKIP_TAGS = frozenset("script style noscript template svg iframe object canvas select datalist math audio video".split())
HEADINGS = frozenset(("h1", "h2", "h3", "h4", "h5", "h6"))
BLOCK_TAGS = frozenset("""address article aside body details dd div dl dt fieldset figcaption figure footer form header main nav
 p section summary center caption thead tbody tfoot tr legend hgroup menu dir""".split())
CLOSES_P = frozenset("""address article aside blockquote details div dl fieldset figcaption figure footer form h1 h2 h3 h4 h5 h6
 header hr main nav ol p pre section table ul""".split())
INLINE_TAGS = frozenset("a span b i em strong code small sub sup abbr time mark u s del ins label".split())
BOILER_TAGS = frozenset(("nav", "aside", "footer", "dialog", "menu"))
BOILER_ROLES = frozenset(("navigation", "banner", "contentinfo", "complementary", "search", "dialog", "alertdialog"))
BOILER_TOKENS = frozenset("""nav navbar navigation menu sidebar footer cookie cookies consent gdpr banner breadcrumb breadcrumbs
 share sharing social related comments comment advert ads ad promo popup modal newsletter subscribe skip toolbar masthead
 pagination""".split())
_HIDDEN_STYLE = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden", re.I)
_WS = re.compile(r"\s+")


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag: str, attrs: dict, parent: "Node | None"):
        self.tag, self.attrs, self.children, self.parent = tag, attrs, [], parent


class Document:
    def __init__(self):
        self.root = Node("#root", {}, None)
        self.body: Node | None = None
        self.title = ""
        self.meta: dict = {}
        self.base = ""
        self.lang = ""
        self.alternates: list = []
        self.canonical = ""
        self.dropped = False


class _Builder(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.doc = Document()
        self.stack = [self.doc.root]
        self.skip = ""
        self.skip_count = 0
        self.in_title = False
        self.title_parts: list = []
        self.nodes = 0

    # -- rozpoznanie znaczników
    def handle_starttag(self, tag, attrs):
        if self.skip:
            if tag == self.skip and tag not in VOID_TAGS:
                self.skip_count += 1
            return
        attributes = {k.lower(): (v or "") for k, v in attrs}
        doc = self.doc
        if tag == "html":
            doc.lang = attributes.get("lang", doc.lang)
            return
        if tag == "head":
            return
        if tag == "title":
            self.in_title = True
            return
        if tag == "base":
            doc.base = attributes.get("href", doc.base)
            return
        if tag == "meta":
            name = (attributes.get("name") or attributes.get("property") or attributes.get("itemprop") or "").lower()
            content = attributes.get("content", "").strip()
            if name and content and name not in doc.meta:
                doc.meta[name] = content
            if attributes.get("charset"):
                doc.meta.setdefault("charset", attributes["charset"])
            return
        if tag == "link":
            rel = attributes.get("rel", "").lower()
            if "canonical" in rel and not doc.canonical:
                doc.canonical = attributes.get("href", "")
            elif "alternate" in rel and attributes.get("href") and len(doc.alternates) < 10:
                doc.alternates.append((attributes.get("type", ""), attributes.get("title", ""), attributes["href"]))
            return
        if tag in SKIP_TAGS:
            self.skip, self.skip_count = tag, 1
            return
        if self.nodes >= MAX_NODES:
            doc.dropped = True
            return
        self._implied_close(tag)
        node = Node(tag, attributes, self.stack[-1])
        self.stack[-1].children.append(node)
        self.nodes += 1
        if tag == "body" and doc.body is None:
            doc.body = node
        if tag not in VOID_TAGS and len(self.stack) < MAX_DEPTH:
            self.stack.append(node)

    def handle_endtag(self, tag):
        if self.skip:
            if tag == self.skip:
                self.skip_count -= 1
                if self.skip_count <= 0:
                    self.skip = ""
            return
        if tag == "title":
            self.in_title = False
            self.doc.title = _WS.sub(" ", "".join(self.title_parts)).strip()
            return
        if tag in VOID_TAGS or tag in ("html", "head"):
            return
        for index in range(len(self.stack) - 1, max(0, len(self.stack) - 31), -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        if self.skip or not data:
            return
        if self.in_title:
            self.title_parts.append(data)
            return
        self.stack[-1].children.append(data)

    def _implied_close(self, tag):
        stack = self.stack
        if tag in CLOSES_P and stack[-1].tag == "p":
            stack.pop()
        if tag in ("li", "dt", "dd", "td", "th", "tr", "thead", "tbody", "tfoot", "option"):
            same = {"li": ("li",), "dt": ("dt", "dd"), "dd": ("dt", "dd"), "td": ("td", "th"), "th": ("td", "th"),
                    "tr": ("tr",), "thead": ("thead", "tbody", "tfoot"), "tbody": ("thead", "tbody", "tfoot"),
                    "tfoot": ("thead", "tbody", "tfoot"), "option": ("option",)}[tag]
            stop = {"li": ("ul", "ol"), "dt": ("dl",), "dd": ("dl",), "td": ("tr", "table"), "th": ("tr", "table"),
                    "tr": ("table",), "thead": ("table",), "tbody": ("table",), "tfoot": ("table",), "option": ("select",)}[tag]
            for index in range(len(stack) - 1, 0, -1):
                if stack[index].tag in same:
                    del stack[index:]
                    break
                if stack[index].tag in stop:
                    break


def parse_html(text: str) -> Document:
    builder = _Builder()
    builder.feed(text)
    builder.close()
    return builder.doc


# ------------------------------------------------------------------------------------------------------ wybór treści głównej

def _text_of(node: Node, memo: dict) -> tuple:
    """(długość tekstu, długość tekstu w odnośnikach) poddrzewa; wyniki w `memo` po identyfikatorze."""
    cached = memo.get(id(node))
    if cached is not None:
        return cached
    total = links = 0
    for child in node.children:
        if isinstance(child, str):
            size = len(child.strip())
            total += size
            if node.tag == "a":
                links += size
        else:
            child_total, child_links = _text_of(child, memo)
            total += child_total
            links += child_total if node.tag == "a" else child_links
    memo[id(node)] = (total, links)
    return total, links


def _tokens(value: str) -> set:
    return {t for t in re.split(r"[^a-z0-9]+", value.lower()) if t}


def _is_hidden(node: Node) -> bool:
    attrs = node.attrs
    return ("hidden" in attrs or attrs.get("aria-hidden", "").lower() == "true" or bool(_HIDDEN_STYLE.search(attrs.get("style", "")))
            or attrs.get("type", "").lower() == "hidden")


def prune(root: Node, boilerplate: bool) -> None:
    """Usuwa z poddrzewa elementy ukryte oraz (przy `boilerplate`) nawigację, stopki, formularze i bloki reklamowe."""
    memo: dict = {}
    total = max(1, _text_of(root, memo)[0])

    def clean(node: Node, depth: int = 0) -> None:
        kept = []
        for child in node.children:
            if isinstance(child, str):
                kept.append(child)
                continue
            drop = _is_hidden(child)
            if not drop and boilerplate and child.tag not in ("html", "body", "main", "article"):
                if (child.tag in BOILER_TAGS or child.attrs.get("role", "").lower() in BOILER_ROLES
                        or (child.tag == "form" and _has_inputs(child))):
                    drop = True
                elif _tokens(child.attrs.get("class", "") + " " + child.attrs.get("id", "")) & BOILER_TOKENS:
                    drop = _text_of(child, memo)[0] <= total * 0.5
            if not drop:
                clean(child, depth + 1)
                kept.append(child)
        node.children = kept

    clean(root)


def _has_inputs(node: Node) -> bool:
    for child in node.children:
        if isinstance(child, Node) and (child.tag in ("input", "textarea", "select", "button") or _has_inputs(child)):
            return True
    return False


def _find_all(node: Node, predicate, out: list | None = None) -> list:
    out = [] if out is None else out
    for child in node.children:
        if isinstance(child, Node):
            if predicate(child):
                out.append(child)
            _find_all(child, predicate, out)
    return out


def _dominant(start: Node) -> Node:
    memo: dict = {}

    def score(node: Node) -> int:
        total, links = _text_of(node, memo)
        return max(0, total - 2 * links)

    current = start
    while True:
        best, best_score = None, -1
        for child in current.children:
            if isinstance(child, Node) and child.tag not in INLINE_TAGS:
                value = score(child)
                if value > best_score:
                    best, best_score = child, value
        if best is None or current.tag in ("p", "li", "pre", "table", "ul", "ol", "blockquote") or HEADINGS & {current.tag}:
            break
        if score(current) > 0 and best_score >= 0.7 * score(current):
            current = best
        else:
            break
    return current if _text_of(current, memo)[0] >= 200 else start


def select_main(doc: Document, main_only: bool) -> Node:
    """Węzeł treści głównej: `main`/`[role=main]`, pojedynczy `article` albo dominujący blok o największej gęstości tekstu."""
    body = doc.body or doc.root
    prune(body, boilerplate=main_only)
    if not main_only:
        return body
    memo: dict = {}
    mains = _find_all(body, lambda n: n.tag == "main" or n.attrs.get("role", "").lower() == "main")
    if mains:
        chosen = max(mains, key=lambda n: _text_of(n, memo)[0])
        if _text_of(chosen, memo)[0] >= 80:
            return chosen
    articles = _find_all(body, lambda n: n.tag == "article")
    top = [a for a in articles if not any(p is not a and p.tag == "article" for p in _ancestors(a))]
    if len(top) == 1 and _text_of(top[0], memo)[0] >= 200:
        return top[0]
    return _dominant(body)


def _ancestors(node: Node):
    parent = node.parent
    while parent is not None:
        yield parent
        parent = parent.parent


# ------------------------------------------------------------------------------------------------------ render ---------------

@dataclasses.dataclass
class Block:
    level: int      # 1-6 nagłówek, 0 pozostałe
    text: str

    def render(self, markdown: bool) -> str:
        return "#" * self.level + " " + self.text if self.level and markdown else self.text


class Renderer:
    """Drzewo HTML -> lista bloków (nagłówki, akapity, listy, tabele, kod) z linkami i obrazami wg trybów."""

    def __init__(self, base: str, markdown: bool, links: str = "inline", images: str = "alt", shared: "Renderer | None" = None):
        self.base, self.markdown, self.links_mode, self.images_mode = base, markdown, links, images
        self.blocks: list = []
        self.buf: list = []
        self.links = shared.links if shared else []
        self.notes = shared.notes if shared else []
        self.no_links = 0

    def sub(self) -> "Renderer":
        child = Renderer(self.base, self.markdown, self.links_mode, self.images_mode, shared=self)
        child.no_links = self.no_links
        return child

    # -- bufor tekstu
    def text(self, value: str) -> None:
        self.buf.append(_WS.sub(" ", value))

    def flush(self, level: int = 0) -> None:
        raw = "".join(self.buf)
        self.buf = []
        lines = [re.sub(r" {2,}", " ", line).strip() for line in raw.split("\n")]
        while lines and not lines[0]:
            lines.pop(0)
        while lines and not lines[-1]:
            lines.pop()
        text = "\n".join(lines)
        if level:
            text = re.sub(r"\s*[¶#]+\s*$", "", " ".join(lines)).strip()
        if text:
            self.blocks.append(Block(level, text))

    def walk(self, node: Node) -> None:
        for child in node.children:
            if isinstance(child, str):
                self.text(child)
            else:
                self.element(child)

    # -- elementy
    def element(self, el: Node) -> None:
        tag = el.tag
        if tag in HEADINGS:
            self.flush()
            self.no_links += 1
            self.walk(el)
            self.no_links -= 1
            self.flush(int(tag[1]))
        elif tag == "br":
            self.buf.append("\n")
        elif tag == "hr":
            self.flush()
        elif tag == "pre":
            self.flush()
            self.pre(el)
        elif tag in ("ul", "ol"):
            self.flush()
            self.listing(el)
        elif tag == "table":
            self.flush()
            self.table(el)
        elif tag == "blockquote":
            self.flush()
            inner = self.sub()
            inner.walk(el)
            inner.flush()
            quoted = "\n\n".join(b.render(self.markdown) for b in inner.blocks)
            if quoted:
                prefix = "> " if self.markdown else "  "
                self.blocks.append(Block(0, "\n".join(prefix + line if line else prefix.rstrip() for line in quoted.split("\n"))))
        elif tag in BLOCK_TAGS:
            self.flush()
            self.walk(el)
            self.flush()
        elif tag == "a":
            self.anchor(el)
        elif tag == "img":
            self.image(el)
        elif tag in ("strong", "b") and self.markdown:
            self.wrap(el, "**")
        elif tag in ("em", "i") and self.markdown:
            self.wrap(el, "*")
        elif tag == "code" and self.markdown:
            self.wrap(el, "`")
        elif tag in ("input", "button", "textarea", "option", "optgroup", "head", "script", "style"):
            return
        else:
            self.walk(el)

    def wrap(self, el: Node, mark: str) -> None:
        index = len(self.buf)
        self.walk(el)
        inner = "".join(self.buf[index:])
        del self.buf[index:]
        core = inner.strip()
        if not core or "\n" in core:
            self.buf.append(inner)
            return
        self.buf.append((" " if inner[:1] == " " else "") + mark + core + mark + (" " if inner[-1:] == " " else ""))

    def resolve(self, href: str) -> str:
        href = href.strip()
        if not href or href.startswith("#") or re.match(r"(?i)(javascript|data|vbscript|blob):", href):
            return ""
        try:
            joined = urllib.parse.urljoin(self.base, href) if self.base else href
        except ValueError:
            return ""
        return joined if re.match(r"(?i)(https?|mailto|tel):", joined) else ""

    def anchor(self, el: Node) -> None:
        index = len(self.buf)
        self.walk(el)
        inner = "".join(self.buf[index:])
        del self.buf[index:]
        label = _WS.sub(" ", inner).strip()
        url = self.resolve(el.attrs.get("href", ""))
        if not label and url:
            label = (el.attrs.get("title") or el.attrs.get("aria-label") or "").strip()
        if not url or not label:
            self.buf.append(inner)
            return
        self.links.append((label, url))
        if self.links_mode == "none" or self.no_links:
            self.buf.append(inner)
        elif self.links_mode == "list":
            if url not in self.notes:
                self.notes.append(url)
            self.buf.append(f"{label}[{self.notes.index(url) + 1}]")
        else:
            self.buf.append(f"[{label}]({url})" if self.markdown else f"{label} ({url})")

    def image(self, el: Node) -> None:
        alt = _WS.sub(" ", el.attrs.get("alt", "")).strip()
        if self.images_mode == "alt" and alt:
            self.buf.append(f"[obraz: {alt}]")

    def pre(self, el: Node) -> None:
        parts: list = []

        def collect(node: Node) -> None:
            for child in node.children:
                if isinstance(child, str):
                    parts.append(child)
                elif child.tag == "br":
                    parts.append("\n")
                else:
                    collect(child)

        collect(el)
        code = "".join(parts).strip("\n").rstrip()
        if not code.strip():
            return
        if not self.markdown:
            self.blocks.append(Block(0, code))
            return
        language = ""
        for node in [el] + [c for c in el.children if isinstance(c, Node)]:
            match = re.search(r"(?:language|lang)-([A-Za-z0-9_+-]+)", node.attrs.get("class", ""))
            if match:
                language = match.group(1)
                break
        fence = "````" if "```" in code else "```"
        self.blocks.append(Block(0, f"{fence}{language}\n{code}\n{fence}"))

    def listing(self, el: Node) -> None:
        ordered = el.tag == "ol"
        try:
            number = int(el.attrs.get("start", "1"))
        except ValueError:
            number = 1
        items: list = []
        for child in el.children:
            if not isinstance(child, Node):
                continue
            if child.tag in ("ul", "ol"):
                inner = self.sub()
                inner.listing(child)
                items.append("\n".join("  " + line for line in "\n".join(b.text for b in inner.blocks).split("\n")))
                continue
            if child.tag != "li":
                continue
            inner = self.sub()
            inner.walk(child)
            inner.flush()
            parts = [b.render(self.markdown) for b in inner.blocks]
            marker = f"{number}. " if ordered else "- "
            number += 1
            lines = "\n".join(parts).split("\n") if parts else [""]
            pad = " " * len(marker)
            items.append(marker + lines[0] + "".join("\n" + (pad + line if line else "") for line in lines[1:]))
        if items:
            self.blocks.append(Block(0, "\n".join(items)))

    def table(self, el: Node) -> None:
        rows = []
        nested = False

        def collect(node: Node) -> None:
            nonlocal nested
            for child in node.children:
                if not isinstance(child, Node):
                    continue
                if child.tag == "table":
                    nested = True
                elif child.tag == "tr":
                    rows.append(child)
                else:
                    collect(child)

        collect(el)
        caption = next((c for c in el.children if isinstance(c, Node) and c.tag == "caption"), None)
        if caption is not None:
            self.walk(caption)
            self.flush()
        cells = [[c for c in row.children if isinstance(c, Node) and c.tag in ("td", "th")] for row in rows]
        width = max((len(r) for r in cells), default=0)
        if nested or width <= 1:
            for row in cells:
                for cell in row:
                    self.walk(cell)
                    self.flush()
            return
        grid = []
        for row in cells:
            texts = []
            for cell in row:
                inner = self.sub()
                inner.walk(cell)
                inner.flush()
                texts.append(" ".join(b.text.replace("\n", " ") for b in inner.blocks).replace("|", "\\|"))
            grid.append(texts + [""] * (width - len(texts)))
        if not grid:
            return
        if self.markdown:
            lines = ["| " + " | ".join(grid[0]) + " |", "| " + " | ".join(["---"] * width) + " |"]
            lines += ["| " + " | ".join(row) + " |" for row in grid[1:]]
        else:
            lines = [" | ".join(row) for row in grid]
        self.blocks.append(Block(0, "\n".join(lines)))

    def finish(self) -> list:
        self.flush()
        return self.blocks


def html_blocks(doc: Document, base: str, main_only: bool, markdown: bool, links: str = "inline", images: str = "alt") -> tuple:
    """(bloki, odnośniki) z dokumentu; przy `main_only` tylko treść główna (z nagłówkiem h1, jeśli leży poza nią)."""
    root = select_main(doc, main_only)
    renderer = Renderer(doc.base and urllib.parse.urljoin(base, doc.base) or base, markdown, links, images)
    renderer.walk(root)
    blocks = renderer.finish()
    if main_only and root is not (doc.body or doc.root):
        inside = _find_all(root, lambda n: n.tag == "h1")
        if not inside and root.tag != "h1":
            outside = _find_all(doc.body or doc.root, lambda n: n.tag == "h1")
            if outside:
                head = Renderer(base, markdown, "none", images)
                head.walk(outside[0])
                title = head.finish()
                if title:
                    blocks = [Block(1, " ".join(b.text for b in title))] + blocks
    if renderer.notes and links == "list":
        blocks.append(Block(0, "\n".join(f"[{i}] {url}" for i, url in enumerate(renderer.notes, 1))))
    return blocks, renderer.links


def join_blocks(blocks: list, markdown: bool) -> str:
    return "\n\n".join(block.render(markdown) for block in blocks)


# ------------------------------------------------------------------------------------------------------ wybór fragmentów ----

def _normalize(value: str) -> str:
    return _WS.sub(" ", value).strip().casefold()


def pick_section(blocks: list, wanted: str) -> list:
    """Sekcja zaczynająca się nagłówkiem o podanym tekście (dokładny, potem zawierający) do następnego nagłówka tego samego lub wyższego poziomu."""
    key = _normalize(wanted)
    headings = [(i, b) for i, b in enumerate(blocks) if b.level]
    chosen = next((h for h in headings if _normalize(h[1].text) == key), None) or next(
        (h for h in headings if key in _normalize(h[1].text)), None)
    if chosen is None:
        names = ", ".join(f'"{b.text[:40]}"' for _, b in headings[:8])
        raise WebError("no_match", "Nie znaleziono sekcji o podanym nagłówku.",
                       f"Dostępne nagłówki: {names}." if names else "Strona nie ma nagłówków.")
    start, heading = chosen
    end = len(blocks)
    for index in range(start + 1, len(blocks)):
        if blocks[index].level and blocks[index].level <= heading.level:
            end = index
            break
    return blocks[start:end]


_NESTED_QUANTIFIER = re.compile(r"\((?:[^()\\]|\\.)*[+*](?:[^()\\]|\\.)*\)\s*[+*{]")


def compile_pattern(pattern: str) -> re.Pattern:
    if len(pattern) > 300:
        raise WebError("invalid_argument", "Wyrażenie find jest dłuższe niż 300 znaków.")
    if _NESTED_QUANTIFIER.search(pattern):
        raise WebError("invalid_argument", "Wyrażenie find z zagnieżdżonymi kwantyfikatorami jest odrzucone (ryzyko zawieszenia).")
    try:
        return re.compile(pattern, re.IGNORECASE)
    except re.error as error:
        raise WebError("invalid_argument", f"Wyrażenie find jest niepoprawne: {error}.") from None


def pick_matches(blocks: list, pattern: str, context: int) -> tuple:
    """(bloki pasujące z kontekstem ±context, liczba trafień); grupy rozdziela blok '…'."""
    regex = compile_pattern(pattern)
    hits = [i for i, block in enumerate(blocks) if regex.search(block.text[:MAX_MATCH_CHARS])]
    keep: list = []
    for i in hits:
        for j in range(max(0, i - context), min(len(blocks), i + context + 1)):
            if j not in keep:
                keep.append(j)
    keep.sort()
    result: list = []
    previous = None
    for j in keep:
        if previous is not None and j != previous + 1:
            result.append(Block(0, "…"))
        result.append(blocks[j])
        previous = j
    return result, len(hits)


# ------------------------------------------------------------------------------------------------------ JSON ----------------

_PATH_TOKEN = re.compile(r"""\[(?:(-?\d+)|(\*)|"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)')\]|([^.\[\]]+)""")


def json_select(data, path: str):
    """Wycinek JSON: `a.b[0].c`, `items[*].name`, `["klucz z kropką"]`; opcjonalny początek `$`."""
    text = path.strip()
    if text.startswith("$"):
        text = text[1:]
    text = text.lstrip(".")
    values = [data]
    position = 0
    while position < len(text):
        if text[position] == ".":
            position += 1
            continue
        match = _PATH_TOKEN.match(text, position)
        if not match:
            raise WebError("invalid_argument", f"Ścieżka json_path jest niepoprawna w pozycji {position + 1}.")
        position = match.end()
        index, star, dq, sq, name = match.groups()
        nxt: list = []
        for value in values:
            if star:
                nxt.extend(value if isinstance(value, list) else list(value.values()) if isinstance(value, dict) else [])
            elif index is not None:
                if isinstance(value, list) and -len(value) <= int(index) < len(value):
                    nxt.append(value[int(index)])
            else:
                key = name if name is not None else (dq if dq is not None else sq)
                if isinstance(value, dict) and key in value:
                    nxt.append(value[key])
        values = nxt
        if not values:
            raise WebError("no_match", "Ścieżka json_path nie wskazuje żadnej wartości.")
    return values if "*" in text else values[0]


def dump_json(value) -> str:
    if isinstance(value, str):
        return value
    compact = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return compact if len(compact) > 1500 else json.dumps(value, ensure_ascii=False, indent=1)


# ------------------------------------------------------------------------------------------------------ wynik --------------

@dataclasses.dataclass
class RenderOptions:
    result_format: str = "markdown"
    main_only: bool = True
    links: str = "inline"
    images: str = "alt"
    section: str = ""
    find: str = ""
    find_context: int = 1
    json_path: str = ""
    links_filter: str = ""
    same_host: bool = False
    outline_first: bool = False
    outline_threshold: int = 0
    charset: str = ""


@dataclasses.dataclass
class Rendered:
    text: str
    title: str = ""
    kind: str = ""
    charset: str = ""
    matches: int = 0
    outlined: bool = False


def format_headers(resp: Response) -> str:
    lines = [f"HTTP/{resp.version} {resp.status} {resp.reason}".rstrip()]
    for name, value in resp.raw_headers:
        if name.lower() == "set-cookie":
            value = value.split("=", 1)[0] + "=[ZAMASKOWANO]"
        lines.append(f"{name.lower()}: {value}")
    return "\n".join(lines)


def _basic_meta(resp: Response, kind: str, charset: str = "") -> dict:
    fields = {"status": f"{resp.status} {resp.reason}".strip(), "type": resp.headers.get("content-type", ""),
              "length": resp.headers.get("content-length", "") or (str(len(resp.body)) if resp.body else ""),
              "modified": resp.headers.get("last-modified", ""), "etag": resp.headers.get("etag", ""),
              "charset": charset}
    if resp.redirects:
        fields["final"] = resp.url
    return {k: v for k, v in fields.items() if v}


def _paragraph_blocks(text: str) -> list:
    return [Block(0, part.strip("\n")) for part in re.split(r"\n\s*\n", text.replace("\r\n", "\n")) if part.strip()]


def render_response(resp: Response, options: RenderOptions) -> Rendered:
    """Zamienia odpowiedź na tekst wyniku wg `result_format` i opcji (section, find, json_path, links_filter...)."""
    fmt = options.result_format
    if fmt not in RESULT_FORMATS:
        raise WebError("invalid_argument", f"Pole result_format przyjmuje wartości: {', '.join(RESULT_FORMATS)}.")
    if fmt == "headers":
        return Rendered(format_headers(resp), kind="headers")
    ctype = resp.headers.get("content-type", "")
    kind = classify(ctype, resp.body)
    if kind == "binary":
        if fmt == "meta":
            return Rendered("\n".join(f"{k}: {v}" for k, v in _basic_meta(resp, kind).items()), kind=kind)
        raise WebError("binary", f"Typ treści {ctype.split(';')[0] or 'nieznany'} nie jest tekstem.",
                       'Dla result_format="headers" albo "meta" odpowiedź jest dostępna; plik pobierz poleceniem powłoki.')
    text, charset = decode_body(resp.body, ctype, options.charset)
    wants_text = fmt in ("markdown", "text")
    if (options.section or options.find) and not wants_text:
        raise WebError("invalid_argument", "Pola section i find działają dla result_format markdown albo text.")
    if options.json_path and kind != "json":
        raise WebError("invalid_argument", "Pole json_path działa tylko dla odpowiedzi JSON.")
    if kind == "json":
        try:
            data = json.loads(text)
        except ValueError:
            data = None
            kind = "text"
        else:
            if fmt == "meta":
                return Rendered("\n".join(f"{k}: {v}" for k, v in _basic_meta(resp, kind, charset).items()), kind=kind, charset=charset)
            if fmt in ("links", "headings"):
                raise WebError("invalid_argument", f"Pole result_format={fmt} wymaga odpowiedzi HTML.")
            if fmt == "raw" and not options.json_path:
                return Rendered(text.replace("\r\n", "\n"), kind="json", charset=charset)
            selected = json_select(data, options.json_path) if options.json_path else data
            out = dump_json(selected)
            if options.find:
                blocks, hits = pick_matches(_paragraph_blocks(out) if "\n\n" in out else [Block(0, line) for line in out.split("\n")],
                                            options.find, options.find_context)
                return Rendered(join_blocks(blocks, False) if hits else "0", kind="json", charset=charset, matches=hits)
            return Rendered(out, kind="json", charset=charset)
    if kind == "html":
        doc = parse_html(text)
        title = doc.title or doc.meta.get("og:title", "")
        base = resp.url
        if fmt == "raw":
            return Rendered(text.replace("\r\n", "\n"), title, kind, charset)
        if fmt == "meta":
            meta = _basic_meta(resp, kind, charset)
            interesting = {"title": title, "lang": doc.lang, "canonical": doc.canonical and urllib.parse.urljoin(base, doc.canonical),
                           "description": doc.meta.get("description") or doc.meta.get("og:description", ""),
                           "robots": doc.meta.get("robots", ""), "author": doc.meta.get("author", ""),
                           "published": doc.meta.get("article:published_time", ""), "site": doc.meta.get("og:site_name", ""),
                           "type": doc.meta.get("og:type", ""), "image": doc.meta.get("og:image", "")}
            meta.pop("type", None)
            meta["content_type"] = resp.headers.get("content-type", "")
            meta.update({k: v for k, v in interesting.items() if v})
            for kind_, name, href in doc.alternates[:5]:
                meta["alternate"] = f"{name or kind_} {urllib.parse.urljoin(base, href)}".strip()
            return Rendered("\n".join(f"{k}: {v}" for k, v in meta.items()), title, kind, charset)
        if fmt == "links":
            _, links = html_blocks(doc, base, False, False, "none", "drop")
            host = urllib.parse.urlsplit(base).hostname
            regex = compile_pattern(options.links_filter) if options.links_filter else None
            seen: set = set()
            rows = []
            for label, url in links:
                if url in seen or (regex and not (regex.search(url) or regex.search(label))):
                    continue
                if options.same_host and urllib.parse.urlsplit(url).hostname != host:
                    continue
                seen.add(url)
                rows.append(f"{label}\t{url}")
            return Rendered("\n".join(rows) if rows else "0", title, kind, charset, matches=len(rows))
        if fmt == "headings":
            blocks, _ = html_blocks(doc, base, False, False, "none", "drop")
            rows = [f"{b.level}\t{b.text}" for b in blocks if b.level]
            return Rendered("\n".join(rows) if rows else "0", title, kind, charset, matches=len(rows))
        markdown = fmt == "markdown"
        blocks, _ = html_blocks(doc, base, options.main_only, markdown, options.links, options.images)
        matches = 0
        if options.section:
            blocks = pick_section(blocks, options.section)
        if options.find:
            blocks, matches = pick_matches(blocks, options.find, max(0, options.find_context))
            if not matches:
                return Rendered("0", title, kind, charset)
        out = join_blocks(blocks, markdown)
        if options.outline_first and options.outline_threshold and not options.section and not options.find \
                and len(out) > options.outline_threshold:
            return Rendered(_outline(blocks, title, len(out)), title, kind, charset, outlined=True)
        return Rendered(out if out.strip() else "0", title, kind, charset, matches=matches)
    # text, xml
    if fmt == "meta":
        return Rendered("\n".join(f"{k}: {v}" for k, v in _basic_meta(resp, kind, charset).items()), kind=kind, charset=charset)
    if fmt in ("links", "headings"):
        if fmt == "links":
            urls = list(dict.fromkeys(re.findall(r"https?://[^\s<>\"')\]]+", text)))
            return Rendered("\n".join(urls) if urls else "0", kind=kind, charset=charset, matches=len(urls))
        raise WebError("invalid_argument", "Pole result_format=headings wymaga odpowiedzi HTML.")
    body = text.replace("\r\n", "\n").strip("\n")
    if options.find:
        blocks, hits = pick_matches(_paragraph_blocks(body), options.find, max(0, options.find_context))
        return Rendered(join_blocks(blocks, False) if hits else "0", kind=kind, charset=charset, matches=hits)
    if options.section:
        raise WebError("invalid_argument", "Pole section działa dla odpowiedzi HTML.")
    return Rendered(body if body.strip() else "0", kind=kind, charset=charset)


def _outline(blocks: list, title: str, size: int) -> str:
    lines = []
    if title:
        lines.append(f"tytuł: {title}")
    lines.append(f"znaków: {size}")
    heads = [b for b in blocks if b.level]
    if heads:
        lines.append("nagłówki:")
        lines.extend(f"{'  ' * (b.level - 1)}{b.text}" for b in heads[:40])
    first = next((b.text for b in blocks if not b.level and len(b.text) > 40), "")
    if first:
        lines.append("początek: " + first[:300])
    lines.append("hint: wskaż nagłówek w polu section albo wzorzec w polu find")
    return "\n".join(lines)


def paginate(text: str, offset: int, max_bytes: int) -> tuple:
    """Fragment tekstu w granicach bajtów UTF-8: (fragment, następny offset albo 0, pominięte wiersze, rozmiar całości w bajtach).

    Odcięcie następuje na granicy znaku, a gdy to możliwe — na końcu wiersza; offset i max_bytes liczone są w bajtach."""
    data = text.encode("utf-8")
    total = len(data)
    if offset < 0 or (offset >= total and total > 0 and offset > 0):
        raise WebError("invalid_argument", f"Pole offset wykracza poza wynik ({total} B).")
    start = offset
    while start < total and (data[start] & 0xC0) == 0x80:
        start += 1
    end = min(total, start + max(1, max_bytes))
    next_offset = 0
    omitted = 0
    if end < total:
        while end > start and (data[end] & 0xC0) == 0x80:
            end -= 1
        newline = data.rfind(b"\n", start + max_bytes // 2, end)
        if newline != -1:
            end = newline
            next_offset = end + 1
        else:
            next_offset = end
        omitted = data[next_offset:].count(b"\n") + 1
    return data[start:end].decode("utf-8", "ignore"), next_offset, omitted, total


def etag_of(text: str, length: int = 12) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:length]
