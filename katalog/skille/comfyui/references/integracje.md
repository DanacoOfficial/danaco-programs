---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/integracje.md
temat: "Łańcuch ComfyUI z innymi programami serwera: wycięcie tła, kadr i tekst, ocena wariantów, publikacja w WebP i AVIF, edycja i montaż"
---
# Integracje

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wygenerowany obraz trzeba dalej obrobić, ocenić lub opublikować.

## Przed generowaniem

| Potrzeba | Program |
|---|---|
| obraz wejściowy do img2img | `magick` (kadr, skala), zdjęcie klienta po `vips autorot` |
| maska lub wycięcie podmiotu jako wejście | `rembg`, `transparent-background` |
| plan kierunków | plik `.tsv` dla `scripts/szkice.py` (wzór: `assets/kierunki-wzor.tsv`) |

## Po generowaniu

| Zadanie | Program i wywołanie |
|---|---|
| plansza szkiców | `scripts/szkice.py` (używa `magick montage`) |
| wycięcie tła | `rembg i -m isnet-general-use wej.png wyj.png` (ok. 3 s; `birefnet-general` do trudnych krawędzi, ok. 20 s); do włosów i szkła `transparent-background -m base` |
| kadr, skala, tło marki, tekst | `magick` (kompozycja, `-gravity`, `-annotate`); napisy składaj tu lub w HTML, nie w obrazie |
| ocena zmian między wersjami | `dssim oryginal.png wariant.png` (próg 0,0025 dla zdjęć w treści strony; wartości w skillu `dssim`) |
| kompresja do publikacji | `rimage webp -q 82 -d wyjscie obraz.png` lub `rimage avif -q 60`; sprawdź `dobierz-jakosc.sh` programu rimage |
| zestaw szerokości do `srcset` | `rimage` ze skryptem `optymalizuj-zdjecia.sh` |
| wideo z klatek | `ffmpeg`, `hyperframes` |

## ComfyUI z sesji agenta

`comfyui-mcp` (`/danaco-nexus/danaco-programs/bin/comfyui-mcp`) wystawia serwer jako narzędzia MCP; adres przez `COMFYUI_URL=http://127.0.0.1:PORT`. Dla zadań wsadowych
i powtarzalnych prostsze jest `scripts/comfy.py`, bo zapisuje receptury i serie ziaren.

## Pakiet dla klienta

1. Plik finalny w formatach docelowych (WebP lub AVIF z JPEG zapasowym).
2. `receptury.jsonl` z promptami, ziarnami i grafami.
3. Karta koncepcji z krótkim uzasadnieniem wyboru kierunku (`assets/karta-koncepcji.yaml`).
4. Plansza szkiców, z której wybrano kierunek.
5. Informacja, że obraz jest wizualizacją koncepcyjną wygenerowaną modelem, bez gwarancji zgodności z rzeczywistym produktem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/integracje.md`
