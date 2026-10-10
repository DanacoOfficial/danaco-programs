---
name: wixl
description: "Buduje instalator Windows .msi z opisu WiX 3 (.wxs) na Linuksie (msitools 0.106): katalogi, komponenty, skróty, wpisy rejestru, MajorUpgrade, zmienne -D, architektura -a x64, fragmenty z drzewa plików (wixl-heat); ogląda i porównuje gotowe MSI (msiinfo, msiextract, msidiff, msidump). Używaj zawsze, gdy pada „zbuduj MSI”, „instalator do wdrożenia przez GPO”, „msiexec /qn”, „co jest w tym pliku MSI”, „porównaj dwie wersje instalatora”, „wixl zgłasza błąd”. Instalator .exe z kreatorem buduje makensis, test instalacji wine, podpis osslsigncode."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0917
  program: wixl
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.106"
---

# wixl

Kompilator plików WiX (XML, schemat `http://schemas.microsoft.com/wix/2006/wi`) do bazy Windows
Installer `.msi`, z pakietu msitools. Obsługuje podzbiór WiX 3 — wystarczający do instalatorów
programów, skrótów, rejestru i aktualizacji, bez własnego interfejsu (`UIRef`) i bez akcji
niestandardowych w DLL.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `wixl` → `/danaco-nexus/danaco-programs/bin/wixl` |
| wersja | `wixl --version` → `0.106` |
| opcje | `-o` plik wynikowy, `-a x86\|x64` architektura, `-D nazwa=wartość`, `-I` katalog dołączeń, `-E` tylko preprocesor, `-v` |
| aliasy (msitools) | `msiinfo` (suminfo, tables, export), `msiextract`, `msidiff`, `msidump`, `msibuild`, `msidb`, `wixl-heat` |
| czas | budowa małego MSI poniżej 1 s; `msiexec /i` pod Wine w nowym prefiksie ok. 70 s |

Kiedy co innego: instalator `.exe` z kreatorem i własnymi stronami — `makensis`; uruchomienie
instalacji — `wine msiexec`; podpis Authenticode — `osslsigncode`; kompilacja programu —
`x86_64-w64-mingw32-gcc`; paczka dla Linuksa — `nfpm`.

## Zasady pracy

1. Dla programu 64-bitowego podaj `-a x64`, katalog `ProgramFiles64Folder` i `Win64="yes"`
   w komponentach. Bez `-a x64` wixl buduje MSI z szablonem `Intel;1033` mimo `Win64="yes"` — bez
   ostrzeżenia.
2. `UpgradeCode` ustal raz na cały produkt i nie zmieniaj; `Product Id="*"` losuje nowy kod przy
   każdej budowie. Z `<MajorUpgrade/>` nowa wersja zastępuje starą zamiast instalować się obok.
3. `Guid="*"` w komponencie wylicza stały identyfikator ze ścieżki — wygodne i bezpieczne dla
   aktualizacji.
4. Wersję wstrzykuj z systemu budowy: `Version="$(var.Wersja)"` i `wixl -D Wersja=1.2.0`; brak
   zmiennej kończy budowę kodem 1 i komunikatem `Undefined variable var.Wersja`.
5. Atrybut `Source` w `<File>` jest względny wobec katalogu pliku `.wxs`, nie bieżącego katalogu
   (sprawdzone: `wixl ../faktury.wxs` znalazł `../faktury.exe`). Pliki z innego miejsca wskaż
   zmienną: `Source="$(var.Bin)/faktury.exe"` i `-D Bin=/ścieżka`.
6. Skrót z `RemoveFolder` wymaga w tym samym komponencie `RegistryValue` w `HKCU` z `KeyPath="yes"`
   (reguła Windows Installer dla zasobów użytkownika).
7. Dziennik `msiexec /l*v` pod Wine z językiem polskim zapisuje się w CP1250: czytaj
   `iconv -f cp1250 -t utf-8 inst.log`.

## Przepisy

### Budowa MSI i odczyt metadanych

```bash przepis
wixl --version
printf '#include <stdio.h>\nint main(void){puts("Faktury 1.0");return 0;}\n' > f.c
x86_64-w64-mingw32-gcc -O2 -o faktury.exe f.c
cp "$SKILL_DIR/assets/faktury.wxs" .
wixl -a x64 -D Wersja=1.2.0 -o faktury.msi faktury.wxs
msiinfo suminfo faktury.msi | grep -E 'Template|Application'
msiinfo export faktury.msi Property | tr -d '\r' | grep ProductVersion
# oczekiwane: 0.106
# oczekiwane: Template: x64;1033
# oczekiwane: Application: msitools 0.106
# oczekiwane: ProductVersion	1.2.0
```

`assets/faktury.wxs` ma program w `Program Files\Faktury`, skrót w menu Start, `MajorUpgrade`
i polski komunikat o próbie instalacji starszej wersji.

### Zawartość MSI bez instalowania

```bash przepis
printf 'int main(void){return 0;}\n' > f.c && x86_64-w64-mingw32-gcc -o faktury.exe f.c
cp "$SKILL_DIR/assets/faktury.wxs" . && wixl -a x64 -D Wersja=1.0.0 -o faktury.msi faktury.wxs
mkdir rozpakowane && msiextract -C rozpakowane faktury.msi > /dev/null
find rozpakowane -type f
msiinfo export faktury.msi Directory | tr -d '\r' | grep INSTALLDIR
# oczekiwane: rozpakowane/Faktury/faktury.exe
# oczekiwane: INSTALLDIR	ProgramFiles64Folder	Faktury
```

`msiinfo tables plik.msi` wypisuje tabele, `msiinfo export plik.msi <Tabela>` — ich zawartość
(`File`, `Component`, `Shortcut`, `Registry`, `Upgrade`).

### Brak zmiennej i porównanie dwóch wersji

```bash przepis
printf 'int main(void){return 0;}\n' > f.c && x86_64-w64-mingw32-gcc -o faktury.exe f.c
cp "$SKILL_DIR/assets/faktury.wxs" .
wixl -a x64 -o zle.msi faktury.wxs 2>&1 || echo "kod=$?"
wixl -a x64 -D Wersja=1.0.0 -o v1.msi faktury.wxs
wixl -a x64 -D Wersja=1.2.0 -o v2.msi faktury.wxs
msidiff v1.msi v2.msi | grep -E '^[-+]ProductVersion'
# oczekiwane: Undefined variable var.Wersja
# oczekiwane: kod=1
# oczekiwane: -ProductVersion	1.0.0
# oczekiwane: +ProductVersion	1.2.0
```

`msidiff` porównuje tabele i strumienie — przy przeglądzie wydania pokazuje, co naprawdę zmieniło
się w instalatorze (nowe pliki, wpisy rejestru, kody produktu).

### Fragment z drzewa plików (wixl-heat)

```bash przepis
mkdir -p dane/szablony && echo a > dane/cennik.csv && echo b > dane/szablony/faktura.html
find dane -type f | wixl-heat --prefix dane/ --directory-ref INSTALLDIR --component-group Dane --var var.Zrodlo > dane.wxs
grep -c '<File ' dane.wxs
grep -o 'ComponentGroup Id="Dane"' dane.wxs
# oczekiwane: 2
# oczekiwane: ComponentGroup Id="Dane"
```

Dołącz `dane.wxs` jako drugi plik wejściowy (`wixl -a x64 -D Zrodlo=dane … faktury.wxs dane.wxs`)
i dodaj `<ComponentGroupRef Id="Dane"/>` do `<Feature>` w głównym pliku.

### Instalacja i deinstalacja pod Wine

```bash przepis
# limit: 600
printf 'int main(void){return 0;}\n' > f.c && x86_64-w64-mingw32-gcc -o faktury.exe f.c
cp "$SKILL_DIR/assets/faktury.wxs" . && wixl -a x64 -D Wersja=1.2.0 -o faktury.msi faktury.wxs
export WINEPREFIX="$PWD/prefiks" WINEDEBUG=-all WINEDLLOVERRIDES="mscoree,mshtml="
trap 'wineserver -k 2> /dev/null || true' EXIT
timeout 400 env -u DISPLAY wine msiexec /i faktury.msi /qn /l*v inst.log > /dev/null 2>&1
ls "$WINEPREFIX/drive_c/Program Files/Faktury"
timeout 300 env -u DISPLAY wine msiexec /x faktury.msi /qn > /dev/null 2>&1
test -d "$WINEPREFIX/drive_c/Program Files/Faktury" || echo odinstalowano
# oczekiwane: faktury.exe
# oczekiwane: odinstalowano
```

Wine instaluje MSI łagodniej niż Windows — ostateczny test na maszynie `danaco-srodowisko windows`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| program w `Program Files (x86)` | brak `-a x64`, `ProgramFiles64Folder` albo `Win64="yes"` | wszystkie trzy |
| nowa wersja instaluje się obok starej | zmieniony `UpgradeCode` albo brak `MajorUpgrade` | stały `UpgradeCode`, `<MajorUpgrade/>` |
| `Undefined variable var.X` | brak `-D X=…` | podaj zmienną albo `<?define?>` w pliku |
| `parser error : attributes construct error` | błąd XML (np. niedomknięty cudzysłów) | `xmllint --noout plik.wxs` |
| element WiX ignorowany z ostrzeżeniem GLib | spoza podzbioru wixl (np. `Platform` w `Package`) | architektura przez `-a` |
| `Couldn't find file faktury.exe` | `Source` szukany obok pliku `.wxs` | plik obok `.wxs` albo zmienna `-D Bin=…` |
| krzaki w dzienniku `msiexec` | dziennik w CP1250 | `iconv -f cp1250` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/faktury.wxs` | gdy potrzebujesz wzorca 64-bitowego MSI: wersja z `-D`, skrót w menu Start, `MajorUpgrade`, polski komunikat |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wixl` · danaco-id-0917 · plik `SKILL.md`
