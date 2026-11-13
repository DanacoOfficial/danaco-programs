---
name: ghost
description: "ghost obsługuje Ghost-CLI 1.32 i blog z newsletterem oraz płatnymi członkostwami Ghost 6.65 uruchamiany na Node 24: instancja lokalna z archiwum wzorcowego (SQLite) w 30 s, adres publiczny i przekierowanie na https, właściciel, wpisy, eksport treści i klucz Content API przez Admin API bez przeglądarki, sprawdzanie motywów gscanem, kopie i przejście na produkcję. Paczka ma skrypt instancji, klienta Admin API oraz zmierzone pułapki (url w konfiguracji różny od portu, https wymusza 301, ghost backup wymaga terminala, wynik Lighthouse motywu Casper). Używaj zawsze, gdy klient chce bloga, newslettera, publikacji lub płatnych członkostw na Ghost, strony redakcyjnej z panelem, albo gdy ghost pada na EACCES lub zła wersja Node, także gdy nikt nie wymienia Ghost. Statyczna strona to hugo, sklep to wp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1081
  program: ghost
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "1.32.5"
---

# ghost

`ghost` to Ghost-CLI 1.32.5: instaluje i prowadzi instancje bloga z newsletterem, członkostwami i panelem redakcji (Ghost 6.65.0, Node 24). Instancja leży w katalogu projektu, ma własną bazę SQLite (lokalnie) albo MySQL 8 (produkcja), własne motywy i obrazy w `content/`. Wydanie wzorcowe w katalogu programów jest tylko do odczytu; instaluje się z niego bez sieci.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/ghost`, Ghost-CLI 1.32.5; nakładka ustawia Node 24 i stan CLI w pamięci konta, więc `HOME` nie wymaga zmiany |
| wydanie wzorcowe | `/danaco-nexus/danaco-programs/applications/ghost/program/ghost-6.65.0.tgz` (Ghost 6.65.0) |
| instalacja | `ghost install local --archive …` ok. 30 s, katalog 1,2 GB, start ok. 8 s |
| baza lokalna | SQLite w `content/data/ghost-local.db`; MySQL 8 tylko w trybie produkcyjnym |
| motyw | Casper (domyślny) i Source w `content/themes`; `gscan` w `current/node_modules/gscan` |
| rejestr instancji | globalny dla konta: `ghost ls` pokazuje także instancje z innych katalogów |

## Przepływ pracy

1. **Instancja**: `bash $SKILL_DIR/scripts/instancja.sh start KATALOG PORT [URL_PUBLICZNY]` instaluje z archiwum, ustawia adres i port, uruchamia i czeka na odpowiedź. Port powyżej 20000, katalog w projekcie lub `$TMPDIR`.
2. **Adres publiczny od razu**: po instalacji `url` to `http://localhost:2368` niezależnie od portu. Ten adres trafia do `canonical`, mapy strony, RSS i linków w e-mailach, więc ustaw docelowy przed pierwszą treścią (skrypt robi to trzecim argumentem).
3. **Właściciel i treść**: `python3 $SKILL_DIR/scripts/ghost-api.py BAZA wlasciciel plik-hasla` zakłada konto (hasło losowe do pliku 600), potem `wpisy`, `eksport`, `klucz` (tabela w nagłówku skryptu).
4. **Motyw**: `node24 KATALOG/current/node_modules/gscan/bin/cli.js KATALOG/content/themes/motyw` przed aktywacją (`references/themes.md`).
5. **Praca z treścią**: Content API z kluczem (`GET /ghost/api/content/posts/?key=…`) do front-endu, Admin API do redakcji (`references/content-and-api.md`).
6. **Zakończenie**: `instancja.sh stop KATALOG` albo `usun`, który odinstalowuje instancję i czyści wpis w rejestrze CLI. Port zwolniony, procesu Node nie zostaje.

Konfiguracja adresów, poczty i logów: `references/configuration.md`. Kopie, produkcja i aktualizacje: `references/production-and-backups.md`.

## Przepisy

### Skrypty paczki i narzędzia CLI bez instancji

```bash przepis
ghost --version 2>&1 | tail -1
ghost install --help 2>&1 | grep -c -- '--archive'
bash "$SKILL_DIR/scripts/instancja.sh" 2>&1 | head -1 || true
python3 "$SKILL_DIR/scripts/ghost-api.py" 2>&1 | head -1 || true
ls /danaco-nexus/danaco-programs/applications/ghost/program/ | grep -c 'ghost-6.65.0.tgz'
# oczekiwane: Ghost-CLI version: 1.32.5
# oczekiwane: 1
# oczekiwane: użycie: instancja.sh
# oczekiwane: Obsługa Ghost 6 przez Admin API
```

### Adres publiczny, przekierowanie na https i mapa strony

```bash przepis
# limit: 400
K=$PWD/blog
trap 'bash "$SKILL_DIR/scripts/instancja.sh" usun "$K" > /dev/null 2>&1' EXIT
bash "$SKILL_DIR/scripts/instancja.sh" start "$K" 20961 https://blog.klient.pl
echo "bez nagłówka: $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:20961/)"
echo "za proxy: $(curl -s -o /dev/null -w '%{http_code}' -H 'X-Forwarded-Proto: https' http://127.0.0.1:20961/)"
curl -s -H 'X-Forwarded-Proto: https' http://127.0.0.1:20961/ | grep -o '<link rel="canonical" href="[^"]*"'
curl -s -H 'X-Forwarded-Proto: https' http://127.0.0.1:20961/sitemap.xml | grep -o '<loc>https://blog.klient.pl/sitemap-pages.xml'
cd blog && ghost config url
ghost config set mail.transport SMTP --no-prompt > /dev/null && ghost config get mail.transport
# oczekiwane: instancja działa: http://127.0.0.1:20961
# oczekiwane: bez nagłówka: 301
# oczekiwane: za proxy: 200
# oczekiwane: <link rel="canonical" href="https://blog.klient.pl/"
# oczekiwane: <loc>https://blog.klient.pl/sitemap-pages.xml
# oczekiwane: https://blog.klient.pl
# oczekiwane: SMTP
```

### Obieg treści: właściciel, wpisy, eksport, klucz Content API i kontrola motywu

```bash przepis
# limit: 600
K=$PWD/blog
trap 'bash "$SKILL_DIR/scripts/instancja.sh" usun "$K" > /dev/null 2>&1' EXIT
B=http://127.0.0.1:20962
bash "$SKILL_DIR/scripts/instancja.sh" start "$K" 20962 > /dev/null
python3 "$SKILL_DIR/scripts/ghost-api.py" $B wlasciciel haslo.txt
stat -c 'prawa hasła %a' haslo.txt
grep -v '^#' "$SKILL_DIR/assets/wpisy-przyklad.json.szablon" > wpisy.json
python3 "$SKILL_DIR/scripts/ghost-api.py" $B wpisy haslo.txt wpisy.json
python3 "$SKILL_DIR/scripts/ghost-api.py" $B eksport haslo.txt eksport.json
python3 "$SKILL_DIR/scripts/ghost-api.py" $B klucz haslo.txt klucz.txt Odczyt
curl -s "$B/ghost/api/content/posts/?key=$(cat klucz.txt)&fields=title,slug" | jq -r '.posts[0].slug'
curl -s "$B/ghost/api/content/posts/?key=zly" | jq -r '.errors[0].code'
curl -s "$B/zazolc-gesla-jazn-pierwszy-wpis/" | grep -o '<meta name="description" content="[^"]*"'
node24 blog/current/node_modules/gscan/bin/cli.js blog/content/themes/casper | grep -o 'compatible with Ghost 6.x'
(cd blog && ghost backup --no-prompt 2>&1 | grep -o 'Prompts have been disabled' || true)
# oczekiwane: właściciel założony
# oczekiwane: prawa hasła 600
# oczekiwane: published http://127.0.0.1:20962/zazolc-gesla-jazn-pierwszy-wpis/
# oczekiwane: draft http://127.0.0.1:20962/p/
# oczekiwane: tabel 20
# oczekiwane: integracja 'Odczyt' utworzona
# oczekiwane: zazolc-gesla-jazn-pierwszy-wpis
# oczekiwane: UNKNOWN_CONTENT_API_KEY
# oczekiwane: <meta name="description" content="Pierwszy wpis na blogu Pracowni Lipowej."
# oczekiwane: compatible with Ghost 6.x
# oczekiwane: Prompts have been disabled
```

Polski tytuł dostaje slug z transliteracją, `custom_excerpt` trafia do `description`, szkic ma adres `/p/UUID/`. Drugie wywołanie `wlasciciel` na skonfigurowanej instancji kończy się komunikatem i kodem 1.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `canonical`, mapa strony i RSS wskazują `localhost:2368` | `url` w konfiguracji nie zależy od `--port` | `ghost config url ADRES` przed treścią, potem restart |
| żądania do portu lokalnego dają 301 na `https://127.0.0.1…` | adres publiczny jest https | nagłówek `X-Forwarded-Proto: https` (w proxy zawsze go ustaw) |
| `ghost backup --no-prompt` kończy się `Prompts have been disabled` (na instancji bez właściciela: `Cannot export content from a blog that hasn't been set up`) | polecenie żąda danych logowania interaktywnie | eksport JSON przez `ghost-api.py eksport` plus kopia `content/` |
| `EACCES` na `~/.ghost` | CLI wywołane z pominięciem nakładki; katalog domowy jest zamknięty do zapisu | wołaj `ghost` po nazwie z `PATH`; nakładka sama przestawia stan |
| aplikacja nie startuje na Node 26 | Ghost 6 wymaga Node 24 | `ghost` używa go sam; do własnych skryptów `node24` i `npm24` |
| `ghost ls` pokazuje instancje, których katalog usunięto `rm` | wpis w rejestrze CLI nie znika z katalogiem | `instancja.sh usun` albo `ghost uninstall` w katalogu |
| `ghost doctor` poza katalogiem instancji | polecenie działa w instancji | uruchom w katalogu instancji |
| `Error: write EPIPE` przy `ghost … \| head` | CLI nie toleruje zamkniętego potoku | czytaj całe wyjście (`\| tail -1`, `\| grep`) albo zapisz do pliku |
| e-maile (logowanie członków, zaproszenia) nie dochodzą | domyślny transport `Direct` | SMTP w sekcji `mail` konfiguracji; newsletter masowy wymaga osobnej usługi w panelu (`references/configuration.md`) |
| instalacja zajmuje 1,2 GB | zależności i silnik w katalogu instancji | katalog w projekcie, po pracy `usun` |

## Pliki paczki

- `references/configuration.md` — adresy, porty, https za proxy, poczta SMTP, logi, `ghost config`; sięgnij przy ustawianiu instancji.
- `references/content-and-api.md` — Admin API i Content API, format wpisów, polskie sluggi, eksport i import, klucze; sięgnij przy automatyzacji redakcji.
- `references/themes.md` — struktura motywu, kontrola gscanem z błędami zmierzonymi na motywie szkicowym, pomiar Lighthouse Caspera; sięgnij przy motywie klienta.
- `references/production-and-backups.md` — kopie, aktualizacje, wiele instancji, bezpieczeństwo, MySQL i proxy; sięgnij przed oddaniem bloga klientowi.
- `scripts/instancja.sh` — instalacja, start, stop i usunięcie instancji z archiwum wzorcowego.
- `scripts/ghost-api.py` — właściciel, wpisy, eksport i klucz Content API przez Admin API.
- `assets/wpisy-przyklad.json.szablon` — wzór wpisów (jeden opublikowany, jeden szkic); wiersze z `#` usuń przy kopiowaniu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ghost` · danaco-id-1081 · plik `SKILL.md`
