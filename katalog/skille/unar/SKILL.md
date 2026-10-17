---
name: unar
description: "Rozpakowuje archiwa, z którymi zawodzą unzip i 7z: RAR (7z na tym serwerze nie ma kodeka RAR), LZH, ARJ, StuffIt, stare ZIP z nazwami w stronie kodowej DOS lub Windows (unar 1.10.8, silnik XADMaster; lsar listuje zawartość). Opcje: -o katalog, -e kodowanie nazw (CP852, CP1250), -f, -r, -s przy kolizjach, -D bez katalogu opakowującego, -p hasło; lsar -j daje listę w JSON. Używaj, gdy klient przysłał archiwum RAR albo nietypowe, gdy nazwy plików po rozpakowaniu mają krzaki, gdy trzeba sprawdzić, czy plik w ogóle jest archiwum. Zwykłe ZIP rozpakowuje unzip, 7z i ZIP z AES 7z, tar.gz i tar.zst tar."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (unar, lsar); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0356
  program: unar
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.10.8"
---

# unar

`unar` 1.10.8 (pakiet Ubuntu w `/danaco-nexus/danaco-programs/dokumenty/unar`) rozpakowuje, `lsar` z tego
samego pakietu listuje bez rozpakowania. Opcje mają postać z jednym myślnikiem (`-o`, `-e`,
`-output-directory`).

## Kiedy użyć, a kiedy innego programu

- RAR, LZH, ARJ, StuffIt, ZIP z nazwami w CP852/CP1250, plik o niepewnym formacie: `unar`/`lsar`.
- Zwykły ZIP: `unzip`; 7z i ZIP szyfrowany AES: `7z`; `.tar.*`: `tar`.
- Obsługa RAR5 nie była sprawdzona na serwerze (brak próbki) — przy błędzie zgłoś plik i jego `file`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-o KATALOG` | katalog docelowy (bez niego — bieżący) |
| `-e CP852` | kodowanie nazw (`-e list` — dostępne kodowania) |
| `-f` / `-r` / `-s` | przy kolizji: nadpisz / zmień nazwę / pomiń |
| `-D` / `-d` | nigdy / zawsze katalog opakowujący |
| `-p HASŁO` | hasło archiwum |
| `-nr` | nie rozpakowuj archiwów zagnieżdżonych (np. `.tar` w `.gz`) |
| `-q` | cicho |
| `lsar -j` | lista w JSON (`lsarContents[].XADFileName`, `XADFileSize`) |

## Pułapki

- **Katalog opakowujący:** archiwum z kilkoma elementami w korzeniu ląduje w `KATALOG/nazwa-archiwum/`;
  z jednym elementem — bez dodatkowego poziomu. `-D` wyłącza opakowanie.
- **Kolizje nazw w skrypcie:** bez `-f`/`-r`/`-s` program pyta albo pomija plik — wybieraj jawnie.
- **Autodetekcja kodowania myli się** dla ZIP z Windows (CP852): bez `-e` nazwy są błędne; sprawdź
  `lsar -e CP852 archiwum`, potem rozpakuj z tym samym `-e`.
- **Format jest rozpoznawany po treści, nie po rozszerzeniu** — `Couldn't recognize the archive format`,
  kod 1; `lsar` jest tanią kontrolą przed przetwarzaniem.
- Hasło w `-p` widać w liście procesów; archiwa klienta rozpakowuj do pustego katalogu w `$TMPDIR`.

## Przepisy

### Lista, JSON i rozpakowanie z katalogiem opakowującym

```bash przepis
mkdir -p src/kat && echo a > "src/Żółw.txt" && echo b > src/kat/b.txt && (cd src && zip -qr ../a.zip .)
lsar a.zip
lsar -j a.zip | python3 -c "import json,sys; print(len(json.load(sys.stdin)['lsarContents']))"
unar -q -o wynik a.zip && find wynik -name b.txt
# oczekiwane: Żółw.txt
# oczekiwane: 3
# oczekiwane: wynik/a/kat/b.txt
```

### Nazwy z archiwum Windows w CP852

```bash przepis
mkdir win && (cd win && python3 -c "open('Zażółć.txt'.encode('cp852'),'wb').write(b'x')" && LC_ALL=C zip -q ../win.zip *)
unar -q -D -e CP852 -o cel win.zip
ls cel
# oczekiwane: Zażółć.txt
```

### Plik, który nie jest archiwum

```bash przepis
echo "to nie archiwum" > lewe.zip
lsar lewe.zip >/dev/null 2>&1 || echo nierozpoznane
unar -o x lewe.zip 2>&1 || echo "kod=$?"
# oczekiwane: nierozpoznane
# oczekiwane: Couldn't recognize the archive format
# oczekiwane: kod=1
```

### RAR od klienta

```bash przepis-bez-uruchomienia
# powód: na serwerze nie ma narzędzia tworzącego archiwa RAR ani próbki RAR do przepisu
lsar faktury.rar
unar -f -o "$TMPDIR/faktury" faktury.rar
```

## Aliasy

`lsar` — lista zawartości archiwum (ten sam pakiet i silnik).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unar` · danaco-id-0356 · plik `SKILL.md`
