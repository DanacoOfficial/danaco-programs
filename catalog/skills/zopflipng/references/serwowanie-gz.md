---
skill: zopflipng
danaco-id: danaco-id-0998
program: zopflipng
plik: references/serwowanie-gz.md
temat: "Prekompresja zasobów statycznych do gzip z zopfli, konfiguracja serwera i weryfikacja"
---
# Serwowanie plików gz

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy strona statyczna ma serwować gotowe pliki `.gz` zamiast kompresować przy każdym żądaniu.

## Co kompresować

Pliki tekstowe: HTML, CSS, JS, SVG, JSON, XML, TXT, mapy źródeł. Nie kompresuj obrazów rastrowych, filmów ani archiwów
(są już skompresowane). Pliki poniżej ok. 150 bajtów nie zyskują, bo nagłówek gzip ma stały narzut.

## Przebieg

```bash
scripts/prekompresja-gz.sh public/
```

Skrypt tworzy `plik.gz` obok `plik` dla pasujących rozszerzeń, sprawdza `gzip -t`, a w raporcie podaje rozmiar przed i po.
Zopfli jest wolniejszy niż `gzip -9` (sekundy dla dużych plików), więc uruchamia się raz przy publikacji, nie przy każdym żądaniu.
Typowy zysk zopfli względem `gzip -9`: kilka procent (próba na małym JSON: 407 B wobec 423 B).

## Serwer

Caddy serwuje gotowe pliki z opcją `precompressed`:

```
example.pl {
    root * /srv/strona
    file_server {
        precompressed gzip
    }
}
```

Dla Nginx: `gzip_static on;`. Serwer odpowiada `Content-Encoding: gzip` tylko, gdy klient wysłał `Accept-Encoding: gzip`.
Weryfikacja: `curl -sI -H 'Accept-Encoding: gzip' https://example.pl/styl.css | grep -i content-encoding`.

## Aktualność

Pliki `.gz` trzeba odtworzyć po każdej zmianie źródła; nieaktualny `.gz` serwuje starą treść. W potoku publikacji uruchamiaj
prekompresję jako ostatni krok po budowie, a stare `.gz` usuń przed nią.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zopflipng` · danaco-id-0998 · plik `references/serwowanie-gz.md`
