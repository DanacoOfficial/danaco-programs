---
name: tee
description: "Kopiuje strumień jednocześnie dalej w potoku i do jednego lub kilku plików; -a dopisuje zamiast nadpisywać (uutils coreutils 0.10 na danaco-nexus). Sięgaj po ten skill, gdy trzeba zapisać wynik budowy, migracji albo testu do logu i jednocześnie go widzieć, dopisać wynik do istniejącego pliku, rozgałęzić potok do pliku pośredniego albo drugiego polecenia, zapisać plik wymagający uprawnień przez sudo tee, oraz gdy w logu brakuje błędów albo skrypt z tee kończy się sukcesem mimo błędu polecenia."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0224
  program: tee
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# tee

`tee PLIK…` przepisuje stdin na stdout i jednocześnie do podanych plików. Na serwerze to uutils
coreutils 0.10.0; wersja GNU: `gnutee`.

## Kiedy `tee`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zapis do pliku z podglądem albo dalszym potokiem | `tee` |
| sam zapis do pliku | przekierowanie `>` / `>>` |
| zapis całej sesji terminala | `script` |
| podgląd rosnącego pliku | `tail -F` |

## Najczęstsze wywołania

```bash
set -o pipefail
npm run build 2>&1 | tee -a "$TMPDIR/build.log"     # log z podglądem, błędy też w logu
polecenie | tee surowe.txt | sort -u > wynik.txt     # plik pośredni w środku potoku
seq 1 5 | tee >(wc -l > ile.txt) | tail -n 1         # rozgałęzienie do drugiego polecenia
echo 'wartość' | sudo tee /etc/danaco/plik > /dev/null   # zapis pliku roota bez sudo dla całej powłoki
```

## Pułapki

- Bez `-a` każde uruchomienie nadpisuje plik; log z wielu przebiegów wymaga `-a`.
- `tee` dostaje tylko stdout. Komunikaty błędów trafią do logu dopiero z `2>&1` przed `| tee`.
- Bez `pipefail` kod wyjścia potoku to kod `tee` (zwykle 0): `false | tee log` → 0. W skryptach
  `set -o pipefail` albo sprawdzaj `${PIPESTATUS[0]}`.
- `sudo polecenie > /etc/plik` nie działa, bo przekierowanie wykonuje powłoka bez uprawnień;
  stąd wzorzec `| sudo tee plik > /dev/null`.
- Logi zapisuj w katalogu projektu albo `$TMPDIR`; katalog domowy konta jest zamknięty do zapisu.

## Przepisy

```bash przepis
echo pierwszy | tee log.txt > /dev/null
echo drugi | tee log.txt > /dev/null
echo trzeci | tee -a log.txt > /dev/null
paste -sd, log.txt
# oczekiwane: drugi,trzeci
```

```bash przepis
if false | tee /dev/null; then echo "kod=0"; else echo "kod=$?"; fi
# oczekiwane: kod=1
```

```bash przepis
{ echo wynik; echo blad >&2; } 2>&1 | tee log.txt > /dev/null
paste -sd, log.txt
# oczekiwane: wynik,blad
```

```bash przepis
seq 1 3 | tee a.txt b.txt | tail -n 1
cat b.txt | wc -l
# oczekiwane: 3
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tee` · danaco-id-0224 · plik `SKILL.md`
