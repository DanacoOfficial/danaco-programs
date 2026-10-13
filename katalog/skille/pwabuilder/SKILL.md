---
name: pwabuilder
description: "pwabuilder (polecenie pwa) zakłada, buduje i uruchamia projekt Progresywnej Aplikacji Webowej z szablonu PWA Starter: Vite 8, TypeScript 7, Lit 3, service worker Workbox, manifest, ikony. Paczka daje skrypt, który tworzy projekt i sprawdza, że powstał (create kończy się kodem 0 także przy błędzie), ustawianie pól manifestu, kontrolę plików PWA oraz sprawdzenie instalowalności w prawdziwym Chrome (Page.getInstallabilityErrors, rejestracja service workera). Wskazuje szablon default jako aktualny, a basic jako przestarzały (Vite 2). Używaj zawsze, gdy zadanie brzmi: zrób aplikację instalowalną, działającą offline, PWA od zera, manifest i service worker, instalacja na telefonie z przeglądarki, także gdy nikt nie wymienia pwabuilder. Pakiet na Androida to bubblewrap, pakiet MSIX tworzy serwis pwabuilder.com, zwykła strona to vite."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1099
  program: pwabuilder
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.0.17"
---

# pwabuilder

`pwabuilder` (polecenie `pwa`, CLI 0.0.17) tworzy projekt Progresywnej Aplikacji Webowej z szablonu PWA Starter, buduje go (`tsc && vite build`) i uruchamia serwer deweloperski. Wynik budowy, katalog `dist/`, zawiera `manifest.json`, `sw.js` (service worker z listą plików do pamięci podręcznej) i ikony: to odróżnia PWA od zwykłej strony, bo przeglądarka proponuje instalację, a aplikacja działa offline po pierwszym wejściu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pwabuilder`, wersja 0.0.17 (nakładka przestawia katalog domowy na konto) |
| sieć | `create` pobiera szablon z GitHuba i pakiety z npm; `build` działa lokalnie |
| czas | `create` ok. 15 s (z pamięcią podręczną npm), `build` ok. 2,5 s |
| rozmiar | po `create` ok. 215 MB (`node_modules`) |
| szablony | `default` (aktualny), `basic` (Vite 2.9, przestarzały), `whisper` (nie uruchamiany) |

## Przepływ pracy

1. **Projekt**: `bash $SKILL_DIR/scripts/nowy-projekt.sh nazwa` zakłada `nazwa/` z szablonu `default`, usuwa podatności (`npm audit fix`) i buduje. Skrypt sprawdza nazwę i istnienie katalogu, a po `create` obecność `package.json`, bo samo CLI w obu błędnych przypadkach milczy i kończy się kodem 0 (nakładka `bin/pwabuilder` zwraca wtedy kod 1).
2. **Marka**: `python3 $SKILL_DIR/scripts/ustaw-manifest.py nazwa --nazwa "Pełna Nazwa" --krotka Krótka --opis "…" --motyw '#hex' --tlo '#hex' --jezyk pl --bez-przykladow`. Szablon ma przykładowe kolory, skróty i widżety.
3. **Ikony i treść**: własne ikony w `public/assets/icons` (program `pwa-asset-generator`), treść w `src/pages`.
4. **Budowa**: `cd nazwa && pwabuilder build`.
5. **Kontrola**: `python3 $SKILL_DIR/scripts/sprawdz-pwa.py nazwa/dist` (pliki) i `node $SKILL_DIR/scripts/instalowalnosc.mjs nazwa/dist` (przeglądarka: błędy instalowalności i service worker).
6. **Wdrożenie**: statyczny hosting z HTTPS (`references/wdrozenie-i-sklepy.md`); sklepy: Google Play przez `bubblewrap`, Microsoft Store przez serwis pwabuilder.com.

Wybór szablonu i wersje: `references/szablony-i-wersje.md`. Pola manifestu i błędy instalowalności: `references/manifest-i-instalowalnosc.md`.

## Przepisy

### Błędy `create` kończą się teraz kodem 1 (nakładka)

```bash przepis
pwabuilder create 'zła nazwa' -t default > wynik.txt 2>&1 || echo "kod=$?"
ls | grep -c 'nazwa' || true
pwabuilder create projekt -t vanilla > szablon.txt 2>&1 || echo "kod=$?"
grep -c "basic - Simplified PWA Starter" szablon.txt
bash "$SKILL_DIR/scripts/nowy-projekt.sh" 'zła nazwa' || echo "skrypt kod=$?"
# oczekiwane: kod=1
# oczekiwane: nazwa projektu może mieć tylko litery
# oczekiwane: skrypt kod=2
```

### Nowy projekt, zmiana manifestu i kontrola instalowalności

```bash przepis
# limit: 600
bash "$SKILL_DIR/scripts/nowy-projekt.sh" sklep
python3 "$SKILL_DIR/scripts/ustaw-manifest.py" sklep --nazwa "Pracownia Lipowa" --krotka Lipowa --opis "Zamówienia mebli." --motyw '#0b5fff' --tlo '#ffffff' --jezyk pl --bez-przykladow
(cd sklep && pwabuilder build > /dev/null 2>&1)
python3 "$SKILL_DIR/scripts/sprawdz-pwa.py" sklep/dist | grep -c '^ok'
node "$SKILL_DIR/scripts/instalowalnosc.mjs" sklep/dist
jq -r '.name + " " + .lang' sklep/dist/manifest.json
# oczekiwane: projekt sklep gotowy: dist/ z manifest.json i sw.js
# oczekiwane: 11
# oczekiwane: zarejestrowane service workery: 1
# oczekiwane: błędy instalowalności: 0
# oczekiwane: Pracownia Lipowa pl
```

### Manifest ze wzoru i pola ustawiane selektywnie

```bash przepis
mkdir -p projekt/public
grep -v "^#" "$SKILL_DIR/assets/manifest-wzor.json.szablon" | sed '/^$/d' > projekt/public/manifest.json
python3 "$SKILL_DIR/scripts/ustaw-manifest.py" projekt --krotka "Lipowa Meble Warsztat"
jq -r '.short_name, .name, .theme_color' projekt/public/manifest.json
python3 "$SKILL_DIR/scripts/ustaw-manifest.py" projekt --bez-przykladow > /dev/null
jq -r 'has("shortcuts")' projekt/public/manifest.json
# oczekiwane: uwaga: short_name dłuższe niż 12 znaków
# oczekiwane: Lipowa Meble Warsztat
# oczekiwane: #0b5fff
# oczekiwane: false
```

### Kontrola plików zgłasza braki

```bash przepis
mkdir -p dist
printf '<!doctype html><html><head><title>x</title></head><body></body></html>\n' > dist/index.html
python3 "$SKILL_DIR/scripts/sprawdz-pwa.py" dist > wynik.txt || echo "kod=$?"
grep -c '^BRAK' wynik.txt
grep -E "BRAK (manifest|sw.js)" wynik.txt
# oczekiwane: kod=1
# oczekiwane: BRAK manifest.json istnieje
# oczekiwane: BRAK sw.js istnieje i nie jest pusty
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `create` bez projektu | nazwa z odstępem lub polskim znakiem, nieznany szablon (np. `vanilla`) albo katalog już istnieje; samo CLI milczy i zwraca 0, nakładka `bin/pwabuilder` (od 12.10.2026) sprawdza `package.json` i zwraca kod 1 z komunikatem | popraw nazwę lub szablon (`-t default`); `scripts/nowy-projekt.sh` robi to samo dla całego przepływu |
| stare wersje, ostrzeżenia `npm audit` | wybrany szablon `basic` (Vite 2.9, TypeScript 4.6, Lit 2) | `-t default`; po `create` `npm audit fix` |
| `tsc` zgłasza `moduleResolution=node10` | stary `tsconfig.json` przy nowym TypeScript | użyj szablonu `default`, który ma `bundler` |
| aplikacja nie jest instalowalna lokalnie | brak ikon 192/512 jako plików, brak `register` w `index.html` albo adres inny niż HTTPS i localhost | `instalowalnosc.mjs` wypisuje identyfikatory błędów |
| przykładowe kolory `#E1477E`, „starter”, skrót „Open About” po wdrożeniu | domyślny manifest szablonu | `ustaw-manifest.py --bez-przykladow` |
| `sw.js` ładuje Workbox z `storage.googleapis.com` | szablon używa `importScripts` z CDN | dla pracy bez dostępu do tego adresu zastąp lokalnym `workbox-precaching` |
| instalacja trwa minutę, `node_modules` ma 215 MB | zależności szablonu `default` | przed przekazaniem usuń `node_modules`, zostaw `dist/` i źródła |
| `pwabuilder build` w złym katalogu drukuje komunikat, kod 0 | brak plików szablonu w katalogu | wejdź do katalogu projektu |

## Pliki paczki

- `references/szablony-i-wersje.md` — porównanie szablonów ze zmierzonymi wersjami, zachowanie CLI przy błędach, co zmienić po `create`; sięgnij przed założeniem projektu.
- `references/manifest-i-instalowalnosc.md` — pola manifestu, wymagania instalowalności, odczyt błędów, service worker; sięgnij, gdy aplikacja nie proponuje instalacji.
- `references/wdrozenie-i-sklepy.md` — hosting z HTTPS, ikony, Google Play i Microsoft Store, audyt po wdrożeniu; sięgnij przy publikacji.
- `scripts/nowy-projekt.sh` — założenie, naprawa podatności i budowa projektu z kontrolą skutku.
- `scripts/ustaw-manifest.py` — selektywna zmiana pól manifestu.
- `scripts/sprawdz-pwa.py` — kontrola plików PWA w `dist/`.
- `scripts/instalowalnosc.mjs` — kontrola instalowalności i service workera w Chrome bez okna.
- `assets/manifest-wzor.json.szablon` — polski wzór manifestu z ikonami zwykłymi i maskable oraz skrótem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwabuilder` · danaco-id-1099 · plik `SKILL.md`
