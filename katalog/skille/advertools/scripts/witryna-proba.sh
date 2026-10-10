#!/bin/sh
# skill: advertools · danaco-id: danaco-id-1061 · program: advertools · plik: scripts/witryna-proba.sh
# Witryna próbna z celowymi usterkami SEO do ćwiczeń crawla na 127.0.0.1 (adresy w treści zależą od portu).
set -eu
cel="${1:?użycie: witryna-proba.sh <katalog> <port>}"
port="${2:?użycie: witryna-proba.sh <katalog> <port>}"
a="http://127.0.0.1:$port"
mkdir -p "$cel"
cat > "$cel/index.html" <<HTML
<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>Kawa i Spółka</title>
<meta name="description" content="Ekspresy do kawy"><link rel="canonical" href="$a/"></head>
<body><h1>Kawa</h1><a href="oferta.html">Oferta</a> <a href="blog.html">Blog</a> <a href="nie-ma.html">Stary cennik</a>
<img src="logo.png"></body></html>
HTML
cat > "$cel/oferta.html" <<HTML
<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>Kawa i Spółka</title></head>
<body><h1>Oferta</h1><h1>Promocje</h1><a href="/">Start</a></body></html>
HTML
cat > "$cel/blog.html" <<HTML
<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>Blog o kawie i ekspresach ciśnieniowych</title>
<meta name="robots" content="noindex"></head><body><h1>Blog</h1></body></html>
HTML
cat > "$cel/sitemap.xml" <<XML
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>$a/</loc><lastmod>2026-10-01</lastmod></url>
<url><loc>$a/oferta.html</loc></url><url><loc>$a/blog.html</loc></url><url><loc>$a/usunieta.html</loc></url>
</urlset>
XML
printf 'User-agent: *\nDisallow: /koszyk/\nSitemap: %s/sitemap.xml\n' "$a" > "$cel/robots.txt"
echo "witryna: $cel ($a)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
