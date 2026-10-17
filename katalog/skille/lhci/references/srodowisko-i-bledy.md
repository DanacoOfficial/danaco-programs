---
skill: lhci
danaco-id: danaco-id-1033
program: lhci
plik: references/srodowisko-i-bledy.md
temat: "Wersje i czasy lhci na serwerze, typowe błędy: objaw, przyczyna, naprawa"
---

# Środowisko Nexusa i typowe błędy (objaw → przyczyna → naprawa)

Kiedy czytać ten plik: gdy lhci zawiesza się, kończy się błędem konfiguracji, asercja zachowuje się inaczej niż oczekujesz albo wyniki skaczą między przebiegami.

Sprawdzone 02.10.2026.

| Element | Stan |
|---|---|
| `lhci --version` | 0.15.1 (`/danaco-nexus/danaco-programs/bin/lhci` → `/danaco-nexus/danaco-programs/web/lighthouse-ci`) |
| Lighthouse w lhci | **12.6.1** (pole `lighthouseVersion` w raporcie) – samodzielne `lighthouse --version` to 13.4.1; identyfikatory audytów i wyniki mogą się różnić między nimi |
| Chrome | `CHROME_PATH=/danaco-nexus/danaco-programs/bin/chrome` (nakładka ustawia) |
| `DISPLAY` | ustawiona w środowisku – zawsze `env -u DISPLAY lhci …` |
| Czas | 1 strona × 3 przebiegi mobile ≈ 35–40 s; 2 strony × 3 ≈ 60 s; desktop × 1 ≈ 11 s |

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zawieszenie / timeout Chrome | wspólny ekran `:99` z `DISPLAY` | `env -u DISPLAY` |
| `WARNING: Timed out waiting for the server to start listening` | serwer buforuje wyjście (`python3 -m http.server`) albo zły wzorzec | `python3 -u`, `startServerReadyPattern` zgodny z logiem serwera |
| `Error: Cannot use both budgets AND assertions` | `budgetsFile` + `assertions`/`preset` | asercje `resource-summary:<typ>:size|count` |
| `Error: No assertions to use` (kod 1) | brak sekcji assert/presetu | dodaj asercje; w testach `--no-lighthouserc` |
| `assert` „przechodzi”, choć nie powinien | wczytał stary `lighthouserc.json` z katalogu | czysty katalog roboczy (robi to `kontrola-lhci.sh`) |
| nieudany `errors-in-console`, „status of 404” | brak `favicon.ico` lub zasobu | dodaj zasób; sprawdź `audits['errors-in-console'].details.items` |
| asercja na audycie „nie działa” | inny identyfikator w tej wersji (np. `viewport` vs `meta-viewport`) | lista `audits` z raportu JSON |
| CLS 0 w mobile, a strona „skacze” | przesunięcie po oknie śladu | profil desktop + `$SKILL_DIR/scripts/cls-terenowy.mjs` |
| `image-delivery-insight` mimo `srcset` | audyt porównuje z pikselami CSS, ignorując DPR | sprawdź wybór obrazu, ewentualnie `warn` z uzasadnieniem |
| wyniki skaczą o 5–10 pkt | współdzielony CPU, 1 przebieg | 3–5 przebiegów, mediana, progi z zapasem |
| raport z kodem 0 „przez potok” | `lhci … | tail` zwraca kod `tail` | `${PIPESTATUS[0]}` lub zapis do pliku |
| publiczny link do raportu klienta | `upload.target: temporary-public-storage` | `filesystem` (raporty zostają lokalnie) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lhci` · danaco-id-1033 · plik `references/srodowisko-i-bledy.md`
