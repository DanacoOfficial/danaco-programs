---
name: 7z
description: "Pakuje i rozpakowuje archiwa 7z (LZMA2), zip, tar, gzip, xz i wim, czyta iso, cab, deb, rpm, msi i dziesiątki innych (7-Zip 26.00): szyfrowanie AES-256 z ukryciem nazw plików (-mhe=on), archiwa wielotomowe (-v), wielowątkowo (-mmt), test integralności (t), sumy (h). Używaj przy pakowaniu materiałów do wysyłki klientowi (ZIP z hasłem AES dla Windows), archiwum z hasłem dla danych poufnych, rozpakowaniu 7z albo ZIP szyfrowanego AES od klienta, podziale dużej paczki na części i sprawdzeniu archiwum przed wysyłką. RAR tylko wyświetla — rozpakowuje go unar; archiwum drzewa Uniksa z właścicielem robi tar."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0239
  program: 7z
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "26.00"
---

# 7z

`7z` (7-Zip 26.00, pakiet `7zip`, `/usr/bin/7z`) obsługuje polecenia: `a` dodaj, `x` rozpakuj ze
ścieżkami, `e` rozpakuj płasko, `l` lista (`-slt` szczegóły), `t` test, `u` aktualizuj, `d` usuń,
`h` suma, `i` obsługiwane formaty.

## Kiedy użyć, a kiedy innego programu

- Najmniejsze archiwum, szyfrowanie AES-256, archiwa wielotomowe, ZIP z AES dla Windows: `7z`.
- Archiwum drzewa z właścicielem, dowiązaniami twardymi, ACL: `tar` (7z ich nie zachowuje).
- RAR (kodeka RAR brak — `7z l` pokaże listę, rozpakowanie nie), LZH, ARJ: `unar`.
- Zwykły ZIP do rozpakowania: `unzip`; jeden plik: `gzip`/`zstd`.

## Przełączniki

| Przełącznik | Działanie |
|---|---|
| `-tzip`, `-t7z` | format niezależnie od rozszerzenia |
| `-mx1` … `-mx9` | poziom (`-mx5` domyślny; `-mx9` daje zwykle <1% więcej, `-mx1` jest wielokrotnie szybszy) |
| `-mmt4` | liczba wątków (nie zajmuj wszystkich 32 na wspólnym serwerze) |
| `-p'HASŁO'`, `-mem=AES256` (zip), `-mhe=on` (7z) | hasło; AES w ZIP; zaszyfrowane nazwy plików |
| `-oKATALOG` | katalog docelowy (bez spacji po `-o`) |
| `-v100m` | tomy po 100 MB (`.001`, `.002` …) |
| `-xr!node_modules` | wykluczenie w skanowanym katalogu |
| `-snl` | dowiązania symboliczne jako dowiązania |
| `-y`, `-aos`, `-aoa` | odpowiedź „tak”; pomiń / nadpisz istniejące przy rozpakowaniu |
| `-scrcSHA256` | algorytm dla `h` (bez spacji) |

## Pułapki

- **Brak hasła przy zaszyfrowanym archiwum** — 7z pyta i w skrypcie wisi; z `< /dev/null` kończy się
  `Break signaled`, kod 255. Zawsze `-p` i `< /dev/null`. Złe hasło przy `t`/`x` daje kod 2.
- **Hasło w `-p` widać w liście procesów** — przy danych klienta podawaj je ze zmiennej w skrypcie
  bez śladu w historii, a odbiorcy przekaż innym kanałem.
- **`e` spłaszcza katalogi** — do rozpakowania używaj `x -oKATALOG`.
- **`-xr!` działa tylko na plikach znalezionych przez skanowanie katalogu**, nie na nazwach już
  rozwiniętych przez powłokę. W bashu ujmij wzorzec w apostrofy (`'-xr!*.log'`) — `!` to historia.
- **Właściciel, ACL i dowiązania twarde giną** — wierne archiwum Uniksa robi `tar`.
- Archiwa SFX (`-sfx`) zbudowane tu działają tylko na Linuksie; klientowi z Windows daj `.zip`.

## Przepisy

### ZIP z hasłem AES-256 i test

```bash przepis
mkdir dane && seq 1 1000 > dane/raport.txt
7z a -tzip -p'Haslo2026' -mem=AES256 paczka.zip dane >/dev/null
7z l -slt -p'Haslo2026' paczka.zip | grep -m1 'Method = AES'
7z t -p'Haslo2026' paczka.zip | grep -o 'Everything is Ok'
7z t -p'zle' paczka.zip < /dev/null > /dev/null 2>&1 || echo "zle-haslo-kod=$?"
# oczekiwane: AES-256
# oczekiwane: Everything is Ok
# oczekiwane: zle-haslo-kod=2
```

### Archiwum 7z z ukrytymi nazwami

```bash przepis
mkdir tajne && echo umowa > tajne/umowa-klient.txt
7z a -t7z -p'Sekret!1' -mhe=on t.7z tajne >/dev/null
7z l t.7z < /dev/null 2>&1 | grep -c umowa-klient || true
7z l -p'Sekret!1' t.7z | grep -c umowa-klient
# oczekiwane: 0
# oczekiwane: 1
```

### Wykluczenie, rozpakowanie ze ścieżkami i tomy

```bash przepis
mkdir -p proj/src proj/node_modules && echo x > proj/src/a.js && echo y > proj/node_modules/m.js
7z a -mx1 -mmt4 p.7z proj '-xr!node_modules' >/dev/null
7z x p.7z -owynik -y >/dev/null && find wynik -type f
head -c 400000 /dev/urandom > losowy.bin && 7z a -v100k tomy.7z losowy.bin >/dev/null && ls tomy.7z.* | wc -l
# oczekiwane: wynik/proj/src/a.js
# oczekiwane: 4
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `7z` · danaco-id-0239 · plik `SKILL.md`
