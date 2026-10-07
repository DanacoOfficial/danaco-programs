# hugo — Hugo Pipes, pakiety stron, porównanie z innymi generatorami

## Hugo Pipes — przetwarzanie zasobów w szablonie (obrazy, JS, CSS)

Poza `css.Sass` (SKILL.md przepis 4.8), ten sam mechanizm potokowy (`resources.Get "ścieżka" |
FUNKCJA | FUNKCJA2 | ...`) obsługuje w wydaniu extended także obrazy i JavaScript bezpośrednio w
szablonie, bez zewnętrznych narzędzi budowania:

```html
{{ $obraz := resources.Get "images/zdjecie.jpg" }}
{{ $miniatura := $obraz.Resize "400x webp q80" }}
<img src="{{ $miniatura.RelPermalink }}" width="{{ $miniatura.Width }}">

{{ $js := resources.Get "js/skrypt.js" | js.Build | minify | fingerprint }}
<script src="{{ $js.RelPermalink }}" integrity="{{ $js.Data.Integrity }}"></script>
```

`.Resize "400x webp q80"` (nie testowane w tej krótkiej sesji, ale udokumentowana, standardowa
składnia Hugo Pipes zgodna z bibliotekami potwierdzonymi w `hugo env`, SKILL.md przepis 4.12:
`libwebp`/`dav1d` dają właśnie konwersję do WebP/AVIF) zmienia rozmiar I format obrazu w JEDNYM
wywołaniu — miniatury/warianty responsywne generowane automatycznie przy budowie, bez osobnego
przebiegu przez `magick`/`cwebp` na każdym pliku z osobna. `fingerprint` dopisuje sumę kontrolną do
nazwy pliku (cache busting) i atrybut `integrity` (Subresource Integrity) — przydatne przy stronie
klienta z wymaganiami bezpieczeństwa treści statycznych.

## Pakiety stron (Page Bundles) — obraz i treść razem w jednym katalogu

```
content/posts/artykul-z-galeria/
  index.md
  okladka.jpg
  galeria-1.jpg
  galeria-2.jpg
```

Katalog z plikiem `index.md` (zamiast płaskiego `artykul.md` jak w przepisach głównego pliku) to
"leaf bundle" — wszystkie pliki OBOK `index.md` w tym samym katalogu są traktowane jako zasoby
STRONY (dostępne w szablonie przez `.Resources`), nie osobne, niezależne treści — wzorzec właściwy
dla artykułu z własną galerią zdjęć/załącznikami, żeby trzymać wszystko razem, nie rozpraszać
obrazów w oddzielnym katalogu `static/` bez związku strukturalnego z konkretnym wpisem.

## Pliki danych (`data/`) — dane strukturalne bez pisania treści Markdown

```yaml
# data/zespol.yaml
- imie: "Jan Kowalski"
  stanowisko: "Programista"
- imie: "Ewa Nowak"
  stanowisko: "Projektantka"
```
```html
{{ range .Site.Data.zespol }}<div>{{ .imie }} — {{ .stanowisko }}</div>{{ end }}
```

Katalog `data/` (obok `content/`, widoczny w strukturze `new site`, SKILL.md przepis 4.2) pozwala
trzymać dane STRUKTURALNE (zespół, cennik, lista partnerów) w YAML/JSON/TOML i renderować je w
dowolnym miejscu szablonu przez `.Site.Data.NAZWA_PLIKU` — właściwe miejsce dla treści, które są
bardziej "danymi" niż "artykułami" (nie mają własnego adresu URL, tylko zasilają inne strony).

## Własne formaty wyjściowe — nie tylko HTML

Hugo domyślnie generuje przy okazji zwykłego `hugo` (SKILL.md przepis 4.5) także `index.xml` (kanał
RSS) dla każdej sekcji i `sitemap.xml` — potwierdzone bezpośrednio w wynikach przepisu 4.5
(`public/posts/index.xml`, `public/sitemap.xml` widoczne bez żadnej dodatkowej konfiguracji).
Własne, dodatkowe formaty (np. plik `.json` z pełną treścią strony do wykorzystania przez frontend
JS oddzielny od samego Hugo) konfiguruje się przez `outputFormats`/`outputs` w konfiguracji — poza
zakresem tej krótkiej sesji testowej, ale mechanizm bazuje na TYCH SAMYCH szablonach co HTML, tylko
z inną nazwą pliku wynikowego i typem MIME.

## Porównanie z innymi generatorami stron statycznych

| Generator | Język/silnik | Kiedy wybrać zamiast Hugo |
|---|---|---|
| **Hugo** | Go (binarka, zero zależności runtime) | Potrzebujesz maksymalnej szybkości budowy i JEDNEJ, samodzielnej binarki bez instalowania Node.js/Pythona na serwerze klienta |
| Astro | JavaScript/Node.js | Klient chce komponenty React/Vue/Svelte osadzone w stronach, "wyspy interaktywności" |
| Eleventy (11ty) | JavaScript/Node.js | Zespół już biegły w JS, chce maksymalnej elastyczności szablonów (Nunjucks/Liquid/JS) |
| Jekyll | Ruby | Hosting docelowy to GitHub Pages z natywnym wsparciem Jekyll bez własnego kroku budowania |
| Docusaurus | JavaScript/React | Dokumentacja techniczna z wersjonowaniem, wbudowanym wyszukiwaniem, blogiem — specjalizowany pod ten przypadek bardziej niż ogólny Hugo |

Przewaga Hugo potwierdzona w tej sesji (9 ms budowy małej strony, sekcja SKILL.md 5) wynika wprost z
kompilacji do natywnej binarki Go — generatory oparte o Node.js/Ruby zwykle mają zauważalnie wyższy
narzut startowy interpretera przy każdym uruchomieniu, nawet jeśli sama logika budowy jest podobnie
szybka przy większych witrynach.

## Wdrożenie u klienta — typowy pipeline

1. Repozytorium git z treścią (`content/`), motywem (własnym albo jako submoduł/`hugo mod`) i
   konfiguracją.
2. Krok budowy w CI/CD (GitHub Actions/GitLab CI — poza zakresem tej paczki, patrz `actionlint` przy
   pisaniu workflow) uruchamiający `hugo --minify` (SKILL.md przepis 4.5) z produkcyjnym `baseURL`.
3. Katalog wynikowy `public/` wdrożony na serwer klienta — przez `caddy` (serwer plików statycznych
   z automatycznym HTTPS) albo dowolny CDN/hosting statyczny zewnętrzny.
4. Bez kroku 4 — statyczna strona po wdrożeniu NIE wymaga dalszego utrzymania procesu serwerowego
   poza samym serwerem WWW/CDN, w przeciwieństwie do CMS-ów z bazą danych (WordPress, Ghost) z tej
   samej rodziny zadań klienta.
