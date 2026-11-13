---
skill: rm
danaco-id: danaco-id-0336
program: rm
plik: references/kosz-wyjatki-i-przywracanie.md
temat: "Kosz /danaco-nexus/danaco-trash: nazewnictwo wpisów, miejsca z prawdziwym kasowaniem, czyszczenie, przywracanie plików i dużych katalogów"
---

# Kosz, wyjątki i przywracanie

## Kiedy czytać ten plik

Czytaj go przed każdym usunięciem ważnych danych, gdy trzeba odzyskać przypadkiem skasowany plik lub katalog,
gdy nie masz pewności, czy dana ścieżka trafia do kosza, oraz gdy planujesz masowe usuwanie dużych katalogów.

## Jak działa nakładka

`/danaco-nexus/danaco-programs/bin/rm` to skrypt powłoki (bash, około 100 wierszy) podstawiony pod standardowe `rm`. Zamiast
trwale usuwać dane, przenosi je do `/danaco-nexus/danaco-trash`, odtwarzając w nim ścieżkę pierwotną i dodając znacznik czasu
przed nazwą. Plik usunięty przez pomyłkę da się więc odzyskać zwykłym `mv`. Agent woła to samo polecenie `rm`;
mechanizm kosza jest przezroczysty.

O tym, czy plik trafia do kosza, decyduje położenie usuwanego pliku, a nie katalog roboczy ani konto.

## Nazewnictwo wpisów

```text
/danaco-nexus/danaco-trash/<ścieżka_katalogu_nadrzędnego>/<RRRR-MM-DDTgg-mm-ss>-<PID>-<LOSOWA>_<nazwa>
```

Pełna ścieżka źródłowa jest odtworzona jako podkatalogi kosza, więc pliki o tej samej nazwie z różnych miejsc
nie kolidują. Znacznik czasu, PID i liczba losowa odróżniają wielokrotne usunięcia tego samego pliku.

## Miejsca, w których kasowanie jest prawdziwe

| Miejsce | Powód |
|---|---|
| `/proc`, `/sys`, `/dev`, `/run` | systemy pseudoplikowe jądra |
| `/tmp`, `/var/tmp` | pamięć ulotna |
| `/danaco-nexus/danaco-cache/accounts/*/tmp`, `/home/*/tmp` | katalogi tymczasowe kont |
| `/danaco-nexus/danaco-cache/accounts/*/tmp` (czyli `$TMPDIR`) | materiał jednorazowy sesji |
| `/danaco-nexus/danaco-mail/server` oraz katalogi danych wrażliwych i roboczych Nexusa | dane wrażliwe (RODO) i pliki robocze |
| `/danaco-nexus/danaco-trash` | inaczej nie dałoby się go opróżnić |
| `/var/cache`, `/var/lib/apt`, `/var/log` | katalogi podręczne systemu i dzienniki |
| `/srv/dane/kopie` | kosz dla kopii zapasowych nie ma sensu |
| `*/.danaco-kosz/*` | kosze na innych dyskach |

Poza tymi miejscami całe drzewo jest chronione, także `/danaco-nexus/danaco-programs`, katalogi projektów i katalog domowy.
Punktu montowania `rm` odmawia usunąć (błąd „to punkt montowania”, kod 1).

## Czyszczenie kosza

| Jednostka | Kiedy | Co robi |
|---|---|---|
| `danaco-trash-cleanup.timer` | codziennie 21:45 UTC | kasuje wpisy leżące w koszu ponad dobę |
| `danaco-trash-permissions.timer` | co 15 minut | uzgadnia kosze `.danaco-kosz` na innych dyskach |

Okno na odzyskanie to od około 24 do 48 godzin: wpis usunięty tuż po 21:45 UTC przetrwa prawie dwie doby, a
usunięty tuż przed 21:45 UTC nieco ponad dobę. Kosz jest siatką bezpieczeństwa, nie archiwum; ważne dane chroni kopia
zapasowa i git. Natychmiastowe opróżnienie wpisu na wyraźne polecenie właściciela: `sudo /usr/bin/rm -rf
/danaco-nexus/danaco-trash/<wpis>`.

## Przywracanie

Dedykowanego polecenia nie ma. Wpis przywracasz zwykłym `mv`:

```bash
ls -d /danaco-nexus/danaco-trash$PWD/*_a.txt
mv -n "/danaco-nexus/danaco-trash$PWD/2026-09-28T08-39-57-812984-27442_a.txt" ./a.txt
```

Skrypt `scripts/przywroc-z-kosza.sh ŚCIEŻKA` robi to samo dla najnowszego wpisu: znajduje wpis, odmawia przy
istniejącym pliku docelowym i używa `mv -n`.

Zasady przywracania:

1. Zrób to jak najszybciej, najpóźniej w ciągu 24 do 48 godzin.
2. Przed przywróceniem sprawdź, czy w miejscu docelowym nie powstał w międzyczasie nowy plik o tej samej
   nazwie: `mv` bez `-n` go nadpisze.
3. Link symboliczny wraca jako link (usuwany jest sam link, nie jego cel).
4. Duży katalog wraca jedną operacją `mv`.

## Duże katalogi

Usunięcie to `mv` w obrębie tego samego systemu plików, więc nie zależy od rozmiaru. Pomiar: katalog z 2000
plikami i 500 MB usunięty w 0,026 s, w koszu 508 MB i 2001 wpisów. Przywrócenie: `mv "$T" ./duzy`. Duże
usunięcia zajmują miejsce na dysku `/danaco-nexus` do najbliższego czyszczenia kosza; przy zajętości dysku około 81
procent sprawdź `df -h /danaco-nexus` przed usunięciem setek GB.

## Usuwanie z innego dysku

Plik z dysku, który ma własny kosz (`<punkt_montowania>/.danaco-kosz`), trafia do niego przez zwykłe
przemianowanie. Dysk bez własnego kosza oddaje pliki do `/danaco-nexus/danaco-trash` kopią, ale tylko gdy po doliczeniu
rozmiaru zostanie co najmniej 10 GB wolnego miejsca (`ZAPAS_MB` równe 10 240). W przeciwnym razie `rm` odmawia
z komunikatem o braku miejsca (kod 1). Czas takiej operacji rośnie z rozmiarem, bo kopiowane są bajty.

## Uprawnienia do kosza

Kosz należy do `root:danaco-official`; konto `danaco-official` widzi i przywraca swoje pliki.
Inne konta (na przykład usługi Nexusa) nie mają dostępu, a ich pomyłki odzyskuje admin. Bit sticky (`T`)
chroni przed usuwaniem cudzych wpisów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rm` · danaco-id-0336 · plik `references/kosz-wyjatki-i-przywracanie.md`
