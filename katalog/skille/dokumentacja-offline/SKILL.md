---
name: dokumentacja-offline
description: "Szuka i czyta lokalną dokumentację 117 języków i bibliotek (Go, TypeScript, JavaScript, DOM, HTML, CSS, HTTP, Node, React, Vite, Tailwind, Python 3.13 i 3.14, Rust, PostgreSQL 18, SQLite, Docker, Bash, Git i inne z DevDocs), 39 RFC (IMAP, SMTP, JMAP, HTTP, WebSocket, DKIM, DMARC, QUIC), Tauri 2, shadcn/ui i Zod. OBOWIĄZKOWO użyj przed wywołaniem funkcji, metody, opcji, flagi albo pola konfiguracji, którego nie masz pewnego w pamięci, oraz przy implementacji protokołu z RFC, żeby nie zmyślać sygnatur ani numerów sekcji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1264
  program: dokumentacja-offline
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.0"
---

# dokumentacja-offline

Agent, który pisze kod z pamięci, zmyśla sygnatury, flagi i nazwy pól. Ten program daje mu źródło prawdy na serwerze: indeks SQLite
(`/danaco-nexus/danaco-programs/zasoby/dokumentacja-offline/indeks.sqlite`) z dokumentacją w Markdown, wyszukiwaniem nazw symboli i pełnego
tekstu oraz odczytem pojedynczej sekcji. Działa bez sieci, w milisekundach.

## Droga pracy

1. **Znajdź hasło.** `dokumentacja-offline szukaj "http.Client.Do" -d go` zwraca najpierw trafienia w nazwach symboli (dokładne, prefiks, zawieranie),
   potem pełny tekst z fragmentem. Wynik to wiersze `slug/sciezka<TAB>nazwa<TAB>[typ]`.
2. **Przeczytaj sekcję.** `dokumentacja-offline czytaj "go/net/http/index#Client.Do"` wypisuje tylko tę sekcję; bez `#kotwica` całą stronę
   (najwyżej 12000 znaków, `--maks 0` znosi limit, `--cala-strona` pomija wycinanie).
3. **Użyj tego, co przeczytałeś.** Sygnaturę, zwracane typy i zachowanie brzegowe kopiujesz z dokumentacji, nie z pamięci.
4. **Brak hasła** oznacza inną nazwę albo brak dokumentacji: `dokumentacja-offline lista` pokazuje zainstalowane, `dostepne <wzorzec>` pełny spis
   DevDocs (842 pozycje), `pobierz <slug>` dodaje nową (wymaga zapisu w katalogu danych, czyli roota).

## Co jest zainstalowane

`lista` jest autorytatywna. Wybór (sprawdzony 10.10.2026): `go`, `typescript`, `javascript`, `dom`, `html`, `css`, `http`, `svg`, `web_extensions`,
`node~24_lts`, `react`, `vite`, `vitest`, `playwright`, `tailwindcss`, `python~3.13`, `python~3.14`, `rust`, `tokio`, `postgresql~18`, `sqlite`,
`docker`, `bash`, `git`, `nginx`, `fastapi`, `django~6.0`, `electron`, `astro`, `nextjs`, `svelte`, `vue~3`; własne: `rfc` (numery 9110–9114, 6455, 9051, 3501,
8620, 8621, 5321, 5322, 6376, 7208, 7489, 9000–9002 i inne), `tauri-v2`, `shadcn-ui`, `zod`.

Slug z wersją ma tylda (`python~3.13`). Opcja `-d python` obejmuje wszystkie wersje Pythona; `-d python~3.13` jedną.

## Przepisy

```bash przepis
dokumentacja-offline szukaj "Promise.all" -d javascript -n 3
# oczekiwane: javascript/global_objects/promise/all
```

```bash przepis
dokumentacja-offline czytaj "go/net/http/index#Client.Do" --maks 400
# oczekiwane: func (c *Client) Do(req *Request) (*Response, error)
```

```bash przepis
dokumentacja-offline czytaj "rfc/rfc9051#section-6.3.2" --maks 600
# oczekiwane: SELECT Command
```

```bash przepis
dokumentacja-offline szukaj "capabilities permissions" -d tauri-v2 -n 3
# oczekiwane: tauri-v2/security/capabilities
```

## Pułapki

| Pułapka | Co robić |
|---|---|
| ścieżki DevDocs kończą się na `/index` dla pakietów i modułów (`go/net/http/index`) | `czytaj` próbuje też dopisać `/index`; w razie braku użyj `szukaj` |
| pełny tekst zwraca stronę, nie sekcję | weź ścieżkę z wyniku, a kotwicę (`#Nazwa`) z wyniku haseł |
| zapytanie z kropką lub znakiem specjalnym | w pełnym tekście znaki niealfanumeryczne są separatorami; nazwę symbolu szukaj w pierwszej części wyniku |
| `pobierz` kończy się `Permission denied` | indeks jest własnością roota; zapis przez `sudo /danaco-nexus/danaco-programs/bin/dokumentacja-offline pobierz …` |
| dokumentacja jest w wersji z DevDocs | przy wersji innej niż w projekcie sprawdź slug z wersją (`python~3.14`) |

## Pliki paczki

- `references/dodawanie-zrodel.md`: sięgnij po nią, gdy brakuje dokumentacji: pobranie z DevDocs, RFC, własne katalogi Markdown, aktualizacja.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dokumentacja-offline` · danaco-id-1264 · plik `SKILL.md`
