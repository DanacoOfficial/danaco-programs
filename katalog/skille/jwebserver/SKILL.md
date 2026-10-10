---
name: jwebserver
description: "jwebserver 21.0.12.1 (Simple Web Server z JDK 21) serwuje katalog plików statycznych przez HTTP, tylko GET i HEAD, z listą katalogu i dziennikiem żądań (-o info|verbose|none), bez HTTPS i bez konfiguracji. Używaj do podglądu zbudowanej strony (dist, build, out), prób pobierania plików, sprawdzania, jak klient widzi nagłówki i statusy, oraz do chwilowego udostępnienia katalogu po HTTP (-b 0.0.0.0). Katalog -d musi być ścieżką bezwzględną. Dla aplikacji z routingiem po stronie klienta, modułów .mjs i HTTPS paczka ma serwer-spa.java albo wskazuje caddy i vite preview."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1086
  program: jwebserver
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jwebserver

Serwer plików statycznych z JDK 21 (moduł `jdk.httpserver`). Nakładka `/danaco-nexus/danaco-programs/bin/jwebserver` uruchamia Temurin 21.0.12.1. Nie ma konfiguracji poza pięcioma opcjami, odpowiada tylko na `GET` i `HEAD` (każda inna metoda dostaje 405 z nagłówkiem `Allow: HEAD, GET`) i nie kończy się sam, więc każdy test musi go zatrzymać.

## Opcje (sprawdzone w `jwebserver -h`)

| Opcja | Znaczenie | Domyślnie |
|---|---|---|
| `-d`, `--directory` | katalog do serwowania, ścieżka bezwzględna | bieżący |
| `-p`, `--port` | port | 8000 |
| `-b`, `--bind-address` | adres nasłuchu; `0.0.0.0` lub `::` wszystkie interfejsy | 127.0.0.1 |
| `-o`, `--output` | dziennik: `none`, `info`, `verbose` (nagłówki żądań i odpowiedzi) | info |
| `-version` | wersja | |

## Zachowanie, które trzeba znać

- `-d dist` kończy się `Path is not absolute: dist`, a dla nieistniejącej ścieżki `Path does not exist`. Używaj `-d "$PWD/dist"`.
- Zajęty port daje `BindException: Adres jest już w użyciu` i kod wyjścia różny od zera. Na współdzielonym serwerze wybieraj porty powyżej 20000 i sprawdzaj `ss -ltn`.
- Domyślne wiązanie to pętla zwrotna: serwer jest niewidoczny z sieci i nie wymaga zabezpieczeń. `-b 0.0.0.0` wystawia cały katalog każdemu, kto dosięgnie portu, więc nie rób tego dla katalogów z kodem, sekretami lub `.git`.
- Katalog bez `index.html` pokazuje listę plików; z `index.html` serwuje go dla `/`. Adres katalogu bez ukośnika (`/sub`) dostaje 301 na `/sub/`.
- Ścieżki spoza korzenia (`/../..`, `%2e%2e`) kończą się 404.
- Nagłówek `Content-type` dla `.html` to `text/html` bez `charset`, a dla `.js` `text/javascript` bez `charset`. Strona z polskimi znakami bez `<meta charset="utf-8">` w `<head>` pokaże krzaki.
- `.mjs`, `.woff2` i `.map` dostają `application/octet-stream`. Przeglądarka odrzuca skrypt modułowy `.mjs` z takim typem, więc aplikacja z modułami ES w plikach `.mjs` nie ruszy. Obejście: rozszerzenie `.js` albo `scripts/serwer-spa.java`.
- Brak przepisywania adresów: trasa aplikacji jednostronicowej (`/panel/klienci`) daje 404. Obejście: `scripts/serwer-spa.java`.
- Brak HTTPS, kompresji, nagłówków cache i CORS. Gdy test wymaga któregoś z nich, użyj `caddy` (HTTPS, nagłówki, przepisywanie) albo `vite preview` dla buildu Vite.

## Przepisy

Każdy przepis uruchamia serwer na własnym porcie, pod `timeout` i z zamknięciem w `trap`, bo proces, który przeżyje przepis, zawiesza test.

### Serwowanie katalogu: statusy, metody, lista plików

```bash przepis
mkdir -p dist/sub && printf '<meta charset="utf-8"><h1>Zażółć</h1>\n' > dist/a.html && echo x > dist/sub/b.txt
timeout 40 jwebserver -d "$PWD/dist" -p 20841 -o none > /dev/null 2>&1 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 3
curl -s -o /dev/null -w 'GET a.html: %{http_code}\n' localhost:20841/a.html
curl -s -o /dev/null -w 'POST a.html: %{http_code}\n' -X POST localhost:20841/a.html
curl -s -o /dev/null -w 'brak pliku: %{http_code}\n' localhost:20841/nie
curl -s -o /dev/null -w 'katalog bez ukośnika: %{http_code}\n' localhost:20841/sub
curl -s localhost:20841/ | grep -o 'href="[^"]*"'
# oczekiwane: GET a.html: 200
# oczekiwane: POST a.html: 405
# oczekiwane: brak pliku: 404
# oczekiwane: katalog bez ukośnika: 301
# oczekiwane: href="a.html"
```

### Błędy wywołania: ścieżka względna i zajęty port

```bash przepis
mkdir -p dist
jwebserver -d dist -p 20842 2>&1 | grep -o 'Path is not absolute: dist' || true
timeout 30 jwebserver -d "$PWD/dist" -p 20843 -o none > /dev/null 2>&1 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 3
jwebserver -d "$PWD/dist" -p 20843 2>&1 | grep -o 'BindException' || true
# oczekiwane: Path is not absolute: dist
# oczekiwane: BindException
```

### Typy zawartości: brak charset i .mjs

```bash przepis
mkdir -p dist && echo '<h1>x</h1>' > dist/a.html && echo 'export const a = 1;' > dist/modul.mjs && echo 'a' > dist/app.js
timeout 30 jwebserver -d "$PWD/dist" -p 20844 -o none > /dev/null 2>&1 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 3
for p in a.html app.js modul.mjs; do printf "$p "; curl -sI localhost:20844/$p | grep -i '^content-type' | tr -d '\r'; done
# oczekiwane: a.html Content-type: text/html
# oczekiwane: app.js Content-type: text/javascript
# oczekiwane: modul.mjs Content-type: application/octet-stream
```

### Aplikacja jednostronicowa: serwer-spa.java

```bash przepis
mkdir -p dist && echo '<meta charset="utf-8"><div id="app">Zażółć</div>' > dist/index.html && echo 'export const a = 1;' > dist/modul.mjs
timeout 60 java -Xmx128m "$SKILL_DIR/scripts/serwer-spa.java" "$PWD/dist" 20845 > /dev/null 2>&1 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null localhost:20845/ && break; sleep 1; done
curl -s -o /dev/null -w 'trasa klienta: %{http_code}\n' localhost:20845/panel/klienci
curl -sI localhost:20845/modul.mjs | grep -i '^content-type' | tr -d '\r'
curl -s -o /dev/null -w 'brak zasobu: %{http_code}\n' localhost:20845/nie.js
# oczekiwane: trasa klienta: 200
# oczekiwane: text/javascript; charset=utf-8
# oczekiwane: brak zasobu: 404
```

## Sprzątanie i bezpieczeństwo

- Zakończ serwer po teście: `kill $SERWER` w `trap`, a poza skryptem `timeout`. Zapomniany `jwebserver -b 0.0.0.0` trzyma port i udostępnia katalog.
- Podgląd w przeglądarce serwera (Playwright) wymaga adresu `http://127.0.0.1:<port>/`; zrzut ekranu strony robi `playwright`, a nie `jwebserver`.
- Sprawdzenie linków podglądanej strony: `lychee` albo `linkinator` na adresie lokalnym.

## Pliki paczki

- `references/dziennik-i-api.md`: format dziennika `info` i `verbose`, użycie z poziomu kodu Java (`SimpleFileServer`) i wybór między serwerami statycznymi; sięgnij, gdy czytasz dziennik albo osadzasz serwer w teście.
- `scripts/serwer-spa.java`: serwer z przepisywaniem tras bez rozszerzenia na `index.html`, poprawnymi typami `.mjs`, `.woff2`, `.wasm` i `charset=utf-8`; uruchamiaj `java -Xmx128m scripts/serwer-spa.java <katalog> <port>`, gdy `jwebserver` nie wystarcza.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jwebserver` · danaco-id-1086 · plik `SKILL.md`
