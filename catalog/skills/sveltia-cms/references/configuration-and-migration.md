---
skill: sveltia-cms
danaco-id: danaco-id-1247
program: sveltia-cms
plik: references/configuration-and-migration.md
temat: "Plik config.yml Sveltia CMS: backendy i logowanie, kolekcje, widżety, i18n oraz przeniesienie panelu z Decap CMS"
---

# Konfiguracja i migracja z Decap CMS

Kiedy czytać ten plik: gdy rozbudowujesz `config.yml` poza szkielet z `sveltia-cms nowy`,
konfigurujesz logowanie redaktorów albo przenosisz istniejący panel Decap lub Netlify CMS.
Wszystkie fakty o polach pochodzą ze schematu `@sveltia/cms/schema/sveltia-cms.json` w wersji 0.233.1.

## Backend i logowanie

| `backend.name` | Logowanie |
|---|---|
| `github` | OAuth z przepływem authorization code: potrzebny klient OAuth (`base_url`, np. własny Cloudflare Worker `sveltia-cms-auth`, albo Netlify); PKCE nie działa z GitHubem; redaktor może też wkleić token osobisty |
| `gitlab` | `auth_type: pkce` z `app_id` aplikacji GitLab — bez własnego serwera; `base_url` dla instancji własnej |
| `gitea` | Gitea i Forgejo, `base_url` instancji, `app_id` aplikacji OAuth |
| `test-repo` | dane w pamięci przeglądarki, do pokazu i testów interfejsu |

`git-gateway` (Netlify Identity) i `local_backend` z Decap nie istnieją. Pracę na lokalnym klonie
Sveltia zapewnia w przeglądarce opcją pracy na lokalnym repozytorium (dostęp do katalogu przez
przeglądarkę opartą na Chromium) — serwer pośredniczący typu `decap-server` nie jest potrzebny.

```yaml
backend:
  name: gitlab
  repo: firma/strona
  branch: main
  auth_type: pkce
  app_id: IDENTYFIKATOR_APLIKACJI
```

## Kolekcje

- Kolekcja folderu: `folder`, `create: true`, `slug: '{{slug}}'`, `fields`; każdy plik to wpis.
- Kolekcja plików: `files:` z listą pojedynczych plików (np. `data/kontakt.yml`) — do ustawień
  strony, stopki, danych kontaktowych.
- `extension` i `format` muszą odpowiadać plikom generatora. Domyślnie format wynika z rozszerzenia:
  dla `.md` jest to `frontmatter`, który czyta frontmatter YAML, TOML albo JSON, ale zapisuje YAML.
  Wpis Zoli z `+++` po edycji w panelu dostanie więc `---`; sprawdź na jednym wpisie, że szablony
  generatora czytają wynik, zanim oddasz panel redakcji.
- `media_folder` w kolekcji nadpisuje globalny — obrazy obok wpisu (Hugo page bundles).

## Widżety rozpoznawane przez schemat

`boolean`, `code`, `color`, `compute`, `datetime`, `file`, `hidden`, `image`, `keyvalue`, `list`,
`map`, `markdown`, `number`, `object`, `relation`, `richtext`, `select`, `string`, `text`, `uuid`.
Inna nazwa przechodzi `sveltia-cms sprawdz` (dopuszczalne są widżety własne), ale bez rejestracji
widżetu w panelu pole się nie wyświetli — porównuj z tą listą.

## Wielojęzyczność

Globalne `i18n: { structure: multiple_folders, locales: [pl, en], default_locale: pl }` i `i18n: true`
w kolekcji oraz w polach tłumaczonych. Struktury: `multiple_folders` (`content/pl/…`, `content/en/…`),
`multiple_files` (`wpis.pl.md`, `wpis.en.md`), `single_file`. Schemat zna też `single_file_default_root`,
`multiple_folders_i18n_root` i `multiple_root_folders`. Wybierz strukturę, której oczekują szablony
generatora (Zola i Hugo: pliki `wpis.en.md`, czyli `multiple_files`, albo katalogi języków).

## Migracja z Decap CMS

1. Zamień w `admin/index.html` skrypt `decap-cms.js` na `sveltia-cms.js` (albo `sveltia-cms nowy`
   w osobnym katalogu i przenieś `config.yml`).
2. Usuń `local_backend: true` i proces `decap-server`; usuń `backend.name: git-gateway`
   i skonfiguruj logowanie według tabeli wyżej.
3. `sveltia-cms sprawdz admin/config.yml` aż do kodu 0.
4. Sprawdź w panelu każdą kolekcję: liczbę wpisów i otwarcie jednego wpisu do edycji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sveltia-cms` · danaco-id-1247 · plik `references/configuration-and-migration.md`
