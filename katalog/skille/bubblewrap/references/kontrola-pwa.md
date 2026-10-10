---
skill: bubblewrap
danaco-id: danaco-id-0933
program: bubblewrap
plik: references/kontrola-pwa.md
temat: "Ocena PWA przed opakowaniem: manifest, service worker, Lighthouse bez kategorii PWA, test offline"
---
# Kontrola PWA

## Kiedy czytać ten plik

Sięgnij po ten plik przed budową aplikacji, żeby nie opakować strony, która nie spełnia warunków TWA.

## Warunki

1. HTTPS na całej domenie; adres z `fullScopeUrl` odpowiada kodem 200.
2. `manifest.json` z `name`, `short_name`, `start_url`, `display: standalone`, kolorami i ikonami (512 px, w tym maskowalna).
3. Service worker z obsługą trybu offline (strona startowa dostępna bez sieci).
4. Szybkie ładowanie: LCP poniżej 2,5 s na telefonie; TWA nie przyspiesza strony.

## Kontrola poleceniami

```bash
curl -s https://DOMENA/manifest.json | jq '{name, short_name, start_url, display, icons: [.icons[] | {sizes, purpose}]}'
lighthouse https://DOMENA --only-categories=performance,accessibility,best-practices --quiet --chrome-flags="--headless --no-sandbox"
```

Lighthouse 13 nie ma kategorii PWA, więc cechy PWA (manifest, rejestracja service workera, tryb
offline) sprawdzaj ręcznie albo skryptem Playwright. `bubblewrap validate --url=…` korzysta ze
zdalnego API PageSpeed Google i bywa ograniczane kodem 429 — traktuj jako opcję, nie jako warunek.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bubblewrap` · danaco-id-0933 · plik `references/kontrola-pwa.md`
