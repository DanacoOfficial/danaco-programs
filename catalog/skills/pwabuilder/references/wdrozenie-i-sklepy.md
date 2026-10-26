---
skill: pwabuilder
danaco-id: danaco-id-1099
program: pwabuilder
plik: references/wdrozenie-i-sklepy.md
temat: "Od zbudowanej PWA do wdrożenia: hosting z HTTPS, ikony, Google Play przez bubblewrap, Microsoft Store"
---

# Wdrożenie i sklepy

## Kiedy czytać ten plik

Gdy zbudowana PWA ma trafić na serwer klienta albo do sklepu z aplikacjami.

## Hosting

`dist/` to statyczne pliki. Serwer musi:

- działać po HTTPS (przeglądarka instaluje PWA tylko z bezpiecznego źródła, wyjątkiem jest localhost);
- zwracać `index.html` dla nieznanych ścieżek (aplikacja ma własny router), ale zwykłe pliki (`sw.js`, `manifest.json`, obrazy) podawać z prawdziwymi typami;
- nie cache'ować `sw.js` długo (`Cache-Control: no-cache` dla `sw.js` i `index.html`, długi czas dla plików z hasłem w nazwie z `dist/code/`);
- podawać `manifest.json` jako `application/manifest+json` lub `application/json`.

Dla Caddy: `try_files {path} /index.html` w bloku `file_server`. Szablon `default` dostarcza `staticwebapp.config.json` dla Azure Static Web Apps; poza tą usługą plik jest nieużywany.

## Ikony i zrzuty

Szablon ma ikony przykładowe. Własny komplet ikon i zrzutów z jednego pliku źródłowego generuje program `pwa-asset-generator` (dziedzina grafika); wynik wpisz w `icons` manifestu i zbuduj ponownie. Ikona `maskable` wymaga motywu w centralnych 80% obrazu.

## Google Play

PWA trafia do Google Play jako aplikacja Android przez Trusted Web Activity. Pakowanie wykonuje program `bubblewrap` (dziedzina mobilne): czyta manifest wdrożonej strony i buduje AAB. Wymaga wdrożonej PWA pod publicznym HTTPS, klucza podpisu i konta dewelopera Google; plik `assetlinks.json` na serwerze potwierdza powiązanie domeny z aplikacją.

## Microsoft Store

Pakiet MSIX tworzy serwis pwabuilder.com, nie to CLI. CLI przygotowuje i buduje szablon, a po wdrożeniu PWA pod publicznym adresem pakiet generujesz w serwisie.

## Audyt po wdrożeniu

Kategorii „PWA” w Lighthouse 13 nie ma (kategorie: wydajność, dostępność, dobre praktyki, SEO). Instalowalność sprawdzaj `scripts/instalowalnosc.mjs` na `dist/`, a po wdrożeniu `Page.getInstallabilityErrors` na adresie produkcyjnym (`chrome-debug` i klient CDP). Wydajność, SEO i dostępność mierzy program `lighthouse`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwabuilder` · danaco-id-1099 · plik `references/wdrozenie-i-sklepy.md`
