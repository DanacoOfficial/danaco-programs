#!/bin/sh
# skill: hugo · danaco-id: danaco-id-1085 · program: hugo · plik: scripts/hugo-szkielet.sh
# Projekt Hugo po polsku z własnymi szablonami (bez motywu z sieci), Sass i pierwszym wpisem.
set -eu
cel="${1:?użycie: hugo-szkielet.sh <katalog> [baseURL]}"
adres="${2:-https://example.com/}"
[ -e "$cel" ] && { echo "istnieje: $cel" >&2; exit 1; }
hugo new site "$cel" --format toml >/dev/null
cat > "$cel/hugo.toml" <<KONFIG
baseURL = "$adres"
locale = "pl-PL"
defaultContentLanguage = "pl"
title = "Nowa witryna"
[taxonomies]
  tag = "tagi"
[markup.goldmark.renderer]
  unsafe = false
KONFIG
mkdir -p "$cel/content/blog" "$cel/assets/sass" "$cel/layouts/_partials"
cat > "$cel/content/_index.md" <<'TRESC'
+++
title = "Strona główna"
+++
Treść strony głównej.
TRESC
cat > "$cel/content/blog/_index.md" <<'TRESC'
+++
title = "Blog"
+++
TRESC
cat > "$cel/content/blog/pierwszy-wpis.md" <<'TRESC'
+++
title = "Pierwszy wpis"
date = 2026-01-15T10:00:00+01:00
draft = false
tagi = ["start"]
+++
Pierwszy wpis z **pogrubieniem** i [odnośnikiem do bloga]({{< ref "/blog" >}}).
TRESC
cat > "$cel/layouts/baseof.html" <<'SZABLON'
<!DOCTYPE html>
<html lang="{{ site.Language.Locale }}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ if .IsHome }}{{ site.Title }}{{ else }}{{ .Title }} | {{ site.Title }}{{ end }}</title>
{{ partial "styl.html" . }}</head>
<body><main>{{ block "main" . }}{{ end }}</main></body>
</html>
SZABLON
cat > "$cel/layouts/_partials/styl.html" <<'SZABLON'
{{ with resources.Get "sass/styl.scss" | css.Sass | minify | fingerprint }}
<link rel="stylesheet" href="{{ .RelPermalink }}" integrity="{{ .Data.Integrity }}">
{{ end }}
SZABLON
cat > "$cel/layouts/home.html" <<'SZABLON'
{{ define "main" }}<h1>{{ .Title }}</h1>{{ .Content }}
<ul>{{ range first 5 (where site.RegularPages "Section" "blog") }}<li><a href="{{ .RelPermalink }}">{{ .Title }}</a></li>{{ end }}</ul>{{ end }}
SZABLON
cat > "$cel/layouts/list.html" <<'SZABLON'
{{ define "main" }}<h1>{{ .Title }}</h1>
<ul>{{ range .Pages }}<li><a href="{{ .RelPermalink }}">{{ .Title }}</a></li>{{ end }}</ul>{{ end }}
SZABLON
cat > "$cel/layouts/page.html" <<'SZABLON'
{{ define "main" }}<article><h1>{{ .Title }}</h1>
<p class="data">{{ .Date | time.Format ":date_long" }}</p>{{ .Content }}</article>{{ end }}
SZABLON
printf '$akcent: #2a6df4;\nbody { font-family: system-ui, sans-serif; max-width: 70ch; margin: 2rem auto; a { color: $akcent; } }\n' > "$cel/assets/sass/styl.scss"
echo "gotowe: $cel (hugo -s $cel)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
