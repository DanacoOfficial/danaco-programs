---
name: npx24
description: "Uruchamia polecenie z pakietu npm na Node.js 24 LTS (npx z npm 11.19.0, Node 24.21, obok domyślnego npx z Node 26): binarkę z node_modules/.bin projektu albo pakiet pobrany jednorazowo do pamięci /danaco-nexus/danaco-cache/packages/npm/_npx; --package dla innej nazwy pakietu, -c dla polecenia w powłoce z Node 24 w PATH. Używaj zawsze, gdy kreator albo narzędzie npm wymaga Node 22 lub 24 (npx24 @vendure/create, gscan dla motywów Ghost), w projektach prowadzonych przez npm24 i gdy npx na Node 26 odmawia pracy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0802
  program: npx24
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "11.19.0"
---

# npx24

`npx` linii Node 24. Nakładka dopisuje `kod/node24/program/bin` na początek `PATH`, więc uruchomione
narzędzie i każde `node` wywołane w jego wnętrzu działa na Node 24.21 (ABI 137).

## 1. Kiedy npx24, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kreator albo narzędzie npm wymagające Node 22/24 (`@vendure/create`, `gscan`) | `npx24` |
| binarka zależności projektu prowadzonego przez `npm24` | `npx24` (z `node_modules/.bin`) |
| narzędzie działające na Node 26 | `npx` |
| projekt na pnpm | `pnpx` |
| narzędzia obecne w katalogu programów | ich polecenia z `/danaco-nexus/danaco-programs/bin` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/npx24` (nakładka) → `kod/node24/program/bin/npx` |
| wersja | `11.19.0`, Node `v24.21.0` |
| pamięć | `/danaco-nexus/danaco-cache/packages/npm`, pakiety jednorazowe w `_npx/` (wspólne z `npx`) |

## 3. Zasady pracy

1. Bez terminala zawsze `--yes` (inaczej pytanie o instalację pakietu) i flagi nieinteraktywne
   kreatora (`--ci`, `--template`, `--yes`), inaczej polecenie czeka na odpowiedź.
2. Przypinaj wersję: `npx24 --yes gscan@6.6.1 …`.
3. Polecenie o innej nazwie niż pakiet: `npx24 --package=typescript@5.9.3 -- tsc --version`.
4. `-c 'polecenie'` uruchamia powłokę z Node 24 w `PATH` — tak sprawdzisz, co zobaczą skrypty.
5. Projekt wygenerowany kreatorem instaluj dalej `npm24`, nie `npm`, żeby moduły natywne pasowały do
   Node 24.
6. Pamięć `_npx` jest wspólna z `npx` — przy konflikcie wersji wymuś `pakiet@wersja`.

## 4. Przepisy

### Przepis 1: Node 24 w poleceniu powłoki

```bash przepis
# opcja-spoza-pomocy: --version — opcja node w poleceniu powłoki, nie npx
npx24 -c 'node --version'
npx24 -c 'node -p process.versions.modules'
npx -c 'node --version'
# oczekiwane: v24.21.0
# oczekiwane: 137
# oczekiwane: v26.8.2
```

### Przepis 2: narzędzie jednorazowo, bez śladu w katalogu

```bash przepis
# opcja-spoza-pomocy: --yes — npm help exec (npm exec --yes)
npx24 --yes cowsay@1.6.0 Nexus > krowa.txt 2> /dev/null
grep -F '< Nexus >' krowa.txt && rm krowa.txt
ls -A | wc -l
# oczekiwane: < Nexus >
# oczekiwane: 0
```

### Przepis 3: polecenie o innej nazwie niż pakiet

```bash przepis
# opcja-spoza-pomocy: --yes — npm help exec (npm exec --yes)
# opcja-spoza-pomocy: --version — opcja tsc, nie npx
npx24 --yes --package=typescript@5.9.3 -- tsc --version
# oczekiwane: Version 5.9.3
```

### Przepis 4: binarka zależności projektu

```bash przepis
printf '{"name":"motyw","version":"1.0.0"}\n' > package.json
npm24 install --no-audit --no-fund cowsay@1.6.0 > /dev/null 2>&1
# opcja-spoza-pomocy: --no — npm help exec (npm exec --no)
npx24 --no cowsay -f tux Ghost > tux.txt
grep -c Ghost tux.txt
# oczekiwane: 1
```

`--no` zabrania pobierania: polecenie musi pochodzić z `node_modules/.bin` projektu — dobra kontrola
w CI, że narzędzie jest zależnością, a nie przypadkowym pobraniem.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie czeka bez końca | pytanie o instalację albo kreator interaktywny | `--yes` i flagi nieinteraktywne |
| `npm error 404` | nazwa polecenia inna niż pakietu | `--package=pakiet@wersja -- polecenie` |
| narzędzie działa na Node 26 | wywołano `npx` zamiast `npx24` | `npx24` |
| wygenerowany projekt ma złe moduły natywne | instalacja zwykłym `npm` | `npm24 ci` |
| inna wersja narzędzia niż oczekiwana | wspólna pamięć `_npx` | `pakiet@wersja` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `npx24` · danaco-id-0802 · plik `SKILL.md`
