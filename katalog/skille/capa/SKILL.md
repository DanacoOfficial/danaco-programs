---
name: capa
description: "Rozpoznaje możliwości nieznanego pliku wykonywalnego bez jego uruchamiania (capa 9.4.0): analiza statyczna ELF, PE, .NET i shellcode według wbudowanych reguł, wynik jako tabela możliwości z przestrzeniami nazw, mapowaniem na MITRE ATT&CK i MBC oraz adresami dopasowań. Używaj zawsze, gdy pada: co robi ten plik binarny, analiza podejrzanego programu, czy to narzędzie zapisuje pliki lub łączy się z siecią, reverse engineering, triage próbki malware, także gdy użytkownik nie wymienia capa. Dopasowanie wzorców w plikach robi yr, makra Office olevba, a podatności binariów trivy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/capa), offline, bez okna, plik wykonywalny nie jest uruchamiany; pozostałe serwery: serwer MCP danaco-programs, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1307
  program: capa
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "9.4.0"
---

# capa — możliwości pliku wykonywalnego

capa (Mandiant) rozbiera plik wykonywalny na funkcje (silnik vivisect), zbiera cechy — wywołania API, ciągi znaków,
stałe, instrukcje, importy — i dopasowuje do kilkuset reguł opisujących zachowania („write file on Linux”, „create
process”, „encrypt data using AES”). Wynik odpowiada na pytanie *co ten program potrafi*, zanim cokolwiek się
uruchomi. Analiza jest statyczna: plik nie jest wykonywany.

| Element | Wartość (sprawdzone 12.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/capa` → `bezpieczenstwo/capa/program/capa` (samodzielna binarka) |
| wersja | `capa 9.4.0`, reguły i sygnatury bibliotek wbudowane |
| formaty | ELF, PE, .NET, shellcode (`sc32`, `sc64`), raporty CAPE, DRAKVUF, VMRay, `freeze`, BinExport2 |
| czas | mały program ok. 3 s; duży (megabajty) od kilkudziesięciu sekund do minut |
| uwaga techniczna | binarka rozpakowuje się do katalogu tymczasowego `_MEI…` w `$TMPDIR` — musi on być zapisywalny |

## Kiedy capa, a kiedy inny program

| Pytanie | Wybór |
|---|---|
| co plik wykonywalny potrafi (zapis plików, sieć, procesy, szyfrowanie) | `capa` |
| czy plik pasuje do znanego wzorca (wzór YARA, ciągi, nagłówki) | `yr` |
| makra i obiekty w dokumentach Office | `olevba` |
| znane podatności w pakietach i obrazach | `trivy`, `osv-scanner` |
| rozbiór kodu instrukcja po instrukcji | `objdump -d` |
| ciągi znaków z pliku | `strings` |

capa mówi, **co program umie**, a nie **czy jest złośliwy**: „write file” ma każdy edytor. Wniosek wymaga zestawienia
z pochodzeniem pliku i kontekstem.

## Najczęstsze polecenia

```bash
capa program                    # tabela możliwości
capa -v program                 # plus adresy dopasowań
capa -vv program                # plus cechy, które dały dopasowanie
capa -j program > wynik.json    # JSON do skryptów
capa -r moje-reguly/ program    # własne reguły zamiast wbudowanych
capa -t "write file" program    # tylko reguły o podanej nazwie lub polu meta
```

Opcje: `-f` wymusza format wejścia, `--os` system próbki, `-q` wycisza logi (wynik zostaje), `--color never` usuwa
kolory z tabeli. Reguły własne i odczyt wyników: `references/reguly-i-wyniki.md`.

## Przepisy

### Tabela możliwości dla małego programu

```bash przepis
printf '#include <stdio.h>\n#include <stdlib.h>\nint main(void){FILE*f=fopen("x.txt","w");if(!f)exit(1);fputs("a",f);fclose(f);return 0;}\n' > t.c
cc -O1 -o probka t.c
capa probka 2>&1 | grep -E 'write file on Linux|terminate process'
# oczekiwane: write file on Linux
# oczekiwane: terminate process
```

Kolumny tabeli: `Capability` (nazwa reguły, w nawiasie liczba dopasowań) i `Namespace` (grupa, np.
`host-interaction/file-system/write`). Osobna tabela pokazuje mapowanie na MITRE ATT&CK i MBC.

### JSON do skryptów

```bash przepis
printf '#include <stdio.h>\n#include <stdlib.h>\nint main(void){FILE*f=fopen("x.txt","w");if(!f)exit(1);fputs("a",f);fclose(f);return 0;}\n' > t.c
cc -O1 -o probka t.c
capa -j probka | python3 -c "
import json, sys
d = json.load(sys.stdin)
print(d['meta']['version'], d['meta']['analysis']['format'], d['meta']['analysis']['os'])
print(sorted(d['rules']))"
# oczekiwane: 9.4.0 elf linux
# oczekiwane: 'write file on Linux'
```

Klucze najwyższego poziomu to `meta` (wersja, format, system, układ funkcji, liczniki cech) i `rules` (słownik: nazwa
reguły → `meta` z przestrzenią nazw, ATT&CK, MBC oraz `matches` z adresami).

### Cechy, które dały dopasowanie

```bash przepis
printf '#include <stdio.h>\n#include <stdlib.h>\nint main(void){FILE*f=fopen("x.txt","w");if(!f)exit(1);fputs("a",f);fclose(f);return 0;}\n' > t.c
cc -O1 -o probka t.c
capa -vv probka 2>&1 | grep -E 'api: (fopen|exit)'
# oczekiwane: api: fopen
# oczekiwane: api: exit
```

### Własna reguła

```bash przepis
printf '#include <stdio.h>\nint main(void){FILE*f=fopen("x.txt","w");if(f)fclose(f);return 0;}\n' > t.c
cc -O1 -o probka t.c
mkdir reguly
cat > reguly/otwiera-plik.yml <<'E'
rule:
  meta:
    name: otwiera plik przez fopen
    namespace: host-interaction/file-system/read
    authors:
      - Danaco
    scopes:
      static: function
      dynamic: process
  features:
    - and:
      - os: linux
      - api: fopen
E
capa -r reguly probka 2>&1 | grep 'otwiera plik przez fopen'
# oczekiwane: otwiera plik przez fopen
```

Po `-r` capa stosuje tylko wskazane reguły, nie wbudowane. Składnia reguł wersji 9 wymaga bloku `scopes`
(`static` i `dynamic`); starszy zapis `scope:` kończy się błędem „legacy rule detected”.

### Plik, którego capa nie obsługuje

```bash przepis
printf '#!/bin/sh\necho test\n' > skrypt.sh
(capa skrypt.sh 2>&1 || true) | grep -c 'does not appear to be a supported'
# oczekiwane: 1
```

capa analizuje pliki wykonywalne (ELF, PE, .NET) i shellcode; skrypty, dokumenty i archiwa kończą się błędem i
kodem wyjścia 16.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Input file does not appear to be a supported file” | skrypt, dokument, archiwum albo uszkodzony plik | sprawdź `file`; skrypty `yr`, dokumenty Office `olevba`; surowy kod `-f sc64` |
| bardzo mało lub zero dopasowań | plik spakowany (np. UPX) lub zaciemniony | rozpakuj programem pakującym, potem ponów analizę |
| analiza trwa minutami | duży plik, wiele funkcji | `--restrict-to-functions ADRES,ADRES`, wcześniej `-v` na małym fragmencie |
| błąd rozpakowania do `/tmp` | `$TMPDIR` niezapisywalny | ustaw `TMPDIR` na katalog roboczy |
| „legacy rule detected (rule.meta.scope)” | reguła w starej składni | `scopes: {static: …, dynamic: …}` |
| ścieżka reguł `_MEI…` w wynikach | binarka samorozpakowująca | normalne; nie jest to zmiana |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/reguly-i-wyniki.md](references/reguly-i-wyniki.md) | gdy interpretujesz tabele ATT&CK i MBC, filtrujesz wyniki, piszesz własną regułę albo analizujesz większy plik |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capa` · danaco-id-1307 · plik `SKILL.md`
