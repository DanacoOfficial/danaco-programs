---
skill: maszyna-studio-projektowe
danaco-id: danaco-id-1305
program: maszyna-studio-projektowe
plik: references/konwencje-budowy.md
temat: "Konwencje budowy w piaskownicy"
---

# Konwencje budowy w piaskownicy

Kiedy czytać ten plik: budujesz stronę, scenę 3D albo film, rysujesz w Penpocie, zlecasz render finalny albo arkusz pokazuje nie to,
co zapisałeś. Polecenia, limity i pułapki: skill maszyny `maszyna-studio-projektowe`. Tu są konwencje, których usługa podglądu
i pośrednik wymagają od pracy w `/praca`.

## Zadanie sesji

Hook zalicza piaskownicę tylko z `--zadanie <przedrostek>` albo `--zadanie <przedrostek>-<nazwa>`, gdzie przedrostek to 8
pierwszych znaków identyfikatora sesji Claude Code, czyli koniec nazwy katalogu `$DANACO_SESSION` (`echo "${DANACO_SESSION##*-}"`).
Komunikat odmowy podaje go wprost. W poleceniach `danaco-srodowisko` wpisuj zadanie dosłownie (`--zadanie 58f7b9a3-znak`): hook
nie rozwija zmiennych, więc `pobierz` z zadaniem ze zmiennej powłoki jest odrzucane. Piaskownica innego zadania tego samego konta (domyślne `<konto>-cli`, zadanie innej
sesji) niczego nie odblokowuje, a `start` z obcym zadaniem albo bez `--zadanie` jest odrzucany. Podagenci sesji mają ten sam
przedrostek, więc własną piaskownicę otwierają jako `<przedrostek>-<nazwa>`.

## Penpot i Inkscape

Penpot jest narzędziem głównym grafiki i stron: otwarty w `chrome` na ekranie, z wtyczką `penpot-mcp` (połączenie ok. 30 s po
`start`); najnowszy `.penpot` z głównego katalogu projektu jest wczytywany przy `start`. Eksport kształtu do `/praca`
(`eksport-ksztaltu png|svg …`) uruchamia arkusz, tak jak zapis pliku z Inkscape; sam `.penpot` jest plikiem roboczym i arkusza
nie tworzy. Inkscape nie startuje sam; uruchamiasz go z `shell` (`inkscape plik.svg &`), a zapis `.svg` w `/praca` odświeża arkusz.
Penpota obsługujesz w `shell` poleceniem `$DANACO_PENPOT` (`penpot-sesja`):

| Polecenie | Działanie |
|---|---|
| `stan` | etap (oczekiwanie, projekt, przeglądarka, wtyczka, gotowy, błąd) i plik |
| `kod rysunek.js` | wykonuje JavaScript wtyczki z pliku w `/praca` |
| `mcp lista`, `mcp wywolaj NARZĘDZIE 'JSON'` | dowolne narzędzie MCP (`execute_code`, `export_shape`, `penpot_api_info`, `high_level_overview`) |
| `eksport-ksztaltu png\|jpeg\|svg\|pdf PLIK [ID]` | zaznaczony albo wskazany kształt (narzędzie MCP `export_shape` zna tylko SVG i PNG) |
| `eksport [katalog]`, `importuj PLIK.penpot` | zapis projektu jako `.penpot` i wczytanie kolejnego |
| `wtyczka` | ponowne podłączenie wtyczki po jej zamknięciu |

Sygnatury API wtyczki sprawdzaj `mcp wywolaj penpot_api_info '{"type":"Board"}'` przed napisaniem kodu (skill `penpot-mcp`).
Penpot znika z sesją: `.penpot` i eksporty zabierasz `pobierz`.

## Strony: stany widoku i projekty Vite

- **Stany.** Widok o kilku stanach deklarujesz w `<head>`: `<meta name="studio-stany" content="pusty,blad">` (do 6 nazw: małe
  litery, cyfry, `-`, `_`, do 24 znaków). Arkusz rysuje każdy stan w 375 px pod adresem `?stan=<nazwa>`, więc strona czyta
  `new URLSearchParams(location.search).get("stan")` i pokazuje odpowiedni widok. Bez deklaracji arkusz ma tylko stan domyślny.
- **Serwer.** Dla `index.html` w katalogu z `vite.config.*` i `node_modules` usługa podglądu uruchamia serwer deweloperski Vite
  (pętla zwrotna piaskownicy, port 5173) i buduje arkusz z działającego projektu, także po zmianie `.ts`, `.tsx`, `.jsx`, `.vue`,
  `.svelte`, `.css`; gdy Vite nie wstanie w 30 s, arkusz powstaje z plików statycznych z uwagą w opisie. Pozostałe strony serwuje
  zwykły serwer statyczny z korzeniem w `/praca` (bez `node_modules`): zasoby strony w podkatalogu muszą mieć ścieżki względne
  (`base: './'`), a `arkusz --plik <ścieżka>` wymusza arkusz wskazanej strony, np. `dist/index.html` po `vite build`.
- Zmiana `.css`, `.js` albo `.mjs` odświeża najbliższy w górę drzewa `index.html`.

## Wzorzec porównania: `referencja.*`

Plik `referencja.*` albo `referencja-<nazwa>.*` w `/praca` lub `/projekt` jest wzorcem, nie źródłem podglądu (zapis takiego pliku
nie tworzy arkusza):

| Profil | Wzorzec | Wynik w arkuszu |
|---|---|---|
| `3d` | obraz `.png`, `.jpg`, `.jpeg`, `.webp` | panel referencja, render, różnica; zgodność struktury (`ssim`) i średnia różnica RGB w `ocena.porownanie_z_referencja` |
| `wideo` | wideo `.mp4`, `.mov`, `.mkv`, `.webm` | VMAF, PSNR i SSIM (`ffmpeg-quality-metrics`) wobec wzorca |

## Render finalny: `renderuj`

`danaco-srodowisko --zadanie <id> studio-projektowe renderuj <plik|katalog z /praca> [opcje] [--profil P]` oddaje pracę do kolejki
strefy: render idzie w osobnej piaskownicy bez ekranu i sieci, nie zajmuje gniazda, więc sesję można zakończyć.

| Wejście | Opcje |
|---|---|
| `.blend` | `--probki N`, `--rozdzielczosc WxH`, `--klatki A-B`, `--format png\|exr`, `--fps N`, `--crf N` (sekwencję PNG usługa składa w MP4; EXR bez MP4) |
| katalog kompozycji HyperFrames (`index.html` z `data-composition-id`) | `--jakosc draft\|looks\|delivery`, `--format mp4\|webm\|mov`, `--fps N` |
| `.kdenlive`, `.mlt` | `--crf N` |

Opcja spoza zestawu wejścia jest odrzucana z listą dozwolonych. Wynik trafia do `<projekt>/renders/render-<id>/` (bez `pobierz`).
Odpowiedź `renderuj` ma pole `dostarczenie`: `projekt` (zwykła sesja, ACL zapisu w `renders` potwierdzone) albo `projekt albo pobranie`
(sesja Code CLI: proces działa w przestrzeni nazw użytkownika bez uid konta usługi, więc klient nie potwierdza ACL i ostrzega na stderr).
Gdy usługa nie zapisze w projekcie, render kończy się stanem `gotowe` z `do_pobrania: true` i `wygasa` (wynik czeka w strefie 72 h),
a odbierasz go poleceniem
`renderuj --pobierz <id> --do <katalog>`: pliki trafiają jako Twoje konto do `<katalog>/render-<id>/` (można pobrać wielokrotnie,
tylko właściciel renderu). Podaj jako `--do` katalog projektu (np. `<projekt>/renders`), żeby układ był taki sam jak przy zapisie
w projekcie.
`renderuj --lista [--wszystkie] [--pelne] [--czekaj S]` pokazuje rendery konta ze wszystkich stref studia (`stan`: w kolejce,
trwa, gotowe, błąd, anulowane, przerwane; `postep.procent`, `pozostalo_s`, `pozycja_w_kolejce`), `--czekaj S` czeka do końca
renderów zamiast `sleep`, `renderuj --anuluj <id>` przerywa. W całym studiu liczy się naraz 1 render (kolejne czekają w kolejce, także
z innych stref), każdy do 8 wątków, z niskim priorytetem i najwyżej 8 h; jeden właściciel ma w strefie najwyżej 4 rendery w toku i w
kolejce razem. Krótki podgląd ruchu daje arkusz, render finalny zlecaj dopiero po akceptacji arkusza. Listę renderów i kolejkę
widzisz tylko własne (rola `admin` ma wgląd nadzorczy).

## Arkusz: `--do`, `--stan`, `--plik`

`arkusz --do <katalog|plik.png>` zapisuje `studio-arkusz-<arkusz_id>.png` i wypisuje JSON; `arkusz --stan` tylko JSON, bez
czekania (kod 1, gdy arkusza nie ma). Gdy obok leży kilka prac albo plik się nie zmienił, `arkusz --plik <ścieżka względna wobec
/praca>` wymusza arkusz wskazanego pliku (czeka do 90 s, także na plik, którego jeszcze nie ma). Odpowiedź z `w_budowie: true`
niesie arkusz nieaktualny: poczekaj (`--czekaj S`) i obejrzyj nowy. Podgląd pomija ukryte nazwy, `node_modules`, `__pycache__`
i katalogi głębsze niż 8 poziomów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyna-studio-projektowe` · danaco-id-1305 · plik `references/konwencje-budowy.md`
