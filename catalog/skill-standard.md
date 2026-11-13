<!-- Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official -->
# Standard skilli i opisów katalogu programów Danaco

Wiążący wzór paczek skilli w `catalog/skills/` i opisów w rejestrze (standard 2, decyzja właściciela
z 10.10.2026). Metoda budowy paczki: skill-creator (Anthropic), kopia w
`/danaco-nexus/danaco-programs/agents/skill-creator/app/SKILL.md`. Kontrola: `danaco-skill-test`
(paczka) i `danaco-descriptions-test` (opisy w rejestrze i `categories.json`). Paczka albo opis, który nie
przechodzi kontroli, nie trafia do gałęzi `main` repozytorium `DanacoGroup/danaco-programs`.

## 1. Trzy poziomy informacji dla modelu

| Poziom | Gdzie | Narzędzie MCP | Długość | Treść |
|---|---|---|---|---|
| dziedzina | `catalog/categories.json` | definicja narzędzia, `dzialy` | 450–500 znaków | co obejmuje dziedzina, kiedy obowiązkowo użyć jej programów (z przykładami programów), polecenie pobrania wykazu narzędziem `lista` |
| program w wykazie | `krotki_opis` wpisu | `lista` | 450–500 znaków | co program robi, czym się wyróżnia, kiedy go wybrać, a kiedy sąsiedni program |
| program w pełni | `opis_szczegolowy` wpisu + paczka skilla | `opis` | 1200–3000 znaków + paczka | stały układ sekcji (rozdział „Opisy w rejestrze”) i cała paczka `skills/<nazwa>/` |

Każdy z tych tekstów: po polsku z polskimi znakami, bez emoji, bez nazwy programu jako pierwszego
słowa, bez reklamy i bez zapisów licencyjnych (rozdział „Zapisy licencyjne”). `krotki_opis` i opis dziedziny w jednym wierszu.

## 2. Jedna paczka na program

- Każdy program z rejestru ma **własną paczkę** `catalog/skills/<nazwa>/`. Paczek wspólnych dla
  kilku programów nie ma; dotychczasowe wspólne paczki są materiałem źródłowym i znikają po przepisaniu
  wszystkich ich programów.
- `<nazwa>` = nazwa polecenia w zapisie wymaganym przez skill-creator (małe litery, cyfry, myślniki):
  małe litery, `+` → `plus`, każdy ciąg innych znaków → `-`, bez myślnika na początku i końcu
  (`pg_dump` → `pg-dump`, `MP4Box` → `mp4box`, `hfuzz-g++` → `hfuzz-gplusplus`). Funkcja:
  `nazwa_skilla` w `build_index.py`.
- Polecenia z `catalog/aliases.json` (aliasy, wersje, polecenia pakietu) nie mają własnych paczek —
  opisuje je paczka pozycji głównej.
- Pole `skill` wpisu = nazwa paczki; frontmatter `name` = nazwa katalogu paczki.
- Maszyny wirtualne: paczki `maszyna-<strefa>` i wspólna `maszyny-wirtualne` (bez zmian).

## 3. Budowa paczki (skill-creator)

```
<nazwa>/
├── SKILL.md            rdzeń: frontmatter + instrukcja, najwyżej 500 wierszy
├── references/*.md     opcjonalnie: tematy czytane na żądanie (pełne opcje, scenariusze, integracje)
├── scripts/            opcjonalnie: gotowe, przetestowane skrypty powtarzalnej logiki
└── assets/             opcjonalnie: szablony i pliki wzorcowe (do 1 MB każdy)
```

- Objętość paczki wynika z programu według metody skill-creatora (decyzja właściciela z 10.10.2026).
  Są dwie klasy programów w paczce, a w rejestrze trzy klasy dla hooka obowiązku opisu (podstawowe, złożone
  z `"skill_required": true` — hook odrzuca uruchomienie do czasu odczytu skilla, pole wyklucza się z
  `skill_optional` — oraz maszyny wirtualne; opis pól: `README.md`, sekcja „Wpis”):
  1. **Proste polecenia** o oczywistym działaniu (`ls`, `cat`, `wc`, `sort` i podobne), dla których
     obowiązkowe czytanie skilla tylko zużywa tokeny: wpis ma `"skill_opcjonalny": true`, a każda pułapka
     tej konfiguracji serwera (nakładka, zmienna, zamknięty `~`, kosz, ścieżki) jest w `opis_szczegolowy`
     i w skrócie w `krotki_opis` — opis czyta każdy agent, więc wiedza nie może zostać tylko w paczce.
  2. **Programy, przy których skill podnosi wynik agenta** — w szczególności specjalistyczne programy do
     budowania i tworzenia artefaktów oraz pracy kreatywnej i specjalistycznej (strony i aplikacje, grafika,
     3D, dźwięk i muzyka, wideo, dokumenty, dane, bezpieczeństwo, wdrożenia). Paczka ma pełny zakres
     skill-creatora: `SKILL.md` do 500 wierszy jako mapa, a wiedza rozłożona na pliki o konkretnym
     przeznaczeniu — `references/` (tematy: opcje, scenariusze, integracje, diagnoza, receptury jakości),
     `scripts/` (przetestowana powtarzalna logika), `assets/` (szablony, pliki wzorcowe, presety). Minimum
     liczby plików nie istnieje, bo wynika z programu: program o szerokim zastosowaniu (Blender, FFmpeg,
     ComfyUI, Next.js, Inkscape, DAW) ma paczkę rzędu kilkunastu do kilkudziesięciu plików; paczka
     złożona z samego `SKILL.md` jest w tej klasie niezgodna.
  Między tymi klasami są programy wąskie i proste (np. warstwa kosza `danaco-trash-fuse`), których nie da
  się rozwinąć w dodatkowe pliki bez wypełniaczy — mają jeden `SKILL.md` i to jest zgodne. Klasę ocenia się
  dla każdego programu osobno pytaniem: czy dodatkowy plik da agentowi umiejętność, której nie ma bez niego?
  Różnica skali: skill obsługi architektury aplikacji w Go to kilkanaście plików, skill `danaco-trash-fuse`
  — jeden.
- Treść bez wypełniaczy i bez powtórzeń między plikami; każdy plik ma wyraźne przeznaczenie.
- **Programy kreatywne** (grafika, obraz, 3D, wideo, dźwięk, strony i interfejsy; decyzja właściciela z
  10.10.2026): paczka buduje kreatywność agenta, nie tylko obsługę programu — zawiera etap koncepcji
  właściwy dla programu (idea przed wykonaniem, kierunki różniące się ideą, test koncepcji, banały
  dziedziny do ominięcia) i przykłady, w których wynik wynika z idei. Ogólna metoda: skill zarządzany
  `myslenie-koncepcyjne`.
- **Programy wiodące** (decyzja właściciela z 10.10.2026): w każdej dziedzinie 3 najlepsze programy, jeden
  z nich domyślny, mają paczki-treningi — nie omówienie programu, lecz materiał, który podnosi umiejętności
  agenta (przepływ pracy, kryteria jakości z progami, typowe błędy agenta z poprawkami, rozpracowane
  przykłady, skrypty kontroli wyniku, wzorce w `assets/`), zwykle kilkanaście plików. Pierwszeństwo mają
  programy jakości wizualnej (strony, interfejsy aplikacji, grafika, obrazy, identyfikacja), gdzie model
  jest najsłabszy; ich przykłady są sprawdzane zrzutem ekranu i oglądane. Wykaz:
  `/danaco-nexus/danaco-projects/przebudowa-katalogu-programow/docs/wznowienie-2026-10-10/wiodace.tsv`,
  instrukcja budowy: `brief-wiodace.md` w tym samym katalogu.
- Progresywne ujawnianie: `SKILL.md` mówi, co i kiedy czytać dalej. Każdy plik z `references/`,
  `scripts/` i `assets/` jest wymieniony w `SKILL.md` (sekcja „Pliki paczki”) z jednym zdaniem,
  kiedy po niego sięgnąć. Każdy plik `references/*.md` zaczyna się akapitem „Kiedy czytać ten plik”,
  a dłuższy niż 300 wierszy ma spis treści.
- Kod dłuższy niż 15 wierszy albo używany więcej niż raz leży w `scripts/` i jest wywoływany przez
  `$SKILL_DIR/scripts/<nazwa>`. Skrypty przechodzą `style_guard.py` (wywołuje go `danaco-skill-test`).
- Paczka jest samowystarczalna: nie odwołuje się do katalogów innych paczek.
- Zakazane w paczce: katalogi `proby/`, `examples/`, `evals/`, `__pycache__`, `node_modules`;
  pliki `README.md`, `CHANGELOG.md`, kopie (`*.bak`, `*-old`, `*.orig`), wyniki prób; drugi `SKILL.md`.

## 4. Frontmatter `SKILL.md`

```yaml
---
name: ffmpeg
description: "Koduje, tnie i przetwarza wideo i dźwięk (FFmpeg 9: AV1, H.264, filtry, napisy). Używaj zawsze, gdy zadanie dotyczy konwersji, cięcia, skalowania, kompresji albo analizy pliku wideo lub audio, także gdy użytkownik nie wymienia FFmpeg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0412
  program: ffmpeg
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "9.0"
---
```

- `license` ma dokładnie postać z wzoru wyżej (licencja Danaco na treść paczki) — bez nazwy programu,
  identyfikatora jego licencji i dopisków; `danaco-skill-test` odrzuca każdą inną postać.
- Klucze najwyższego poziomu tylko z listy skill-creator: `name`, `description`, `license`,
  `compatibility`, `metadata`, `allowed-tools`. Pola Danaco wyłącznie w `metadata`
  (`danaco-id` z `indexes.json`, `program`, `dziedzina` = `dzial` wpisu, `plik`).
- `description` to wyzwalacz: w jednym wierszu, w cudzysłowie, 200–1024 znaki, bez `<` i `>`;
  mówi, co program robi i **kiedy** go użyć (słowa zleceń, sytuacje), stanowczo, żeby skill nie był
  pomijany. Czytnik MCP czyta frontmatter wierszami — bloki `>-` i `|` są zabronione.
- Program, którego żadnego przepisu nie da się uruchomić na serwerze (urządzenie, GPU, konto
  zewnętrzne, okno), ma w `metadata` pole `przepisy: bez-uruchomienia`.

## 5. Nagłówki i stopki pozostałych plików

`references/*.md` zaczynają się nagłówkiem YAML:

```yaml
---
skill: ffmpeg
danaco-id: danaco-id-0412
program: ffmpeg
plik: references/filtry.md
temat: "Filtry wideo i audio: graf filtrów, skalowanie, nakładki, normalizacja"
---
```

Skrypty mają te same pola (`skill`, `danaco-id`, `program`, `plik`) w komentarzu w pierwszych
wierszach. Każdy plik `.md` kończy się stopką; skrypt kończy się jednym wierszem licencji Danaco jako komentarzem
(identyfikacja skilla jest w nagłówku, a krótkie skrypty inaczej przekraczają limit udziału komentarzy):

```markdown
---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-0412 · plik `SKILL.md`
```

## 6. Przepisy uruchamialne

Przepis to blok kodu, który `danaco-skill-test` uruchamia i sprawdza:

````markdown
```bash przepis
ffmpeg -hide_banner -f lavfi -i testsrc=duration=2:size=320x240:rate=25 -c:v libx264 wynik.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 wynik.mp4
# oczekiwane: 2.0
```
````

- Każdy przepis ma co najmniej jeden wiersz `# oczekiwane: <tekst>`; `<tekst>` musi wystąpić
  w wyjściu, a kod wyjścia bloku musi być 0.
- Uruchamiany w pustym katalogu tymczasowym; `SKILL_DIR` wskazuje katalog paczki. Dane wejściowe
  przepis tworzy sam (generator, heredoc, plik z `assets/`). Limit 180 s, `# limit: <s>` do 900 s.
- Zakazane w przepisie uruchamianym: `sudo`, `systemctl`, `git push`, zapis do `/etc`, `/usr`
  i katalogu programów, usuwanie poza katalogiem przepisu, uruchamianie maszyn wirtualnych.
- Proces uruchomiony w tle (serwer podglądu, usługa próbna) ma `timeout` albo zamknięcie w `trap … EXIT`;
  proces, który przeżyje przepis i trzyma jego wyjście, zawiesza `danaco-skill-test`.
- Polecenie niesprawdzalne na serwerze oznacza się i uzasadnia:

````markdown
```bash przepis-bez-uruchomienia
# powód: wymaga tokenu klienta CEIDG_TOKEN
api-pl ceidg --nip 5250001009
```
````

- Paczka ma **co najmniej 3 przepisy uruchamiane i wszystkie przechodzą**. Wyjątek: paczka
  z `metadata.przepisy: bez-uruchomienia` ma co najmniej 3 przepisy bez uruchomienia z powodem.
- Bloki `bash` bez znacznika są ilustracją. Opcję (`--opcja`), której nie ma w pomocy programu,
  test zgłasza jako ostrzeżenie; źródło spoza pomocy: `# opcja-spoza-pomocy: --opcja — źródło`.

## 7. Opisy w rejestrze

Wpis przepisany według tego standardu ma pole `"standard": 2`. Wtedy:

- `krotki_opis` — 450–500 znaków, jeden wiersz (rozdział „Trzy poziomy informacji dla modelu”);
- `opis_szczegolowy` — 1200–3000 znaków, wiersze w stałym układzie sekcji, każda od początku wiersza,
  w tej kolejności:

```
Do czego: …
Kiedy używać: …
Kiedy nie używać: …                     (wskazuje programy zamienne)
Wejście i wyjście: …                    (opcjonalnie)
Wywołanie (przykład): …
Test działania: `…` — wynik weryfikacji RRRR-MM-DD: …
Pułapki:
- …
Powiązane programy: …
Aliasy: …                               (opcjonalnie, gdy aliases.json wskazuje ten program)
Pełna instrukcja: skill <nazwa> — /danaco-nexus/danaco-programs/catalog/skills/<nazwa>/SKILL.md
```

- `skill` = własna paczka programu (rozdział „Jedna paczka na program”).
- Pola `opis_wykaz` i `opis_pelny` są wycofane (10.10.2026); narzędzie `lista` pokazuje `krotki_opis`.

Okres przejściowy: wpis bez pola `standard` zachowuje stare długości (`krotki_opis` 15–500,
`opis_szczegolowy` 300–8000) i nie jest sprawdzany pod kątem układu; `build_index.py` podaje liczbę
wpisów przepisanych. Pole `standard` ustawia się dopiero wtedy, gdy wpis i paczka spełniają ten
standard — schemat sprawdza wtedy długości, a `build_index.py` układ sekcji i nazwę paczki.

## 8. Zapis do rejestru

Wyłącznie przez `danaco-registry` (`catalog/entry.py`): blokada `catalog/.registry-lock`, kontrola
zmienianego wpisu według schematu i standardu, zapis atomowy. Plik jest wczytywany pod blokadą, więc
kilku agentów może równolegle zmieniać różne wpisy tego samego pliku (`registry/kod.json`).

```
danaco-registry pokaz <polecenie>
danaco-registry zastap <wpis.json>                 cały wpis (polecenie, id, dzial bez zmian)
danaco-registry ustaw <polecenie> <pole> <wartość> [--json]
danaco-registry usun-pole <polecenie> <pole>
```

Po zmianach: `flock /danaco-nexus/danaco-programs/catalog/.registry-lock python3
/danaco-nexus/danaco-programs/catalog/build_index.py --sprawdz` (kod 0).

## 9. Treść

- Język polski z polskimi znakami; nazwy poleceń, opcji, plików i kod w oryginale.
- Bez emoji, wymyślonych nazw, tekstu zastępczego (`TODO`, `lorem`, „…reszta”) i liczenia aplikacji
  platformy („trzy aplikacje”).
- Wersje, ścieżki, opcje i wyniki sprawdzone na serwerze (pomoc programu, uruchomienie), nie z pamięci.
- Forma rozkazująca, wyjaśnienie „dlaczego” zamiast samych zakazów (skill-creator, „Writing Style”).

## 10. Zapisy licencyjne

Decyzja właściciela z 10.10.2026. Jedynym zapisem licencyjnym w katalogu (paczki skilli, wpisy rejestru,
opisy dziedzin) jest licencja Danaco na treść: pole `license` w `SKILL.md` (rozdział „Frontmatter `SKILL.md`”) i stopka plików
(rozdział „Nagłówki i stopki pozostałych plików”).

- Nie piszesz o licencji programu, modelu, wag, biblioteki, zależności, danych ani zasobu — także
  neutralnie (`MIT`, `Apache-2.0`, `GPL`, „wolne komercyjnie”), w tabelach, nawiasach i opisach.
- Nie piszesz ostrzeżeń ani zakazów użycia opartych na licencji („niekomercyjne”, „research only”,
  „sprawdź licencję przed użyciem komercyjnym”, znaczniki `[NIEKOMERCYJNE]`, `[SA]`).
- Paczka nie ma sekcji „Licencja”, „Licencje”, „Licencja programu” ani plików poświęconych licencjom.
- Licencja nie decyduje o domyślnym wyborze ani o zaleceniu programu, modelu czy zasobu.
- Funkcji programu istniejącej tylko z powodu licencji (filtr `--komercyjne`, `--licencja`, plik
  licencji obok eksportu) nie opisujesz ani nie zalecasz; kod programu zostaje bez zmian.
- Nazwy pól, opcji i plików w blokach kodu i w kodzie w wierszu (`license = "…"`, `--licenses`, `LICENSE`)
  są składnią, nie adnotacją. Komentarz w bloku kodu (`# …`, poza wierszami `# oczekiwane:`) jest prozą:
  bez identyfikatorów licencji. Polskich słów „licencja” i „(nie)komercyjny” nie używasz nigdzie, także w kodzie.

Jedyny wyjątek (kontrola go nie sprawdza): programy wyszukiwania i pobierania zdjęć stockowych —
licencja i atrybucja zdjęcia to dane wyniku (decyzja właściciela: licencja zdjęć stockowych, nie innych
zasobów): `szukaj-zdjec`, `zdjecia-szukaj`, `stock-szukaj` i `wyszukiwanie-zasobow-cc0-i-stock` (w części
zdjęć i obrazów), `pixabay`, `klienci-zewnetrznych-api-obrazu`, a także `europeana` i `muzea-cc0` jako
źródła zdjęć z kolekcji otwartych, traktowane jak zdjęcia stockowe. Programy badające licencje kodu
nie mają wyjątku.

Kontrola: `danaco-skill-test` (paczka) i `danaco-descriptions-test` (wpisy rejestru i opisy dziedzin) według
wspólnego modułu `/danaco-nexus/danaco-programs/agents/narzedzia-danaco/licencje_kontrola.py`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Standard skilli katalogu programów (standard 2, 10.10.2026)
