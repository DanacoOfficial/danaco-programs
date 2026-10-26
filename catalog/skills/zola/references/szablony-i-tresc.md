---
skill: zola
danaco-id: danaco-id-1121
program: zola
plik: references/szablony-i-tresc.md
temat: "Treść i szablony Tera: sekcje, strony, taksonomie, paginacja, skróty, obrazy"
---

# Treść i szablony Zoli

Kiedy czytać ten plik: gdy szkielet ze skryptu nie wystarcza i trzeba dopisać własne szablony,
sekcje z paginacją, taksonomie, skróty w treści albo skalowanie obrazów podczas budowy.

## Treść: sekcje i strony

- Katalog z plikiem `_index.md` to **sekcja**; pozostałe pliki `.md` w nim to **strony**.
- Frontmatter TOML między `+++`: `title`, `date`, `draft`, `weight`, `template` (szablon sekcji),
  `page_template` (szablon stron sekcji), `sort_by = "date" | "weight" | "title"`, `paginate_by`.
- Odnośnik wewnętrzny zapisuj ścieżką od katalogu `content/` poprzedzoną `@/` (na przykład
  `@/blog/wpis.md` jako cel odnośnika Markdown) — `zola check` go sprawdza, a przy zmianie
  `base_url` zostaje poprawny.
- Strona z `draft = true` trafia do wyniku tylko z `zola build --drafts`.

## Dziedziczenie szablonów

```html
{% extends "base.html" %}
{% block title %}{{ page.title }} | {{ config.title }}{% endblock title %}
{% block content %}{{ page.content | safe }}{% endblock content %}
```

Zmienne: w szablonie sekcji `section` (`section.pages`, `section.subsections`), w szablonie strony
`page` (`page.title`, `page.date`, `page.permalink`, `page.taxonomies`), zawsze `config`, `lang`,
`current_url`. Treść Markdown wstawiaj filtrem `| safe`, inaczej HTML zostanie zakodowany.

## Taksonomie

Każda nazwa z `[[taxonomies]]` w `zola.toml` wymaga szablonów `taxonomy_list.html` (lista
wartości, zmienne `taxonomy`, `terms`) i `taxonomy_single.html` (jedna wartość, `term.pages`),
o ile choć jedna strona ma przypisaną wartość. Z `feed = true` każda wartość dostaje własny
`atom.xml`.

```html
{% extends "base.html" %}
{% block content %}<h1>{{ taxonomy.name }}</h1><ul>
{% for term in terms %}<li><a href="{{ term.permalink }}">{{ term.name }}</a> ({{ term.pages | length }})</li>{% endfor %}
</ul>{% endblock content %}
```

## Paginacja

`paginate_by = 5` w `_index.md` sekcji: Zola tworzy `/page/2/` itd., a szablon dostaje
`paginator` (`paginator.pages`, `paginator.previous`, `paginator.next`, `paginator.number_pagers`).
W szablonie z paginacją iteruj po `paginator.pages`, nie po `section.pages`.

## Skróty (shortcodes)

Plik `templates/shortcodes/uwaga.html` z treścią `<aside class="uwaga">{{ body }}</aside>` wywołujesz
w Markdown blokiem `{% uwaga() %}Tekst{% end %}`; skrót bez treści — `{{ film(id="abc") }}`.

## Obrazy w trakcie budowy

`resize_image(path="static/zdjecie.jpg", width=640, height=360, op="fill")` zwraca obiekt z `url`;
`op`: `fit_width`, `fit_height`, `fit`, `fill`, `scale`. Wynik ląduje w
`public/processed_images/` pod nazwą z sumy kontrolnej parametrów. `get_image_metadata(path=…)`
podaje wymiary do atrybutów `width`/`height` (mniej przeskoków układu).

## Wielojęzyczność

`[languages.en]` w `zola.toml` i pliki `strona.en.md` obok `strona.md`; w szablonach `lang`
i `trans(key="…", lang=lang)` z tabel `[translations]`. Przy polskim języku domyślnym wyłącz
`build_search_index` (brak obsługi polskiego w indeksie) i użyj `pagefind`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zola` · danaco-id-1121 · plik `references/szablony-i-tresc.md`
