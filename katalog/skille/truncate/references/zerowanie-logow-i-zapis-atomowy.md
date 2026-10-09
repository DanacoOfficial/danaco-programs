---
skill: truncate
danaco-id: danaco-id-0354
program: truncate
plik: references/zerowanie-logow-i-zapis-atomowy.md
temat: "Zerowanie pliku otwartego przez proces, trybu dopisywania, zapis atomowy zamiast ucinania, kosz i nakładka rm, decyzje kopiuj przenieś usuń"
---

# Zerowanie logów, zapis atomowy i bezpieczne operacje na plikach

**Kiedy czytać ten plik.** Sięgnij po niego, gdy chcesz wyzerować rosnący log bez restartu procesu, gdy proces czytający plik może zobaczyć go w połowie zapisu albo gdy zastanawiasz się, czy ucięcie, przeniesienie czy usunięcie jest właściwym ruchem. Fakty z rejestru (uutils coreutils 0.10, zweryfikowano 2026-10-01) i prób z 01.10.2026.

## Zerowanie logu: `truncate -s 0`

- `truncate -s 0 logi/aplikacja.log` ustawia rozmiar na zero, nie zmieniając i-węzła pliku.
- Proces, który ma plik otwarty, nadal pisze do tego samego pliku, więc nie trzeba go restartować.
- Sprawdzona próba: po `cp l.txt t.log` i `truncate -s 0 t.log` rozmiar wynosi 0 (`stat -c %s`).
- Ucięte dane znikają bez kosza. Przed zerowaniem ważnego logu zrób kopię, jeśli zatwierdzona automatyzacja lub plan zadania to przewiduje; w pozostałych przypadkach zeruj bez kopii.

### Pułapka: log otwarty bez trybu dopisywania

- Proces, który otworzył plik bez trybu dopisywania, pamięta pozycję zapisu.
- Po `truncate -s 0` jego następny zapis ląduje na starej pozycji, a plik zawiera „dziurę” zer do tego miejsca.
- Plik ma wtedy rozmiar większy niż nowa treść, choć dane są pod koniec.
- Procesy otwierające log w trybie dopisywania (`>>`) piszą zawsze na końcu, więc zerowanie jest dla nich bezpieczne.

Przykład z powłoki:

```
exec 3> log.txt
echo "linia" >&3
truncate -s 0 log.txt
echo "po" >&3
stat -c %s log.txt
```

Wynik to 9: pozycja zapisu została na 6 (po „linia”), więc po zerowaniu plik ma 6 bajtów zer i 3 bajty nowego tekstu. W trybie dopisywania (`exec 3>> log.txt`) ten sam przebieg daje 3.

## Przycinanie do określonej długości

- `truncate -s 3 plik` zostawia pierwsze trzy bajty pliku, resztę usuwa.
- Dla tekstu UTF-8 cięcie w bajtach może przeciąć wielobajtowy znak, więc przycinaj tekst z polskimi literami wierszami lub znakami innym narzędziem.
- Rozmiar większy niż obecny dopełnia plik zerami (plik rzadki, patrz `references/pliki-rzadkie-i-zajetosc.md`).

## Zapis atomowy zamiast ucinania

Gdy plik czyta inny proces (serwer WWW, inny agent), ucinanie i zapis w miejscu pokazuje czytelnikowi pusty lub urwany plik. Bezpieczny wzorzec:

```
tmp=$(mktemp "konfig.txt.XXXXXX")
printf 'nowa treść\n' > "$tmp" && chmod 644 "$tmp" && mv -f "$tmp" konfig.txt
```

- Plik tymczasowy leży w tym samym katalogu, więc na tym samym systemie plików.
- `mv` w obrębie systemu plików to zmiana nazwy: czytelnik widzi stary albo nowy plik, nigdy w połowie zapisany.
- Plik z `mktemp` ma prawa 600; ustaw docelowe przed `mv`.
- `mktemp` w `/tmp` i `mv` do `/danaco` nie jest atomowe, bo to kopia między systemami plików.
- Bezpośrednie `> konfig.txt` najpierw obcina plik do zera, tak samo jak `truncate -s 0`.

## Usuwanie: `rm` czy `truncate`

| Potrzeba | Narzędzie | Skutek |
|---|---|---|
| plik ma zniknąć | `rm` | na tym serwerze nakładka przenosi do kosza `/danaco-nexus/danaco-trash` (poza `$TMPDIR` i `/tmp`, gdzie kasuje od razu) |
| plik ma zostać pusty, proces go używa | `truncate -s 0` | dane znikają bez kosza, i-węzeł bez zmian |
| plik ma mieć zadany rozmiar | `truncate -s ROZMIAR` | dane poza rozmiarem znikają bez kosza |

`truncate` nie kasuje przez kosz. Do plików projektu, które mają zniknąć, użyj `rm`.

Zasady nadpisywania oraz pliki i katalogi tymczasowe opisuje `SKILL.md`, w rozdziale 5.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik po zerowaniu ma niezerowy rozmiar | proces pisze od starej pozycji | tryb dopisywania w procesie albo restart procesu |
| inny proces czyta pusty plik | zapis przez `>` lub `truncate` w miejscu | zapis atomowy |
| dane zniknęły bez śladu | `truncate` nie używa kosza | kopia przed zerowaniem, jeśli plan ją przewiduje |
| `mktemp` plik ma prawa 600 | domyślne prawa pliku tymczasowego | `chmod` przed `mv` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `truncate` · danaco-id-0354 · plik `references/zerowanie-logow-i-zapis-atomowy.md`
