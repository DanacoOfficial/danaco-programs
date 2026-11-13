---
skill: gltfpack
danaco-id: danaco-id-0019
program: gltfpack
plik: references/additional-recipes.md
temat: "Przepisy dodatkowe: bufor zapasowy, ponowne przetwarzanie, podgląd f3d, kody wyjścia, pętla po plikach"
---

# Przepisy dodatkowe `gltfpack`

## Kiedy czytać ten plik

Czytaj ten plik, gdy `SKILL.md` odsyła do przepisów dodatkowych: gdy trzeba obsłużyć czytniki bez meshopt (bufor
zapasowy `-cf`), gdy ktoś chce przetworzyć plik już skompresowany, gdy potrzebny jest podgląd modelu do PNG
przez `f3d`, gdy skrypt ma rozpoznawać kody wyjścia programu albo gdy trzeba przetworzyć wiele plików jednym
przebiegiem. Przepisy podstawowe (podstawy, raport, uproszczenie, tekstury, kwantyzacja, animacje, weryfikacja)
są w `SKILL.md`. Dane wejściowe wszystkie przepisy tworzą same skryptami z katalogu `scripts/` paczki,
wskazanego zmienną `SKILL_DIR`.

### Przepis 12: bufor zapasowy dla starszych czytników

`-cf` zapisuje obok skompresowanych danych drugi bufor bez kompresji, z którego korzystają czytniki bez obsługi
meshopt. Działa tylko z `-c`.

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o strona.gltf -c -cf -tc
ls strona.gltf strona.bin strona.fallback.bin
gltfpack -i kula.obj -o zly.gltf -cc -cf 2>&1 || echo "kod=$?"
# oczekiwane: strona.fallback.bin
# oczekiwane: Option -cf can not be used together with -cc
# oczekiwane: kod=1
```

W próbie bufor główny miał 25 620 B, a zapasowy 58 896 B, czyli plik z `-cf` jest znacznie cięższy do pobrania,
jeśli serwer odda oba. Używaj tylko tam, gdzie naprawdę trzeba obsłużyć stare czytniki. Wybór formatu `.gltf`
w opcji `-o` powoduje zapis osobnych plików obok pliku głównego (`.bin`, a z `-cf` także `.fallback.bin`), więc
przy publikacji trzeba skopiować wszystkie.

Kiedy ten przepis ma sens:

- strona korzysta z czytnika glTF, który nie zna rozszerzenia `EXT_meshopt_compression`;
- nie da się dodać dekodera meshopt do strony;
- rozmiar pobierania jest mniej ważny niż zgodność ze starszym środowiskiem.

W pozostałych przypadkach wybieraj `-cc` bez `-cf`, a czytnik wyposaż w dekoder.

### Przepis 13: ponowne przetwarzanie skompresowanego pliku

`gltfpack` wczytuje także własne wyjście, ale ostrzega, że kwantyzacja zostanie nałożona drugi raz.

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o pierwszy.glb -cc -tc
gltfpack -i pierwszy.glb -o drugi.glb -cc 2>&1 | grep -o "increased quantization error"
test -s drugi.glb && echo "drugi plik zapisany"
# oczekiwane: increased quantization error
# oczekiwane: drugi plik zapisany
```

Wniosek: kompresję robisz raz, z oryginału. Jeśli trzeba zmienić parametry, wracasz do pliku źródłowego, a nie
do wyniku poprzedniego przebiegu. W projekcie trzymaj oryginał obok wyniku (w katalogu projektu, nie w
`/danaco-nexus/danaco-programs`), żeby kolejna próba z innymi opcjami zaczynała od pełnej precyzji.

### Przepis 14: podgląd modelu do PNG przez wariant bez kwantyzacji

`f3d` nie wczytuje wyjścia `gltfpack` z kwantyzacją, więc do podglądu zapisujesz wariant `-noq`.

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
gltfpack -i kula.obj -o podglad.glb -noq
f3d --output=podglad.png --resolution=320,240 podglad.glb > /dev/null 2>&1
test -s podglad.png && echo "podglad gotowy"
gltfpack -i kula.obj -o web.glb -cc -tc
f3d --output=web.png web.glb > blad.txt 2>&1 || echo "f3d konczy sie kodem $?"
grep -o "failed to load scene" blad.txt
# oczekiwane: podglad gotowy
# oczekiwane: f3d konczy sie kodem 1
# oczekiwane: failed to load scene
```

Wariant `-noq` jest tylko do oglądania: nie wysyłaj go na stronę, bo jest większy od wyniku z kompresją.
Wynik przeznaczony dla przeglądarki (`-cc -tc`) sprawdzaj w przeglądarce z three.js albo `model-viewer` oraz
przez `gltf-transform validate` (przepis „weryfikacja rozszerzeń i poprawności przez `gltf-transform`” w `SKILL.md`).

### Przepis 15: błędy wywołania i kody wyjścia

```bash przepis
gltfpack -i nie-ma.obj -o wynik.glb 2>&1 || echo "kod=$?"
gltfpack -i nie-ma.obj > bez-wyjscia.txt 2>&1 || echo "bez -o kod=$?"
grep -m1 Usage bez-wyjscia.txt
# oczekiwane: Error loading nie-ma.obj: file not found
# oczekiwane: kod=2
# oczekiwane: bez -o kod=1
# oczekiwane: Usage: gltfpack
```

Kody wyjścia z prób: 0 po powodzeniu, 1 przy błędnym zestawie opcji lub braku `-o`, 2 przy nieczytelnym
wejściu. Skrypt, który wywołuje `gltfpack`, powinien sprawdzać kod wyjścia każdego wywołania, a nie tylko
istnienie pliku wynikowego: przy błędzie opcji program może nie zostawić żadnego pliku, ale przy częściowym
niepowodzeniu bywa, że plik o tej nazwie istnieje z poprzedniego przebiegu.

### Przepis 16: przetwarzanie wielu plików w pętli

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-kule.py"
mkdir -p wejscie wyjscie
for n in 8 16 32; do
  python3 "$SKILL_DIR/scripts/generuj-kule.py" --dlugosc $((n*2)) --szerokosc $n --tekstura 64
  cp kula.obj wejscie/kula-$n.obj
done
cp kula.mtl tekstura.png wejscie/
for f in wejscie/*.obj; do
  gltfpack -i "$f" -o "wyjscie/$(basename "$f" .obj).glb" -cc -tc -r "wyjscie/$(basename "$f" .obj).json" || exit 1
done
for r in wyjscie/*.json; do echo "$(basename "$r" .json) $(jq .render.triangleCount "$r")"; done
# oczekiwane: kula-8 256
# oczekiwane: kula-16 1024
# oczekiwane: kula-32 4096
```

Wzorzec do masowej obróbki: jeden przebieg na plik, raport obok pliku, `exit 1` przy pierwszym błędzie, żeby
nie dostać katalogu wyników z dziurami. Raporty `.json` pozwalają po przebiegu zestawić liczby trójkątów i
rozmiary buforów wszystkich plików bez ich otwierania. W prawdziwej serii plików katalog wejściowy i wyjściowy
wskaż w katalogu projektu, a przy bardzo dużych modelach poprzedź wywołanie poleceniem `timeout 900`.

### Zestawienie przepisów dodatkowych

| Przepis | Temat | Opcje użyte po raz pierwszy |
|---|---|---|
| 12 | czytniki bez meshopt | `-c`, `-cf` |
| 13 | ponowne przetwarzanie wyniku | brak nowych, komunikat `increased quantization error` |
| 14 | podgląd `f3d` | `-noq` |
| 15 | błędy wywołania | brak, kody wyjścia 1 i 2 |
| 16 | pętla po plikach | `-r` w pętli, `exit 1` przy błędzie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltfpack` · danaco-id-0019 · plik `references/additional-recipes.md`
