---
skill: python-lottie
danaco-id: danaco-id-1163
program: python-lottie
plik: references/motion-and-quality.md
temat: "Zasady ruchu logo, waga, zgodność odtwarzaczy, kod osadzenia z prefers-reduced-motion"
---

# Animacja logo w Lottie – zasady ruchu, waga, zgodność

## Kiedy czytać ten plik

Czytaj go, gdy projektujesz ruch logo (czas, kolejność, przestrzelenie), oceniasz wagę i zgodność
z odtwarzaczami albo przygotowujesz kod osadzenia animacji na stronie.

## Jak myśli motion designer przy logo

1. **Logo ma się dać przeczytać.** Ruch prowadzi do stanu końcowego, który stoi ≥ 35% czasu
   (`animuj-logo.py` ostrzega, gdy mniej). Intro logo: 1,2–2,0 s; reveal rysowaniem: 2–3 s;
   pętle (loader, puls): 1,5–2,5 s, bez szwu (pierwsza = ostatnia klatka, RMSE < 1%).
2. **Kolejność opowiada markę**: najpierw znak (sygnet), potem nazwa, na końcu deskryptor;
   przesunięcie (stagger) 0,1–0,2 s – dłuższe wygląda jak awaria, krótsze jak jeden blok.
3. **Wyhamowanie**: wejścia ease-out, wyjścia ease-in, pętle sigmoid (ease-in-out). Ruch liniowy
   wygląda mechanicznie (wyjątek: ciągły obrót).
4. **Przestrzelenie 3–5%** (skala 60 → 104 → 100%) daje sprężystość; > 10% – kreskówkowo, nie dla
   marek poważnych (kancelaria, bank, medycyna – bez przestrzelenia, samo krycie + 4% skali).
5. **Oś obrotu ma sens fizyczny**: liść kołysze się od trzonka, wahadło od góry, kropla od dołu
   (`kolysanie` ustawia oś u dołu grupy).
6. **Jeden pomysł na ruch**: rysowanie ALBO skala ALBO obrót – nie wszystko naraz.
7. **60 fps** dla UI na stronie (płynność przy skalowaniu), **30 fps** wystarcza do wideo/naklejek
   30 fps; > 60 fps bez sensu.

## Waga i wydajność (zmierzone na logo „Brzoza”)

| Wariant | Rozmiar |
|---|---|
| JSON z importu SVG + animacja | 32 666 B |
| po zaokrągleniu liczb do 2 miejsc (`lottie-convert`, skrypt kontroli w jego paczce) | 17 940 B (−45%), render bez zmian (RMSE 0,14%) |
| JSON w gzip -9 (tak serwuje serwer WWW) | 5 268 B → po zaokrągleniu 3 548 B |
| dotLottie | 22 808 B |
| GIF tej samej animacji | 126 617 B (rysowanie: 374 628 B) |
| MP4 1920×492 H.264 | 32 005 B; WebM VP9 z alfą 86 517 B; ProRes 4444 6,2 MB |

Wnioski: na stronę JSON (gzip po stronie serwera) albo dotLottie; GIF tylko tam, gdzie nic innego
nie działa. Precyzja 2 miejsc wystarcza dla płócien do ~2000 px (błąd < 0,01 px).

Koszt renderu w przeglądarce rośnie z: liczbą masek i matowań, trim paths na wielu ścieżkach,
gradientami, rozmiarem płótna. Logo w nagłówku: < 50 kształtów, bez masek.

## Zgodność odtwarzaczy (audyt: skrypt kontroli z paczki `lottie-convert`)

| Funkcja | lottie-web | Android/iOS | rlottie (Telegram) |
|---|---|---|---|
| wyrażenia (expressions) | tak | nie | nie |
| efekty warstw (blur, glow…) | częściowo | nie | nie |
| merge paths | nie | Android tak, iOS domyślnie wył. | częściowo |
| warstwy tekstowe | wymagają fontu | wymagają fontu | nie |
| osadzone rastry | tak (waga!) | tak | nie (naklejki) |

Logo zawsze w krzywych przed importem (`inkscape`; wzór: `assets/logo-krzywe.svg`).

## Osadzenie na stronie

```html
<script src="/js/lottie.min.js"></script>   <!-- lottie-web 5.13.0 z zasoby/web-biblioteki -->
<div id="logo" style="width:240px;aspect-ratio:406/104" role="img" aria-label="Brzoza – pracownia stolarska"></div>
<script>
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const a = lottie.loadAnimation({container: document.getElementById('logo'), renderer: 'svg',
    loop: false, autoplay: !reduce, path: '/anim/logo-wejscie.json'});
  if (reduce) a.addEventListener('DOMLoaded', () => a.goToAndStop(a.totalFrames - 1, true));
</script>
```
Sprawdzone 02.10.2026: strona z tym kodem serwowana lokalnie (`python3 -m http.server` na 127.0.0.1),
zrzut `shot-scraper … --wait 2500` pokazał końcowy stan logo 240 px (sygnet, nazwa, deskryptor).

Dostępność: `prefers-reduced-motion` → od razu klatka końcowa; pętle w tle – zatrzymywalne
(WCAG 2.2.2 dla ruchu > 5 s); `aria-label` z nazwą marki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lottie` · danaco-id-1163 · plik `references/motion-and-quality.md`
