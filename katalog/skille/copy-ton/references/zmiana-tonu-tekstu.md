---
skill: copy-ton
danaco-id: danaco-id-0386
program: copy-ton
plik: references/zmiana-tonu-tekstu.md
temat: "Jak zmienić ton tekstu: czemu redakcja stylu nie zmienia tonu, techniki przesunięcia, wpływ tematu, praca ze zdaniami"
---

# Zmiana tonu tekstu

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `copy-ton` pokazuje, że tekst nie brzmi tak, jak marka chce, i musisz zdecydować, co
zmienić, aby ton się przesunął.

## Spis treści

1. Redakcja stylu a ton
2. Techniki przesunięcia tonu
3. Temat ciągnie ton
4. Praca ze zdaniami
5. Przykład: biuro rachunkowe
6. Kolejność pracy
7. Kontrola po zmianie
8. Typowe błędy

## 1. Redakcja stylu a ton

Redakcja stylu (konkret zamiast frazesów, czasowniki zamiast rzeczowników, krótsze zdania) poprawia jakość tekstu, ale
nie zmienia jego tonu sama. Zmierzone na opisie biura rachunkowego: po redakcji stylu miejsce tonu „przyjazny-swobodny”
pozostało trzecie z dziesięciu (NIE TRAFIA), choć ocena stylu wzrosła z 45 do 100. Ton zmieniają inne zabiegi.

## 2. Techniki przesunięcia tonu

| Technika | Przykład | Kierunek |
|---|---|---|
| pytanie retoryczne | „Papiery?” | przyjazny |
| zwrot potoczny | „mówi po ludzku”, „wpadnij” | przyjazny, swobodny |
| zwrot do „Ty” | „Ty masz czas na klientów” | przyjazny |
| krótkie zdania | „Zostaw je nam.” | swobodny |
| rzeczowe liczby i dowody | „140 firm”, „odpowiadamy w 4 godziny” | ekspercki |
| słownictwo urzędowe | „uprzejmie informujemy” | urzędowy-formalny |
| przymiotniki piękna i wyjątkowości | „ponadczasowa elegancja” | luksusowy |
| wykrzykniki, terminy, liczby promocji | „Tylko dziś -50%!” | pilny-promocyjny |

Zastosuj zabiegi odpowiednie dla tonu docelowego i usuń te z przeciwnych kolumn.

## 3. Temat ciągnie ton

Niektóre tematy mają wbudowany ton: księgowość (VAT, ZUS) zawsze ma składnik urzędowy, medycyna empatyczny, dane
techniczne techniczny. Dlatego oceniaj przesunięcie względem wersji wyjściowej, nie liczbę bezwzględną. Cel
„przyjazny” dla księgowości może zająć drugie miejsce (TRAFIA), mimo że ton urzędowy pozostaje wysoki.

## 4. Praca ze zdaniami

```
copy-ton tekst.txt --cel przyjazny-swobodny --zdania
```

Opcja `--zdania` pokazuje, które zdania ciągną ton w złą stronę. Przepisuj od najbardziej odbiegających, po każdej
zmianie uruchom polecenie ponownie. Nie przepisuj wszystkiego naraz: nie wiadomo wtedy, co zadziałało.

## 5. Przykład: biuro rachunkowe

Wersja przed redakcją (urzędowa): „Nasza firma jest dynamicznie rozwijającym się liderem rynku usług
księgowych... uprzejmie informujemy...”. Wersja przyjazna:

> Papiery? Zostaw je nam. Prowadzimy księgowość 140 firmom z Krakowa, a Ty masz czas na klientów. Masz jednego
> opiekuna, który odbiera telefon i mówi po ludzku. Odpisujemy w ciągu 4 godzin. Wpadnij na bezpłatną rozmowę –
> sprawdzimy razem, ile możesz zaoszczędzić.

Ta wersja ma FOG-PL 6,7 i ocenę stylu 100/100, a ton przyjazny w trafieniu (miejsce 2 z 10).

## 6. Kolejność pracy

1. Zmierz wersję wyjściową: `copy-ton tekst.txt --cel TON`.
2. Zapisz miejsce tonu docelowego i z-wynik.
3. Zastosuj techniki z sekcji 2, po jednej grupie naraz.
4. Powtórz pomiar i porównaj z poprzednim.
5. Zachowaj stylistyczne zyski: sprawdź też `copy-styl` i `czytelnosc` po zmianie tonu.
6. Na końcu zrób typografię (`typografia-pl`).

## 7. Kontrola po zmianie

- Ton docelowy jest w pierwszych dwóch i ma z-wynik powyżej 0,5.
- Sentyment jest adekwatny do kategorii (promocja dodatni, komunikat formalny bliski zera).
- Zmiana tonu nie wprowadziła claimów bez dowodu ani błędów językowych.
- Wersja jest zapisana razem z wynikiem pomiaru w raporcie.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ton się nie zmienia po redakcji stylu | styl i ton to różne warstwy | techniki z sekcji 2 |
| za dużo potocznych zwrotów, ton „zabawny” | przesada | jeden–dwa zwroty na akapit |
| cel nie jest osiągalny | temat ciągnie ton | oceń przesunięcie, nie wartość bezwzględną |
| przepisanie psuje styl | zmiana tonu bez kontroli stylu | `copy-styl` po zmianie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-ton` · danaco-id-0386 · plik `references/zmiana-tonu-tekstu.md`
