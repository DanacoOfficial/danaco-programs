---
skill: hyperframes
danaco-id: danaco-id-1139
program: hyperframes
plik: references/tryb-offline-i-serwer.md
temat: "HyperFrames na serwerze Nexusa: instalacja, ścieżki, praca bez sieci (GSAP i czcionki lokalnie), brakujące moduły, usługi zewnętrzne"
---

# HyperFrames na serwerze Nexusa

## Kiedy czytać ten plik

Czytaj, gdy render działa u jednego konta, a pada u drugiego, gdy kompozycja sięga do sieci, gdy potrzebny jest
moduł oznaczony w `hyperframes doctor` krzyżykiem, albo gdy polecenie zgłasza `EACCES` lub próbuje pobierać
z sieci.

## 1. Instalacja i ścieżki

- Polecenie: `/danaco-nexus/danaco-programs/bin/hyperframes`; pakiet npm w
  `/danaco-nexus/danaco-programs/wideo/hyperframes/program/` (tylko do odczytu). Wersja 0.8.72.
- Wołaj zawsze `hyperframes <polecenie>`. Skrypty `npm run render` i `npm run dev` z `package.json` wygenerowanego
  projektu wołają `npx --yes hyperframes@…`, czyli pobierają pakiet z sieci przy każdym wywołaniu.
- Chrome headless-shell 152 i czcionki: `~/.cache/hyperframes/` jest dowiązaniem do
  `/danaco-nexus/danaco-cache/konta/<konto>/xdg/hyperframes/{chrome,fonts}`; każde konto (admin, agent) ma własną kopię.
- Klatki tymczasowe: `$TMPDIR/hyperframes-extract-cache-<uid>`; zmiana miejsca opcją `--frames-cache-dir`.
- FFmpeg i FFprobe: polecenia `ffmpeg` i `ffprobe` serwera (wersja 9.0.2).
- `hyperframes init` próbuje doinstalować skille agentowe przez `npx skills` i kończy komunikatem
  „HyperFrames skills skipped” albo `EACCES` w `~/.agents`. To nieszkodliwe: projekt powstaje i renderuje się.
- Szablony `init --example`: `blank`, `title-card`, `video-edit`. Katalog bloków (`add`, `catalog`) działa przez sieć.

## 2. Praca bez sieci

Szablony i przykłady ładują GSAP z CDN. Konto admin ma sieć, ale środowiska agentów i zadania bez sieci nie
mają: kompozycja ze skryptem z CDN kończy się błędem `sub_timeline_script_failure` (sprawdzone w przestrzeni
sieciowej tylko z pętlą zwrotną); ta sama kompozycja z lokalną kopią daje klatki identyczne. Lint tego nie zgłasza,
więc kontroluje to `scripts/kontrola-projektu.sh`.

Zasada: każda biblioteka JS i każda czcionka leży w katalogu projektu.

```bash
cp /danaco-nexus/danaco-programs/zasoby/web-biblioteki/inne/node_modules/.pnpm/gsap@3.15.0/node_modules/gsap/dist/gsap.min.js projekt/
# w index.html: <script src="gsap.min.js"></script>
```

Inne biblioteki (Lottie, Three.js, Anime.js): `find /danaco-nexus/danaco-programs/zasoby/web-biblioteki -name '*.min.js'`.

Czcionki: Inter jest w systemie (`fc-list : family | grep -i inter`) i w pamięci HyperFrames, polskie znaki
(„Przestrzeń”, „pamięta”, „Tobą”) renderują się poprawnie. Czcionki Google pobierane są przy pierwszym renderze;
bez sieci render użyje zastępczej bez błędu, więc napis będzie wyglądał inaczej niż w projekcie. Przed renderem
offline sprawdź `fc-list | grep -i NAZWA` albo dołącz plik `.woff2` z `@font-face` o ścieżce względnej.
Kroje Danaco: `/danaco-nexus/danaco-programs/zasoby/kroje`.

## 3. Moduły, których brakuje

`hyperframes doctor` (10.10.2026): Node, Chrome, FFmpeg, Docker i pamięć w porządku; brak `whisper-cpp`,
Kokoro (`hyperframes tts`) i MusicGen. Nie instaluj ich w środowisku programu (to zmiana wspólnej instalacji).
Zamienniki z katalogu: `references/napisy-lektor-muzyka.md`.

## 4. Usługi zewnętrzne

Polecenia `publish`, `cloud`, `lambda`, `cloudrun`, `auth` oraz opcja `--describe` (Gemini) wysyłają materiał do
usług zewnętrznych (HeyGen, AWS, Google). Używaj ich tylko na wyraźne polecenie właściciela. Komunikat
`--describe: GEMINI_API_KEY not set, skipping` jest oczekiwany. Docker jest dostępny (`--docker`), ale obraz
trzeba pobrać z sieci, więc nie służy jako obejście braku sieci.

## 5. Materiały marki

Materiały marki Danaco Nexus (logo, tokeny, ruch) leżą w `/danaco/nexus/repozytorium/marka/`, tylko do odczytu.
Planszę `assets/plansza-tytulowa.html` zbudowano na tle `#0b0d12`, akcentach `#635bff` i `#8b85ff` oraz Interze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `references/tryb-offline-i-serwer.md`
