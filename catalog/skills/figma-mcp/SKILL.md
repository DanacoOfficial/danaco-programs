---
name: figma-mcp
description: "Serwer MCP Figma Context (figma-developer-mcp 0.13.2, Framelink): pobiera z pliku Figma klienta układ, style, teksty i komponenty wybranej ramki w zwięzłym formacie dla modelu oraz zapisuje obrazy i ikony węzłów jako PNG lub SVG — żeby agent zbudował stronę albo ekran wiernie według projektu. Używaj zawsze, gdy klient przysyła link do Figmy i trzeba wdrożyć projekt w kodzie, odczytać kolory, kroje i odstępy z makiety albo pobrać ikony i grafiki z pliku — także gdy użytkownik nie wymienia MCP. Wymaga osobistego tokenu Figma od klienta (FIGMA_API_KEY albo /etc/danaco/klucze/figma); bez niego serwer nie startuje. Projekt w Penpocie: penpot-mcp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie jako serwer MCP stdio; wymaga sieci (api.figma.com) i tokenu Figma"
metadata:
  danaco-id: danaco-id-0555
  program: figma-mcp
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "0.13.2"
---

# figma-mcp — projekt z Figmy dla agenta

Serwer zamienia odpowiedź API Figma na zwięzły opis ramki (układ, auto layout, style tekstu, kolory,
efekty, komponenty) czytelny dla modelu i pozwala pobrać obrazy węzłów. Dzięki temu strona powstaje
z wartości projektanta, a nie z oglądania zrzutu ekranu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `figma-mcp` → nakładka nad `figma-developer-mcp` 0.13.2 z `--stdio --no-telemetry` |
| klucz | `FIGMA_API_KEY` albo plik `/etc/danaco/klucze/figma` (prawa 640) — **na serwerze go nie ma** |
| narzędzia | `get_figma_data` (`fileKey`, `nodeId`, `depth`), `download_figma_images` (`fileKey`, `nodes`, `pngScale`, `localPath`) |
| bez klucza | nakładka kończy się kodem 1 z instrukcją, skąd wziąć token |

Token tworzy właściciel pliku: Figma → Settings → Security → Personal access tokens (zakresy: File
content: Read, Dev resources: Read). Klucz trzymaj w zmiennej albo w pliku 0640, nigdy w poleceniu
widocznym w `ps` ani w repozytorium.

## Jak czytać link Figma

`https://www.figma.com/design/<fileKey>/<nazwa>?node-id=12-345` → `fileKey` to segment po `/design/`,
`nodeId` to `12:345` (myślnik zamieniony na dwukropek). Zawsze podawaj `nodeId` konkretnej ramki —
cały plik to tysiące węzłów i odpowiedź przekracza kontekst.

## Przepisy

### 1. Brak klucza: czytelne odrzucenie

```bash przepis
env -u FIGMA_API_KEY figma-mcp < /dev/null || echo "kod=$?"
# oczekiwane: Brak klucza Figma
# oczekiwane: kod=1
```

Gdy plik `/etc/danaco/klucze/figma` zostanie założony, ten przepis zacznie startować serwer — wtedy
zamiast niego sprawdź listę narzędzi (przepis 2).

### 2. Lista narzędzi i parametrów

```bash przepis
FIGMA_API_KEY=niepoprawny python3 "$SKILL_DIR/scripts/mcp-stdio.py" figma-mcp lista
# oczekiwane: serwer: Figma MCP Server 0.13.2
# oczekiwane: get_figma_data - fileKey, nodeId, depth
# oczekiwane: download_figma_images - fileKey, nodes, pngScale, localPath
```

### 3. Błędny token: diagnoza z odpowiedzi API

```bash przepis
FIGMA_API_KEY=niepoprawny python3 "$SKILL_DIR/scripts/mcp-stdio.py" figma-mcp wywolaj get_figma_data '{"fileKey":"abc123"}' > wynik.txt || echo "kod=$?"
head -3 wynik.txt
# oczekiwane: kod=1
# oczekiwane: 403 Forbidden
# oczekiwane: Invalid token
```

Narzędzie oznacza odpowiedź jako błąd (klient kończy się kodem 1) i podaje listę przyczyn (brak zakresów tokenu, brak dostępu
do pliku, ustawienia udostępniania). Przekaż klientowi konkretną przyczynę z odpowiedzi.

### 4. Ramka projektu i ikony (z tokenem klienta)

```bash przepis-bez-uruchomienia
# powód: wymaga tokenu Figma klienta i dostępu do jego pliku
python3 "$SKILL_DIR/scripts/mcp-stdio.py" figma-mcp wywolaj \
  get_figma_data '{"fileKey":"KLUCZ_PLIKU","nodeId":"12:345","depth":3}' \
  download_figma_images "{\"fileKey\":\"KLUCZ_PLIKU\",\"nodes\":[{\"nodeId\":\"12:400\",\"fileName\":\"logo.svg\"}],\"localPath\":\"$PWD/obrazy\"}"
```

Pobrane SVG przepuść przez `svgo`, PNG przez `oxipng`; kolory i kroje z opisu ramki przenieś do tokenów
(`style-dictionary`), nie wpisuj ich na sztywno w kodzie.

## Pułapki

- Bez `nodeId` odpowiedź dla dużego pliku jest ogromna — zawsze wskazuj ramkę i ogranicz `depth`.
- `download_figma_images` zapisuje tylko w katalogu `--image-dir` (domyślnie bieżący katalog serwera) —
  podawaj `localPath` w nim.
- Kroje z projektu muszą istnieć jako pliki — sprawdź `kroje-szukaj`, zanim obiecasz
  wierność typografii.
- Pliki zespołowe wymagają, by konto tokenu należało do zespołu; inaczej 403 mimo poprawnego tokenu.

## Pliki paczki

- `scripts/mcp-stdio.py` — klient MCP po stdio (`lista`, `wywolaj` w jednej sesji); sięgnij przy pracy
  bez klienta AI i przy diagnozie tokenu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `figma-mcp` · danaco-id-0555 · plik `SKILL.md`
