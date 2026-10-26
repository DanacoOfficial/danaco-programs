---
skill: copy-limity
danaco-id: danaco-id-0381
program: copy-limity
plik: references/pisanie-pod-kanal.md
temat: "Pisanie pod kanał: role nagłówków, część widoczna, SMS, e-mail, marketplace, jeden brief na wiele kanałów"
---

# Pisanie pod kanał

Kiedy czytać ten plik: gdy `copy-limity` pokazał przekroczenie albo tekst ucięty przed „więcej”
i trzeba go przepisać, oraz gdy z jednego briefu powstają teksty na kilka kanałów naraz.

## Google Ads (RSA)

- Nagłówki są łączone w dowolne trójki z 15 — każdy musi działać samodzielnie i nie powtarzać innych.
- Role 15 nagłówków: 3–4 z frazą kluczową, 3 korzyści, 2 dowody (liczba, ocena), 2 oferta
  (cena, dostawa), 2 wezwania, 1–2 marka. Przypinaj tylko, gdy wymaga tego prawo albo marka.
- Opis 80–90 znaków: korzyść + dowód + wezwanie.
- Przekroczenie o 1–2 znaki rozwiązuj podziałem na dwa nagłówki („Dostawa jutro” i „2 lata
  gwarancji”), nie zamianą słowa na inne znaczeniowo („ochrona” to nie „gwarancja” — inna obietnica).

## Meta, Instagram, LinkedIn, X

- Meta i Instagram: pierwsze 125 znaków to hak (ból, korzyść, pytanie); wezwanie przed „więcej”.
  Nagłówek pod grafiką do 40 znaków, na telefonie widać ok. 27.
- Instagram: najwyżej 5 hasztagów (od 19.12.2025, opis i komentarze łącznie).
- LinkedIn: pierwsze 140–210 znaków decydują o rozwinięciu — teza z liczbą albo pytanie do branży;
  akapity 1–2 zdania.
- X, Threads, Bluesky: jedna myśl, link na końcu; na X emoji kosztują 2 znaki.

## E-mail, SMS, push

- Temat 25–50 znaków, kluczowe słowa w pierwszych ok. 35; preheader 40–100 znaków dopowiada
  temat, nie powtarza go.
- SMS: jeden segment (160 GSM-7 albo 70 z polskimi znakami), rozpoznawalny nadawca, jedna oferta,
  termin, krótki link, sposób rezygnacji (STOP). Decyzja o ogonkach to decyzja o koszcie: przy
  dużej wysyłce UCS-2 podwaja liczbę segmentów.
- Push: tytuł do 40, treść do 100 znaków, konkretna korzyść i czas („Twoja kawa czeka w koszyku —
  -10% do 20:00”).

## Marketplace i wizytówka

- Allegro (75), OLX (70), Amazon (widoczne ok. 80): tytuł to słowa, których szukają kupujący —
  typ, marka, model, kluczowe cechy. Kolor i rozmiar przenieś do parametrów oferty.
- Profil Firmy w Google: opis do 750 znaków, widać ok. 250 — czym się zajmujesz, dla kogo, gdzie,
  wyróżnik; bez linków i cen promocyjnych w opisie.

## YouTube, TikTok, sklepy z aplikacjami

- YouTube: tytuł do 100, widoczne ok. 70 — pytanie albo obietnica i słowo, którego ludzie szukają.
- App Store: nazwa 30, podtytuł 30 (korzyść), słowa kluczowe 100 po przecinku bez spacji;
  Google Play: tytuł 30, krótki opis 80.

## Jeden brief, wiele kanałów

Ten sam produkt dostaje w każdym kanale inny kąt, zgodny z tym, po co ludzie tam są
(sprawdzone `copy-limity` 01.10.2026, brief: ekspres Aroma 3000):

| Kanał | Kąt | Tekst | Wynik |
|---|---|---|---|
| `meta-ads-tekst` | emocja i obraz | „Kawa jak z kawiarni, a Ty w kapciach. Aroma 3000 mieli ziarna i spienia mleko jednym przyciskiem – espresso gotowe w 30 s.” | 122 — cały hak przed „więcej” |
| `linkedin-post` | rachunek dla firmy | „Policzyliśmy: zespół 10 osób wydaje na kawę na mieście ok. 1200 zł miesięcznie. Ekspres w biurze zwraca się w 3 miesiące. Jak to wygląda u Was?” | mieści się przed „więcej” |
| `email-temat` | wartość edukacyjna | „3 błędy, przez które espresso jest kwaśne” | 41 |
| `push-tytul` | przypomnienie z terminem | „Twoja kawa czeka w koszyku” | 26 |
| `app-store-podtytul` | korzyść | „Kawa z ekspresu jednym kliknięciem” → „Twoja kawa jednym kliknięciem” | 34 PRZEKROCZONY → 29 |

Wszystkie teksty kampanii zapisz w jednym `kampania.json` i sprawdzaj `copy-limity --pakiet`
po każdej poprawce.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-limity` · danaco-id-0381 · plik `references/pisanie-pod-kanal.md`
