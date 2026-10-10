---
name: chromium-drzewo
description: "Zakłada projektowi drzewo budowy przeglądarki z wspólnych, czystych źródeł Chromium 154.0.8037.57 serwera (/danaco-nexus/danaco-programs/kod/chromium) przez twarde dowiązania: kilka MB zamiast dziesiątek GB, ok. 75 s, pliki źródeł należą do root, katalogi i stan gita do konta; --lista wypisuje wersje, --wersja wybiera wersję. Obok depot_tools (gclient, gn 2540, autoninja, siso) do gn gen i autoninja. Używaj zawsze, gdy trzeba zbudować przeglądarkę opartą na Chromium (Nexus One), założyć drzewo budowy dla nowego projektu, nałożyć poprawki projektu na Chromium albo gdy zapis do pliku drzewa kończy się „Brak dostępu”, także gdy użytkownik nie wymienia chromium-drzewo. Strony i testy w przeglądarce obsługują chrome i playwright, pakiet MSVC do budowy pod Windows msvc-pakiet-chromium."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: brak (źródła i twarde dowiązania tylko na danaco-nexus)"
metadata:
  danaco-id: danaco-id-0664
  program: chromium-drzewo
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "154.0.8037.57"
---

# chromium-drzewo

Skrypt Danaco: jedna czysta kopia źródeł Chromium dla wszystkich projektów, a każdy projekt dostaje
własne drzewo budowy z twardych dowiązań do tych plików. Projekt trzyma tylko swoje poprawki
i wyniki `out/`, nie własną kopię źródeł.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/chromium-drzewo` → `kod/chromium/chromium-drzewo` (bash) |
| źródła | `kod/chromium/154.0.8037.57/` — `.gclient`, `src/` bez `out/`, commit `73c14f6228`, właściciel root |
| narzędzia | `kod/chromium/depot_tools` (gclient, gn, autoninja, siso); `src/buildtools/linux64/gn` = gn 2540 |
| tworzenie | `sudo cp -al` (twarde dowiązania do plików roota wymagają roota), katalogi i pliki `.git/index`, `config`, `HEAD` przejmuje konto; ok. 75 s |
| ograniczenie | drzewo musi leżeć na tym samym systemie plików co `/danaco-nexus/danaco-programs` (`/dev/md5`, cały `/danaco-nexus`) |

## Kiedy chromium-drzewo, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| budowa przeglądarki opartej na Chromium | `chromium-drzewo`, potem `gn gen` i `autoninja` |
| pakiet MSVC i Windows SDK do budowy pod Windows | `msvc-pakiet-chromium` |
| otwieranie stron, zrzuty, testy E2E | `chrome`, `playwright` |
| nowa wersja źródeł Chromium | admin: `gclient sync --no-history` do `kod/chromium/<wersja>` |

## Zasady pracy

1. Drzewo zakładaj w katalogu projektu: `<projekt>/budowa/chromium`. Nie kopiuj źródeł do projektu.
2. Pliki drzewa są wspólne ze źródłami i należą do root: zapis w miejscu (`>>`, edytor zapisujący
   w miejscu, `sed -i` bez podmiany) kończy się „Brak dostępu” — to zabezpieczenie wspólnej kopii.
   Poprawki nakładaj narzędziami, które usuwają plik i tworzą nowy: `git apply`, `git checkout`,
   `install`, w Pythonie zapis do pliku tymczasowego i `Path.replace`.
3. W drzewie `core.trustctime=false` (kopiowana konfiguracja) — inaczej git po zmianie właściciela
   uznałby wszystkie pliki za zmienione, a `git apply --3way` zgłasza „nie pasuje do indeksu”.
4. Środowisko budowy: `PATH=/danaco-nexus/danaco-programs/kod/chromium/depot_tools:$PATH`,
   `DEPOT_TOOLS_UPDATE=0`, pamięci vpython, cipd i siso w katalogu konta albo projektu.
5. Na co dzień profil testowy; pełna budowa oficjalna (wszystkie rdzenie, godziny) wymaga zgody
   właściciela. `autoninja` ograniczaj `-j`, bo serwer jest współdzielony.

## Przepisy

### Dostępne wersje i wersja źródeł

```bash przepis
# opcja-spoza-pomocy: --lista — nagłówek skryptu kod/chromium/chromium-drzewo (program nie ma --help)
chromium-drzewo --lista
grep -E '^(MAJOR|PATCH)=' /danaco-nexus/danaco-programs/kod/chromium/154.0.8037.57/src/chrome/VERSION
# oczekiwane: 154.0.8037.57
# oczekiwane: MAJOR=154
# oczekiwane: PATCH=57
```

### gn z drzewa źródeł

```bash przepis
cd /danaco-nexus/danaco-programs/kod/chromium/154.0.8037.57/src
PATH=/danaco-nexus/danaco-programs/kod/chromium/depot_tools:$PATH DEPOT_TOOLS_UPDATE=0 gn --version
# oczekiwane: 2540 (150a9d6ba0aa)
```

`gn` z depot_tools szuka binarki w bieżącym checkoucie (`src/buildtools/linux64/gn`) — poza drzewem
zgłasza `Unable to find gn in your $PATH`.

### Kontrola argumentów przed utworzeniem

```bash przepis
# opcja-spoza-pomocy: --wersja — nagłówek skryptu kod/chromium/chromium-drzewo (program nie ma --help)
chromium-drzewo --wersja 1.0 nowe > wynik.txt 2>&1 || echo "kod=$?"
cat wynik.txt
mkdir -p istniejace/src
chromium-drzewo istniejace 2>&1 || true
# oczekiwane: kod=1
# oczekiwane: Brak źródeł Chromium 1.0 w /danaco-nexus/danaco-programs/kod/chromium
# oczekiwane: Drzewo już istnieje: istniejace/src
```

### Utworzenie drzewa i nałożenie poprawki

```bash przepis-bez-uruchomienia
# powód: wywołuje sudo cp -al na milionach plików (ok. 75 s) — poza zakresem przepisu uruchamianego
chromium-drzewo /danaco-nexus/danaco-projects/<projekt>/budowa/chromium
cd /danaco-nexus/danaco-projects/<projekt>/budowa/chromium/src
git apply "$KATALOG_POPRAWEK_PROJEKTU"/*.patch
echo x >> chrome/VERSION    # zapis w miejscu: Brak dostępu
```

Sprawdzone 10.10.2026: drzewo powstało w 76 s, `chrome/VERSION` miał 2 dowiązania i właściciela root,
`git status` był czysty, `git apply` podmienił plik (po nim właściciel konta, 1 dowiązanie, źródło
nietknięte), zapis `>>` dał „Brak dostępu”, `git checkout` przywrócił plik. Drzewo usuwa się zwykłym
`rm -rf` (konto jest właścicielem katalogów; źródła zostają).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Brak dostępu” przy zapisie do pliku drzewa | plik współdzielony ze źródłami, właściciel root | zapis przez podmianę (`git apply`, `install`, `Path.replace`) |
| `git apply --3way`: nie pasuje do indeksu | `core.trustctime` włączone | `git config core.trustctime false`, `git update-index --refresh` |
| `Invalid cross-device link` przy tworzeniu | cel na innym systemie plików | drzewo pod `/danaco-nexus` |
| `Unable to find gn in your $PATH` | `gn` uruchomione poza checkoutem | `cd <drzewo>/src` przed `gn` |
| depot_tools próbuje się aktualizować | brak `DEPOT_TOOLS_UPDATE=0` | ustaw zmienną w środowisku budowy |
| budowa zajmuje wszystkie rdzenie | domyślne `-j` autoninja | `autoninja -j 16 -C out/…` po uzgodnieniu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `chromium-drzewo` · danaco-id-0664 · plik `SKILL.md`
