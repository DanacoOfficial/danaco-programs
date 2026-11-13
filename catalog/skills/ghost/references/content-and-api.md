---
skill: ghost
danaco-id: danaco-id-1081
program: ghost
plik: references/content-and-api.md
temat: "Ghost Admin API i Content API: właściciel, wpisy, eksport, klucze, format treści i polskie sluggi"
---

# Treść i API

## Kiedy czytać ten plik

Przy automatyzacji redakcji bloga bez przeglądarki, publikacji wpisów skryptem, eksporcie treści i odczycie treści przez front-end.

## Dwa API

| API | Dostęp | Do czego |
|---|---|---|
| Admin (`/ghost/api/admin`) | sesja właściciela (ciasteczko) albo klucz integracji w tokenie JWT | tworzenie i zmiana wpisów, stron, tagów, eksport bazy, integracje |
| Content (`/ghost/api/content`) | klucz Content API w parametrze `key` | odczyt opublikowanych treści dla strony lub aplikacji |

`scripts/ghost-api.py` używa sesji właściciela. Nagłówki wymagane przez Admin API: `Content-Type: application/json`, `Origin` równy adresowi bazowemu, `Accept-Version: v6.0`. Przy adresie publicznym https dodaj `X-Forwarded-Proto: https` (zmienna `GHOST_SCHEMAT=https` w skrypcie).

## Właściciel

Nowa instancja nie ma konta. `ghost-api.py BAZA wlasciciel plik-hasla` pyta `GET /authentication/setup/`, a przy braku konfiguracji wysyła `POST /authentication/setup/` z losowym hasłem zapisanym do pliku 600; na ekran nic nie wychodzi. Zmienne `GHOST_EMAIL` i `GHOST_TYTUL` ustawiają adres właściciela i tytuł bloga. Na instancji już skonfigurowanej skrypt kończy się kodem 1 (zmierzone), bo nie wolno założyć drugiego właściciela.

## Wpisy

`POST /posts/?source=html` z treścią HTML; Ghost zamienia ją na format edytora. Pola:

| Pole | Uwagi |
|---|---|
| `title`, `html` | wymagane |
| `status` | `published` (domyślnie w skrypcie) albo `draft`; szkic dostaje adres podglądu `/p/UUID/` |
| `tags` | lista nazw; brakujące tagi powstają |
| `custom_excerpt` | trafia do `<meta name="description">`, `og:description` i listy wpisów |
| `slug` | domyślnie z tytułu z transliteracją polskich znaków (`Zażółć gęślą jaźń` daje `zazolc-gesla-jazn`) |
| `feature_image` | adres obrazu (wgranie przez `POST /images/upload/`) |

Zmierzone: po publikacji nagłówki `h2` dostają `id` z tekstu (`o-pracowni`), a tytuł z polskimi znakami jest poprawny w `<title>`.

## Eksport i import

`GET /db/` zwraca całą zawartość (20 tabel: wpisy, strony, tagi, użytkownicy, ustawienia, integracje) jako JSON; `ghost-api.py BAZA eksport plik-hasla wynik.json` zapisuje go do pliku. Eksport nie zawiera plików: obrazy (`content/images`) i motywy (`content/themes`) kopiuj osobno. Import: `ghost import plik.json` w katalogu instancji albo `ghost install --from-export plik.json`. Wynik eksportu zawiera dane użytkowników, więc ma prawa 600 i nie trafia do repozytorium.

## Klucz Content API

`ghost-api.py BAZA klucz plik-hasla plik-klucza [nazwa]` tworzy integrację i zapisuje klucz Content API do pliku 600. Użycie:

```
GET /ghost/api/content/posts/?key=KLUCZ&fields=title,slug,url&include=tags&limit=10
```

Zły klucz zwraca `UNKNOWN_CONTENT_API_KEY` (zmierzone). Klucz Content API jest przeznaczony do użycia w publicznym front-endzie, ale nadal nie zapisuj go w repozytorium; klucz Admin API (z tej samej integracji) daje zapis i nie wolno go wystawiać w przeglądarce.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| 403 przy `POST /session/` | brak nagłówka `Origin` albo zły adres bazowy | `Origin` równy adresowi, którym wołasz |
| 301 zamiast JSON | adres publiczny https bez nagłówka | `GHOST_SCHEMAT=https` |
| wpis bez formatowania | wysłany HTML bez `?source=html` | dopisz `?source=html` |
| `UNKNOWN_CONTENT_API_KEY` | zły klucz albo klucz Admin API | klucz typu content z integracji |
| puste `posts` | wpis w szkicu | `status: published` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ghost` · danaco-id-1081 · plik `references/content-and-api.md`
