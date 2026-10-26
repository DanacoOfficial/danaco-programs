---
skill: fog-pl
danaco-id: danaco-id-0402
program: fog-pl
plik: references/prosty-jezyk-i-progi.md
temat: "Wskaźnik FOG-PL: wzór, progi poziomów, progi według odbiorcy, zasady prostego języka, przykład urzędowego zdania i jego przeróbki"
---

# FOG-PL, progi i zasady prostego języka

## Kiedy czytać ten plik

Czytaj go, gdy trzeba zinterpretować wynik `fog-pl`, ustalić docelowy próg dla odbiorcy (klient, B2B, regulamin), uprościć
tekst tak, żeby wskaźnik realnie spadł, albo wytłumaczyć klientowi, czego wskaźnik nie mierzy. Zawartość opisuje program
`fog-pl` (skrypt wewnętrzny nlp-pl) sprawdzony 2 października 2026.

## Spis treści

1. Wzór i definicje
2. Poziomy
3. Progi według odbiorcy
4. Przykład: zdanie urzędowe i jego przeróbka
5. Jak upraszczać
6. Ograniczenia wskaźnika

## 1. Wzór i definicje

FOG-PL to polski wskaźnik mglistości tekstu. Wzór:

```
FOG-PL = 0,4 × (słowa na zdanie + 100 × odsetek słów 4+ sylabowych)
```

- „słowa na zdanie” to liczba słów podzielona przez liczbę zdań;
- „odsetek słów 4+ sylabowych” to ułamek (0–1) słów trudnych, czyli czterosylabowych i dłuższych;
- sylaby program liczy automatycznie, więc liczby, skróty i nazwy własne mogą zawyżyć lub zaniżyć wynik.

Wynik jest orientacyjnym odpowiednikiem lat nauki potrzebnych do zrozumienia tekstu.

## 2. Poziomy

| FOG-PL | Poziom |
|---|---|
| poniżej 10 | prosty |
| od 10 do 12 | średni |
| od 13 do 16 | trudny |
| 17 i więcej | bardzo trudny |

## 3. Progi według odbiorcy

| Odbiorca | Próg | Uwaga |
|---|---|---|
| strona dla klientów indywidualnych, reklama, e-mail | do 9 | tekst ma być zrozumiały bez wysiłku |
| oferta B2B, artykuł branżowy | do 12 | odbiorca zna terminologię |
| regulamin, umowa | dąż do 14 | prawnik i tak napisze trudniej, ale każdy punkt mniej to realnie łatwiejszy tekst |

Skrypt `scripts/ocena-fog.py ocena --odbiorca klient|b2b|regulamin` porównuje wynik z progiem i podaje `wynik=OK` albo
`wynik=ZA-TRUDNY`.

## 4. Przykład: zdanie urzędowe i jego przeróbka

| Wersja | FOG-PL | Słów/zdanie | Trudnych |
|---|---|---|---|
| „W związku z koniecznością zapewnienia prawidłowej realizacji zobowiązań… przedsiębiorstwo zastrzega sobie możliwość jednostronnego dostosowania harmonogramu…” | 34,1 | 38 | 47,4% |
| „Chcemy dobrze wykonać umowę. Dlatego możemy zmienić harmonogram usług. Zrobimy to tylko wtedy, gdy wydarzy się coś, na co nie mamy wpływu…” | 5,7 | 7,8 | 6,5% |

Pierwsza wersja: jedno zdanie o 38 słowach, z czego 18 jest trudnych. Wynik z wzoru:
0,4 × (38 + 47,4) ≈ 34,1, czyli „bardzo trudny”. Druga wersja ma krótkie zdania i niewiele długich słów.

## 5. Jak upraszczać

Zasady prostego języka, stosowane w administracji i bankowości:

1. Jedno zdanie, jedna myśl; średnio 10–15 słów.
2. Strona czynna i podmiot, który działa („możemy zmienić”, a nie „zastrzega się możliwość dostosowania”).
3. Czasowniki zamiast rzeczowników odczasownikowych („zapewnić”, a nie „zapewnienie realizacji”).
4. Zwracaj się do odbiorcy („Ty” albo „Państwo”), konsekwentnie w całym tekście.
5. Konkret zamiast ogólnika („awaria serwera”, a nie „okoliczności o charakterze technicznym”).
6. Słowa z listy `przyklady_trudnych` zamieniaj na krótsze tylko wtedy, gdy krótsze znaczy to samo.

Kolejność pracy: zrozumiałość najpierw (upraszczaj, zanim poprawiasz szczegóły), potem pisownia i gramatyka, na końcu
typografia.

## 6. Ograniczenia wskaźnika

- FOG-PL mierzy długość zdań i słów, nie sens. Krótkie zdania z żargonem albo bez związku logicznego dostaną dobry wynik:
  przeczytaj tekst jako odbiorca.
- Na krótkich próbkach (kilka zdań) wynik skacze skrajnie: dla dwóch zdań, w których było osiem słów i 75% trudnych, program
  zwrócił 31,6 („bardzo trudny”). Oceniaj teksty od około 100 słów.
- Liczby, skróty i nazwy własne zniekształcają liczenie sylab; usuń je przed pomiarem albo oceń wynik z rezerwą.
- Pełniejszą ocenę czytelności z poradami daje `czytelnosc`, a analizę tekstu marketingowego (FOG, wypełniacze, CTA, SEO)
  `copy-analiza`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fog-pl` · danaco-id-0402 · plik `references/prosty-jezyk-i-progi.md`
