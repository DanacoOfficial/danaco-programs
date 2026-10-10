---
skill: synfig
danaco-id: danaco-id-1173
program: synfig
plik: references/napisy-i-kolory.md
temat: "Napisy w scenach Synfig: obejście błędu warstw text, obrazy PNG z ffmpeg, kolory sRGB i gamma, kroje"
---

# Napisy i kolory

## Kiedy czytać ten plik

Czytaj, gdy scena ma napisy, gdy napisy wyglądają jak przypadkowe znaki albo gdy kolory na wyjściu odbiegają od zamierzonych.

## Błąd warstw `text` w Synfig 1.5.3

Pierwsza warstwa `text` z daną czcionką renderuje się poprawnie; każda następna z tą samą kombinacją
(rodzina, styl, wytłuszczenie) pokazuje inne znaki (`Alfa Beta` → `G;—&bH–„&`). Sprawdzone: ten sam wynik przy jednym
wątku, z grupami, z wyłączonym kerningiem; inna rodzina albo styl (np. `style` = 1) daje poprawny napis, ale tylko raz.
Błąd nie zgłasza ostrzeżenia, dlatego zawsze oglądaj klatkę z napisami.

Obejście stosowane w paczce: napisy jako obrazy PNG z `ffmpeg` i warstwa `import`.

```bash
F=/danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexMono-Bold.ttf
printf 'Zażółć gęślą 42%%' > napis.txt
ffmpeg -nostdin -v error -y -f lavfi -i "color=c=black@0.0:s=600x100:d=1,format=rgba" \
  -vf "drawtext=fontfile=$F:textfile=napis.txt:expansion=none:fontsize=56:fontcolor=0x1a1a1a:x=(w-text_w)/2:y=(h-text_h)/2" \
  -frames:v 1 -update 1 napis.png
```

```xml
<layer type="import" active="true" version="0.2" desc="Napis">
  <param name="tl"><vector><x>-3.0</x><y>0.5</y></vector></param>
  <param name="br"><vector><x>3.0</x><y>-0.5</y></vector></param>
  <param name="filename"><string>napis.png</string></param>
</layer>
```

Proporcje obrazu `tl`–`br` mają odpowiadać proporcjom PNG, inaczej napis się rozciągnie. Napis rób w 2-krotnie większym
rozmiarze niż na ekranie. Animację pojawiania się daje `amount` warstwy `import`. Polskie znaki działają, bo `drawtext` bierze krój
z pliku; treść podawaj przez `textfile=…:expansion=none`. Krój jednej warstwy tekstowej (pierwszej) możesz zostawić
natywny, gdy scena ma jeden napis.

## Kolory

- Przy `gamma-r/g/b="1.0"` wartość `r`, `g`, `b` to ułamek sRGB: `#d8452b` = 216/255, 69/255, 43/255 = 0.847, 0.271, 0.169.
  Sprawdzone pikselem renderu: 216, 69, 43.
- Przy domyślnych `2.2` te same liczby dają jaśniejszy, wyblakły kolor (0.85, 0.27, 0.17 → 237, 142, 115). Jeśli dostajesz plik od
  grafika z gamma 2.2, przeliczaj kolory `ułamek = (sRGB/255)^2.2` albo zmień gamma całego pliku na 1.0 wraz z kolorami.
- Krycie warstwy to `amount`; kolor ma własny kanał `a`.

## Kroje

Krój w warstwie `text` wskazuje `family` (nazwa rodziny z fontconfig); nieznana rodzina cicho zastępowana jest krojem
domyślnym. W PNG z `ffmpeg` wskazujesz plik `.ttf` z `/danaco-nexus/danaco-programs/zasoby/kroje` i sprawdzasz polskie znaki na klatce.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `synfig` · danaco-id-1173 · plik `references/napisy-i-kolory.md`
