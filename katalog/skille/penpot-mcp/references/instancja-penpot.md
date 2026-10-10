---
skill: penpot-mcp
danaco-id: danaco-id-0589
program: penpot-mcp
plik: references/instancja-penpot.md
temat: "Jednorazowy Penpot 2.17.0 w sesji: postawienie, połączenie wtyczki, eksport pliku .penpot, sprzątanie"
---

# Instancja Penpota na serwerze

Kiedy czytać ten plik: zanim zaczniesz projektować bez projektu klienta, albo gdy `penpot-jednorazowy.sh start` nie przechodzi.
Decyzja właściciela: Penpot jest **jednorazowy w sesji**, wynik to plik `.penpot` w katalogu projektu.

## Co musi działać

```
Chromium bez okna (przegladarka-penpot.js) ── otwiera plik Penpota, ładuje wtyczkę z http://localhost:4400
        │                                     wtyczka łączy się z ws://localhost:4402
        ▼                                                      │
Penpot 2.17.0 (podman-compose, 127.0.0.1:19001)                ▼
                                              penpot-mcp (HTTP /mcp na 12130, WebSocket 4402)
                                                          ▲
                                       Ty: scripts/mcp-klient.py (execute_code, export_shape)
```

Człowieka z przeglądarką zastępuje skrypt, więc tunel SSH jest zbędny: wszystko działa na jednym hoście.

## Postawienie (jedno polecenie, ok. 1 minuty przy obrazach w pamięci konta)

```bash
$SKILL_DIR/scripts/penpot-jednorazowy.sh start Nazwa-pliku   # wypisuje adres MCP i identyfikator pliku
$SKILL_DIR/scripts/mcp-klient.py http://127.0.0.1:12130/mcp kod ekran.js
$SKILL_DIR/scripts/mcp-klient.py http://127.0.0.1:12130/mcp eksport ID_PLANSZY ekran.png   # potem Read na PNG
$SKILL_DIR/scripts/penpot-jednorazowy.sh eksport $PROJEKT/ekran.penpot
$SKILL_DIR/scripts/penpot-jednorazowy.sh stop
```

Pierwsze uruchomienie pobiera obrazy `penpotapp/frontend`, `backend`, `exporter`, `mcp` oraz postgres, valkey i mailcatcher
(kilka minut, ok. 2 GB w pamięci konta). Katalog roboczy: `$TMPDIR/penpot-sesja` (zmienna `PENPOT_ROBOCZY`).

## Dlaczego tak (decyzje, które sprawdziłem, a nie założyłem)

- **Podman, nie docker.** Demon `docker` na tym serwerze jest produkcyjny i skill `docker` zabrania zakładania w nim kontenerów próbnych.
  `podman-compose` działa rootless; plik `assets/penpot-compose.yaml` ma nazwy obrazów z `docker.io/` (bez tego podman
  odmawia: brak zdefiniowanych rejestrów), port `127.0.0.1:19001` i bez konsoli administratora.
- **Wersja 2.17.0, nie 2.18.** Serwer `penpot-mcp` w katalogu to 2.17; wtyczka i serwer muszą mieć tę samą wersję.
  Obraz `admin-console` w 2.17.0 nie istnieje; zależność usunięto z pliku compose, a flaga `enable-admin-console` z `PENPOT_FLAGS`.
- **Porty 4400 i 4402 są zaszyte we wtyczce** (`ws://localhost:4402`). Dlatego serwer MCP ma WebSocket na 4402, a wtyczka jest
  serwowana na 4400. Jeśli port zajęty przez inną sesję, `start` zawiedzie przy MCP: poczekaj na zwolnienie portów 4400 i 4402
  albo poczekaj; nie zmieniaj wtyczki.
- **Własny serwer plików wtyczki** (`serwer-wtyczki.py`), bo `python3 -m http.server` nie wysyła nagłówka CORS, a Penpot
  pobiera `manifest.json` z innego pochodzenia: bez nagłówka instalacja kończy się błędem CORS w konsoli.
- **Konto i plik zakłada API RPC** (`prepare-register-profile` → `register-profile` → `login-with-password` → `create-file`),
  bo wersja bez weryfikacji e-mail pozwala na rejestrację bez poczty.
- **Eksport pliku**: `export-binfile` odpowiada strumieniem zdarzeń; ostatnie zdarzenie `end` niesie adres pliku `.penpot`
  (archiwum ZIP), który skrypt pobiera. Wynik otwiera się w Penpocie klienta przez import.

## Sprzątanie

`stop` zatrzymuje przeglądarkę, serwer wtyczki i MCP, robi `compose down -v` (woluminy z danymi pliku znikają, dlatego **eksport
przed stop**) i czyści woluminy. Obrazy zostają w pamięci konta: kolejny start jest szybki; usunięcie: `podman image rm`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `penpot-mcp` · danaco-id-0589 · plik `references/instancja-penpot.md`
