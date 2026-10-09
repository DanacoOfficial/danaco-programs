---
skill: find
danaco-id: danaco-id-0269
program: find
plik: references/usuwanie-potoki-i-wydajnosc.md
temat: "Bezpieczne usuwanie (kosz, -delete), potoki z xargs, dowiązania, wydajność względem fd, który find jest używany"
---

# Usuwanie, potoki i wydajność

## Kiedy czytać ten plik

Czytaj go przed każdym usuwaniem plików poleceniem `find`, gdy przekazujesz listę plików dalej (`xargs`),
gdy nazwy mogą zawierać spacje, gdy `find` jest wolny na dużym drzewie albo gdy nie masz pewności, który
program `find` faktycznie działa w danym kontekście.

## Który find działa

Rejestr opisuje `find` jako GNU findutils 4.10 (`/usr/bin/find --version` zwraca
`find (GNU findutils) 4.10.0`). W niektórych sesjach interaktywnych polecenie `find` bywa podstawione funkcją
powłoki wywołującą `bfs` (przeszukiwanie wszerz, składniowo zgodne z GNU find). Dla zwykłych zadań (nazwa,
typ, rozmiar, czas, `-exec`) oba działają tak samo. Gdy skrypt zależy od niuansu specyficznego dla GNU,
wywołuj `/usr/bin/find` pełną ścieżką.

## Usuwanie: -delete omija kosz

Na serwerze `rm` jest podstawione i przenosi usuwane pliki do kosza `/danaco-nexus/danaco-trash`. `find ... -delete`
kasuje natomiast trwale: to wywołanie systemowe `unlink()` w samym `find`, a nie uruchomienie zewnętrznego
`rm`. Sprawdzone testem: plik skasowany przez `-delete` nie pojawił się w `/danaco-nexus/danaco-trash`.

| Sposób | Skutek |
|---|---|
| `find ... -delete` | usuwa trwale, z pominięciem kosza |
| `find ... -exec rm {} +` | `rm` przenosi pliki do kosza `/danaco-nexus/danaco-trash` |
| `find ... -print0 \| xargs -0 rm --` | to samo, bezpieczne dla nazw ze spacjami |

Zasady:

1. Najpierw `-print`, sprawdź listę, dopiero potem akcja usuwania. Pomyłka w kryteriach plus akcja usuwania to
   najkosztowniejszy błąd.
2. Do usuwania odwracalnego używaj `-exec rm {} +`, nie `-delete`.
3. `-delete` stosuj świadomie, gdy kosz szkodzi (duże pliki tymczasowe) albo gdy praca odbywa się w katalogu
   zadania, który i tak znika.
4. W `run_program` katalog roboczy znika po zadaniu, więc `-delete` tam jest nieszkodliwe.
5. Katalog tylko do odczytu (na przykład `/danaco-nexus/danaco-programs`) odrzuci `-delete` i `-exec rm` błędem uprawnień.

## Potoki i nazwy ze spacjami

`-print0` wypisuje ścieżki oddzielone znakiem NUL i jest jedynym w pełni bezpiecznym sposobem przekazania listy
plików dalej, gdy nazwy mogą zawierać spacje, cudzysłowy, a nawet nowe linie:

```bash
find drzewo -name "*.txt" -print0 | xargs -0 -n1 basename
find drzewo -type f -print0 | xargs -0 grep -l wzorzec
find drzewo -type f -exec sha256sum {} + | sort
```

Pierwszy przykład traktuje `plik ze spacja.txt` jako jedną ścieżkę. Drugi łączy filtr po metadanych z filtrem
po treści. Trzeci liczy sumy kontrolne zbioru plików w jednym poleceniu (duplikaty: `sort | uniq -c`).

## Dowiązania symboliczne

Domyślnie `find` nie podąża za dowiązaniami: `-type l` znajdzie samo dowiązanie, nie cel. Opcja `-L` podąża
za dowiązaniami, ale może wpaść w pętlę na dowiązaniach cyklicznych albo zejść w bardzo duży katalog
docelowy. Używaj `-L` świadomie.

## Wydajność

| Przypadek | Wynik |
|---|---|
| 5000 małych plików w 50 katalogach | `find` 0,002 s, `fd` 0,017 s |
| `-exec program {} \;` na wielu plikach | wolne: osobny proces dla każdego pliku |
| `-exec program {} +` | grupuje; mniej procesów |

Na małym drzewie `find` bywa szybszy niż `fd`, bo narzut uruchomienia wątków `fd` przeważa. Na dużych
drzewach (dziesiątki i setki tysięcy plików) `fd` zwykle wygrywa dzięki równoległości i domyślnemu pomijaniu
`.git` i plików z `.gitignore`. Do samego szukania po nazwie wybierz `fd`, do treści `rg`. `find` zostaw na
złożone kryteria (rozmiar, czas, prawa, właściciel) połączone z akcją.

## Błędy dostępu

Komunikaty „Permission denied” zaśmiecają wynik, gdy `find` trafia na katalogi bez uprawnień. Przekieruj
stderr (`2>/dev/null`) albo zawęź punkt startu i `-maxdepth`.

## Bardzo duże zbiory

`-exec program {} +` na tysiącach dużych plików może uruchomić program z ogromną listą argumentów. `xargs` ma
wbudowany limit długości wiersza poleceń i dzieli listę na partie przewidywalnie, więc dla bardzo dużych
zbiorów preferuj `find -print0 | xargs -0`.

## Pliki tymczasowe

`find` sam nie tworzy plików. Listy i wyniki (`-printf > plik`) zapisuj w `$TMPDIR` (czyli
`/danaco-nexus/danaco-cache/konta/<konto>/tmp`), nie w katalogu domowym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `find` · danaco-id-0269 · plik `references/usuwanie-potoki-i-wydajnosc.md`
