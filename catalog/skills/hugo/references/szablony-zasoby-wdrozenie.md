---
skill: hugo
danaco-id: danaco-id-1085
program: hugo
plik: references/szablony-zasoby-wdrozenie.md
temat: "Szablony Go, pakiety stron, dane, JS, wielojęzyczność i publikacja przez Caddy"
---

# Szablony, zasoby i wdrożenie w Hugo

Kiedy czytać ten plik: gdy szkielet ze skryptu paczki nie wystarcza i trzeba dopisać własne
szablony, galerię w pakiecie strony, dane strukturalne, skrypt JS, drugą wersję językową albo
przygotować publikację `public/` za Caddy. Wszystkie fragmenty sprawdzone na Hugo 0.166.0 extended
(10.10.2026) z `--panicOnWarning`.

## Układ szablonów (od Hugo 0.146)

| Plik w `layouts/` | Kiedy użyty |
|---|---|
| `baseof.html` | szkielet strony; pozostałe szablony wypełniają w nim `{{ block "main" . }}` |
| `home.html` | strona główna |
| `list.html` | sekcje (`content/blog/_index.md`), listy taksonomii i terminów |
| `page.html` | pojedyncza strona treści |
| `section.html`, `taxonomy.html`, `term.html` | węższe odpowiedniki `list.html`, gdy potrzebny inny wygląd |
| `_partials/nazwa.html` | fragment wstawiany `{{ partial "nazwa.html" . }}` |
| `_shortcodes/nazwa.html` | skrót w treści `{{< nazwa >}}…{{< /nazwa >}}` (`.Inner` to zawartość) |

Układ sprzed Hugo 0.146 (`layouts/_default/single.html`, `partials/`, `shortcodes/`) nadal działa, ale nie
mieszaj obu w jednym projekcie — przy kolizji trudno ustalić, który plik wygrał. Lista użytych
szablonów: `hugo --printUnusedTemplates` pokazuje te, których nic nie wywołało.

## Pakiety stron i obrazy

Katalog z `index.md` to pakiet strony: pliki obok (`zdjecie.jpg`, `galeria-1.jpg`) są zasobami tej
strony, dostępnymi przez `.Resources`:

```go-html-template
{{ with .Resources.GetMatch "zdjecie.*" }}
  {{ $m := .Resize "400x webp q80" }}{{ $d := .Resize "800x webp q80" }}
  <img src="{{ $m.RelPermalink }}" srcset="{{ $m.RelPermalink }} 400w, {{ $d.RelPermalink }} 800w"
       width="{{ $m.Width }}" height="{{ $m.Height }}" alt="Opis zdjęcia">
{{ end }}
```

Wynik dla obrazu 800×500: dwa pliki `zdjecie_hu_<skrót>.webp`, tabela budowy `Processed images 2`,
w HTML `width=400 height=250`. `width` i `height` zapobiegają przeskokom układu (CLS). Inne metody:
`.Fit "600x400"` (mieści w prostokącie), `.Fill "600x400 Center"` (kadruje), `.Crop`. Galeria:
`{{ range .Resources.ByType "image" }}`.

## Dane strukturalne z `data/`

```yaml
# data/zespol.yaml
- imie: "Jan Kowalski"
  rola: "Programista"
```

```go-html-template
{{ range hugo.Data.zespol }}<p>{{ .imie }} — {{ .rola }}</p>{{ end }}
```

`.Site.Data` ze starszych poradników jest przestarzałe od 0.156 (ostrzeżenie, z `--panicOnWarning`
błąd). Dane bez własnego adresu (cennik, zespół, partnerzy) trzymaj w `data/`, nie jako strony.

## CSS i JS bez Node

```go-html-template
{{ with resources.Get "sass/styl.scss" | css.Sass | minify | fingerprint }}
<link rel="stylesheet" href="{{ .RelPermalink }}" integrity="{{ .Data.Integrity }}">{{ end }}
{{ with resources.Get "js/main.js" | js.Build (dict "minify" true) | fingerprint }}
<script src="{{ .RelPermalink }}"></script>{{ end }}
```

`css.Sass` spłaszcza zagnieżdżenia (`body { a { … } }` → `body a{…}`), `js.Build` (esbuild)
łączy importy w jeden plik IIFE, `fingerprint` dopisuje skrót SHA-256 do nazwy — takie pliki mogą
mieć roczny cache. Tailwind 4: zbuduj CSS programem `tailwindcss` (samodzielny CLI) do `assets/`
przed `hugo`, wskazując szablony jako źródło klas, i dalej prowadź go potokiem `minify | fingerprint`.

## Wielojęzyczność

```toml
locale = "pl-PL"
defaultContentLanguage = "pl"
[languages.pl]
  weight = 1
  label = "Polski"
[languages.en]
  weight = 2
  label = "English"
  title = "New site"
```

Tłumaczenie to plik z przyrostkiem języka obok oryginału (`pierwszy-wpis.en.md`). Wynik: wersja
domyślna w katalogu głównym, angielska w `public/en/`, w tabeli budowy dwie kolumny (PL, EN), daty
po angielsku na stronach EN. Przełącznik języków:

```go-html-template
{{ range .Translations }}<a href="{{ .RelPermalink }}" hreflang="{{ .Language.Locale }}">{{ .Language.Label }}</a>{{ end }}
```

`.Translations` nie zawiera bieżącego języka; strona bez tłumaczenia nie ma odnośnika.

## Publikacja za Caddy

```caddyfile
strona.example.pl {
	root * /sciezka/public
	encode zstd gzip
	file_server
	@zasoby path *.webp *.css *.js *.woff2
	header @zasoby Cache-Control "public, max-age=31536000, immutable"
	handle_errors {
		rewrite * /404.html
		file_server
	}
}
```

Długi cache tylko dla plików z odciskiem w nazwie (`_hu_<skrót>.webp`, `fingerprint`); HTML bez
długiego cache. Strona `404.html` powstaje z szablonu `layouts/404.html`. Kolejność przed
wdrożeniem: `hugo --panicOnWarning --minify --cleanDestinationDir` → `pagefind --site public` →
kopiowanie `public/` na serwer.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hugo` · danaco-id-1085 · plik `references/szablony-zasoby-wdrozenie.md`
