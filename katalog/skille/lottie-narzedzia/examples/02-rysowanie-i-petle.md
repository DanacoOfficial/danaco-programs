# Przykład 2: „logo reveal” rysowaniem oraz pętle (kołysanie, puls)

**Polecenia.**
```bash
python-lottie $S/animuj-logo.py examples/logo-krzywe.svg rysowanie.json --styl rysowanie
python-lottie $S/animuj-logo.py examples/logo-krzywe.svg kolysanie.json --styl kolysanie
python-lottie $S/animuj-logo.py examples/logo-krzywe.svg puls.json --styl puls
for f in rysowanie kolysanie puls; do bash $S/podglad-lottie.sh $f.json podglad 6 --web; done
```
**Wynik (02.10.2026):**

| Styl | Czas | JSON | pierwsza vs ostatnia | py vs web (środek) | GIF |
|---|---|---|---|---|---|
| rysowanie | 2,40 s / 144 kl. | 35 096 B | 24,3% (reveal) | 5,39% (faza szybkiej zmiany krycia) | 374 628 B |
| kołysanie | 2,00 s / 120 kl. | 32 171 B | 0,04% – pętla bez szwu | 0,42% | 555 815 B |
| puls | 2,00 s / 120 kl. | 32 108 B | 0,00% – pętla bez szwu | 0,39% | 569 340 B |

Klatki: `style-paski.jpg` (rząd 2 – rysowanie, rząd 3 – kołysanie).

**Ocena i historia poprawek (wartość dla kolejnych zadań).** Pierwsza wersja „rysowania” była
błędna, a pomiar to wykrył: w klatce 0 widać było kontur liścia i cały deskryptor. Przyczyna – Trim
w grupie nadrzędnej przycina tylko ostatnią podgrupę; po przeniesieniu Trim+Stroke do każdej grupy
ze ścieżkami klatka 0 jest pusta, kontur rysuje się 0–1,3 s, wypełnienie wchodzi 1,0–1,5 s, kontur
gaśnie. Druga poprawka: grubość konturu 0,02 × krótszy bok (było 0,012 × dłuższy – 3,7 px
pogrubiało małe litery). Różnica 5,4% między rendererami w klatce 72 to przesunięcie fazy rampy
krycia, w klatkach statycznych zgodność < 0,5%.
