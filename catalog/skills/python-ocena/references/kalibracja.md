---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/kalibracja.md
temat: "Jak zmierzono progi paczki: zbiory, metoda, ograniczenia, dane w assets/kalibracja, powtórzenie pomiaru na własnym materiale"
---
# Kalibracja progów

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy chcesz ocenić, ile warte są progi z `references/progi.md`, gdy materiał klienta różni się od zbiorów paczki (inny rodzaj obrazu, inna estetyka stron) albo gdy powtarzasz pomiar.

## Zasada

Próg jest użyteczny, gdy wiesz, co przepuszcza i co odrzuca. Każdy próg paczki wynika z pomiaru na dwóch zbiorach: materiale **wzorcowo dobrym** i materiale **znanym jako słaby**, oraz z dwóch liczb:
udziału dobrych, które przechodzą (ustawiany na 90–95%), i udziału słabych, które odpadają. Miara, która nie oddziela obu zbiorów (AUC poniżej 0,7), nie dostaje twardego progu.
AUC to prawdopodobieństwo, że losowy dobry materiał ma lepszy wynik niż losowy słaby (0,5: rzut monetą, 1,0: idealne rozdzielenie).

## Zbiory

| Zbiór | Zawartość | Dobre | Słabe | Dane |
|---|---|---|---|---|
| zdjęcia | 60 zdjęć poziomych z `unsplash-lite` (`podglad`, dłuższy bok 640 px), losowanych z ziarnem 7 | oryginały (60) | 6 pogorszeń każdego: rozmycie 2 i 5 px, szum 25, JPEG jakość 8, powiększenie ze zmniejszenia 5×, płaski kontrast 0,3 (360) | `assets/kalibracja/foto-metryki.tsv` |
| zgodność z opisem | te same 60 zdjęć z opisem `opis_ai` z indeksu | para zdjęcie i własny opis (60) | para zdjęcie i opis innego zdjęcia (60) | `assets/kalibracja/zgodnosc.tsv` |
| ekrany | 7 stron: 5 wzorców paczki `tailwindcss` i 2 podstrony Nexus Home, w szerokościach 1280 i 390 px (pierwszy ekran) | 14 zrzutów | 4 strony zbudowane celowo jako kontrprzykłady w obu szerokościach (8) | `assets/kalibracja/ekrany-1280.tsv`, `ekrany-390.tsv` |
| palety | znane palety: Okabe-Ito, viridis, Set1, tab10, Dark2, semafor, statusy Nexusa | palety projektowane pod daltonizm | palety bez tej cechy | w `references/kolor-i-daltonizm.md` |
| znaki | 6 znaków z marek Nexus i e-kancelaria | 6 | 6 znaków zbudowanych celowo | `assets/kalibracja/znaki.tsv` |
| regresja | 8 zmian CSS jednej strony | — | — | `assets/kalibracja/regresja.tsv` |
| uwaga widza | 9 zrzutów po JPEG 85 i przesunięciu | — | — | `assets/kalibracja/szum-uwagi.tsv` |

## Ograniczenia, o których trzeba pamiętać

1. **Słabe zdjęcia są pogorszeniami sztucznymi.** Wykrywanie rozmycia czy szumu tak zmierzone jest łatwiejsze niż wykrywanie wad prawdziwych obrazów (zniekształcona anatomia, nielogiczna scena),
   których żadna z tych miar nie widzi.
2. **Kontrprzykłady stron są zbudowane przeze mnie**, a nie zebrane w sieci: reprezentują wady typowe (szablon AI, równe przyciski, blady tekst), nie wszystkie możliwe.
3. **Zbiory są małe** (kilkanaście stron, kilkanaście znaków): progi stron i znaków to wskazówki z udokumentowanym zakresem, nie normy. Zbiór zdjęć (60 × 7) jest wystarczający dla progów zdjęć.
4. **Obrazy z generatora to inna populacja niż zdjęcia** (gładkie gradienty, grain filmowy): progi zdjęć są dla nich błędne (`references/ocena-obrazow.md`).
5. **Rozmiar wpływa na miary**: te same sceny mają NIQE 8,6 w 256 px, 3,9 w 640 px i 5,7 po powiększeniu do 1280 px; progi dotyczą dłuższego boku do 640 px, a `ocena-obrazu.py` zmniejsza większe obrazy.

## Powtórzenie na własnym materiale

```bash
python-ocena $SKILL_DIR/scripts/korpus-pogorszen.py dobre/ pogorszone/                       # z dobrych obrazów robi słabe
python-ocena $SKILL_DIR/scripts/metryki.py pogorszone/*__ostre.png --metryki niqe,musiq,clipiqa > dobre.tsv 2>/dev/null
python-ocena $SKILL_DIR/scripts/metryki.py pogorszone/*__rozmycie2.png pogorszone/*__szum25.png --metryki niqe,musiq,clipiqa > slabe.tsv 2>/dev/null
python-ocena $SKILL_DIR/scripts/kalibruj-progi.py dobre.tsv slabe.tsv --przepusc 0.95
```

Wynik to tabela: miara, kierunek, AUC, próg przepuszczający 95% dobrych, udział odrzuconych słabych. Własne progi zapisz w kontrakcie akceptacji zadania (`references/evaluation-workflow.md`).
Dla stron: `ocena-ekranu.py` na zrzutach dobrych i słabych, to samo `kalibruj-progi.py`. Dla obrazów z generatora: zbiór dobrych wybierz oczami spośród własnych wyników, słabych spośród odrzuconych,
po co najmniej 10 w każdym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/kalibracja.md`
