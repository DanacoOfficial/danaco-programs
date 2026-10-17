---
skill: caddy
danaco-id: danaco-id-0254
program: caddy
plik: references/bledy-typowe-agenta.md
temat: "Czego model nie robi albo robi źle przy Caddy: zapis zły i dobry, z pomiarem"
---

# Błędy typowe agenta

**Kiedy czytać ten plik.** Po napisaniu Caddyfile, przed uruchomieniem. Każdy punkt to błąd, który model popełnia zwykle bez ostrzeżenia, bo konfiguracja się ładuje i „wygląda dobrze”. Wszystkie sprawdzone na Caddy 2.11.4.

## 1. Nagłówki z pamięci, nie z analizy strony

Zły: skopiowane z poradnika `Content-Security-Policy "default-src 'self' 'unsafe-inline' 'unsafe-eval'"`. Dyrektywa przepuszcza wszystko, co CSP ma blokować, więc daje wynik dobrze wyglądający i nic nie chroni.
Dobry: najpierw `scripts/inline-csp.sh KATALOG`; jeśli stron nie ma inline, CSP zaczyna od `default-src 'none'` i dopisuje tylko to, co strona woła (`script-src 'self'`, `style-src 'self'`, `img-src 'self' data:`, `font-src 'self'`, `connect-src 'self'`, `base-uri 'none'`, `form-action 'self'`, `frame-ancestors 'none'`). Szczegóły: `naglowki-i-csp.md`.

## 2. Przekierowanie HTTP na HTTPS gubi port

Objaw: instancja próbna z `https_port 21381` przekierowuje `http://localhost:21380/` na `https://localhost/` (bez portu) i próba kończy się odmową połączenia. Automatyczne przekierowanie zna tylko standardowy port.
Dobry: w próbie `auto_https disable_redirects` i jawny blok `http://localhost:21380 { redir https://localhost:21381{uri} permanent }`. Na produkcji (porty 80 i 443) automatyczne przekierowanie działa i jawnego bloku nie trzeba.

## 3. `HEAD` do pomiaru kompresji

`curl -I` na odpowiedź kompresowaną dynamicznie pokazuje bezsensowną długość (w próbie `content-length: 20` dla HTML 23708 B). Mierzysz GET z `-o /dev/null -w '%{size_download}'`. Skrypty paczki używają GET.

## 4. Kompresja „gzip” i uznanie sprawy za załatwioną

Rdzeń Caddy nie ma `encode br`: klient z samym `Accept-Encoding: br` dostaje plik bez kompresji (w próbie 330774 B). Przeglądarki oferują `gzip, deflate, br, zstd` i dostają zstd, ale to wariant słabszy od brotli q11. Zły: `encode gzip`. Dobry: pliki `.br`, `.zst`, `.gz` przygotowane przez `scripts/prekompresja.sh` i `file_server { precompressed br zstd gzip }` plus `encode zstd gzip` dla odpowiedzi dynamicznych. Zysk na 330 kB JS: gzip dynamiczny 46008 B, gzip pre-kompresowany 35269 B, brotli 29415 B.

## 5. `immutable` bez odcisku

`Cache-Control: public, max-age=31536000, immutable` na `/js/app.js` oznacza, że użytkownik nie zobaczy poprawki przez rok. Reguła `immutable` dotyczy tylko nazw z odciskiem (`app.3f9a1c.js`), dopasowanych `path_regexp \.[0-9a-f]{6,}\.(js|css|woff2|svg|png)$`. Wszystko inne: godzina i `ETag` (Caddy dodaje go sam), HTML: `no-cache`.

## 6. `header /index.html` zamiast dopasowania po ścieżce żądania

Żądanie `/` nie ma w ścieżce `index.html`. Reguła `@html path / *.html` obejmuje oba przypadki.

## 7. Dwa `header` na to samo pole

Drugi `header Cache-Control …` nadpisuje pierwszy. W SPA reguła „wszystko inne ma `no-cache`” zapisana jako `not path_regexp odcisk` (nazwa bez wzorca) dopasowała wszystko i zdjęła `immutable` z plików z odciskiem. Dobry: ten sam wzorzec w obu matcherach, a wynik sprawdzony `curl -sI` na pliku z odciskiem i bez.

## 8. Proxy bez kontroli zdrowia

Zły: `reverse_proxy a b c` bez niczego więcej. Gdy jedno zaplecze padnie, co trzecie żądanie dostaje 502 (w próbie z dwoma zapleczami i jednym martwym: 10 z 20). Dobry: `lb_try_duration 2s` (ponowienie na zdrowym) plus aktywna `health_uri`/`health_interval`: 0 błędów z 20 po dwóch sekundach. Przy jednym zapleczu sam `lb_try_duration` zamienia krótki restart w opóźnienie zamiast w 502.

## 9. Kontrola zdrowia na ścieżce, która zawsze odpowiada 200

`health_uri /` na aplikacji, która renderuje stronę bez bazy, nie wykryje awarii bazy. Zdrowie ma sprawdzać to, od czego zależy odpowiedź, na osobnej, taniej ścieżce, i zwracać 503, gdy zależność nie działa. Test: zepsuj zależność i sprawdź, czy `rozklad-zaplecza.sh` przestaje kierować ruch.

## 10. WebSocket „na wszelki wypadek” z dodatkowymi nagłówkami

Caddy sam obsługuje `Upgrade`; ręczne `header_up Connection upgrade` jest zbędne i bywa szkodliwe. `reverse_proxy` do zaplecza WebSocket działa bez dodatków (próba: echo przez proxy w ~300 ms). Strumienie SSE potrzebują `flush_interval -1`.

## 11. Limit rozmiaru ustawiony globalnie

`request_body { max_size 1KB }` na całym serwerze zepsuje formularze i wysyłki. Limit ustaw na ścieżce wysyłki w osobnym `handle`, a dla reszty dużo wyższy. Sprawdź oba: 413 przy 4000 B i 200 przy 500 B.

## 12. Certyfikat własny i `curl -k`

`-k` wyłącza weryfikację także tego, co chcesz sprawdzić. Przy `tls internal` użyj `--cacert $XDG_DATA_HOME/caddy/pki/authorities/local/root.crt --resolve host:port:127.0.0.1`. Wtedy łańcuch i nazwa są naprawdę sprawdzone.

## 13. Adres bez schematu i porty

Adres z nazwą hosta bez schematu (`localhost:21381`) w nagłówku bloku oznacza HTTPS i włącza automatyczne przekierowanie z portu HTTP. Jawny schemat `http://` albo `https://` oraz `auto_https off` w blokach HTTP-owych usuwają niespodzianki. Brak uprawnień do portów poniżej 1024 objawia się błędem `permission denied` przy starcie.

## 14. `pkill` po nazwie

Zob. `przeplyw-pracy.md`: na tym serwerze działa produkcyjny serwer Caddy na tej samej binarce, a `pkill -f` potrafi zabić własną powłokę. Zapisuj numer procesu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `references/bledy-typowe-agenta.md`
