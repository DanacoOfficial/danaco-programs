---
name: decap-server
description: "Uruchamia lokalny backend Decap CMS (decap-server 3.11, panel decap-cms 3.16): panel /admin strony statycznej edytuje pliki Markdown w katalogu projektu bez logowania do GitHub, w trybie git zapisuje każdą zmianę jako commit i obsługuje obieg redakcyjny na gałęziach. API JSON pozwala też czytać i zapisywać wpisy skryptem. Używaj zawsze, gdy zadanie brzmi: podgląd i edycja treści w panelu Decap lokalnie, local_backend w config.yml, sprawdź panel /admin przed wdrożeniem, zapisz wpis do repozytorium strony przez API Decap, także gdy użytkownik nie wymienia decap-server."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1260
  program: decap-server
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "3.11.3"
---

# decap-server — lokalny backend panelu Decap CMS

Decap CMS (dawniej Netlify CMS) to panel `/admin` strony statycznej: `index.html` ładuje
`decap-cms.js`, a `config.yml` opisuje kolekcje treści. Na produkcji panel zapisuje przez API
GitHub, GitLab albo Gitea. `decap-server` zastępuje to lokalnie: serwer Express przyjmuje żądania
panelu pod `/api/v1` i czyta oraz zapisuje pliki w bieżącym katalogu (albo w
`GIT_REPO_DIRECTORY`). Panel przełącza się na niego, gdy `config.yml` ma `local_backend`.
Pakiety leżą w `aplikacje/decap-cms/program/node_modules` (`decap-cms/dist` do skopiowania do
`admin/`, `decap-server`).

## Kiedy decap-server, a kiedy inny program

- **decap-server** — praca lokalna z panelem Decap: podgląd kolekcji, edycja wpisów bez konta
  GitHub, test `config.yml` przed wdrożeniem, zapis wpisów skryptem przez API panelu.
- **sveltia-cms** — panel zgodny z `config.yml` Decap, aktywnie rozwijany; nie obsługuje
  `local_backend` (edycję lokalną robi przez API plików przeglądarki Chromium), więc z
  `decap-server` nie współpracuje.
- **wagtail**, **ghost** — CMS z bazą danych i kontami redaktorów; **wp** — WordPress.
- **hugo**, **zola**, **astro-nowy** — budowa strony z plików, które panel edytuje.

## Zasady pracy

1. **Zawsze `BIND_HOST=127.0.0.1`.** Bez tej zmiennej serwer słucha na wszystkich interfejsach,
   a API nie ma uwierzytelnienia: każdy, kto dosięgnie portu, czyta i nadpisuje pliki projektu.
2. **Port i tryb ustawiasz zmiennymi, nie opcjami.** `PORT` (domyślnie 8081), `MODE=fs|git`,
   `GIT_REPO_DIRECTORY` (domyślnie bieżący katalog), `LOG_LEVEL`, `ORIGIN` (CORS; domyślnie tylko
   `localhost` i `127.0.0.1`). Plik `.env` w katalogu startu też jest czytany.
3. **`MODE=fs` (domyślny) tylko zapisuje pliki; `MODE=git` robi commit przy każdym zapisie**
   (`--no-verify`, bez podpisu) i dodaje obieg redakcyjny (gałęzie `cms/<kolekcja>/<slug>`).
   Tryb git wymaga repozytorium z gałęzią z `branch` w żądaniach panelu (zwykle `main`) i tożsamości
   git (`user.name`, `user.email`); bez niej zapis zwraca `{"error":"Unknown error"}`, a przyczyna
   (`nie można wykryć automatycznie adresu e-mail`) jest tylko w logu serwera.
4. **Ścieżki poza repozytorium są odrzucane** (`must resolve to a path under the configured
   repository`, kod 422) — panel i skrypty piszą tylko w katalogu projektu.
5. **Serwer kończ po pracy.** W skryptach uruchamiaj go w tle z pułapką `trap 'kill …' EXIT`
   (`scripts/serwer-proba.sh`).
6. **Na produkcji `local_backend` jest ignorowany poza localhost**, więc wzór `assets/config.yml`
   można wdrożyć bez zmian; panel na domenie klienta użyje `backend` (GitHub).

## Przepisy

Tryb plików: informacja o backendzie, lista wpisów kolekcji, serwer tylko na 127.0.0.1:

```bash przepis
source "$SKILL_DIR/scripts/serwer-proba.sh" repo fs
api '{"action":"info"}'
api '{"action":"entriesByFolder","params":{"branch":"main","folder":"content/aktualnosci","extension":"md","depth":1}}' | grep -o '"path":"[^"]*"'
ss -ltn | grep -c "127.0.0.1:$DECAP_PORT"
# oczekiwane: "type":"local_fs"
# oczekiwane: "path":"content/aktualnosci/pierwszy.md"
# oczekiwane: 1
```

Zapis wpisu przez API i odrzucenie ścieżki spoza repozytorium:

```bash przepis
source "$SKILL_DIR/scripts/serwer-proba.sh" repo fs
api '{"action":"persistEntry","params":{"branch":"main","entry":{"slug":"drugi","path":"content/aktualnosci/drugi.md","raw":"---\ntitle: Drugi\n---\nNowy wpis.\n"},"assets":[],"options":{"collectionName":"aktualnosci","commitMessage":"Dodaj wpis","useWorkflow":false,"status":"draft"}}}'
head -2 repo/content/aktualnosci/drugi.md | tail -1
api '{"action":"getEntry","params":{"branch":"main","path":"../../etc/passwd"}}'
# oczekiwane: entry persisted
# oczekiwane: title: Drugi
# oczekiwane: must resolve to a path under the configured repository
```

Tryb git: obieg redakcyjny w informacji o backendzie i commit przy każdym zapisie:

```bash przepis
source "$SKILL_DIR/scripts/serwer-proba.sh" repo git
api '{"action":"info"}'
api '{"action":"persistEntry","params":{"branch":"main","entry":{"slug":"trzeci","path":"content/aktualnosci/trzeci.md","raw":"---\ntitle: Trzeci\n---\n"},"assets":[],"options":{"collectionName":"aktualnosci","commitMessage":"Dodaj wpis trzeci","useWorkflow":false,"status":"draft"}}}' > /dev/null
git -C repo log --oneline | wc -l
git -C repo log -1 --format=%s
# oczekiwane: editorial_workflow
# oczekiwane: "type":"local_git"
# oczekiwane: 2
# oczekiwane: Dodaj wpis trzeci
```

## Panel w projekcie strony

```bash
D=/danaco-nexus/danaco-programs/aplikacje/decap-cms/program/node_modules/decap-cms/dist
mkdir -p static/admin && cp -r "$D" static/admin/decap
cp "$SKILL_DIR/assets/admin-index.html" static/admin/index.html
cp "$SKILL_DIR/assets/config.yml" static/admin/config.yml     # popraw repo, kolekcje, media_folder
BIND_HOST=127.0.0.1 PORT=8081 decap-server &                  # w katalogu głównym projektu
hugo server --bind 127.0.0.1                                  # panel: http://127.0.0.1:1313/admin/
```

Katalog `static/` dotyczy Hugo; w Zoli też `static/`, w Astro `public/`. Port w
`local_backend.url` musi zgadzać się z `PORT`.

## API (żądania POST na `/api/v1`, treść JSON z polem `action`)

| Akcja | Parametry | Wynik |
|---|---|---|
| `info` | — | typ backendu (`local_fs` albo `local_git`), tryby publikacji |
| `entriesByFolder` | `branch`, `folder`, `extension`, `depth` | wpisy z treścią |
| `getEntry` | `branch`, `path` | jeden wpis |
| `persistEntry` | `branch`, `entry{slug,path,raw}`, `assets[]`, `options{…}` | zapis (w trybie git commit) |
| `persistMedia`, `getMedia`, `deleteFile` | ścieżka i `options.commitMessage` | pliki mediów |

## Pułapki

- Brak `BIND_HOST` — serwer na `*:PORT` bez uwierzytelnienia.
- Zajęty port kończy start błędem `EADDRINUSE`; wybierz inny `PORT` i popraw `local_backend.url`.
- Tryb git na katalogu bez repozytorium kończy start komunikatem `is not a valid git repository`.
- `ORIGIN` ogranicza CORS; panel otwarty z innego adresu niż `localhost`/`127.0.0.1` nie połączy
  się z serwerem bez ustawienia tej zmiennej.
- Pakiet `decap-cms` nie jest już rozwijany tak aktywnie jak Sveltia CMS; nowe wdrożenia u klienta
  planuj na `sveltia-cms`, a `decap-server` stosuj do projektów na Decap i do pracy lokalnej z API.

## Weryfikacja wyniku

`info` zwraca oczekiwany typ backendu, `ss -ltn` pokazuje tylko `127.0.0.1:PORT`, zapisany wpis
leży w katalogu kolekcji z poprawnym frontmatterem, w trybie git `git log` ma commit z treścią
z `commitMessage`, a strona buduje się (`hugo`, `zola build`) z nowym wpisem. Po pracy proces
zatrzymany.

## Pliki paczki

- `scripts/serwer-proba.sh <katalog> [fs|git]` — repozytorium próbne z wpisem i serwer w tle na
  wolnym porcie z funkcją `api`; użyj do sprawdzenia akcji API i konfiguracji przed pracą na
  projekcie klienta (wczytuj przez `source`).
- `assets/config.yml` — wzór `admin/config.yml` z `local_backend`, backendem GitHub, polskim
  interfejsem i kolekcją aktualności.
- `assets/admin-index.html` — strona panelu ładująca lokalną kopię `decap-cms.js`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `decap-server` · danaco-id-1260 · plik `SKILL.md`
