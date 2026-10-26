---
skill: ipptool
danaco-id: danaco-id-0406
program: ipptool
plik: references/atrybuty-i-testy.md
temat: "Atrybuty drukarki IPP do diagnozy, gotowe pliki .test z CUPS, zmienne i kody statusu"
---

# Atrybuty drukarki, gotowe testy i kody statusu IPP

## Kiedy czytać ten plik

Gdy trzeba zinterpretować wynik `get-printer-attributes.test`, dobrać gotowy plik testu z
`/usr/share/cups/ipptool/`, napisać własny test z wieloma operacjami albo zrozumieć kod statusu.

## Atrybuty, które rozstrzygają o wydruku

| Atrybut | Przykład (drukarka wirtualna) | Jak czytać |
|---|---|---|
| `printer-state` | `idle` | `idle` gotowa, `processing` drukuje, `stopped` zatrzymana |
| `printer-state-reasons` | `none` | przy `stopped`: `media-empty`, `media-jam`, `toner-low`, `door-open`, `offline` |
| `printer-is-accepting-jobs` | `true` | `false` — drukarka odrzuca zadania |
| `document-format-supported` | `application/pdf,image/jpeg,image/pwg-raster` | wysyłaj tylko format z listy; bez PDF trzeba rastra (`image/pwg-raster`, `image/urf`) |
| `media-supported` | `…iso_a4_210x297mm…` | formaty, które drukarka zna |
| `media-ready` | `na_letter_8.5x11in,…` | papier faktycznie w podajnikach — A4 w `supported` nie znaczy A4 w podajniku |
| `sides-supported` | `one-sided,two-sided-long-edge,two-sided-short-edge` | `long-edge` — jak książka, `short-edge` — jak notes |
| `print-color-mode-supported` | `auto,color,monochrome` | druk w szarości: `print-color-mode monochrome` |
| `ipp-versions-supported` | `1.1,2.0` | IPP Everywhere wymaga 2.0 |

Filtr wiersza: `ipptool -tv URI get-printer-attributes.test | grep -E '^\s+(printer-state|media-ready) '`.

## Gotowe testy w `/usr/share/cups/ipptool/`

| Plik | Do czego |
|---|---|
| `get-printer-attributes.test` | wszystkie atrybuty drukarki |
| `print-job.test` | druk pliku z `-f` bez dodatkowych atrybutów |
| `print-job-and-wait.test` | druk i czekanie na zakończenie zadania |
| `create-job.test` | Create-Job + Send-Document (kilka plików w jednym zadaniu) |
| `get-jobs.test` | lista zadań; zakończone: `-d which-jobs=completed` |
| `get-job-attributes.test` | stan jednego zadania |
| `cancel-current-job.test` | anulowanie bieżącego zadania |
| `identify-printer.test` | drukarka mruga lub piszczy — potwierdzenie, że to ta maszyna |
| `ipp-everywhere.test` | pełna kontrola zgodności IPP Everywhere przed wdrożeniem |
| `ipp-2.0.test`, `ipp-2.1.test` | zgodność z wersją protokołu |

Nazwę gotowego testu podajesz bez ścieżki — `ipptool` szuka jej w tym katalogu.

## Zmienne w plikach `.test`

- `$uri` — adres z wiersza poleceń, `$user` — bieżące konto, `$filename` — plik z `-f`.
- Własne zmienne: `-d nazwa=wartość` (np. `-d media=iso_a4_210x297mm`), w pliku `$nazwa`.
- `EXPECT atrybut` — wymaga atrybutu w odpowiedzi; `STATUS kod` — lista akceptowanych statusów.

## Kody statusu

| Status | Znaczenie |
|---|---|
| `successful-ok` | przyjęte bez zmian |
| `successful-ok-ignored-or-substituted-attributes` | przyjęte, ale część atrybutów pominięta lub podmieniona — czytaj `status-message` i grupę `unsupported-attributes` |
| `client-error-document-format-not-supported` | format pliku spoza `document-format-supported` |
| `client-error-not-found` | zły adres zasobu (np. `/ipp/print` kontra `/printers/Kolejka`) |
| `server-error-busy` | drukarka bez kolejki właśnie drukuje — ponów (`-R`) |
| `client-error-not-authorized` | wymagane uwierzytelnienie |

Wirtualna drukarka `ippeveprinter` przy nieznanym `media` zwraca `successful-ok` z komunikatem
`Unsupported media keyword value.` — zadanie przyjęte, papier domyślny.

## Adresy i szyfrowanie

Drukarka IPP Everywhere: `ipp://ADRES/ipp/print` (port 631), z TLS `ipps://ADRES/ipp/print` albo
`ipptool -E` (upgrade do TLS). Kolejka serwera CUPS: `ipp://serwer:631/printers/Kolejka`.
IPP bez TLS przesyła treść dokumentów otwartym tekstem — przy dokumentach poufnych używaj `ipps://`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ipptool` · danaco-id-0406 · plik `references/atrybuty-i-testy.md`
