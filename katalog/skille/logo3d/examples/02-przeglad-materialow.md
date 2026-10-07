# Przykład 2: wybór materiału z klientem (plansza 8 materiałów w 17 s)

**Polecenie.**
```bash
bash scripts/przeglad-materialow.sh examples/sygnet-3d.svg $TMPDIR/mat \
  "zloto chrom srebro miedz szczotkowany plastik mat szklo" -- --kamera front
```
**Wynik:** 8 renderów 480×270/16 próbek po 1,0–2,2 s, razem 17 s; plansza `materialy-plansza.jpg`
(stan PRZED poprawką dielektryków – plastik różowy, mat biały).

**Co z niej wynikło (wartość tego kroku):**
1. W ujęciu frontalnym metale (chrom, srebro, stal) mają lico prawie jednolicie jasne – do metali
   kamera 3/4.
2. Plastik (czerwony 0,80/0,05/0,05) wyszedł różowy (255,216,212), czarny mat jasnoszary (216) –
   błąd sceny, nie materiału. Naprawione w `logo3d.py` mnożnikiem `LOGO3D_DIELEKTRYK` (dobrany
   pomiarem: 0,12 → mat 134, 0,05 → mat 90, plastik #2E7D4F → lico (49,115,73)).
   Przed/po: `dielektryki-przed-poprawka.jpg`, `dielektryki-po-poprawce.jpg`.
3. Szkło z mnożnikiem robiło się niewidoczne – wyłączone z poprawki (potrzebuje jasnych odbić).

Tryb HDRI (scena przezroczysta, 3 obroty): `TRYB=hdri … "0 120 240" -- --scena przezroczysta --material chrom` – 7 s.
