---
name: dembrandt-mcp
description: "Serwer MCP (stdio) programu dembrandt 0.37: agent wyciąga z działającej strony tokeny projektowe przez prawdziwą przeglądarkę (kolory z rolami, typografia, odstępy, cienie, komponenty, logo), liczy dryf wizualny względem wzorca, eksportuje W3C DTCG, Tailwind, shadcn i DESIGN.md, sprawdza kontrast par kolorów i poprawność pliku DTCG — jako wywołania narzędzi zamiast parsowania wyjścia CLI. Używaj zawsze, gdy agent ma podłączyć narzędzie tokenów projektowych, sprawdzić identyfikację strony z poziomu MCP, porównać wygląd wygenerowanego UI z marką, zwalidować tokeny DTCG albo ocenić kontrast WCAG par kolorów, także gdy użytkownik nie wymienia dembrandt."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1074
  program: dembrandt-mcp
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.37.0"
---

# dembrandt-mcp — tokeny projektowe strony jako narzędzia MCP

`dembrandt-mcp` to ten sam silnik co `dembrandt` (Node, Playwright z przeglądarką w
`web/dembrandt/przegladarki`), wystawiony jako serwer MCP po stdio. Klient MCP (Claude Code, agent
Nexusa) dostaje 21 narzędzi: ekstrakcje (`get_design_tokens`, `get_color_palette`, `get_typography`,
`get_component_styles`, `get_surfaces`, `get_spacing`, `get_motion`, `get_brand_identity`), kolejkę
zadań (`get_job_status`, `list_jobs`, `cancel_job`), eksporty na wyniku zadania (`export_dtcg`,
`export_tailwind`, `export_shadcn`, `generate_design_md`, `render_report`, `get_findings`) oraz
narzędzia bez przeglądarki (`compute_drift`, `validate_dtcg`, `check_contrast`, `check_robots`).

## Kiedy dembrandt-mcp, a kiedy inny program

- **dembrandt-mcp** — agent pracuje z tokenami w pętli narzędzi: ekstrakcja, eksport na tym samym
  `job_id` bez ponownego renderu, dryf wygenerowanego UI wobec wzorca, walidacja DTCG, kontrast.
- **dembrandt** — jednorazowa ekstrakcja z terminala albo skryptu (pliki w `output/`, `--compare`
  z kodem wyjścia do CI).
- **playwright-mcp** — sterowanie przeglądarką (klikanie, formularze, zrzuty), nie tokeny.
- **motyw-shadcn**, **shadcn** — gotowe motywy i komponenty, gdy marka nie ma jeszcze strony.

## Zasady pracy

1. **Podłączaj go jako serwer MCP, nie uruchamiaj w terminalu.** `claude mcp add dembrandt --
   dembrandt-mcp`. Uruchomiony w skrypcie bez przekierowania stdin pochłania resztę strumienia
   skryptu jako komunikaty JSON-RPC i dalsze polecenia po cichu się nie wykonują — w skryptach
   zawsze potok albo `< /dev/null`.
2. **Ekstrakcja jest domyślnie asynchroniczna.** `get_design_tokens` zwraca `job_id` ze statusem
   `queued`; wynik daje `get_job_status` po statusie `completed`. Eksporty (`export_dtcg` i inne)
   przyjmują `job_id` zakończonego zadania — nie przesyłaj całej ekstrakcji z powrotem przez model.
3. **`sync: true` blokuje do końca ekstrakcji** (strona próbna: ok. 5 s, typowo 15–40 s, na
   obciążonym serwerze dłużej) i nie zostawia `job_id` — eksport wymaga wtedy wyniku w polu `result`.
   W agencie używaj trybu asynchronicznego, w skryptach testowych synchronicznego.
4. **W piaskownicy i kontenerze podawaj `noSandbox: true`**, inaczej Chromium odmawia startu.
5. **Ekstrakcja to materiał do porządkowania, nie gotowy system.** Paleta ma szum (kolory
   `confidence: low`, odcienie prawie identyczne); role semantyczne i skale projektuje człowiek.
6. **Narzędzia bez przeglądarki są natychmiastowe**: `check_contrast` (WCAG 2.1, próg 4,5:1 albo 3:1
   dla dużego tekstu), `validate_dtcg` (specyfikacja DTCG 2025.10 — kolor jako obiekt
   `colorSpace`/`components`, goły `#hex` jest błędem), `compute_drift` (0–100, 0 = identyczne).

## Przepisy

Uścisk dłoni i lista narzędzi serwera (skrypt paczki: `initialize`, potem `tools/list`):

```bash przepis
python3 "$SKILL_DIR/scripts/mcp-wywolaj.py" --lista > lista.txt
head -1 lista.txt
grep -c '' lista.txt
grep -o '^get_design_tokens url sync' lista.txt
# oczekiwane: serwer: dembrandt 0.37.0
# oczekiwane: 22
# oczekiwane: get_design_tokens url sync
```

Narzędzia bez przeglądarki: kontrast dwóch par i walidacja pliku DTCG z kolorem zapisanym jako tekst:

```bash przepis
python3 "$SKILL_DIR/scripts/mcp-wywolaj.py" \
  check_contrast '{"pairs":[{"foreground":"#ff0000","background":"#ffffff"},{"foreground":"#e8e6f0","background":"#0b0d14"}]}' \
  validate_dtcg '{"tokens":{"kolor":{"$type":"color","$value":"#7c5cff"}}}' > wynik.txt
grep -o '"failingAA": 1' wynik.txt
grep -o '"valid": false' wynik.txt
grep -o 'Bare strings like' wynik.txt
# oczekiwane: "failingAA": 1
# oczekiwane: "valid": false
# oczekiwane: Bare strings like
```

Ekstrakcja ze strony próbnej (serwowanej lokalnie przez skrypt): tryb asynchroniczny zwraca
`job_id`, synchroniczny — kolory z rolami:

```bash przepis
# limit: 400
S="$SKILL_DIR/assets/strona-testowa.html"
python3 "$SKILL_DIR/scripts/mcp-wywolaj.py" --strona "$S" get_design_tokens '{"url":"{URL}","noSandbox":true}' | grep -o '"status": "queued"'
nice -n 10 python3 "$SKILL_DIR/scripts/mcp-wywolaj.py" --limit 360 --strona "$S" get_color_palette '{"url":"{URL}","sync":true,"noSandbox":true}' > paleta.txt
grep -o '"primary": "rgb(124, 92, 255)"' paleta.txt
grep -o '"background": "rgb(11, 13, 20)"' paleta.txt
# oczekiwane: "status": "queued"
# oczekiwane: "primary": "rgb(124, 92, 255)"
# oczekiwane: "background": "rgb(11, 13, 20)"
```

## Przepływ pracy agenta

1. `check_robots` dla cudzej witryny, potem `get_design_tokens` z `url` (i `paths` albo `pages` dla
   kilku podstron, `darkMode`, `mobile`).
2. `get_job_status` co kilka sekund do `completed` (albo `failed` z komunikatem).
3. Na tym samym `job_id`: `export_dtcg` (tokeny dla Style Dictionary i Penpota), `export_tailwind`,
   `export_shadcn` (z listą slotów niewykrytych na stronie), `generate_design_md`, `get_findings`.
4. Kontrola: `validate_dtcg` na pliku po ręcznej edycji, `check_contrast` dla par tekst–tło.
5. Dryf: `compute_drift` z `baselineJobId` (zatwierdzony wygląd) i `candidateJobId` (nowa wersja);
   wynik powyżej `failThreshold` oznacza zmianę do decyzji człowieka.

## Pułapki

- Strona z bardzo małą ilością tekstu albo blokująca automaty potrafi zakończyć zadanie błędem po
  ok. 2 minutach — sprawdzaj `status: failed` i komunikat.
- Wynik `sync` jest duży (pełna paleta z LCH i OKLCH); w agencie pobieraj go raz i pracuj na `job_id`.
- Narzędzie nie ma własnego `--help`; uruchomione bez wejścia kończy się bez wyjścia na EOF.
- Kolejka zadań żyje w procesie serwera — po restarcie klienta MCP stare `job_id` przepadają.

## Weryfikacja wyniku

Role `background`, `text`, `primary` zgodne z CSS strony (strona próbna: `#0b0d14`, `#e8e6f0`,
`#7c5cff`), eksport DTCG przechodzi `validate_dtcg`, pary tekst–tło przechodzą `check_contrast`,
a `compute_drift` po zmianie strony wskazuje dokładnie zmienione tokeny.

## Pliki paczki

- `scripts/mcp-wywolaj.py [--strona PLIK.html] [--limit S] [--lista] [NARZĘDZIE 'JSON' …]` —
  klient próbny: `initialize`, opcjonalnie lista narzędzi, kolejne wywołania; `{URL}` zastępuje
  adres strony serwowanej lokalnie, `{JOB}` — `job_id` z poprzedniej odpowiedzi. Użyj do sprawdzenia
  narzędzia i argumentów przed podłączeniem serwera w agencie.
- `assets/strona-testowa.html` — strona o znanej palecie (`#7c5cff`, `#0b0d14`, `#e8e6f0`),
  typografii i komponentach do sprawdzania trafności ekstrakcji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dembrandt-mcp` · danaco-id-1074 · plik `SKILL.md`
