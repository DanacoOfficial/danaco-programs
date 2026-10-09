---
skill: copy-ton
danaco-id: danaco-id-0386
program: copy-ton
plik: references/warstwy-wyniku.md
temat: "Cztery warstwy wyniku copy-ton: sentyment, emocje, profil tonu, słowa nacechowane i wartości; modele, interpretacja, granice"
---

# Warstwy wyniku copy-ton

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy czytasz wynik `copy-ton` i chcesz wiedzieć, co oznacza każda sekcja, jak ją interpretować,
na jakim modelu się opiera i kiedy jej nie ufać.

## Spis treści

1. Cztery warstwy
2. Sentyment
3. Emocje
4. Profil tonu
5. Słowa nacechowane
6. Wartości
7. Modele i licencje
8. Granice interpretacji
9. Typowe błędy

## 1. Cztery warstwy

| Warstwa | Pytanie | Źródło |
|---|---|---|
| sentyment | czy tekst jest pozytywny, czy negatywny | HerBERT (PL), Twitter-RoBERTa (EN) |
| emocje | jakie emocje niesie | bardsai (PL), GoEmotions (EN) |
| profil tonu | jak brzmi (dziesięć tonów) | osadzenia MMLW i wzorcowe zdania |
| słowa nacechowane | które słowa niosą emocję i wartość | słownik plWordNet-emo (tylko PL) |

Warstwy wzajemnie się uzupełniają. Sentyment i emocje mówią, co czuje odbiorca; profil tonu, jak brzmi marka;
słowa nacechowane, które słowa to powodują.

## 2. Sentyment

Bilans pozytywny minus negatywny w skali od −1 do +1. Dla PL liczy go model HerBERT, dla EN Twitter-RoBERTa.
Przykłady z pomiaru: nagłówek promocyjny +0,70, elegancki +0,91, urzędowy +0,09. Bliskie zera oznacza ton
neutralny, typowy dla komunikatów formalnych. Sentyment nie mówi, czy tekst sprzedaje; opisuje wydźwięk.

## 3. Emocje

PL: radość, optymizm, złość, smutek (model bardsai). EN: 28 emocji GoEmotions. Modele były trenowane na krótkich
wpisach z mediów społecznościowych, więc w neutralnym tekście formalnym potrafią zgłosić np. „złość”. Patrz na
emocje jako tło, a na sentyment i profil tonu jako podstawę oceny. W raporcie wymieniaj emocje z największym
wynikiem, nie wszystkie.

## 4. Profil tonu

Z-wynik podobieństwa tekstu do wzorcowych zdań dziesięciu tonów: wartość powyżej +1 oznacza ton wyraźny, około 0
przeciętny, poniżej 0 przeciwny. Pełny opis tonów i opcji `--cel`: `references/profil-tonu-marki.md`.

## 5. Słowa nacechowane

Dla polskiego tekstu `copy-ton` wypisuje słowa niosące emocję według słownika plWordNet-emo (Słowosieci), z
polaryzacją i emocjami Plutchika: radość, zaufanie, cieszenie się na, zaskoczenie, smutek, złość, strach,
wstręt. Słownik działa na lematach i bywa zaskakujący (np. „klient” ma wartość ujemną −0,25), więc traktuj wynik
jako wskazówkę. Przykład: dla tekstu „przed” redakcją: radość (6), zaufanie (5).

## 6. Wartości

Ten sam słownik przypisuje słowom wartości: użyteczność, dobro, prawda, wiedza, piękno, szczęście i ich
przeciwieństwa. Zastosowanie w copywritingu: sprawdź, jakie wartości przywołuje tekst. Opis kosmetyku powinien
przywoływać piękno i szczęście, opis usługi B2B użyteczność i wiedzę, kampania społeczna dobro. Dla tekstu
„przed”: użyteczność (6), dobro (3), wiedza (3). Brak słów nacechowanych oznacza tekst emocjonalnie płaski:
dobry dla specyfikacji, słaby dla strony docelowej.

## 7. Modele i licencje

| Model | Zastosowanie | Licencja |
|---|---|---|
| `herbert-sentyment-pl` (Voicelab) | sentyment PL | CC BY 4.0 |
| `emocje-pl-bardsai` (bardsai) | emocje PL | CC BY 4.0 |
| `roberta-sentyment-en` (Cardiff NLP) | sentyment EN | CC BY 4.0 |
| `roberta-go-emotions-en` (SamLowe) | emocje EN | MIT |
| `mmlw-retrieval-roberta-large` (sdadas) | profil tonu | Apache-2.0 |

Modele leżą w `/danaco-nexus/danaco-programs/modele/tekst/copy-ton/`. Słownik: `warsztat-copy/dane/leksykon.sqlite`
(Słowosieć 4.2, plWordNet-emo; użycie komercyjne dozwolone).

## 8. Granice interpretacji

- Wynik opisuje wydźwięk tekstu według modeli, nie skuteczność sprzedażową.
- Krótkie teksty (jedno zdanie) dają niestabilne wyniki; porównuj warianty tej samej długości.
- Ton zależy od tematu: księgowość ma zawsze składnik urzędowy. Oceniaj przesunięcie względem wersji wyjściowej,
  nie liczbę bezwzględną.
- Dla języka angielskiego nie ma warstwy słów nacechowanych.

## 9. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „złość” w neutralnym tekście | model trenowany na tweetach | patrz na sentyment i profil tonu |
| sentyment bliski 0 mimo emocjonalnego tekstu | tekst formalny | to właściwa ocena wydźwięku |
| brak słów nacechowanych | tekst angielski albo bardzo techniczny | to oczekiwane |
| wyniki różne dla krótkich zdań | niska stabilność | dłuższe próbki, porównania względne |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-ton` · danaco-id-0386 · plik `references/warstwy-wyniku.md`
