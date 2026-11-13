---
name: bielik
description: "Pisze krótkie teksty po polsku lokalnym modelem Bielik 11B v3.0 Instruct (GGUF Q4_K_M, llama.cpp na CPU) bez chmury i klucza API: hasła, nagłówki, krótkie opisy, warianty, korekta, streszczenie, odpowiedź na podstawie podanego kontekstu, ekstrakcja danych do JSON ze schematem. Jedno polecenie z treścią zapytania, czyste wyjście zakończone znacznikiem [end of text]. Używaj zawsze, gdy treść (np. brief z danymi klienta) nie może opuścić serwera, gdy model w chmurze jest niedostępny albo gdy trzeba ustawić prompt systemowy, temperaturę, limit tokenów lub wykryć ucięcie odpowiedzi. Nie używaj do długich tekstów wieloakapitowych (za wolno na CPU) ani do ustalania faktów. Inny polski model to pllum, wiele zapytań pod rząd llama-server."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie bielik; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0031
  program: bielik
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "11B v3.0 Q4_K_M"
---

# bielik

`bielik` to nakładka na `llama-completion` (llama.cpp) z modelem Bielik 11B v3.0 Instruct
(SpeakLeash i Politechnika Wrocławska). Sama buduje prompt ChatML z promptu
systemowego i zapytania, wyłącza tryb rozmowy i wypisuje samą odpowiedź zakończoną znacznikiem
` [end of text]`. Dane nie opuszczają serwera.

## Kiedy bielik, a kiedy inny program

| Zadanie | Program |
|---|---|
| krótki tekst po polsku, treść nie może trafić do chmury | `bielik` |
| porównanie z innym polskim modelem | `pllum` |
| wiele zapytań pod rząd, API zgodne z OpenAI | `llama-server` z tym samym modelem |
| własne opcje llama.cpp, inny model GGUF | `llama-cli` |
| długi tekst, treść może trafić do chmury | model w chmurze |
| fakty, ceny, dane prawne | źródło danych, nie model |

## Wywołanie

```bash
bielik "TREŚĆ ZAPYTANIA" [opcje llama-completion, np. --temp 0.1 --json-schema '{…}']
```

| Zmienna | Znaczenie | Domyślnie |
|---|---|---|
| `BIELIK_SYSTEM` | prompt systemowy (rola, ton) | neutralny asystent po polsku |
| `BIELIK_TOKENY` | limit długości odpowiedzi | 400 |
| `BIELIK_WATKI` | wątki CPU | 16 — na współdzielonym serwerze ustaw 4–8 |
| `BIELIK_LOG` | `1` — dziennik llama.cpp na stderr | wyłączony |

Model: `/danaco-nexus/danaco-programs/models/tekst/bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf`
(6,7 GB, ok. 12 GB pamięci procesu). `bielik --help` wypisuje ściągawkę bez wczytywania modelu.

## Zasady i pułapki

1. **Jeden ciężki proces naraz, niski priorytet.** `nice -n 10`, `BIELIK_WATKI=4`–`8`, zewnętrzny
   `timeout`. Pierwsze wywołanie po przerwie wczytuje model z dysku (do ok. 2 min), kolejne
   kilka sekund. Tempo: 2–6 tokenów/s zależnie od obciążenia serwera.
2. **Limit ucina tekst bez ostrzeżenia.** Brak ` [end of text]` na końcu = odpowiedź ucięta;
   sprawdzaj `scripts/sprawdz-odpowiedz.sh`, a przed parsowaniem JSON usuń znacznik (`--czysty`).
3. **Fakty podawaj w kontekście.** Bez niego model pewnym tonem zmyśla adresy, lata i liczby; z
   promptem „odpowiadasz wyłącznie na podstawie kontekstu” odmawia poprawnie.
4. **Każde wywołanie to nowa rozmowa.** Historię wklejaj w treść zapytania.
5. **To samo zapytanie daje podobny wynik.** Warianty: `--temp 1.1` albo nowe sformułowanie.
6. **Wynik to szkic.** Pisownię sprawdź `hunspell`, fakty u źródła, redakcję robi człowiek.
7. `env BIELIK_SYSTEM=…` w poleceniu widać na liście procesów — nie umieszczaj tam danych poufnych.

## Przepisy

Przepisy 2–4 wczytują model (11B) i liczą na 4 wątkach z niskim priorytetem.

### Przepis 1: ściągawka bez wczytywania modelu

```bash przepis
bielik --help 2>&1 | grep -o 'BIELIK_SYSTEM'
# oczekiwane: BIELIK_SYSTEM
```

### Przepis 2: hasło z rolą copywritera i kontrola ucięcia

```bash przepis
env BIELIK_WATKI=4 BIELIK_TOKENY=60 BIELIK_SYSTEM="Jesteś copywriterem. Piszesz krótko, bez wykrzykników." \
  nice -n 10 timeout 500 bielik "Napisz jedno hasło reklamowe dla kawiarni z Krakowa." > haslo.txt
sh "$SKILL_DIR/scripts/sprawdz-odpowiedz.sh" haslo.txt
sh "$SKILL_DIR/scripts/sprawdz-odpowiedz.sh" haslo.txt --czysty | grep -c .
# limit: 600
# oczekiwane: odpowiedz-pelna
# oczekiwane: 1
```

### Przepis 3: odpowiedź tylko z kontekstu

```bash przepis
env BIELIK_WATKI=4 BIELIK_TOKENY=40 BIELIK_SYSTEM="Odpowiadasz wyłącznie na podstawie kontekstu. Gdy brak informacji, napisz: brak informacji." \
  nice -n 10 timeout 500 bielik "Kontekst: Kawiarnia otwiera się o ósmej. Pytanie: O której kawiarnia się otwiera?" --temp 0.1 > odp.txt
grep -o -i 'ósm[a-z]*\|8[:.]00\|8' odp.txt | head -1
# limit: 600
# oczekiwane: ósm
```

### Przepis 4: ucięcie przy za małym limicie

```bash przepis
env BIELIK_WATKI=4 BIELIK_TOKENY=5 nice -n 10 timeout 500 bielik "Opisz w trzech zdaniach historię Gdańska." > krotka.txt
sh "$SKILL_DIR/scripts/sprawdz-odpowiedz.sh" krotka.txt || echo "kod=$?"
# limit: 600
# oczekiwane: odpowiedz-uciete
# oczekiwane: kod=1
```

## Szablony zapytań

- Hasła: `Napisz [liczba] haseł dla [firma] z [miasto]. Ton: [ton]. Każde w osobnym wierszu, do [n] słów.`
- Kontekst: `Kontekst: [tekst]. Pytanie: [pytanie]. Odpowiedz wyłącznie na podstawie kontekstu.`
- Korekta: `Popraw pisownię i interpunkcję, nie zmieniaj sensu i nie dodawaj zdań: [tekst]`
  (ustaw `BIELIK_TOKENY` na ok. 1,5 długości tekstu w tokenach).

Jedno zadanie na zapytanie, liczba elementów podana wprost, kontekst przed pytaniem.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/sprawdz-odpowiedz.sh` | po każdym wywołaniu: `odpowiedz-pelna` albo `odpowiedz-uciete` (kod 1); `--czysty` usuwa znacznik |
| `references/performance-and-timings.md` | gdy planujesz limit czasu, liczbę wątków i pamięć |
| `references/result-quality.md` | przy ekstrakcji JSON (`--json-schema`), korekcie, odpowiedziach z kontekstu, doborze temperatury |
| `references/pitfalls-and-limitations.md` | gdy odpowiedź jest ucięta, wyniki się powtarzają albo zadanie przekracza możliwości modelu |
| `references/chains-and-verification.md` | gdy wynik idzie dalej w łańcuchu narzędzi albo trzeba go sprawdzić bez człowieka |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bielik` · danaco-id-0031 · plik `SKILL.md`
