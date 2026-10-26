---
skill: web-ext
danaco-id: danaco-id-1117
program: web-ext
plik: references/manifest-i-kody-lintu.md
temat: "Manifest V3 dla Firefoksa i Chrome, kody błędów lintu, migracja V2 na V3, podpis AMO, test załadowania w Chrome for Testing"
---

# Manifest, kody lintu, migracja i podpis

Kiedy czytać ten plik: gdy lint zgłasza kod, którego naprawy nie znasz, gdy manifest ma działać
w Firefoksie i Chrome, przy migracji rozszerzenia z Manifest V2 na V3, przed podpisem dodatku
Firefoksa albo gdy trzeba sprawdzić, czy Chrome w ogóle załaduje rozszerzenie.

## Manifest V3 dla obu przeglądarek

Wzór tworzy `scripts/nowe-rozszerzenie.sh`. Kluczowe pola manifestu:

| Pole | Wartość | Dlaczego |
|---|---|---|
| `background` | `{"service_worker": "bg.js", "scripts": ["bg.js"]}` | Chrome czyta `service_worker`, Firefox `scripts` |
| `permissions` | `storage`, `activeTab`, `scripting` | bez adresów stron |
| `host_permissions` | `https://*.domena-klienta.pl/*` | zawężone, nie `<all_urls>` |
| `browser_specific_settings.gecko.id` | `nazwa@domena.pl` | wymagane w Firefoksie MV3, stałe między wersjami |
| `gecko.data_collection_permissions` | `{"required": ["none"]}` | deklaracja zbierania danych, od Firefoksa 140 |
| `gecko.strict_min_version`, `gecko_android.strict_min_version` | `140.0`, `142.0` | niższe wartości dają ostrzeżenie o nieobsługiwanym polu |
| `icons` | 48 i 128 px | wymagane przez sklepy |

Kod tła działa jako service worker: bez `window` i `document`, stan w `chrome.storage`, zadania
cykliczne przez `chrome.alarms` zamiast `setInterval`.

## Kody lintu (sprawdzone 2026-10-10, web-ext 10.7.0)

| Kod | Poziom | Naprawa |
|---|---|---|
| `ADDON_ID_REQUIRED` | błąd w V3 | dodaj `browser_specific_settings.gecko.id` |
| `MISSING_ADDON_ID` | ostrzeżenie w V2 | jak wyżej |
| `BACKGROUND_SERVICE_WORKER_NOFALLBACK` | błąd | dodaj `background.scripts` obok `service_worker` |
| `BACKGROUND_SERVICE_WORKER_IGNORED` | ostrzeżenie | oczekiwane przy wspólnym manifeście |
| `MANIFEST_PERMISSIONS` | ostrzeżenie | adres z `permissions` przenieś do `host_permissions` |
| `MISSING_DATA_COLLECTION_PERMISSIONS` | ostrzeżenie | dodaj `data_collection_permissions` |
| `VERSION_FORMAT_INVALID` | błąd | `version` z 1–4 liczb bez liter |
| `UNSAFE_VAR_ASSIGNMENT` | ostrzeżenie | `textContent` albo `createElement` zamiast `innerHTML` |
| `DANGEROUS_EVAL` | ostrzeżenie | bez `eval` i `new Function` |
| `NO_IMPLIED_EVAL` | ostrzeżenie | funkcja zamiast napisu w `setTimeout` |
| `REMOTE_SCRIPT` | ostrzeżenie | biblioteka w paczce; MV3 zakazuje zdalnego kodu |
| `MANIFEST_FIELD_INVALID` | błąd | typ pola zgodny z komunikatem |

Każdy komunikat zawiera odnośnik do dokumentacji Mozilli z pełnym wyjaśnieniem wymogu.

## Migracja V2 → V3

| V2 | V3 |
|---|---|
| `browser_action`, `page_action` | `action` |
| `background.scripts`, `persistent` | `service_worker` (i `scripts` dla Firefoksa) |
| adresy w `permissions` | `host_permissions` |
| `content_security_policy` jako napis | obiekt `{"extension_pages": "…"}` |
| `web_accessible_resources` jako lista | lista obiektów `{"resources": […], "matches": […]}` |
| `chrome.tabs.executeScript` | `chrome.scripting.executeScript` z uprawnieniem `scripting` |

Zmiana modelu tła (trwały proces → usypiany service worker) często wymaga przepisania logiki, nie
tylko manifestu; lint tego nie wykryje.

## Podpis dodatku Firefoksa

```bash
web-ext sign -s ext -a dist --channel unlisted \
  --api-key="$AMO_API_KEY" --api-secret="$AMO_API_SECRET" --approval-timeout 300000
```

`unlisted` — podpis do dystrybucji własnej (strona firmy, wdrożenie w firmie), `listed` — publikacja
w katalogu AMO z recenzją. Kod budowany bundlerem wymaga źródeł do recenzji:
`--upload-source-code zrodla.zip`. Bez kluczy wykonuj tylko `lint` i `build`.

## Test załadowania w Chrome for Testing

```bash
chrome --headless=new --no-sandbox --user-data-dir="$PWD/profil" \
  --remote-debugging-port=0 --load-extension="$PWD/ext" \
  --disable-extensions-except="$PWD/ext" about:blank > chrome.log 2>&1 &
```

Port z wiersza `DevTools listening on ws://127.0.0.1:PORT` w `chrome.log`; lista celów
`http://127.0.0.1:PORT/json/list` zawiera wpis typu `service_worker` z adresem
`chrome-extension://…/bg.js`, gdy Chrome przyjął manifest i uruchomił tło. Brak wpisu oznacza błąd
manifestu albo wyjątek w kodzie tła. Po teście zakończ proces `kill`.

## Konfiguracja projektu

Plik `web-ext-config.mjs` w katalogu projektu (wykrywany automatycznie) zastępuje powtarzanie opcji:

```js
export default {
  sourceDir: './ext',
  artifactsDir: './dist',
  build: { overwriteDest: true },
  ignoreFiles: ['README.md', 'src/**', '**/*.test.js', '*.map'],
};
```

`web-ext dump-config` pokazuje, czy plik został wczytany.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `web-ext` · danaco-id-1117 · plik `references/manifest-i-kody-lintu.md`
