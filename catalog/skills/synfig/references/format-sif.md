---
skill: synfig
danaco-id: danaco-id-1173
program: synfig
plik: references/format-sif.md
temat: "Format sceny Synfig (.sif): płótno, warstwy, animacja punktami zwrotnymi, grupy i przekształcenia, sprawdzone interpolacje"
---

# Format .sif

## Kiedy czytać ten plik

Czytaj, gdy trzeba napisać lub zmienić scenę ręcznie: dodać warstwę, animować parametr, zagnieździć grupę, zmienić czas.

## Płótno

```xml
<canvas version="1.4" width="640" height="360" gamma-r="1.0" gamma-g="1.0" gamma-b="1.0"
        view-box="-8.0 4.5 8.0 -4.5" antialias="1" fps="24" begin-time="0s" end-time="2s" bgcolor="0.5 0.5 0.5 1.0">
```

- `view-box` to lewy, górny, prawy i dolny brzeg w jednostkach sceny; środek ma współrzędne (0, 0), oś Y rośnie do góry.
  Proporcje `view-box` mają odpowiadać proporcjom `width` i `height` (16:9 to ±8 na ±4,5).
- `begin-time` i `end-time` z jednostką (`"1.5s"`); klatek jest `końcowy czas × fps + 1`.
- `gamma-* = 1.0` oznacza, że kolory podajesz w sRGB; przy domyślnych 2.2 byłyby liniowe i obraz wychodzi jaśniejszy.
- Zmienne płótna do odczytu: `--canvas-info=w,h,frame_rate,time_start,time_end,frame_end` (lista: `--canvas-info=all`).

## Warstwy użyte w paczce (`synfig --layers` podaje wszystkie)

| Typ | Ważne parametry |
|---|---|
| `solid_color` | `color` (tło; pierwsza warstwa w pliku jest najniższa) |
| `rectangle` | `color`, `point1`, `point2` (rogi) |
| `circle` | `color`, `radius`, `origin` |
| `star` | `color`, `radius1`, `radius2`, `points` (liczba całkowita) |
| `group` | `transformation`, `amount`, `canvas` (warstwy wewnątrz) |
| `import` | `filename` (ścieżka względem pliku sceny), `tl`, `br` (rogi obrazu) |
| `text` | `text`, `family`, `size`, `origin`; patrz pułapka napisów |

Opis parametrów dowolnej warstwy: `synfig --layer-info=NAZWA`. Wspólne parametry każdej warstwy: `amount` (krycie 0–1),
`z_depth`, `blend_method`.

## Animacja parametru

Parametr zastępujesz elementem `animated` z punktami zwrotnymi:

```xml
<param name="point2">
  <animated type="vector">
    <waypoint time="0s" before="halt" after="halt"><vector><x>-2.0</x><y>-3.0</y></vector></waypoint>
    <waypoint time="1s" before="halt" after="halt"><vector><x>-2.0</x><y>2.0</y></vector></waypoint>
  </animated>
</param>
```

Typy wartości: `real` (`<real value="1.0"/>`), `vector`, `angle` (`<angle value="90.0"/>`, stopnie), `color`, `integer`.
Interpolacje `before` i `after`: `halt` (zatrzymanie z łagodnym wejściem i wyjściem), `linear`, `constant` (skok),
`clamped`, `auto`; `ease` i `tcb` loader odrzuca. Pierwszy wybór dla ruchu z akcentem na końcu to `halt`.

## Grupa i przekształcenie

```xml
<layer type="group" active="true" version="0.3" desc="Znak">
  <param name="transformation">
    <composite type="transformation">
      <offset><vector><x>0.0</x><y>0.0</y></vector></offset>
      <angle><angle value="0.0"/></angle>
      <skew_angle><angle value="0.0"/></skew_angle>
      <scale><vector><x>1.0</x><y>1.0</y></vector></scale>
    </composite>
  </param>
  <param name="canvas"><canvas> …warstwy… </canvas></param>
</layer>
```

Składowe `offset`, `angle` i `scale` można zastąpić elementem `animated`; `amount` grupy zmienia krycie całości (pojawianie się).
Obrót ujemny kręci zgodnie z ruchem wskazówek zegara. Grupa o animowanym `angle` od 0 do −360 w czasie `end-time` daje pętlę.

## Własna scena

1. Zacznij od kopii `assets/znak-wchodzi.sif` lub `assets/petla-obrotowa.sif`.
2. Zmieniaj wartości (kolory, promienie, czasy) i sprawdzaj `kontrola-sceny.sh`.
3. Po każdej zmianie struktury uruchom `synfig scena.sif --canvas-info=all`: błąd składni zgłasza wczytanie, np. nieznana interpolacja.
4. Wielokrotnie powtarzany element generuj skryptem (jak `wykres-slupkowy-sif.py`), nie kopiuj ręcznie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `synfig` · danaco-id-1173 · plik `references/format-sif.md`
