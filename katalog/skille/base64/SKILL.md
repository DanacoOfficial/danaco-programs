---
name: base64
description: "Koduje dane binarne do tekstu Base64 i dekoduje z powrotem (-d); -w 0 daje jeden wiersz bez łamania, -i pomija śmieci przy dekodowaniu (uutils coreutils 0.10 na danaco-nexus; wariant URL-safe przez basenc --base64url). Sięgaj po ten skill, gdy trzeba osadzić obraz lub plik jako data URI w HTML/CSS, przekazać plik binarny przez JSON, zmienną środowiskową albo nagłówek HTTP, zdekodować wartość Base64 z odpowiedzi API, sekretu Kubernetes albo segmentu tokenu JWT, oraz przy błędzie invalid input. Base64 nie szyfruje."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0108
  program: base64
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# base64

`base64` zamienia bajty na tekst z alfabetu `A–Z a–z 0–9 + /` (z dopełnieniem `=`) i z powrotem.
Na serwerze to uutils coreutils 0.10.0; wersja GNU: `gnubase64`. Wariant URL-safe (`-` i `_`,
używany w JWT i adresach) obsługuje `basenc --base64url` (`/usr/bin/basenc`).

## Kiedy `base64`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| plik → tekst do data URI, JSON, nagłówka; dekodowanie | `base64 -w 0`, `base64 -d` |
| Base64URL (JWT, parametry adresu) | `basenc --base64url` |
| podgląd bajtów pliku binarnego | `od -c`, `xxd` |
| dekodowanie danych CBOR | `cbor2` |
| ukrycie sekretu | szyfrowanie (`gpg`, `age`), nie Base64 |

## Najczęstsze wywołania

```bash
echo "data:image/png;base64,$(base64 -w 0 logo.png)"      # data URI w jednym wierszu
jq -r '.plik' odpowiedz.json | base64 -d > plik.pdf          # pole JSON → plik
printf '%s' "$TEKST" | base64 -w 0                           # bez \n dopisywanego przez echo
kubectl get secret s -o jsonpath='{.data.haslo}' | base64 -d # sekret Kubernetes
```

## Pułapki

- Bez `-w 0` wynik jest łamany co 76 znaków — w data URI, nagłówku HTTP i zmiennej to błąd.
- `echo tekst | base64` koduje też `\n`; koduj `printf '%s'`.
- Dekodowanie odrzuca spacje i inne znaki spoza alfabetu (`base64: error: invalid input`, kod 1).
  Dane wklejone z łamaniem albo spacjami dekoduj `base64 -d -i`.
- Base64URL: `base64 -d` odrzuca `-` i `_`. Użyj `basenc --base64url -d`, które jednak wymaga
  dopełnienia `=` — segment JWT (bez `=`) uzupełnij do długości podzielnej przez 4.
  uutils `base64 -d` przyjmuje brak dopełnienia, więc `tr '_-' '/+' | base64 -d` też działa.

## Przepisy

```bash przepis
printf 'Zażółć' | base64 -w 0
printf 'Zażółć' | base64 -w 0 | base64 -d
# oczekiwane: WmHFvMOzxYLEhw==
# oczekiwane: Zażółć
```

```bash przepis
head -c 300 /dev/urandom > losowe.bin
base64 losowe.bin | wc -l
base64 losowe.bin | base64 -d | cmp - losowe.bin && echo identyczne
# oczekiwane: 6
# oczekiwane: identyczne
```

```bash przepis
if echo 'RGFu YWNv' | base64 -d > /dev/null 2>&1; then echo kod=0; else echo "kod=$?"; fi
echo 'RGFu YWNv' | base64 -d -i
# oczekiwane: kod=1
# oczekiwane: Danaco
```

```bash przepis
printf '\xfb\xff' | basenc --base64url
echo 'eyJhbGciOiJIUzI1NiJ9' | tr '_-' '/+' | base64 -d
# oczekiwane: -_8=
# oczekiwane: {"alg":"HS256"}
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `base64` · danaco-id-0108 · plik `SKILL.md`
