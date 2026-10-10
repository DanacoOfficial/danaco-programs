---
name: sha256sum
description: "Liczy i sprawdza sumy kontrolne SHA-256 (uutils coreutils 0.10): -c lista sum, --ignore-missing dla cudzych plików SHA256SUMS, --quiet tylko niezgodne, --status sam kod, --tag format BSD. Używaj przy weryfikacji pobranego wydania z sumą od wydawcy, przygotowaniu manifestu sum wyników do przekazania klientowi, sprawdzeniu kopii po przeniesieniu, porównaniu katalogów po treści i wyszukiwaniu duplikatów. Własne bardzo duże kopie szybciej sprawdzi b3sum, sumę MD5 od dostawcy md5sum."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0338
  program: sha256sum
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# sha256sum

`sha256sum` (uutils coreutils 0.10.0) wypisuje `SKRÓT  nazwa` (64 znaki, dwie spacje) i sprawdza
listy w tym formacie. Skrót obejmuje wyłącznie treść — nie nazwę, prawa ani czasy.

## Kiedy użyć, a kiedy innego programu

- Weryfikacja pobrań, manifest dla klienta, kontrola kopii: `sha256sum` (standard wydawców).
- Setki GB własnych danych, kontrola wewnętrzna: `b3sum` (BLAKE3, wielowątkowo, kilka razy szybciej).
- Wydawca podał MD5: `md5sum`; drzewa z synchronizacją: `rsync -c`.
- Autentyczność wobec podmiany pliku razem z sumą: podpis (`gpg --verify`, `minisign`).

## Opcje sprawdzania (`-c`)

| Opcja | Działanie |
|---|---|
| `--ignore-missing` | pomija pliki z listy, których nie pobrano |
| `--quiet` | wypisuje tylko `FAILED` |
| `--status` | nic nie wypisuje, tylko kod (0 zgodne, 1 nie) |
| `--strict` | błędnie sformatowane wiersze dają kod różny od 0 |

## Pułapki

- **Ścieżki w liście są względne** do katalogu liczenia — `-c` uruchamiaj z tego samego katalogu.
- **Cudzy `SHA256SUMS`** zawiera wszystkie pliki wydania: bez `--ignore-missing` brak nieobecnych
  daje błąd; z nim sprawdź, że wiersz `OK` dotyczy właśnie Twojego pliku.
- **Suma z tego samego serwera co plik** wykrywa uszkodzenie transferu, nie podmianę.
- **Manifest nie może leżeć w liczonym katalogu** (policzyłby sam siebie); kolejność ustal `sort -z`.
- Manifest dużego katalogu licz z niskim priorytetem: `nice -n 19 ionice -c3`.

## Przepisy

### Wartość kontrolna i pusty strumień

```bash przepis
printf abc | sha256sum
printf '' | sha256sum
# oczekiwane: ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
# oczekiwane: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

### Manifest katalogu i wykrycie zmiany

```bash przepis
mkdir wyniki && echo 1 > wyniki/a.txt && echo 2 > "wyniki/z spacją.txt"
(cd wyniki && find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum --) > SUMY.sha256
(cd wyniki && sha256sum -c --quiet ../SUMY.sha256) && echo zgodne
echo zmiana >> wyniki/a.txt
(cd wyniki && sha256sum -c --quiet ../SUMY.sha256) 2>&1 || echo "kod=$?"
# oczekiwane: zgodne
# oczekiwane: ./a.txt: FAILED
# oczekiwane: kod=1
```

### Pobrane wydanie z cudzym SHA256SUMS

```bash przepis
printf abc > program.tar.gz
printf '%s  %s\n' ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad program.tar.gz \
  e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 inny-plik.zip > SHA256SUMS
sha256sum -c --status SHA256SUMS 2>/dev/null || echo bez-opcji-blad
sha256sum -c --ignore-missing SHA256SUMS
# oczekiwane: bez-opcji-blad
# oczekiwane: program.tar.gz: OK
```

### Duplikaty po treści

```bash przepis
printf a > 1.txt; printf a > 2.txt; printf b > 3.txt
sha256sum 1.txt 2.txt 3.txt | sort | awk '{n[$1]=n[$1]" "$2} END{for(s in n) if (split(n[s],t," ")>1) print "duplikaty:" n[s]}'
# oczekiwane: duplikaty: 1.txt 2.txt
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sha256sum` · danaco-id-0338 · plik `SKILL.md`
