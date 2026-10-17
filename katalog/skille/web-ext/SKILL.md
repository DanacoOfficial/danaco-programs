---
name: web-ext
description: "Sprawdza, pakuje i podpisuje rozszerzenia przeglądarki WebExtension dla Firefoksa i Chrome z jednego kodu (web-ext 10.7, Mozilla): lint tym samym silnikiem co recenzja AMO (manifest V3 i V2, uprawnienia, niebezpieczne wzorce innerHTML, eval, zdalne skrypty), wynik JSON do kontroli w CI, budowa ZIP z kontrolą zawartości, podpis do dystrybucji poza sklepem. Używaj zawsze, gdy zadanie brzmi: sprawdź rozszerzenie przed publikacją, spakuj rozszerzenie, migracja Manifest V2 na V3, dlaczego sklep odrzuca dodatek, podpisz dodatek Firefoksa, także gdy użytkownik nie wymienia web-ext."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1117
  program: web-ext
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "10.7.0"
---

# web-ext — lint, budowa i podpis rozszerzeń przeglądarki

web-ext (Mozilla) obsługuje rozszerzenia w formacie WebExtension (`manifest.json` i skrypty), tym
samym dla Firefoksa, Chrome i Edge. Podpolecenia: `lint` (silnik `addons-linter`, którym AMO
sprawdza każde zgłoszenie), `build` (ZIP do sklepu), `sign` (podpis Mozilli, wymaga kluczy API),
`run` (przeglądarka z oknem), `dump-config`. `lint` i `build` działają bez sieci w ułamku sekundy.

## Kiedy web-ext, a kiedy inny program

- **web-ext** — kontrola manifestu i kodu przed publikacją, ZIP do sklepu, podpis do Firefoksa.
- **chrome-webstore-upload** — wysyłka i publikacja ZIP w Chrome Web Store.
- **chrome** — test załadowania rozszerzenia w Chrome for Testing bez okna (`--load-extension`).
- **eslint** — jakość i błędy logiki JavaScriptu; lint web-ext ich nie ocenia.
- **playwright** — testy działania popupu i skryptów treści w przeglądarce.

## Zasady pracy

1. **Wspólny manifest V3 dla Firefoksa i Chrome ma oba wskazania tła:**
   `"background": {"service_worker": "bg.js", "scripts": ["bg.js"]}`. Sam `service_worker` to błąd
   w Firefoksie (`BACKGROUND_SERVICE_WORKER_NOFALLBACK`), same `scripts` odrzuci Chrome. Zostaje
   jedno oczekiwane ostrzeżenie `BACKGROUND_SERVICE_WORKER_IGNORED`.
2. **Firefox w V3 wymaga `browser_specific_settings.gecko.id`** (`ADDON_ID_REQUIRED`) i deklaracji
   `data_collection_permissions` (`{"required": ["none"]}`, gdy rozszerzenie nic nie zbiera); stały
   `id` między wersjami, bo zmiana tworzy nowe rozszerzenie.
3. **Najmniej uprawnień.** Adresy stron tylko w `host_permissions` i zawężone do domen klienta;
   zamiast `tabs` z `<all_urls>` zwykle wystarczy `activeTab` i `scripting`.
4. **Kontrola: kod wyjścia z pliku, nie z potoku.** `lint` kończy się 1 przy błędach, 0 przy samych
   ostrzeżeniach; `-w` traktuje ostrzeżenia jak błędy, więc przy wspólnym manifeście filtruj kody
   w JSON zamiast używać `-w`.
5. **Przed wysyłką przejrzyj ZIP.** Pliki i katalogi z kropką oraz `node_modules` są pomijane, ale
   `README.md`, `src/` i testy trafiają do paczki — wyklucz je `--ignore-files`.

## Przepisy

Szkielet ze skryptu paczki przechodzi lint z jednym oczekiwanym ostrzeżeniem:

```bash przepis
bash "$SKILL_DIR/scripts/nowe-rozszerzenie.sh" ext > /dev/null
web-ext lint -s ext --output json > lint.json && echo "lint: kod 0"
python3 -c 'import json; d=json.load(open("lint.json")); print(d["summary"]["errors"], "błędów", [w["code"] for w in d["warnings"]])'
# oczekiwane: lint: kod 0
# oczekiwane: 0 błędów ['BACKGROUND_SERVICE_WORKER_IGNORED']
```

Typowe błędy wykrywane przez lint (kod 1) i kontrola na liście kodów:

```bash przepis
mkdir zle
printf '{"manifest_version": 3, "name": "Z", "version": "1.0a", "permissions": ["<all_urls>"], "background": {"service_worker": "bg.js"}}\n' > zle/manifest.json
printf 'document.body.innerHTML = location.hash;\neval("1");\n' > zle/bg.js
web-ext lint -s zle --output json > lint.json || echo "lint: kod $?"
python3 -c 'import json; d=json.load(open("lint.json")); print(" ".join(sorted({w["code"] for w in d["errors"] + d["warnings"]})))' | tr ' ' '\n'
# oczekiwane: lint: kod 1
# oczekiwane: ADDON_ID_REQUIRED
# oczekiwane: BACKGROUND_SERVICE_WORKER_NOFALLBACK
# oczekiwane: DANGEROUS_EVAL
# oczekiwane: UNSAFE_VAR_ASSIGNMENT
# oczekiwane: VERSION_FORMAT_INVALID
```

Budowa ZIP i kontrola zawartości: `README.md` trafia do paczki, dopóki go nie wykluczysz:

```bash przepis
bash "$SKILL_DIR/scripts/nowe-rozszerzenie.sh" ext > /dev/null && echo "notatki" > ext/README.md
web-ext build -s ext -a dist -o | grep -o 'dist/nexus_notatki-1.0.0.zip'
python3 -c 'import zipfile; print("README w paczce:", "README.md" in zipfile.ZipFile("dist/nexus_notatki-1.0.0.zip").namelist())'
web-ext build -s ext -a dist -o --ignore-files README.md > /dev/null
python3 -c 'import zipfile; print("po wykluczeniu:", "README.md" in zipfile.ZipFile("dist/nexus_notatki-1.0.0.zip").namelist())'
# oczekiwane: dist/nexus_notatki-1.0.0.zip
# oczekiwane: README w paczce: True
# oczekiwane: po wykluczeniu: False
```

Podpis bez kluczy — program wylicza brakujące argumenty:

```bash przepis
bash "$SKILL_DIR/scripts/nowe-rozszerzenie.sh" ext > /dev/null
web-ext sign -s ext > sign.txt 2>&1 || true
grep -o 'Brak wymaganych argumentów: api-key, api-secret, channel' sign.txt
# oczekiwane: Brak wymaganych argumentów: api-key, api-secret, channel
```

## Opcje używane na co dzień

| Polecenie | Ważne opcje |
|---|---|
| `lint -s KAT` | `--output json`, `-w/--warnings-as-errors`, `--self-hosted` (bez wymogów katalogu AMO), `--privileged`, `--ignore-files` |
| `build -s KAT -a DIST` | `-o/--overwrite-dest`, `--ignore-files WZORZEC…`, `-n NAZWA` |
| `sign -s KAT` | `--channel listed\|unlisted`, `--api-key`, `--api-secret`, `--upload-source-code`, `--approval-timeout` |
| `dump-config` | wynikowa konfiguracja (opcje, zmienne `WEB_EXT_*`, plik `web-ext-config.mjs`) |

Manifest dla obu przeglądarek, tabela kodów lintu, migracja V2 → V3, podpis i test załadowania
w Chrome: `references/manifest-i-kody-lintu.md`.

## Pułapki

- `web-ext run` otwiera przeglądarkę z oknem; na serwerze nie ma to sensu i zostawia procesy.
  Test załadowania robi `chrome --load-extension` (opis w references).
- Lint nie sprawdza logiki JS ani zgodności kodu tła z modelem service workera (brak DOM, stan
  znikający po uśpieniu) — to przegląd ręczny.
- `version` to 1–4 liczby bez liter (`VERSION_FORMAT_INVALID`); sklepy odrzucają wersję już wysłaną.
- Klucze AMO (`--api-key`, `--api-secret`) tylko ze zmiennych środowiskowych, nigdy w skrypcie
  ani logu.

## Weryfikacja wyniku

Lint bez błędów i bez ostrzeżeń poza oczekiwanym, ZIP bez plików źródłowych i sekretów (lista
`zipfile` albo `unzip -l`), rozszerzenie ładuje się w Chrome for Testing, `gecko.id` niezmieniony.

## Pliki paczki

- `scripts/nowe-rozszerzenie.sh <katalog> [nazwa] [domena] [id-gecko]` — tworzy sprawdzony szkielet
  MV3 dla Firefoksa i Chrome (manifest, tło jako service worker, skrypt treści bez `innerHTML`,
  popup, ikony 48 i 128 px); uruchom na początku każdego nowego rozszerzenia.
- `references/manifest-i-kody-lintu.md` — czytaj, gdy poprawiasz manifest pod obie przeglądarki,
  tłumaczysz kod błędu lintu, migrujesz z V2 na V3, podpisujesz dodatek albo testujesz załadowanie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `web-ext` · danaco-id-1117 · plik `SKILL.md`
