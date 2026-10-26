---
skill: darktable-mcp
danaco-id: danaco-id-0958
program: darktable-mcp
plik: references/sesja-i-biblioteka.md
temat: "Narzędzia biblioteki darktable przez MCP: sesja xvfb z wtyczką Lua, oceny, tagi, notatki, style, arkusz"
---

# Sesja darktable dla narzędzi biblioteki

## Kiedy czytać ten plik

Gdy oprócz podglądów, ocen w XMP i eksportu trzeba pracować na bibliotece darktable: arkusz
kontaktowy dla klienta, tagi hierarchiczne, notatki, style aparatów na zdjęciu testowym. Te narzędzia
wymagają żywej sesji darktable z wtyczką Lua; bez niej odpowiadają po 15–120 s błędem.

## Trzy klasy narzędzi

| Klasa | Narzędzia | Wymaga | Stan |
|---|---|---|---|
| A. pliki | `extract_previews`, `apply_ratings_batch`, `export_images`, `import_from_camera` | nic | działa (sprawdzone 10.10.2026) |
| B. biblioteka | `view_photos`, `rate_photos`, `tag_photo`, `set_photo_note`, `get_photo_note`, `list_collections`, `list_photos_in_collection`, `import_batch`, `list_styles`, `apply_preset`, `get_contact_sheet` | sesja darktable z wtyczką Lua | działała w sesji `xvfb-run` (sprawdzone 02.10.2026) |
| C. ciemnia | `list_modules`, `get_params`, `set_params`, `enable_module`, maski, retusz, LUT-y, `get_preview`, `add_instance` … | łatany darktable-agentic z API `darktable.develop` | **nie działa** na oficjalnym darktable 5.6.1 |

Klasy C nie obiecuj: korektę modułami zastępuje styl (`apply_preset`), przygotowany XMP albo obróbka
`rawtherapee-cli`, `gmic`, `magick`.

## Uruchomienie sesji

```bash
D=$TMPDIR/dt-zadanie/dom; mkdir -p "$D"
export HOME=$D XDG_CONFIG_HOME=$D/.config XDG_CACHE_HOME=$D/.cache XDG_DATA_HOME=$D/.local/share
darktable-mcp install-plugin
nohup nice -n 10 timeout 900 xvfb-run -a darktable --configdir "$D/.config/darktable" \
  --cachedir "$D/.cache/darktable" /proj/raw > gui.log 2>&1 &
sleep 25
```

Klient MCP musi działać z tym samym `HOME` (`scripts/mcp-wywolaj.py "$D" …`), bo most wymienia
pliki `request-*.json` i `response-*.json` w `$XDG_CACHE_HOME/darktable-mcp/`. Wtyczka trafia do
`$HOME/.config/darktable/lua/darktable_mcp.lua`. Zatrzymanie: `kill` PID procesu `timeout`, nie `pkill`.

## Wyniki z 02.10.2026 (CR2 Canon EOS 550D)

- `list_styles` 0,3 s, 534 style (lista obcięta do 50 — pełne nazwy w plikach
  `/danaco-nexus/danaco-programs/graphics/darktable/program/app/usr/share/darktable/styles/*.dtstyle`).
- `view_photos` 0,15 s z ocenami nadanymi wcześniej przez `apply_ratings_batch`.
- `get_contact_sheet {"filter": "rated"}` 4 s, obraz JPEG w odpowiedzi.
- `tag_photo` tworzy tag hierarchiczny `klient|wybor`; zmiany od razu w XMP.
- Identyfikatory zdjęć to ID biblioteki z `view_photos` (`"1"`), nie ścieżki.
- `apply_preset` ze stylem `EOS 60D`: nasycenie 34,7% → 43,3%, jasność 95 → 70 — styl dokłada krzywą,
  więc zawsze akceptuj go na jednym zdjęciu przed serią.

## Pułapki sesji

- Brak sesji: `darktable not running, or plugin not loaded` po 15 s (`list_styles`), 30 s
  (`view_photos`), 120 s (`import_batch`, `apply_preset`) — zewnętrzny `timeout` ustaw powyżej.
- Bez wtyczki od razu: `darktable-mcp plugin not installed. Run: darktable-mcp install-plugin`.
- Polski interfejs psuje `open_image_in_darkroom` (porównanie nazwy widoku) — `LANGUAGE=en LANG=C.UTF-8`.
- `--http` bez `DTMCP_BEARER_TOKEN` jest bez uwierzytelnienia; tylko `127.0.0.1`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `darktable-mcp` · danaco-id-0958 · plik `references/sesja-i-biblioteka.md`
