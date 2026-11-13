---
skill: lilypond
danaco-id: danaco-id-0507
program: lilypond
plik: references/srodowisko-i-bezpieczenstwo.md
temat: "Środowisko lilypond na serwerze: nakładka fontconfig, pliki tymczasowe, plik .ly jako program, składanie obcych plików w bwrap, wydajność"
---

# Środowisko, bezpieczeństwo i wydajność

## Kiedy czytać ten plik

Czytaj go, gdy `lilypond` startuje wolno albo wypisuje setki komunikatów `Fontconfig error`, gdy plik `.ly` pochodzi od klienta
lub z internetu, gdy skład działa w piaskownicy bez zapisu do `/tmp`, albo gdy trzeba ocenić czas i pamięć przy dużej partii.
Wyniki pomiarów pochodzą z 29 września 2026 (przed zmianą nakładki) i z rejestru z 1 października 2026 (po zmianie).

## Spis treści

1. Nakładka i pamięć czcionek
2. Pliki tymczasowe
3. Plik .ly jest programem
4. Składanie obcych plików w bwrap
5. Wydajność

## 1. Nakładka i pamięć czcionek

LilyPond przy starcie sam ustawia `XDG_CACHE_HOME` na `/usr/share/lilypond/2.24.4`. Pokazuje to `lilypond --loglevel=DEBUG`
(`Setting XDG_CACHE_HOME to '/usr/share/lilypond/2.24.4'`). Zakłada, że w katalogu danych leży gotowa pamięć czcionek, ale w
pakiecie Debiana jej nie ma. Pozostałe katalogi pamięci też nie przyjmują zapisu: `/var/cache/fontconfig` należy do roota, a
`~/.fontconfig` nie powstanie, bo katalog domowy jest zamknięty. Skutek bez naprawy: przy każdym uruchomieniu fontconfig skanuje
wszystkie czcionki od nowa. W próbie zajęło to 10,3 s i wypisało 449 bloków `Fontconfig error: No writable cache directories`.

Naprawia to nakładka `/danaco-nexus/danaco-programs/bin/lilypond`. Gdy zmienna `FONTCONFIG_FILE` jest pusta, nakładka tworzy w katalogu
zapisu konta plik `lilypond/fonts.conf` z własnym `<cachedir>` (pamięć czcionek w `xdg/fontconfig` konta) i ustawia
`FONTCONFIG_FILE`. Po zmianie rejestr podaje skład pliku w 0,9 s i brak komunikatów fontconfig. Własny `FONTCONFIG_FILE`
ustawiony przed poleceniem ma pierwszeństwo. Katalog zapisu konta ustala wspólny skrypt nakładek: zwykle
`/danaco-nexus/danaco-cache/accounts/KONTO`, a w piaskownicy katalog zadania.

## 2. Pliki tymczasowe

- Pośrednie pliki składu: `$TMPDIR/lilypond-tmp-NNN` (PostScript), `$TMPDIR/gs_XXXX` (Ghostscript) oraz `lilypond-tmp-NNN.pdf` w
  katalogu wyniku. Po udanym składzie wszystko jest usuwane.
- `TMPDIR` musi być zapisywalny, co ma znaczenie w piaskownicy (punkt 4).
- Wyniki zapisuj w katalogu projektu, nie w katalogu domowym.

## 3. Plik .ly jest programem

Plik `.ly` może wykonać dowolny kod Scheme, także polecenia systemowe. Próba z linią `#(system "echo KOD_WYKONANY > wykonano.txt")`
utworzyła plik. Tryb bezpieczny usunięto: `lilypond -dsafe` kończy się błędem
`fatal error: Due to security vulnerabilities deemed unfixable by the developers, LilyPond's safe mode was removed in version 2.23.12`
(kod 1). Opcja `-j` (chroot) wymaga roota. Wniosek: obcych plików `.ly`, na przykład od klienta lub z internetu, nie składaj bez
piaskownicy.

Przed składem obcego pliku przeczytaj go i wyszukaj wywołania `system`, ale sama lektura nie zastępuje piaskownicy.

## 4. Składanie obcych plików w bwrap

```bash
mkdir -p wynik
bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --setenv TMPDIR /tmp \
  --bind "$PWD/wynik" "$PWD/wynik" --unshare-all --die-with-parent \
  lilypond -s -o "$PWD/wynik/obcy" "$PWD/obcy.ly"
```

Plik testowy próbował zapisać poza `wynik/`. Skończyło się komunikatem `cannot create …/poza.txt: Read-only file system`, a skład
przeszedł w 0,97 s (PDF 41 207 B). Ważne szczegóły:

- bez `--setenv TMPDIR /tmp` skład się nie udał, bo `TMPDIR` był tylko do odczytu;
- `--unshare-all` odcina też sieć;
- pamięć czcionek musi już istnieć, bo w piaskownicy jest tylko do odczytu;
- po składzie sprawdź, że w `wynik/` są tylko oczekiwane pliki.

## 5. Wydajność

- Pojedynczy skład trwa około 1 s przy poprawnie ustawionej pamięci czcionek.
- Wiele plików składaj jednym wywołaniem z `-djob-count=N`: 8 plików zajęło 1,08 s zamiast 7,21 s w pętli.
- Backend `cairo` był najszybszy (1,02 s) i dał najmniejszy PDF (38 921 B). Domyślny `ps` przez Ghostscript jest najlepiej sprawdzony;
  przy druku porównaj oba wyniki.
- Rozdzielczość PNG prawie nie zmienia czasu (1,05 s przy 300 dpi), ale zwiększa plik.
- Duże partytury orkiestrowe liczą się dłużej. Pojedynczy proces zajmował około 137 MB pamięci, więc `nice` przy pracy wsadowej
  wystarcza.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lilypond` · danaco-id-0507 · plik `references/srodowisko-i-bezpieczenstwo.md`
