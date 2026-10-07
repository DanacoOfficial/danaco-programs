# Lottie – objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| MP4 nie odtwarza się w przeglądarce | `lottie-convert … .mp4` koduje mpeg4 part 2 | `scripts/lottie-do-wideo.py` (H.264) |
| wideo ma 1 klatkę za dużo / skok na końcu pętli | renderowanie klatki `op` (wyłącznej) | klatki `range(ip, op)` |
| MP4 z lavfi `color` ma za mało klatek (40 z 96) | źródło koloru domyślnie 25 fps | `color=…:r=FPS` (poprawione w skrypcie) |
| element przesunięty po dodaniu skali/obrotu | anchor ustawiony w układzie rodzica | `references/api-python-lottie.md`, pułapka 1 |
| „rysowanie”: część logo widoczna od początku | Trim w grupie nadrzędnej | Trim w każdej grupie ze ścieżkami |
| kropki w klatce 0 rysowania | okrągłe zakończenia przy długości 0 | `LineCap.Butt` |
| gradient nie znika/nie pojawia się | szukano tylko `Fill` | `GradientFill` też |
| `--svg-animated`: `NameError: glaxnimate` | brak modułu | `glaxnimate` (aplikacja) |
| render warstwy tekstowej: `AttributeError … TextDocument … color` | ograniczenie renderera python-lottie | `anim-klatki`; logo – tekst na krzywe przed importem |
| animacja w aplikacji mobilnej wygląda inaczej niż na stronie | wyrażenia/efekty/merge paths | `scripts/kontrola-lottie.py` – usuń funkcje z ostrzeżeń |
| TGS odrzucony przez Telegram | ≠ 512×512, > 3 s, > 64 KB, rastry/wyrażenia | `scripts/naklejka-tgs.py` |
| po `--width/--height 512` animacja w rogu | skalowanie bez wyśrodkowania | `naklejka-tgs.py` (null-rodzic) |
| plik 1,9 MB | rastry / tysiące kształtów / precyzja | `kontrola-lottie.py --zaokraglij 2`, uproszczenie w edytorze, gzip na serwerze |
| pętla „przeskakuje” | pierwsza ≠ ostatnia klatka | `podglad-lottie.sh` (RMSE pierwsza/ostatnia < 1%) |
| GIF ciężki | GIF ≫ JSON (126 kB vs 5 kB gzip) | na stronę JSON/dotLottie; GIF tylko poczta |
