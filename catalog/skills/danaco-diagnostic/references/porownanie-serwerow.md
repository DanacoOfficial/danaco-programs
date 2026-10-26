---
skill: danaco-diagnostic
danaco-id: danaco-id-1221
program: danaco-diagnostic
plik: references/porownanie-serwerow.md
temat: "Porównanie serwerów Danaco jednym dokumentem: wzorzec zdrowego stanu i rozpoznanie, czy problem jest lokalny"
---

# Porównanie serwerów

## Kiedy czytać ten plik

Gdy pytanie dotyczy więcej niż jednego serwera („który jest wolniejszy”, „czy to tylko nexus”), albo gdy chcesz
ocenić, czy liczba jest dla tego serwera normalna.

## Narzędzie

```bash
python3 "$SKILL_DIR/scripts/porownaj-serwery.py" "$TMPDIR/stan.json"
```

Odczyt z 11.10.2026, 01:40 (`!` próg ostrzeżenia, `!!` krytyczny):

| Wskaźnik | danaco-nexus | danaco-server |
|---|---|---|
| obciążenie na wątek | 6,60 `!!` | 0,02 |
| PSI procesora 10 s | 71,6 `!!` | 0,0 |
| pamięć dostępna | 37% | 80% |
| swap zajęty | 75% `!` | 36% |
| zapis wymiany | 2878 str/s `!` | 0 |
| najpełniejszy dysk | 94,3% `!` | 72,3% |
| zamknięte z braku RAM | 62 | 0 |
| alarmy (kryt/ostrz/inf) | 5/30/5 | 0/8/1 |

Wniosek z porównania: problem jest lokalny dla nexusa (węzeł obliczeniowy z modelami, renderami i sesjami agentów),
a danaco-server jest w spoczynku; jego 8 ostrzeżeń to wyłącznie zgodność konfiguracji Claude (`config:*`).
Zalecenia o procesorze i pamięci dotyczą nexusa, a nie całej floty.

## Wzorzec zdrowego stanu

Rodzaj pracy serwera wyznacza, co jest normą:

| Serwer | Rola | Normalny stan |
|---|---|---|
| danaco-nexus | obliczenia, programy, sesje agentów, maszyny wirtualne | CPU 90-100% przy pracy zadań, obciążenie na wątek 1-3, PSI procesora 20-70%; wysoki swap i dyski `/danaco` w okolicach 90% są znaczące, bo w tej chwili jest tam brak zapasu |
| danaco-server | usługi produkcyjne, łączność z Internetem | CPU poniżej 10%, obciążenie na wątek poniżej 0,1, PSI zero |
| danaco-system, danaco-web, danaco-data | wyłączone (11.10.2026) | brak danych |

Nie uznawaj alarmu nexusa o procesorze za odchylenie samo przez się: sprawdź, czy PSI i obciążenie na wątek
przekraczają zwykły poziom pracy z ostatnich dni (`sar -q` z poprzednich dni). Wzorzec do porównania daje
plik `assets/stan-odczyt-2026-10-11.json`.

## Sąsiedzi i tunel

`siec.sasiedzi[]` mówi, czy serwer widzi sąsiada przez WireGuard (`osiagalny`, `opoznienie_ms`, `ostatni_kontakt`),
`siec.wireguard.peery[].ostatnie_uzgodnienie` to czas ostatniego uzgodnienia tunelu (progi 180 i 600 s). Odczyt
11.10: danaco-server osiągalny w 44,5 ms. Serwer „nieosiągalny” w jednym odczycie, a osiągalny w API drugiego, to
problem trasy lub tunelu, nie samego serwera.

## Pytania typu „który serwer”

- Ten sam wskaźnik, dwa serwery: `porownaj-serwery.py`.
- Jedna sekcja: `jq -c '.serwery | map_values(.pamiec.dostepne_b)' stan.json`.
- Różnica wersji programu: `jq -r '.serwery | map_values(.wersja_programu)' stan.json` (rozjazd wersji tłumaczy
  brakujące pola).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `references/porownanie-serwerow.md`
