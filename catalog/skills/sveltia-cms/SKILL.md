---
name: sveltia-cms
description: "Dodaje panel redakcyjny Sveltia CMS 0.233 (następca Decap i Netlify CMS) do strony statycznej na Hugo, Zoli, Astro albo 11ty: wstawia katalog panelu z index.html, config.yml i lokalną kopią skryptu oraz sprawdza config.yml schematem Sveltia przed wdrożeniem. Treść zapisuje się jako commity w repozytorium GitHub, GitLab albo Gitea. Używaj zawsze, gdy zadanie brzmi: klient ma sam edytować treść strony statycznej, panel /admin do bloga na Hugo lub Zoli, migracja z Decap CMS albo Netlify CMS, sprawdź config.yml panelu treści, także gdy użytkownik nie wymienia Sveltii."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1247
  program: sveltia-cms
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.233.1"
---

# sveltia-cms — panel treści dla strony statycznej

Sveltia CMS to aplikacja w jednym pliku JavaScript (`sveltia-cms.js`, około 2,3 MB), którą serwuje
się jako statyczną stronę `/admin/` obok witryny. Redaktor loguje się kontem Git (GitHub, GitLab,
Gitea/Forgejo), edytuje wpisy w formularzach, a panel zapisuje pliki Markdown i obrazy jako commity
w repozytorium; budowa i wdrożenie strony dzieją się potem jak zwykle. Konfiguracja `config.yml`
jest zgodna z Decap CMS (dawniej Netlify CMS), z kilkoma różnicami opisanymi niżej.

Polecenie `sveltia-cms` (nakładka Danaco na pakiet `@sveltia/cms` 0.233.1) ma dwa podpolecenia:

| Podpolecenie | Działanie |
|---|---|
| `nowy <katalog> [opcje]` | tworzy `index.html`, `config.yml` i kopię `sveltia-cms.js` (z `--cdn` odnośnik do unpkg zamiast kopii) |
| `sprawdz <config.yml>` | kontrola konfiguracji schematem JSON Sveltii: kod 0 zgodna, 1 błędy, 2 złe wywołanie |

## Kiedy sveltia-cms, a kiedy inny program

- **sveltia-cms** — strona z `zola`, `hugo`, `astro-nowy`, w repozytorium Git, a redakcja ma
  edytować treść bez znajomości Markdown i Gita.
- **wagtail**, **ghost** — treść w bazie danych, role i przepływ akceptacji, dużo redaktorów.
- **wp** — klient potrzebuje ekosystemu WordPressa (wtyczki, sklep).
- `decap-server` został usunięty z katalogu (decyzja audytu 10.10.2026); konfiguracje Decap
  przenoś do Sveltii.

## Zasady pracy

1. **Katalog panelu leży w plikach statycznych witryny:** `static/admin` (Hugo, Zola) albo
   `public/admin` (Astro, 11ty). Po budowie panel jest pod `/admin/`.
2. **Bez `--cdn` panel nie zależy od zewnętrznego CDN** — `sveltia-cms.js` leży obok; wersja jest
   przypięta do zainstalowanej. Z `--cdn` mniejsze repozytorium, ale wersja z unpkg.
3. **`sprawdz` przed każdym wdrożeniem.** Panel z błędną konfiguracją nie startuje u redaktora,
   a błąd widać dopiero w przeglądarce.
4. **`folder` kolekcji i `media_folder` muszą odpowiadać strukturze generatora:** Zola
   `content/blog` i `static/images`, Hugo `content/posts` i `static/images`, Astro
   `src/content/wpisy` i `public/images`. Nazwy pól (`title`, `date`, `draft`) muszą zgadzać się
   z frontmatterem używanym przez szablony.
5. **Logowanie:** GitHub wymaga aplikacji OAuth i małego serwera wymiany tokenu (np. Cloudflare
   Worker `sveltia-cms-auth`) albo tokenu osobistego wpisanego w panelu; GitLab i Gitea mają PKCE
   bez serwera. Konfiguracja logowania: `references/configuration-and-migration.md`.

## Przepisy

Panel dla strony Zoli i kontrola konfiguracji:

```bash przepis
sveltia-cms nowy static/admin --repo firma/strona --kolekcja wpisy:content/blog --media static/images --public /images
ls static/admin
grep -o 'folder: content/blog' static/admin/config.yml
sveltia-cms sprawdz static/admin/config.yml
# oczekiwane: sveltia-cms.js
# oczekiwane: folder: content/blog
# oczekiwane: zgodny ze schematem Sveltia CMS 0.233.1
```

Konfiguracja z Decap: `local_backend` i `git-gateway` nie istnieją w Sveltii, `sprawdz` je wskazuje:

```bash przepis
sveltia-cms nowy admin >/dev/null
{ echo 'local_backend: true'; cat admin/config.yml; } > decap.yml
sveltia-cms sprawdz decap.yml || echo "kod $?"
sed 's/^  name: github/  name: git-gateway/' admin/config.yml > gateway.yml
sveltia-cms sprawdz gateway.yml > gateway.txt || true
grep -o '/backend/name: must be equal to constant' gateway.txt
# oczekiwane: additional properties (local_backend)
# oczekiwane: kod 1
# oczekiwane: /backend/name: must be equal to constant
```

Wariant z CDN i ochrona istniejącego panelu przed nadpisaniem:

```bash przepis
sveltia-cms nowy admin --cdn
grep -o 'unpkg.com/@sveltia/cms@[0-9.]*' admin/index.html
test ! -e admin/sveltia-cms.js && echo "bez lokalnej kopii"
sveltia-cms nowy admin 2>&1 || echo "kod $?"
# oczekiwane: unpkg.com/@sveltia/cms@0.233.1
# oczekiwane: bez lokalnej kopii
# oczekiwane: istnieje: admin/config.yml
# oczekiwane: kod 1
```

## Opcje `nowy`

| Opcja | Domyślnie | Znaczenie |
|---|---|---|
| `--repo` | `wlasciciel/repozytorium` | repozytorium `właściciel/nazwa` |
| `--branch` | `main` | gałąź, do której idą commity |
| `--media` | `static/images/uploads` | katalog obrazów w repozytorium |
| `--public` | `/images/uploads` | adres obrazów na stronie |
| `--kolekcja` | `wpisy:content/wpisy` | `nazwa:folder` pierwszej kolekcji |
| `--cdn` | wyłączone | skrypt z unpkg zamiast kopii lokalnej |

## Pułapki

- Schemat dopuszcza własne widżety, więc literówka w nazwie widżetu (`strin`) przechodzi
  `sprawdz`; panel pokaże wtedy pole jako nieznane. Nazwy widżetów porównaj z listą
  w `references/configuration-and-migration.md`.
- Przy błędzie w kolekcji raport zawiera komunikaty wszystkich wariantów schematu (`files`,
  `divider`, `anyOf`); właściwą przyczynę wskazuje zwykle wiersz `additional properties (nazwa)`.
- Domyślne `--repo wlasciciel/repozytorium` przechodzi kontrolę, ale panel się nie zaloguje —
  zawsze podaj prawdziwe repozytorium.
- Panel jest publiczny jak cała witryna; dostęp chroni wyłącznie uprawnienie do repozytorium,
  dlatego nie dodawaj do `/admin/` żadnych sekretów ani tokenów.

## Weryfikacja wyniku

`sveltia-cms sprawdz` z kodem 0, panel obecny w zbudowanej witrynie (`public/admin/index.html`
po `zola build`), ścieżki `folder` i `media_folder` istnieją w repozytorium, a pola kolekcji
odpowiadają frontmatterowi istniejących wpisów.

## Pliki paczki

- `references/configuration-and-migration.md` — czytaj, gdy rozbudowujesz `config.yml` (widżety,
  kolekcje plików, i18n), konfigurujesz logowanie GitHub, GitLab albo Gitea, albo przenosisz
  panel z Decap CMS.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sveltia-cms` · danaco-id-1247 · plik `SKILL.md`
