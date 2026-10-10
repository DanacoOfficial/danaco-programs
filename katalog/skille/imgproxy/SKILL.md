---
name: imgproxy
description: "Serwer HTTP przetwarzający obrazy na żądanie (imgproxy 4.0.15, Go i libvips): opcje w adresie URL skalują (rs:fit, rs:fill), kadrują z inteligentnym wyborem fragmentu (g:sm), zmieniają format na AVIF, WebP, JPEG lub PNG, dodają znak wodny i rozmycie; z IMGPROXY_AUTO_AVIF i IMGPROXY_AUTO_WEBP wybiera format według nagłówka Accept przeglądarki, z IMGPROXY_KEY i IMGPROXY_SALT przyjmuje tylko podpisane adresy. Używaj zawsze, gdy sklep, CMS albo serwis klienta ma serwować responsywne warianty zdjęć (srcset, miniatury, AVIF dla nowych przeglądarek) bez generowania ich przy budowaniu strony, gdy trzeba zaprojektować wdrożenie serwera obrazów albo sprawdzić adresy przetwarzania. Jednorazowe przetworzenie plików rób w vips, sharp albo magick, bez stawiania serwera."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0971
  program: imgproxy
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "4.0.15"
---

# imgproxy

Długo działający serwer HTTP: każde żądanie zawiera w ścieżce opcje przetwarzania i adres źródła,
a odpowiedzią jest gotowy obraz. Zdjęcie 640×853 do AVIF 400×300 z inteligentnym kadrem zajęło
138 ms, do JPEG 300 px kilka milisekund. Serwer nie kończy się sam — uruchamiaj go w tle i zawsze
zatrzymuj po zadaniu.

## Kiedy `imgproxy`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| serwis klienta z tysiącami zdjęć i wariantami pod `srcset` | `imgproxy` za `caddy` albo CDN |
| AVIF dla przeglądarek, które go przyjmują, JPEG dla reszty | `imgproxy` z `IMGPROXY_AUTO_AVIF=true` |
| jednorazowo przetworzyć katalog zdjęć | `vips`, `sharp`, `magick` — bez serwera |
| warianty generowane przy budowie strony (Astro, Next) | `sharp` w procesie budowania |
| kompresja gotowych plików | `caesiumclt`, `mozjpeg-cjpeg`, `avifenc` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `imgproxy` → `/danaco-nexus/danaco-programs/bin/imgproxy` → `serwery/imgproxy/program/imgproxy` |
| wersja | `imgproxy version` → `4.0.15` (build lokalny z libvips 8.18) |
| podpolecenia | `version`, `health` (sprawdza serwer z bieżącej konfiguracji), `help` |
| konfiguracja | wyłącznie zmienne środowiska `IMGPROXY_*`; domyślny adres `:8080` — zawsze ustaw `IMGPROXY_BIND` |

## Adres żądania

```
http://127.0.0.1:PORT/PODPIS/OPCJA/OPCJA/.../plain/ZRODLO@FORMAT
```

- `PODPIS` — `insecure`, gdy serwer nie ma klucza; z kluczem — HMAC (skrypt `scripts/podpisz.py`).
- `ZRODLO` — `local:///sciezka` względem `IMGPROXY_LOCAL_FILESYSTEM_ROOT` albo adres `http(s)://`.
- `@FORMAT` — `avif`, `webp`, `jpg`, `png`; bez niego format źródła albo wybór według `Accept`.

| Opcja | Działanie |
|---|---|
| `rs:TYP:W:H` | skalowanie; typy `fit`, `fill`, `fill-down`, `force`, `auto`; `0` = wymiar z proporcji |
| `g:sm`, `g:ce`, `g:no` … | punkt odniesienia kadru; `sm` wybiera najciekawszy fragment |
| `c:W:H:GRAW` | przycięcie przed skalowaniem |
| `q:N` | jakość wyjścia |
| `wm:PRZEZR:POZYCJA` | znak wodny z `IMGPROXY_WATERMARK_PATH` (pozycje `ce`, `soea`, `nowe` …) |
| `bl:N`, `sh:N` | rozmycie, wyostrzenie |

## Zmienne środowiska

| Zmienna | Rola |
|---|---|
| `IMGPROXY_BIND=127.0.0.1:PORT` | adres nasłuchu; na serwerze współdzielonym tylko `127.0.0.1` |
| `IMGPROXY_LOCAL_FILESYSTEM_ROOT` | katalog źródeł `local:///`; wskazuj wyłącznie katalog zdjęć projektu |
| `IMGPROXY_KEY`, `IMGPROXY_SALT` | klucz i sól (hex) — włączają obowiązkowe podpisy |
| `IMGPROXY_AUTO_AVIF`, `IMGPROXY_AUTO_WEBP` | wybór formatu według `Accept`, odpowiedź z `Vary: Accept` |
| `IMGPROXY_WATERMARK_PATH` | plik znaku wodnego dla `wm:` |

## Zasady

1. **Zawsze w tle, zawsze zatrzymany.** `scripts/serwer.sh start KATALOG` wybiera wolny port,
   czeka na `/health` i zapisuje PID; `scripts/serwer.sh stop` zabija proces i sprawdza, że port
   nie odpowiada. Osierocony serwer zajmuje port na wspólnej maszynie.
2. **Błędy mają kod 404 i ogólną treść.** Wersja 4 zwraca `Invalid URL` (zła opcja) albo
   `Source is unreachable` (brak pliku); przyczynę ze szczegółami (`error=…`) podaje tylko log
   serwera. Przy 404 czytaj log, nie zgaduj.
3. **Bez klucza każdy może zamówić dowolne przetwarzanie.** Log ostrzega `No keys defined,
   signature checking is disabled`. Wdrożenie publiczne: `IMGPROXY_KEY` i `IMGPROXY_SALT`
   (`openssl rand -hex 32`), adresy podpisywane w aplikacji; adres `insecure` daje wtedy 403.
4. **Format według przeglądarki tylko na życzenie.** Bez `IMGPROXY_AUTO_AVIF` adres bez `@format`
   zwraca format źródła mimo `Accept: image/avif`.
5. **Pamięć podręczna.** Odpowiedź ma `Cache-Control: max-age=31536000, public`; AVIF koduje się
   kilka razy wolniej niż JPEG, więc postaw CDN albo `caddy` z pamięcią podręczną przed serwerem.
6. **`q:` nie jest porównywalne między formatami.** Punkty startowe dla zdjęć: WebP 75–80,
   AVIF 60–65, JPEG 80–85; ostatecznie dobierz metryką `ssimulacra2` na próbce serwisu.

## Przepisy

### 1. Wariant AVIF z inteligentnym kadrem

```bash przepis
mkdir zdjecia
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg zdjecia/foto.jpg
bash "$SKILL_DIR/scripts/serwer.sh" start zdjecia
P=$(cat .imgproxy.port)
curl -s -o miniatura.avif -w '%{http_code} %{content_type}\n' \
  "http://127.0.0.1:$P/insecure/rs:fill:400:300/g:sm/plain/local:///foto.jpg@avif"
bash "$SKILL_DIR/scripts/serwer.sh" stop
file miniatura.avif
# oczekiwane: imgproxy gotowy
# oczekiwane: 200 image/avif
# oczekiwane: imgproxy zatrzymany
# oczekiwane: AVIF
```

### 2. Zestaw szerokości do `srcset`

```bash przepis
mkdir zdjecia
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--6JlGcHl-w.jpg zdjecia/foto.jpg
bash "$SKILL_DIR/scripts/serwer.sh" start zdjecia >/dev/null
P=$(cat .imgproxy.port)
for w in 160 320 480; do
  curl -s -o "foto-$w.webp" "http://127.0.0.1:$P/insecure/rs:fit:$w:0/q:78/plain/local:///foto.jpg@webp"
done
bash "$SKILL_DIR/scripts/serwer.sh" stop >/dev/null
for w in 160 320 480; do file "foto-$w.webp" | grep -o 'Web/P image'; done | sort | uniq -c
# oczekiwane: 3 Web/P image
```

W szablonie strony: `srcset="…rs:fit:480:0… 480w, …rs:fit:800:0… 800w"` z `sizes` dopasowanym do układu.

### 3. Podpisane adresy i format według przeglądarki

```bash przepis
mkdir zdjecia; cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--Jy_8mvs4E.jpg zdjecia/foto.jpg
K=$(openssl rand -hex 32); S=$(openssl rand -hex 32)
IMGPROXY_KEY=$K IMGPROXY_SALT=$S IMGPROXY_AUTO_AVIF=true IMGPROXY_AUTO_WEBP=true \
  bash "$SKILL_DIR/scripts/serwer.sh" start zdjecia >/dev/null
P=$(cat .imgproxy.port)
SCIEZKA=$(python3 -I "$SKILL_DIR/scripts/podpisz.py" "$K" "$S" /rs:fit:300:0/plain/local:///foto.jpg)
for a in 'image/avif,image/webp' 'image/webp' '*/*'; do curl -s -o /dev/null -H "Accept: $a" -w 'podpisany: %{content_type}\n' "http://127.0.0.1:$P$SCIEZKA"; done
curl -s -o /dev/null -w 'insecure: %{http_code}\n' "http://127.0.0.1:$P/insecure/rs:fit:300:0/plain/local:///foto.jpg"
bash "$SKILL_DIR/scripts/serwer.sh" stop >/dev/null
# oczekiwane: podpisany: image/avif
# oczekiwane: podpisany: image/webp
# oczekiwane: podpisany: image/jpeg
# oczekiwane: insecure: 403
```

### 4. Diagnoza 404 z logu serwera

```bash przepis
mkdir zdjecia
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg zdjecia/foto.jpg
bash "$SKILL_DIR/scripts/serwer.sh" start zdjecia >/dev/null
P=$(cat .imgproxy.port)
curl -s -w ' %{http_code}\n' "http://127.0.0.1:$P/insecure/rs:zly:300:0/plain/local:///foto.jpg"
curl -s -w ' %{http_code}\n' "http://127.0.0.1:$P/insecure/rs:fit:300:0/plain/local:///brak.jpg"
bash "$SKILL_DIR/scripts/serwer.sh" stop >/dev/null
grep -o 'error="[^"]*"' .imgproxy.log
# oczekiwane: Invalid URL 404
# oczekiwane: Source is unreachable 404
# oczekiwane: error="Invalid resizing_type: zly
```

### 5. Znak wodny

```bash przepis
mkdir zdjecia
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg zdjecia/foto.jpg
python3 -I "$SKILL_DIR/scripts/znak-wodny.py" znak.png
IMGPROXY_WATERMARK_PATH="$PWD/znak.png" bash "$SKILL_DIR/scripts/serwer.sh" start zdjecia >/dev/null
P=$(cat .imgproxy.port)
curl -s -o bez.jpg "http://127.0.0.1:$P/insecure/rs:fit:300:0/plain/local:///foto.jpg@jpg"
curl -s -o ze-znakiem.jpg "http://127.0.0.1:$P/insecure/rs:fit:300:0/wm:0.8:soea/plain/local:///foto.jpg@jpg"
bash "$SKILL_DIR/scripts/serwer.sh" stop >/dev/null
cmp -s bez.jpg ze-znakiem.jpg || echo "znak wodny nalozony"
# oczekiwane: znak wodny nalozony
```

## Wdrożenie dla projektu klienta

Katalog zdjęć projektu → klucz i sól (`openssl rand -hex 32` dwa razy, w pliku środowiska 0600) →
jednostka systemd z `IMGPROXY_BIND=127.0.0.1:PORT`, `IMGPROXY_KEY`, `IMGPROXY_SALT`,
`IMGPROXY_LOCAL_FILESYSTEM_ROOT`, `IMGPROXY_AUTO_AVIF=true`, `IMGPROXY_AUTO_WEBP=true` →
`caddy` jako odwrotne proxy (`handle_path /img/* { reverse_proxy 127.0.0.1:PORT }`) → podpisywanie
adresów w aplikacji tym samym algorytmem co `scripts/podpisz.py`.

## Pliki paczki

- `scripts/serwer.sh` — start na wolnym porcie z czekaniem na gotowość i zatrzymanie z kontrolą
  portu; używaj w każdej próbie i w skryptach testowych.
- `scripts/znak-wodny.py` — półprzezroczysty prostokąt PNG jako próbny znak wodny (przepis 5).
- `scripts/podpisz.py` — podpis adresu HMAC-SHA256; sięgnij po niego przy serwerze z kluczem i jako
  wzór dla kodu aplikacji klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `imgproxy` · danaco-id-0971 · plik `SKILL.md`
