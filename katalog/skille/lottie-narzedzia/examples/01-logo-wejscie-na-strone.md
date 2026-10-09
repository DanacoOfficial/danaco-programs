# Przykład 1: animowane wejście logo w nagłówku strony (Lottie)

**Zadanie.** Logo „Brzoza” (SVG w krzywych z pakietu `inkscape`) ma się pojawić w nagłówku:
najpierw liść, potem nazwa, ~1,5 s, lekko; z poszanowaniem `prefers-reduced-motion`.

**Polecenia.**
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/lottie-narzedzia/scripts
python-lottie $S/animuj-logo.py examples/logo-krzywe.svg logo-wejscie.json --styl wejscie
bash $S/podglad-lottie.sh logo-wejscie.json podglad 6 --web
python3 $S/kontrola-lottie.py logo-wejscie.json --zaokraglij 2 -o logo-wejscie.min.json
```
**Wynik (02.10.2026):**
```
logo-wejscie.json: 32666 B, 406x104, 96 kl. @ 60 fps (1.60 s), grupy: ['sygnet', 'logotyp']
pierwsza vs ostatnia klatka: RMSE 24.27% (intro – zgodnie z oczekiwaniem)
GIF: 126617 B | dotLottie: 22808 B | JSON gzip: 5275 B
python-lottie vs odtwarzacz webowy (klatka 48): RMSE 0.42%
zaokrąglenie do 2 miejsc: 32666 → 17940 B (45% mniej), gzip 3548 B; render przed/po max RMSE 0.140% OK
```
Plik wynikowy: `logo-wejscie.min.json`; klatki: `style-paski.jpg` (pierwszy rząd).
Strona testowa (kod z `references/ruch-i-jakosc.md`) – zrzut po 2,5 s: logo w stanie końcowym.

**Ocena.** Ruch: liść 0–0,55 s, nazwa od 0,15 s (stagger), stan końcowy od 0,7 s do 1,6 s – 56%
czasu na odczytanie (> 35%). Waga po kompresji serwera 3,5 kB – mniej niż jedna ikona PNG.
Zgodność: brak wyrażeń/efektów/tekstu; render referencyjny i przeglądarkowy zgodne (0,42%).
