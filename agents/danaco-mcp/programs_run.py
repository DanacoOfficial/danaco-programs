# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Elementy narzędzia `run` wspólne dla serwerów katalogu programów: ucięcie i zapis wyjścia oraz konto na nexusie."""
from __future__ import annotations

import base64
import mimetypes
import os
import pwd
import subprocess
import sys

sys.dont_write_bytecode = True

MAX_OUTPUT = 4000
PREVIEW_ENTRIES = 5
KIND_EXTENSIONS = {
    "obraz": ("png", "jpg", "jpeg", "gif", "webp", "svg"),
    "pdf": ("pdf",),
    "tekst": ("txt", "md", "csv", "json", "log"),
    "wideo": ("mp4", "webm", "mkv"),
    "audio": ("wav", "mp3", "flac"),
}
IMAGE_MIME_BY_EXTENSION = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif", "webp": "image/webp",
                           "svg": "image/svg+xml"}
_ACCOUNT: dict[str, str] = {}


def truncate(text: str, full_path: str = "") -> str:
    """Wyjście polecenia w odpowiedzi `run`: do MAX_OUTPUT znaków (początek i koniec), z ścieżką pliku z pełnym wyjściem."""
    if len(text) <= MAX_OUTPUT:
        return text
    head = MAX_OUTPUT * 3 // 8
    tail = MAX_OUTPUT - head
    where = f"; pełne wyjście: {full_path}" if full_path else ""
    return f"{text[:head]}\n[… ucięto {len(text) - MAX_OUTPUT} znaków{where}]\n{text[-tail:]}"


def save_output(results_dir: str, name: str, text: str) -> str:
    """Zapisuje pełne wyjście w katalogu wyników, gdy przekracza limit odpowiedzi; zwraca ścieżkę albo pusty napis."""
    if len(text) <= MAX_OUTPUT:
        return ""
    path = os.path.join(results_dir, name)
    try:
        with open(path, "w", encoding="utf-8", errors="replace") as file:
            file.write(text)
    except OSError:
        return ""
    return path


def nexus_account(local: bool, ssh_command: list[str], nexus: str, environment: dict[str, str] | None = None) -> str | None:
    """Konto, jako które serwer pracuje na nexusie (zapamiętane w procesie); lokalnie bieżące konto."""
    if _ACCOUNT.get("name"):
        return _ACCOUNT["name"]
    if local:
        _ACCOUNT["name"] = pwd.getpwuid(os.getuid()).pw_name
        return _ACCOUNT["name"]
    try:
        result = subprocess.run([*ssh_command, nexus, "id -un"], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                timeout=30, env=environment, check=False)
        if result.returncode == 0 and result.stdout.strip():
            _ACCOUNT["name"] = result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        pass
    return _ACCOUNT.get("name")


def file_kind(name: str) -> str:
    """Rodzaj pliku wyniku po rozszerzeniu (obraz, pdf, tekst, wideo, audio, plik)."""
    extension = os.path.splitext(name)[1].lstrip(".").lower()
    for kind, extensions in KIND_EXTENSIONS.items():
        if extension in extensions:
            return kind
    return "plik"


def human_size(size: int) -> str:
    """Rozmiar w opisie odnośnika: `300 B`, `12 kB`, `1,2 MB`."""
    if size < 1000:
        return f"{size} B"
    if size < 1_000_000:
        return f"{size / 1000:.0f} kB"
    return f"{size / 1e6:.1f} MB".replace(".", ",")


def result_links(stdout_path: str, stderr_path: str, files: list[str]) -> list[dict[str, str]]:
    """Odnośniki wyniku `run`: zapisane stdout i stderr, potem pliki wyników z rodzajem i rozmiarem w opisie."""
    links = [{"uri": path, "name": "", "mime": "text/plain", "description": label}
             for path, label in ((stdout_path, "pełne stdout"), (stderr_path, "pełne stderr")) if path]
    for path in files:
        try:
            size = os.path.getsize(path)
        except OSError:
            continue
        mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
        links.append({"uri": path, "name": "", "mime": mime, "description": f"{file_kind(path)}, {human_size(size)}"})
    return links


def preview_entries(results_dir: str, files: list[str]) -> list[dict[str, object]]:
    """Pole `preview` zapisu structured.jsonl: `{name, kind, bytes}` pierwszych plików o rozpoznanym rodzaju."""
    entries: list[dict[str, object]] = []
    for path in files:
        kind = file_kind(path)
        if kind == "plik":
            continue
        try:
            size = os.path.getsize(path)
        except OSError:
            continue
        entries.append({"name": os.path.relpath(path, results_dir), "kind": kind, "bytes": size})
        if len(entries) >= PREVIEW_ENTRIES:
            break
    return entries


def preview_image_block(files: list[str], max_bytes: int, max_dim: int) -> dict[str, str] | None:
    """Blok `image` z pierwszego obrazu wykazu (files_ops.prepare_image); None, gdy brak obrazu albo przygotowanie się nie udało."""
    for path in files:
        if file_kind(path) != "obraz":
            continue
        import files_ops  # noqa: PLC0415
        extension = os.path.splitext(path)[1].lstrip(".").lower()
        try:
            prepared = files_ops.prepare_image(path, IMAGE_MIME_BY_EXTENSION[extension], max_bytes, max_dim)
        except (OSError, ValueError):
            return None
        if prepared.get("error") or not prepared.get("data"):
            return None
        return {"type": "image", "data": base64.b64encode(prepared["data"]).decode("ascii"), "mimeType": prepared["mime"]}
    return None
