---
skill: danaco-trash-fuse
danaco-id: danaco-id-0096
program: danaco-trash-fuse
plik: references/recovery-and-trash-layout.md
temat: "Układ kosza, nazwy wpisów, odnajdywanie i przywracanie skasowanych plików, różnice między koszem nakładki rm a koszem warstwy FUSE"
---

# Układ kosza i odzysk skasowanych plików

## Kiedy czytać ten plik

Czytaj go, gdy ktoś pyta, gdzie jest skasowany plik i jak go przywrócić, gdy trzeba odtworzyć drzewo katalogów
skasowane rekurencyjnie, albo gdy należy wyjaśnić, dlaczego dwa mechanizmy kosza dają różny układ wpisów.
Kosz opróżnia się codziennie z wpisów starszych niż doba, więc przywracaj od razu.

## Spis treści

1. Dwa układy kosza
2. Nazwa wpisu
3. Odnajdywanie wpisu
4. Przywracanie
5. Kasowanie rekurencyjne
6. Czego kosz nie obejmuje

## 1. Dwa układy kosza

| Mechanizm | Układ w koszu | Przykład |
|---|---|---|
| nakładka `/danaco-nexus/danaco-programs/bin/rm` | pełna ścieżka katalogu, w którym leżał plik | `/danaco-nexus/danaco-trash/danaco/nexus/projekt/src/<znacznik>_<nazwa>` |
| warstwa `danaco-trash-fuse` | pierwszy człon ścieżki względem punktu montażu (projekt) | `<kosz>/projekt-a/<znacznik>_<nazwa>` |

Plik leżący bezpośrednio w punkcie montażu warstwy FUSE trafia do `<kosz>/poza-projektami/`. To samo dzieje się,
gdy katalog projektu w koszu nie istnieje (fallback). Programu nie zakłada żadnego katalogu, więc gdy nie ma też
`poza-projektami`, kasowanie kończy się błędem `No such file or directory`, a plik zostaje w źródle.

## 2. Nazwa wpisu

Nazwa wpisu to `RRRR-MM-DDTGG-MM-SS-PID-LOSOWA_nazwa`, na przykład
`2026-10-01T23-22-54-3202831-88191_plik.txt`. Trzy skutki:

1. dwa pliki o tej samej nazwie skasowane osobno nie nadpiszą się w koszu;
2. konto sesyjne bez prawa odczytu katalogu kosza nie odgadnie łatwo nazwy pliku innej osoby;
3. kolejność chronologiczna jest czytelna z samej nazwy, bez sortowania po czasie modyfikacji.

Właściciel i prawa pliku zostają (to ten sam i-węzeł): w próbie plik konta `danaco-official` leżał w koszu jako `danaco-official`,
mimo że warstwa FUSE działała jako root.

## 3. Odnajdywanie wpisu

```bash
ls -lt /danaco-nexus/danaco-trash/danaco/nexus/projekt/src/ | head
find /danaco-nexus/danaco-trash -name '*_raport.pdf' -printf '%TY-%Tm-%Td %TH:%TM  %p\n' | sort
find /danaco-nexus/danaco-trash/projekt-a -name '*_plik.txt'
```

Pierwsze polecenie dotyczy kosza nakładki `rm` i sortuje od najnowszego, drugie szuka po nazwie w całym koszu,
trzecie przeszukuje kosz jednego projektu warstwy FUSE.

## 4. Przywracanie

Program nie ma polecenia „przywróć”: kosz to zwykły katalog na dysku, więc przywrócenie to `mv` z usunięciem
znacznika z nazwy. Zasady:

- użyj `mv -n`, żeby nie nadpisać istniejącego pliku;
- przy kilku wersjach tego samego pliku najnowszy znacznik to ostatnio skasowana wersja;
- skrypt `scripts/przywroc-z-kosza.sh KATALOG_KOSZA NAZWA CEL` robi to jednym poleceniem: wybiera najnowszy wpis
  `*_NAZWA`, nie nadpisuje istniejącego celu i zgłasza brak wpisu kodem 4.

```bash
mv -n "/danaco-nexus/danaco-trash/…/2026-10-01T23-22-54-3202831-88191_plik.txt" /sciezka/docelowa/plik.txt
```

## 5. Kasowanie rekurencyjne

Katalog skasowany przez nakładkę `rm -r` leży w koszu w całości, więc wystarczy jedno `mv`. Przez warstwę FUSE
kasowanie przebiega inaczej: `rmdir` na katalogu niepustym zwraca `ENOTEMPTY` i niczego nie przenosi, więc
`rm -r` kasuje element po elemencie. Najpierw każdy plik (`unlink`), potem puste katalogi od najgłębszego.
W koszu powstaje płaska lista wpisów z różnymi znacznikami czasu, a nie kopia drzewa. Drzewo trzeba odtworzyć z
nazw wpisów.

Przerwane w połowie rekurencyjne kasowanie zostawia katalog źródłowy częściowo opróżniony: część plików w
koszu, reszta na miejscu. Jest to zachowanie zwykłego systemu plików przy przerwanym `rm -r`.

## 6. Czego kosz nie obejmuje

- Zmiany nazwy i przeniesienia (`rename`, `mv`) nie są przechwytywane. Nadpisanie pliku przez `mv -f` albo
  wzorzec „zapisz nowy plik, potem `os.rename()` na miejsce starego” nie tworzy kopii w koszu. Kosz chroni przed
  kasowaniem, nie przed nadpisaniem; do tego służy `git` albo kopia zapasowa.
- Zapis i obcięcie (`write`, `truncate`) także nie trafiają do kosza.
- Pliki z `/tmp`, `/var/tmp`, `$TMPDIR` kont i kilku katalogów roboczych Nexusa nakładka `rm` kasuje od razu.
- Dopóki warstwa FUSE nie jest wdrożona, kosz obejmuje wyłącznie polecenie `rm` z `PATH`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-trash-fuse` · danaco-id-0096 · plik `references/recovery-and-trash-layout.md`
