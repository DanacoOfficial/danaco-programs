---
skill: fastwan
danaco-id: danaco-id-1129
program: fastwan
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do wybranego ujęcia: koncepcja, opis, warianty w małej rozdzielczości, ocena, wybór, większa rozdzielczość"
---

# Przepływ pracy: od zlecenia do ujęcia

## Kiedy czytać ten plik

Czytaj na początku każdego zlecenia na ruchome ujęcie. Przepływ jest pętlą: wygeneruj kilka tanich wariantów,
zmierz, obejrzyj, wybierz jeden i dopiero jego powiększ. Model nie daje ujęcia „za pierwszym razem” — daje rozrzut,
z którego wybiera się najlepsze ziarno. Agent bez pętli oddaje pierwszy wynik; z pętlą oddaje najlepszy z trzech do pięciu.

## Budżet czasu (zmierzony na tym serwerze, 8 wątków w ciężkiej próbie)

| Etap | Wejście | Czas |
|---|---|---|
| wariant próbny | 352×640, 5 klatek | ok. 90–120 s |
| trzy warianty | 3 × 5 klatek | ok. 5–6 min |
| ujęcie docelowe | 352×640, 17 klatek | ok. 3–4 min, 23,5 GB RAM |
| ujęcie większe | 480×832 lub 544×960, 17 klatek | kilkanaście minut — tylko dla wybranego ziarna i za zgodą na czas |

Ciężka próba idzie przez kolejkę miejsc serwera; zgłaszaj czas oczekiwania, nie zakładaj go. Jeden proces dyfuzyjny naraz.

## Kroki

1. **Koncepcja (2 minuty myślenia, zero generowania).** Wypełnij `assets/karta-ujecia.yaml`: co się zmienia w ciągu
   sekundy, dlaczego ten ruch niesie sens projektu, trzy kierunki w jednym zdaniu. Wybierz kierunek, który coś mówi,
   nie ten, który najłatwiej opisać.
2. **Opis po angielsku** według układu podmiot i kadr → ruch → światło (`opis-ujecia.md`). Jeden ruch na ujęcie.
3. **Zdjęcie startowe, jeśli ujęcie ma konkretną osobę, produkt lub obraz.** Przytnij do proporcji wyniku.
   Zdjęcie z `sd-cpp` lub `comfyui` jest dobrym zdjęciem startowym: najpierw dopracuj kadr jako obraz nieruchomy
   (tam ocena estetyki i wybór są tanie), potem ożyw. To główny sposób na jakość: ujęcie dziedziczy kompozycję i
   kolor z obrazu, który wybrałeś wzrokiem.
4. **Warianty:** `scripts/warianty.sh` — trzy ziarna, 352×640 lub 384×384, 5 klatek. Nie schodź poniżej 320 px:
   przy 192×320 postać jest zniekształcona i ocena traci sens.
5. **Ocena:** tabela `miary.tsv` odsiewa USZKODZONY, STATYCZNY i ROZPAD (progi w `kryteria-jakosci.md`); reszta
   wymaga wzroku. Obejrzyj `porownanie.png` narzędziem Read: wiersz to wariant, kolumna to czas.
6. **Wybór:** jedno ziarno. Zapisz w karcie ujęcia, dlaczego (jedno zdanie). Gdy żaden wariant nie przechodzi,
   zmień opis (nie ziarno): wzmocnij czasownik ruchu, uprość scenę, dodaj zdjęcie startowe.
7. **Ujęcie docelowe:** `ujecie.sh` z wybranym ziarnem, 17 klatek, te same wymiary. Ziarno i wymiary muszą się
   zgadzać z wariantem, inaczej wynik jest innym ujęciem.
8. **Obróbka:** napis, podkład, płynność 32 kl./s, kodowanie do MP4 — `ffmpeg` (`integracje.md`).
9. **Kontrola końcowa:** `siatka-klatek.sh` na pliku dostarczanym, lista z `diagnoza.md`.

## Decyzje na rozwidleniach

| Pytanie | Odpowiedź |
|---|---|
| sam opis czy zdjęcie? | osoba, produkt, marka, kolorystyka narzucona — zdjęcie; nastrój i tło — sam opis |
| ile wariantów? | trzy na start; piąty i szósty tylko gdy wszystkie trzy są tej samej wady (wtedy zmień opis) |
| ile klatek w wariancie? | 5; ruch widać już na 5, a 17 kosztuje trzy razy więcej |
| ujęcie ma trwać dłużej niż 1 s | sklej kilka ujęć, każde z ostatniej klatki poprzedniego (`opis-ujecia.md`) |
| potrzebny dźwięk lub mówiąca postać | nie ten program: `python-awatar-*`, lektor z działu `dzwiek` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fastwan` · danaco-id-1129 · plik `references/przeplyw-pracy.md`
