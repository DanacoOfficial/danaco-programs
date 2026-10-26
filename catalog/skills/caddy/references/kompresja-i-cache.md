---
skill: caddy
danaco-id: danaco-id-0254
program: caddy
plik: references/kompresja-i-cache.md
temat: "Kompresja, pliki pre-kompresowane (ect, brotli, zstd) i cache statycznych zasobów w Caddy, z pomiarami"
---

# Kompresja i cache

**Kiedy czytać ten plik.** Gdy zmniejszasz transfer strony, przygotowujesz pliki `.gz`/`.br`/`.zst` albo ustawiasz `Cache-Control`.

## Co robi serwer, czego nie robi

- `encode zstd gzip` kompresuje odpowiedzi w locie, domyślnymi poziomami (tanimi). Brotli w rdzeniu jako kompresor w locie nie istnieje (moduły: `http.encoders.gzip`, `http.encoders.zstd`).
- `file_server { precompressed br zstd gzip }` odsyła gotowy plik `nazwa.br`, `nazwa.zst`, `nazwa.gz`, jeśli klient go akceptuje, i dopisuje `Vary: Accept-Encoding`. Kompresja jest wtedy za darmo w czasie żądania i może używać najwyższych poziomów.
- Kolejność w `precompressed` to kolejność preferencji serwera. Brotli pierwszy: najmniejszy wynik tam, gdzie klient go zna.

## Pomiar (pakiet JS 330 774 B, localhost)

| Wariant | Bajty | Mediana żądania (50 prób) |
|---|---|---|
| bez kompresji | 330 774 | 6,7 ms |
| gzip w locie (`encode`) | 46 008 | 7,7 ms |
| gzip pre-kompresowany (`ect -gzip -9`) | 35 269 | nie mierzono osobno |
| zstd pre-kompresowany (`-19`) | 32 536 | nie mierzono osobno |
| brotli pre-kompresowany (q11) | 29 415 | 5,6 ms |

Na localhost czas jest rzędu kilku milisekund w każdym wariancie; liczy się liczba bajtów w łączu.

Cała strona Nexus Home (34 pliki tekstowe, 553 034 B): gzip 105 902 B, zstd 103 429 B, brotli 92 779 B. HTML strony głównej: 23 708 B, gzip 6 044, brotli 5 533. Wniosek: brotli wygrywa 12–17% z gzip-em, a pre-kompresja jest wyraźnie lepsza niż kompresja w locie na dużych plikach. Na małych (poniżej kilku kB) różnice giną; plików poniżej 256 B nie kompresuj.

Mały plik pojedynczy (14 163 B): `ect -gzip -9` 4 317 B, zwykły `gzip -9` 4 430 B, zstd 4 302 B, brotli 4 038 B.

## Procedura

1. Zbuduj stronę do katalogu wdrożeniowego (kopia, nie źródła).
2. `scripts/prekompresja.sh KATALOG` tworzy warianty dla `html css js mjs json svg xml txt webmanifest`, pomija pliki poniżej 256 B i usuwa wariant, który nie zmniejsza pliku o co najmniej 5%. Pomija pliki już skompresowane (woff2, png, jpg, webp, avif, mp4). Ponowne uruchomienie przelicza tylko zmienione pliki (porównanie dat). Czas całej strony: około 8 s.
3. `precompressed br zstd gzip` w `file_server`, `encode zstd gzip` dla reszty.
4. `scripts/pomiar-kompresji.sh URL` pokazuje dla czterech wartości `Accept-Encoding`, co serwer naprawdę zwrócił (`brak` oznacza brak kompresji).
5. Obrazy: nie przez Caddy. Przed wdrożeniem `ect`, `oxipng`, `cwebp`, `avifenc` (skille tych programów); zdjęcia i wideo nie są kompresowane `encode`.

## Pułapki

- Plik `.br` starszy od źródła serwuje nieaktualną treść. Prekompresja ma być ostatnim krokiem wdrożenia, a skrypt porównuje daty.
- Serwer nie kompresuje odpowiedzi poniżej progu i typów niepasujących do listy `encode`; sprawdź `Content-Encoding` na realnym pliku.
- `HEAD` na odpowiedź kompresowaną w locie zwraca mylącą długość; mierz GET-em.
- Klient z samym `Accept-Encoding: br` bez plików `.br` dostaje dane bez kompresji.

## Cache

| Zasób | Nagłówek | Powód |
|---|---|---|
| HTML (`/`, `*.html`) | `no-cache` | zawsze rewalidowany; `ETag` daje 304 bez treści |
| zasób z odciskiem w nazwie | `public, max-age=31536000, immutable` | nazwa zmienia się z treścią |
| zasób bez odcisku (`/css/*`, `/js/*`, czcionki, obrazy) | `public, max-age=3600` | poprawka widoczna najwyżej po godzinie |
| odpowiedzi API | `no-store` lub nic | nie cache'uj danych użytkownika |

Pomiar rewalidacji: żądanie z `If-None-Match` na nagłówku `ETag` zwraca 304 i 0 B, mediana 1,7 ms wobec 5–8 ms dla pełnego pobrania. `ETag` Caddy dla wariantów pre-kompresowanych różni się od wariantu bez kompresji; rewalidację mierz z tym samym `Accept-Encoding`.

Odcisk w nazwie generuje build (hash zawartości). Jeśli narzędzie budujące go nie robi, a strona ma stałe nazwy, nie udawaj `immutable`; zgłoś potrzebę zmiany buildu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `references/kompresja-i-cache.md`
