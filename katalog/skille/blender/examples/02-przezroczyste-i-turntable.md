# Przykład 2: produkt na przezroczystym tle i obrót 360°

**Przezroczyste (sklep, kompozycja na własnym tle).**
```bash
bash $S/b8.sh -P $S/studio-produkt.py -- --model $M --wysokosc 0.26 --przezroczyste --rozdzielczosc 600x600 --probki 32 -o alfa.png
magick alfa.png -background '#3a4a5a' -alpha remove na-tle.png        # albo white → e-commerce
```
Wynik: 4,6 s, PNG `srgba`, nieprzezroczysty = False; cień zostaje w alfie (shadow catcher) –
na granatowym tle produkt stoi, nie „wisi” (`przezroczyste-na-tle.jpg`).

**Turntable.**
```bash
ROZ=480x480 PROBKI=16 bash $S/turntable.sh $M tt 24 -- --wysokosc 0.26
```
Wynik: `klatki: 24 w 45 s (1.87 s/kl.) | mp4 35105 B | webm 54741 B`,
`sąsiednie klatki RMSE 6.06%, szew pętli 5.87% OK – pętla bez skoku`. Klatki 1, 7, 13, 19:
`turntable-klatki.jpg`. Finał 72 kl. 960×960/48 próbek – policz `budzet-renderu.sh … 72` przed startem.
