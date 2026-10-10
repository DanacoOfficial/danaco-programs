---
name: vercel
description: "Wdraża projekty na platformę Vercel klientem Vercel CLI 62.2.0: powiązanie katalogu z projektem (link, pull), budowa w formacie platformy (build), wdrożenie podglądowe i produkcyjne (deploy, deploy --prebuilt --prod), awans i wycofanie wdrożenia (promote, rollback), zmienne środowiska, domeny i dzienniki. Używaj zawsze, gdy projekt klienta (Next.js, Astro, SvelteKit, strona statyczna) jest hostowany albo ma być hostowany na Vercel, trzeba przygotować wdrożenie w CI z tokenem, wycofać wadliwe wydanie albo ocenić, czego brakuje do publikacji. Każde polecenie poza wersją wymaga tokenu VERCEL_TOKEN."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0361
  program: vercel
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "62.2.0"
---

# vercel

Vercel CLI łączy lokalny katalog z projektem na koncie Vercel (`.vercel/project.json`), pobiera
jego ustawienia i zmienne, buduje wynik w formacie Build Output API (`.vercel/output`) i wysyła go
jako wdrożenie podglądowe albo produkcyjne.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `vercel` → nakładka (Node 26, `VERCEL_TELEMETRY_DISABLED=1`); alias `vc` |
| wersja | Vercel CLI 62.2.0 (CLI zgłasza dostępne 63.1.2) |
| bez konta | tylko `--version` i `--help` — **`build`, `dev`, `deploy` wymagają ważnego tokenu** |
| z kontem | `VERCEL_TOKEN` (lub `--token`), `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` od właściciela |

W odróżnieniu od `netlify build --offline` i `wrangler dev` Vercel nie ma trybu lokalnego bez konta:
`vercel build` wczytuje zespoły z API, a `vercel dev` czeka na zalogowanie. Bez tokenu budujesz
projekt jego własnym narzędziem (`npm run build`, `next build`) i sprawdzasz wynik statycznie albo
przez lokalny serwer frameworka.

**Wdrożenie tylko na polecenie i z tokenem ze zlecenia.** `vercel deploy --temporary` tworzy
publiczne wdrożenie bez konta, poza kontrolą Danaco — nie używaj go jako obejścia braku tokenu.

Kiedy co innego: Netlify — `netlify`; Cloudflare — `wrangler`; strona na serwerze Danaco —
`caddy`; rekordy DNS domeny — `dnscontrol`.

## Przepisy

### Stan bez poświadczeń

```bash przepis
vercel whoami > kto.log 2>&1 || echo "kod=$?"
grep -o 'Logged out.' kto.log
# oczekiwane: kod=1
# oczekiwane: Logged out.
```

### Budowa wymaga tokenu

```bash przepis
mkdir -p public && echo '<h1>Sklep</h1>' > public/index.html
env -u VERCEL_TOKEN vercel build --yes > budowa.log 2>&1 || echo "kod=$?"
grep -o 'The specified token is not valid' budowa.log
# oczekiwane: kod=1
# oczekiwane: The specified token is not valid
```

### Wdrożenie wymaga tokenu

```bash przepis
mkdir -p public && echo '<h1>Sklep</h1>' > public/index.html
env -u VERCEL_TOKEN vercel deploy --yes > wdrozenie.log 2>&1 || echo "kod=$?"
grep -o 'No existing credentials found' wdrozenie.log
# oczekiwane: kod=1
# oczekiwane: No existing credentials found
```

Te trzy komunikaty oznaczają brak tokenu, nie usterkę projektu — zgłoś właścicielowi potrzebę
`VERCEL_TOKEN` z identyfikatorami zespołu i projektu.

## Wdrożenie z tokenem w CI

```bash przepis-bez-uruchomienia
# powód: wymaga tokenu Vercel klienta i publikuje wdrożenie
export VERCEL_ORG_ID="$ZESPOL" VERCEL_PROJECT_ID="$PROJEKT"
vercel pull --yes --environment=preview --token "$VERCEL_TOKEN"
vercel build --token "$VERCEL_TOKEN"
url=$(vercel deploy --prebuilt --token "$VERCEL_TOKEN")
curl -sI "$url" | head -1
```

Kolejność `pull` → `build` → `deploy --prebuilt` gwarantuje, że wysyłany jest dokładnie zbudowany
lokalnie wynik z ustawieniami projektu. Produkcja: `--environment=production` przy `pull`,
`build --prod`, `deploy --prebuilt --prod`.

```bash przepis-bez-uruchomienia
# powód: wymaga tokenu i istniejących wdrożeń na koncie klienta
vercel ls sklep --token "$VERCEL_TOKEN"
vercel promote https://sklep-abc123.vercel.app --token "$VERCEL_TOKEN"
vercel rollback --token "$VERCEL_TOKEN"
```

```bash przepis-bez-uruchomienia
# powód: wymaga tokenu; zmienia ustawienia projektu klienta
printf '%s' "$KLUCZ_API" | vercel env add API_KEY production --token "$VERCEL_TOKEN"
vercel domains add sklep.pl --token "$VERCEL_TOKEN"
```

Wartości sekretów przekazuj ze standardowego wejścia, nigdy w argumentach (zostają w historii
i liście procesów).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `The specified token is not valid` przy `build` | brak lub nieważny token | `VERCEL_TOKEN` od właściciela |
| `No existing credentials found` | brak tokenu przy `deploy` | jw.; nie `--temporary` |
| `vercel dev` wisi na „Waiting for authentication” | brak logowania | serwer frameworka (`npm run dev`) |
| `deploy --prebuilt` bez wyniku | brak `.vercel/output` | najpierw `vercel build` |
| wdrożenie z ustawieniami innego projektu | brak `VERCEL_ORG_ID`/`VERCEL_PROJECT_ID` | ustaw oba albo `vercel link` |
| ramka „Update available” w dzienniku | CLI sprawdza nową wersję | informacja, nie błąd |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vercel` · danaco-id-0361 · plik `SKILL.md`
