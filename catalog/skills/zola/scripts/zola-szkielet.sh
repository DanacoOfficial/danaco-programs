#!/bin/sh
# skill: zola · danaco-id: danaco-id-1121 · program: zola · plik: scripts/zola-szkielet.sh
# Szkielet witryny Zola bez interaktywnego kreatora zola init (wymaga TTY).
set -eu
cel="${1:?użycie: zola-szkielet.sh <katalog> [base_url]}"
adres="${2:-https://example.com}"
[ -e "$cel" ] && { echo "istnieje: $cel" >&2; exit 1; }
mkdir -p "$cel/content/blog" "$cel/templates" "$cel/sass" "$cel/static"
cat > "$cel/zola.toml" <<KONFIG
base_url = "$adres"
title = "Nowa witryna"
default_language = "pl"
compile_sass = true
build_search_index = false
generate_feeds = true
KONFIG
cat > "$cel/content/_index.md" <<'TRESC'
+++
title = "Strona główna"
+++
Treść strony głównej.
TRESC
cat > "$cel/content/blog/_index.md" <<'TRESC'
+++
title = "Blog"
sort_by = "date"
page_template = "wpis.html"
+++
TRESC
cat > "$cel/content/blog/pierwszy-wpis.md" <<'TRESC'
+++
title = "Pierwszy wpis"
date = 2026-01-15
+++
Pierwszy wpis z **pogrubieniem** i [odnośnikiem do bloga](@/blog/_index.md).
TRESC
cat > "$cel/templates/base.html" <<'SZABLON'
<!DOCTYPE html>
<html lang="{{ lang }}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{% block title %}{{ config.title }}{% endblock title %}</title>
<link rel="stylesheet" href="{{ get_url(path='style.css') }}"></head>
<body><main>{% block content %}{% endblock content %}</main></body>
</html>
SZABLON
cat > "$cel/templates/index.html" <<'SZABLON'
{% extends "base.html" %}
{% block content %}<h1>{{ section.title }}</h1>{{ section.content | safe }}{% endblock content %}
SZABLON
cat > "$cel/templates/section.html" <<'SZABLON'
{% extends "base.html" %}
{% block content %}<h1>{{ section.title }}</h1><ul>
{% for page in section.pages %}<li><a href="{{ page.permalink }}">{{ page.title }}</a></li>{% endfor %}
</ul>{% endblock content %}
SZABLON
cat > "$cel/templates/wpis.html" <<'SZABLON'
{% extends "base.html" %}
{% block title %}{{ page.title }} | {{ config.title }}{% endblock title %}
{% block content %}<article><h1>{{ page.title }}</h1>{{ page.content | safe }}</article>{% endblock content %}
SZABLON
printf 'body { font-family: system-ui, sans-serif; max-width: 70ch; margin: 2rem auto; }\n' > "$cel/sass/style.scss"
echo "gotowe: $cel (zola --root $cel build)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
