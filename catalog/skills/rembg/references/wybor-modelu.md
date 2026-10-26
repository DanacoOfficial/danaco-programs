---
skill: rembg
danaco-id: danaco-id-0991
program: rembg
plik: references/wybor-modelu.md
temat: "rembg: wybór modelu"
---

# rembg: wybór modelu

Kiedy czytać ten plik: wynik domyślnego modelu jest zły, trzeba przyspieszyć wsad, zlecenie dotyczy
portretów, szkła albo włosów.

## Modele na dysku (`/danaco-nexus/danaco-programs/models/rembg/models`, `U2NET_HOME`)

| Model | Czas (obraz 1024 px) | Kiedy |
|---|---|---|
| `bria-rmbg` (domyślny nakładki) | około 16 s, 9,4 GB RAM | wynik końcowy |
| `birefnet-general` | 17–22 s, około 9,6 GB RAM | drugi wybór, gdy `bria-rmbg` źle odetnie obiekt |
| `birefnet-portrait` | około 17 s | portrety z rekwizytami i trudnymi włosami |
| `isnet-general-use` | około 1 s | szybki podgląd, proste zdjęcia produktowe |
| `u2net`, `u2netp`, `silueta` | 0,2–0,8 s | szkice, bardzo duże wsady |
| `u2net_human_seg` | 0,4 s | tylko ludzie (odcina trzymane przedmioty) |

Nazwy spoza tej listy (`birefnet-hrsod`, `sam`, `isnet-anime`, `birefnet-general-lite` i inne)
CLI przyjmuje, ale próba pobrania wag do katalogu tylko do odczytu kończy się błędem
`PermissionError … Pooch could not create data`. Nowy model to decyzja właściciela.

## Porównanie 09.10.2026

16 prawdziwych zdjęć 1024 px (produkty, włosy, zwierzęta, szkło, rower, dokumenty) oceniono wizualnie,
8 kompozycji z wzorcową alfą — IoU i MAE:

| Model | śr. IoU | min IoU | śr. MAE | Zdjęcia prawdziwe |
|---|---:|---:|---:|---|
| `bria-rmbg` | 0,988 | 0,969 | 0,0018 | najmniej błędów; błąd: obrus pod butelką |
| `birefnet-general` | 0,993 | 0,984 | 0,0013 | rozbity tukan, ucięta łapa kota, część naszyjnika |
| `birefnet-portrait` | 0,990 | 0,973 | 0,0015 | gubi rower i kieliszki, zostawia tło |
| `isnet-general-use` | 0,990 | 0,977 | 0,0017 | gubi aparat na liściach, prześwitujące włosy i kartki |
| `u2net`, `u2netp`, `silueta` | 0,962–0,964 | 0,917–0,937 | 0,0044–0,0054 | gubią kartki, twarz w zbliżeniu |
| `u2net_human_seg` | 0,504 | 0,000 | 0,0597 | tylko ludzie |

Na kompozycjach cztery najlepsze modele różnią się o mniej niż 0,006 IoU; na prawdziwych zdjęciach
`bria-rmbg` popełnił najmniej błędów i jest modelem domyślnym nakładki. Gdy wynik jest zły, sprawdź
kolejno `birefnet-general`, `isnet-general-use`, `birefnet-portrait` i program `transparent-background`.

## Wskazówki

- `-a` i `-vm` poprawiają krawędzie istniejącej maski, ale nie naprawią złej decyzji modelu, co jest
  obiektem — wtedy zmień model.
- Zdjęcie 4000×3000 zmniejsz przed wycinaniem (`vips thumbnail … 1600`), gdy wynik nie musi mieć
  pełnej rozdzielczości — czas rośnie z liczbą pikseli.
- Mały obiekt na dużym tle bywa wycięty częściowo — skadruj najpierw do obiektu z marginesem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rembg` · danaco-id-0991 · plik `references/wybor-modelu.md`
