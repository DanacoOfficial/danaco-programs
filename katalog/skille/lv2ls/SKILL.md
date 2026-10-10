---
name: lv2ls
description: "Wypisuje wszystkie zainstalowane wtyczki audio LV2 (lilv 0.26.2): domyślnie ich URI, z -n nazwy wyświetlane; na serwerze 360 wtyczek LSP, x42, Calf i Dragonfly, a z LV2_PATH także bundle spoza systemu, np. rubberband.lv2. Używaj zawsze jako pierwszego kroku, gdy pada: jakie wtyczki LV2 są na serwerze, znajdź URI kompresora, limitera albo pogłosu, czy jest wtyczka do zmiany wysokości, sprawdź, czy wtyczka się zainstalowała, porównaj listę po aktualizacji pakietów. Obecność na liście nie oznacza, że wtyczka zadziała w lv2apply. Parametry wtyczki pokazuje lv2info, nałożenie efektu lv2apply, efekty Airwindows airwindows lista."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0511
  program: lv2ls
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "lilv 0.26.2"
---

# lv2ls

Najprostsze narzędzie lilv: przegląda katalogi wtyczek LV2 i wypisuje po jednej wtyczce w wierszu.
Służy do znalezienia URI, który potem podajesz `lv2info` (parametry) i `lv2apply` (nałożenie efektu).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lv2ls` → `/danaco-nexus/danaco-programs/bin/lv2ls` → `/usr/bin/lv2ls` (pakiet `lilv-utils`) |
| wersja | lilv 0.26.2 |
| opcje | `-n` / `--names` nazwy zamiast URI, `-V`, `-h` |
| wtyczki systemowe | 360: LSP 194 (`http://lsp-plug.in/…`), x42 113 (`http://gareus.org/…`), Calf 49 (`http://calf.sourceforge.net/…`), Dragonfly 4 (`urn:dragonfly:…`) |
| bundle spoza systemu | rubberband.lv2 w `/danaco-nexus/danaco-programs/wideo/shotcut/program/app/usr/bin/lib/lv2` |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| symbole, zakresy i funkcje hosta jednej wtyczki | `lv2info URI` |
| nałożenie wtyczki na plik WAV | `lv2apply` |
| efekty Airwindows (osobny zestaw, nie LV2) | `airwindows lista` |
| wtyczki VST3 w łańcuchu | `python-dzwiek` (pedalboard) |

## Przepisy

### Liczba wtyczek według dostawcy

```bash przepis
lv2ls | awk -F/ '/^http/ {print $3} /^urn:/ {split($0, a, ":"); print a[2]}' | sort | uniq -c | sort -rn
# oczekiwane: 194 lsp-plug.in
# oczekiwane: 49 calf.sourceforge.net
```

Liczby zmieniają się po aktualizacji pakietów wtyczek; porównaj je z poprzednim wynikiem, żeby wykryć zmianę.

### URI kompresora, limitera i pogłosu Calf oraz x42

```bash przepis
lv2ls | grep -E 'calf.sourceforge.net/plugins/(Compressor|Limiter|Reverb)$|darc#'
# oczekiwane: http://calf.sourceforge.net/plugins/Reverb
# oczekiwane: http://gareus.org/oss/lv2/darc#mono
```

To wtyczki sprawdzone w `lv2apply`. Kompresory i limitery LSP są na liście, ale w tym hoście kończą się błędem.

### Nazwy wyświetlane zamiast URI

```bash przepis
lv2ls -n | grep -E '^Calf (Reverb|Compressor)$'
# oczekiwane: Calf Reverb
```

`-n` wypisuje same nazwy, bez URI — do wyszukiwania po słowie, a URI ustal potem pełnym `lv2ls | grep`.
Kolejność wierszy w obu trybach jest różna, więc nie łącz ich wiersz po wierszu.

### Bundel spoza katalogów systemowych

```bash przepis
LV2_PATH=/danaco-nexus/danaco-programs/wideo/shotcut/program/app/usr/bin/lib/lv2 lv2ls
# oczekiwane: http://breakfastquay.com/rdf/lv2-rubberband#mono
# oczekiwane: http://breakfastquay.com/rdf/lv2-rubberband#r3mono
```

Ustawiona `LV2_PATH` zastępuje ścieżki domyślne: w tym wywołaniu widać tylko 6 wariantów rubberband.
Aby widzieć wszystko naraz, dopisz katalogi systemowe:

```bash przepis
LV2_PATH=/danaco-nexus/danaco-programs/wideo/shotcut/program/app/usr/bin/lib/lv2:/usr/lib/lv2:/usr/lib/x86_64-linux-gnu/lv2 lv2ls | wc -l
# oczekiwane: 366
```

### Pusta lista przy złej ścieżce

```bash przepis
echo "wtyczek=$(LV2_PATH=/nie/ma lv2ls | wc -l)"
# oczekiwane: wtyczek=0
```

Pusta lista bez komunikatu błędu i z kodem 0 oznacza złą `LV2_PATH`, nie brak pakietów.

## Pułapki

- Obecność na liście nie znaczy, że wtyczka zadziała bez okna — przed użyciem zrób próbę w `lv2apply`.
- Dragonfly ma URI w postaci `urn:dragonfly:…`, nie `http://…`; filtr `^http` je pomija.
- Katalog z błędnym `manifest.ttl` daje komunikaty `lilv_world_load_file(): error` na stderr, a wtyczki z niego nie ma na liście.
- Własna `LV2_PATH` bez katalogów systemowych ukrywa wszystkie wtyczki systemowe.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lv2ls` · danaco-id-0511 · plik `SKILL.md`
