"""Układ komunikatów serwera agentów w tle: pomocniki widoku (cel, zadanie, wiadomość, konto z limitem, liczniki agentów).

Moduł nie zna stanu agentów ani procesu w tle: dostaje dane i ścieżki jako argumenty, więc `background_agents.py` (odpowiedzi
`agent_uruchom`, `agent_wynik`, `agent_wiadomosc`, `agent_zatrzymaj`, powiadomienia, `/agent-lista`, `/agent-podglad`) składa z niego
każdy komunikat tak samo. Pliki tokenów kont modelu nie są tu czytane ani wypisywane: konto jest pokazywane jako etykieta
(`@domena` z `labels` w `api-gateway/timeout-accounts/config.json` albo `konto-N`) razem z pozostałym limitem z `timeout-accounts.json`.
"""

from __future__ import annotations

import json
import os
import re
import time

#: Pozycja „zadanie”/„wiadomość” będąca tylko odsyłaczem do pliku pokazuje ścieżkę zamiast treści.
WORKING_STATES = ("uruchamianie", "pracuje")
#: Słowa, które mogą towarzyszyć ścieżce w odsyłaczu („Przeczytaj i wykonaj zadanie z pliku /x/y.md”); inne słowa = zwykła treść.
REFERENCE_WORDS = frozenset(
    "zadanie zadania zadaniu zadaniem treść treści plik pliku pliki plikiem w we z ze zob zobacz patrz opis opisu instrukcja "
    "instrukcji instrukcję czytaj przeczytaj wykonaj i oraz jest jak na pod ścieżką ścieżce ścieżka dokładnie całe cały od do "
    "według wg zgodnie tutaj tu task see file read the in at to".split())
LIST_TASK_LIMIT = 100
LIST_GOAL_LIMIT = 80
PREVIEW_TEXT_LIMIT = 200

_PATH_TOKEN = re.compile(r"(?:(?<=\s)|^)([~/][^\s\"'`<>|;]*[^\s\"'`<>|;.,:)])")


def shorten(text, limit: int) -> str:
    """Tekst w jednym wierszu, najwyżej `limit` znaków (z wielokropkiem)."""
    flat = " ".join(str(text or "").split())
    return flat if len(flat) <= limit else flat[: max(limit - 1, 1)] + "…"


def file_reference(text) -> str | None:
    """Ścieżka pliku, gdy `text` to ścieżka albo krótki odsyłacz do pliku („Zadanie w pliku /x/y.md”); inaczej None.

    Odsyłaczem jest jednowierszowy tekst z jedną ścieżką bezwzględną (albo `~/…`) i najwyżej kilkoma innymi słowami."""
    flat = str(text or "").strip()
    if not flat or "\n" in flat or len(flat) > 400:
        return None
    paths = _PATH_TOKEN.findall(flat)
    if len(paths) != 1 or "/" not in paths[0][1:]:
        return None
    others = [w.strip(".,:;()—–-=>\"'").lower() for w in flat.replace(paths[0], " ").split()]
    return paths[0] if all(not w or w in REFERENCE_WORDS for w in others) and len(others) <= 10 else None


def labeled(label: str, text: str) -> str:
    """Pozycja `etykieta: treść`; kolejne wiersze treści wcięte, żeby pozycja zostawała jednym blokiem."""
    lines = str(text).splitlines() or [""]
    return f"{label}: {lines[0]}" + "".join(f"\n  {w}" if w.strip() else "\n" for w in lines[1:])


def task_item(task, limit: int | None = None) -> str:
    """Wiersz `zadanie: …`: ścieżka pliku dla odsyłacza, inaczej pełna treść (albo skrót ≤ `limit`)."""
    path = file_reference(task)
    if path:
        return f"zadanie: {path}"
    if limit is not None:
        return f"zadanie: {shorten(task, limit)}"
    return labeled("zadanie", str(task or "").strip() or "-")


def message_item(message: dict, limit: int | None = None) -> str:
    """Wiersz `wiadomość (od X, GG:MM UTC): …` z wpisu skrzynki (`od`, `czas`, `tekst`)."""
    meta = [m for m in ((f"od {message['od']}" if message.get("od") else ""), _clock(message.get("czas"))) if m]
    label = "wiadomość" + (f" ({', '.join(meta)})" if meta else "")
    text = message.get("tekst")
    path = file_reference(text)
    if path:
        return f"{label}: {path}"
    if limit is not None:
        return f"{label}: {shorten(text, limit)}"
    return labeled(label, str(text or "").strip() or "-")


def _clock(iso) -> str:
    match = re.search(r"T(\d\d:\d\d)", str(iso or ""))
    return f"{match.group(1)} UTC" if match else ""


# --- konta modelu: etykieta i pozostały limit -------------------------------------------------------------------------------

def read_json(path: str):
    try:
        with open(path, encoding="utf-8") as stream:
            return json.load(stream)
    except (OSError, ValueError):
        return None


def load_accounts_config(paths: list[str]) -> dict:
    """Scalona konfiguracja kont (`labels`, `max_state_age_s`): pierwsza wartość z kolejnych plików; plik nieczytelny pomijany."""
    merged: dict = {}
    for path in paths:
        config = read_json(path)
        if isinstance(config, dict):
            for key in ("labels", "max_state_age_s"):
                if key in config and key not in merged:
                    merged[key] = config[key]
    # Etykiety Danaco Official leżą obok konfiguracji w osobnym pliku `labels.json` (konto → `@domena`), żeby ich uzupełnienie
    # nie zmieniało `config.json` zarządzanego przy zmianach nazw kont; niepusta etykieta z pliku wygrywa z `labels` z konfiguracji.
    overlay: dict = {}
    for path in paths:
        extra = read_json(os.path.join(os.path.dirname(path), "labels.json"))
        if isinstance(extra, dict):
            for account, label in extra.items():
                if str(label or "").strip() and account not in overlay:
                    overlay[account] = label
    if overlay:
        merged["labels"] = {**(merged.get("labels") or {}), **overlay}
    return merged


def account_label(account, config: dict | None = None) -> str:
    """`@domena` dla konta z uzupełnioną etykietą w `labels`, inaczej `konto-N` (albo `-` bez konta)."""
    if not account:
        return "-"
    label = ((config or {}).get("labels") or {}).get(account)
    label = str(label or "").strip()
    if not label:
        return str(account)
    return label if label.startswith("@") else "@" + label


def remaining_percent(util) -> int | None:
    """Pozostało = round((1 - util) * 100), w przedziale 0–100; None dla braku liczby."""
    try:
        return max(0, min(100, round((1 - float(util)) * 100)))
    except (TypeError, ValueError):
        return None


def limits_text(account, state: dict | None, config: dict | None = None, now: float | None = None) -> str:
    """`5 h: pozostało X %, tydzień: pozostało Y %` (z dopiskiem o wieku pomiaru) albo `limit: brak pomiaru`."""
    entry = ((state or {}).get("accounts") or {}).get(account) if account else None
    entry = entry if isinstance(entry, dict) else {}
    five, week = remaining_percent(entry.get("util_5h")), remaining_percent(entry.get("util_7d"))
    if five is None and week is None:
        return "limit: brak pomiaru"
    parts = []
    if five is not None:
        parts.append(f"5 h: pozostało {five} %")
    if week is not None:
        parts.append(f"tydzień: pozostało {week} %")
    text = ", ".join(parts)
    measured = entry.get("checked_at") or (state or {}).get("updated_at")
    max_age = float((config or {}).get("max_state_age_s") or 900)
    try:
        age = (now if now is not None else time.time()) - float(measured)
    except (TypeError, ValueError):
        age = None
    if age is not None and age > max_age:
        text += f", pomiar sprzed {max(1, int(age // 60))} min"
    return text


def account_item(account, state: dict | None, config: dict | None, now: float | None = None) -> str:
    """`@domena (5 h: …, tydzień: …)` / `konto-N (limit: brak pomiaru)`; bez konta — informacja o trwającym wyborze."""
    if not account:
        return "wybór konta w toku (limit: brak pomiaru)"
    return f"{account_label(account, config)} ({limits_text(account, state, config, now)})"


# --- liczniki agentów: ta sesja i cały serwer ---------------------------------------------------------------------------

def pid_alive(pid) -> bool:
    """Czy proces istnieje i nie jest zombie (przez /proc: działa też dla procesów innych kont, bez sygnału)."""
    try:
        with open(f"/proc/{int(pid)}/stat", encoding="utf-8") as stream:
            return stream.read().rsplit(")", 1)[1].split()[0] != "Z"
    except (OSError, TypeError, ValueError, IndexError):
        return False


def count_working(accounts_root: str, alive=pid_alive) -> tuple[int, bool]:
    """(M, niepełne): agenci w stanie pracy ze wszystkich sesji wszystkich kont (`<root>/*/agenci-w-tle/*/NNN/agent.json`).

    Agent ze stanem „pracuje” bez żywego procesu w tle się nie liczy. Odmowa dostępu do katalogu konta, sesji albo pliku
    ustawia `niepełne` (wynik obejmuje to, co dało się odczytać)."""
    total, partial = 0, False

    def listing(path: str) -> list[str]:
        nonlocal partial
        try:
            return os.listdir(path)
        except PermissionError:
            partial = True
        except OSError:
            pass
        return []

    for account in listing(accounts_root):
        base = os.path.join(accounts_root, account, "agenci-w-tle")
        for session in listing(base):
            session_dir = os.path.join(base, session)
            if not os.path.isdir(session_dir):
                continue
            for number in listing(session_dir):
                if not number.isdigit():
                    continue
                path = os.path.join(session_dir, number, "agent.json")
                try:
                    with open(path, encoding="utf-8") as stream:
                        data = json.load(stream)
                except PermissionError:
                    partial = True
                    continue
                except (OSError, ValueError):
                    continue
                if isinstance(data, dict) and data.get("stan") in WORKING_STATES and alive(data.get("pid_runnera")):
                    total += 1
    return total, partial


def counters_item(number, session_working: int, server_working: int, partial: bool) -> str:
    """Pozycja `podagent: #N (w tej sesji pracuje: K, na serwerze łącznie: M)`."""
    suffix = " (+ sesje niedostępne)" if partial else ""
    return f"#{number} (w tej sesji pracuje: {session_working}, na serwerze łącznie: {server_working}){suffix}"
