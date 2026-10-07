# Przykład 1: migracja przestarzałego API w projekcie TypeScript (codemod z kontrolą typów)

**Zadanie.** `api.get(url[, opcje])` i `api.post(url, ciało)` są przestarzałe; docelowo
`api.request(metoda, url, opcje, ciało)`. Projekt: 9 plików, w tym wywołania w komentarzu i w napisie.

**1. Mapa** – `bash scripts/raport-wzorca.sh -l ts -p 'api.$M($$$A)' -m M src`:
`trafienia: 21, pliki: 9` (`src/zamowienia` 18, `src/klienci` 3), `$M`: `get` 15, `post` 6.
Komentarz `// api.get('/w-komentarzu')` i napis `"api.get('/w-napisie')"` nie zostały policzone.

**2. Codemody od najbardziej szczegółowego, każdy z `tsc` i commitem:**
```bash
bash scripts/refaktor-bezpieczny.sh -l ts -p 'api.get($URL, $OPC)' -r "api.request('GET', \$URL, \$OPC)" -s "tsc -p ." .
bash scripts/refaktor-bezpieczny.sh -l ts -p 'api.get($URL)'       -r "api.request('GET', \$URL)"        -s "tsc -p ." .
bash scripts/refaktor-bezpieczny.sh -l ts -p 'api.post($URL, $C)'  -r "api.request('POST', \$URL, {}, \$C)" -s "tsc -p ." .
```
Wyniki: 9 trafień w 9 plikach → `SPRAWDZENIE OK`; 6/6 → OK; 6/6 → OK. Raport końcowy: `$M`:
`request` 21. Drugi codemod przed commitem pierwszego został odrzucony: „niezatwierdzone zmiany”.

**3. Kontrola negatywna** – zamiennik z zamienionymi argumentami (`'POST', $C, $URL`):
`SPRAWDZENIE NIEUDANE – cofam zmienione pliki`, `error TS2345: Argument of type '{ id: number; … }'
is not assignable to parameter of type 'string'`, `git status` czysty.

**Ocena.** 21 wywołań przepisanych bez ręcznej edycji, zero trafień fałszywych (komentarz, napis),
każdy krok weryfikowany typami. Bez kontroli `tsc` zły zamiennik przeszedłby niezauważony
(ast-grep nie zna typów).
