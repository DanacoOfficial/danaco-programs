---
skill: python-lektor-voxcpm
danaco-id: danaco-id-0526
program: python-lektor-voxcpm
plik: references/koncepcja-glosu.md
temat: "Koncepcja głosu przed generowaniem: kto mówi, do kogo, jakim tempem i z jaką emocją"
---

# Koncepcja głosu przed generowaniem

## Kiedy czytać ten plik

Czytaj przed napisaniem pierwszego opisu głosu i przy każdym zleceniu, w którym o odbiorze decyduje pomysł na głos,
a nie samo uruchomienie modelu: lektor filmu, zapowiedź marki, audiobook, e-learning, wiadomość głosowa produktu.

Model dostaje opis w nawiasie i tekst. Z „(Spokojny męski głos)” zrobi poprawnego, anonimowego lektora, który pasuje
do każdego filmu i do żadnego. Idea musi przyjść od Ciebie, zanim powstanie pierwszy plik. Generowanie zdania kosztuje
minuty procesora, więc koncepcja jest tańsza niż poprawianie losowania.

## Cztery kroki

1. **Rdzeń w jednym zdaniu.** Kto mówi, do kogo, w jakim momencie i po co. Nie „lektor do filmu o miodzie”, tylko
   „sąsiad przy płocie pasieki opowiada przechodniowi, skąd się bierze miód; ma sprawić, że widz zwolni i zechce spróbować”.
   Słuchacz jest częścią rdzenia: głos do słuchawek w pociągu i głos z głośnika w sklepie to dwa różne zlecenia.
2. **Złoża znaczeń.** Zapisz 5–8 skojarzeń marki lub filmu i przełóż każde na cechę głosu (tabela niżej). Szukasz
   skojarzenia nieoczywistego, ale z podłożem. Wzór: znak Danaco Nexus to łuk jako „n” i drzwi do Twojej przestrzeni z AI
   w środku. Głos tej marki nie jest „futurystyczny”; jest gospodarzem, który otwiera drzwi: ciepły, niespieszny,
   bez sprzedażowego błysku, z krótką pauzą przed ważnym słowem.
3. **Trzy kierunki o różnych ideach**, nie trzy warianty jednego głosu. „Męski, spokojny” i „męski, bardzo spokojny”
   to jeden kierunek. Kierunki to np. sąsiad przy płocie (średni wiek, ciepły, lekko rozbawiony), notatnik dziadka
   (starsza kobieta, miękko, wspominająco), poranek na pasiece (młoda kobieta, jasno, żywo). Każdy w jednym zdaniu,
   zanim padnie opis głosu.
4. **Test koncepcji.** Czy każdy kierunek da się opisać cechą, której drugi nie ma? Czy głos pasuje do rejestru tekstu
   (zdania krótkie i rzeczowe czy długie i opowieściowe)? Czy zmieści się pod muzyką lub obok niej (pasmo mowy
   250 Hz–4 kHz jest zajęte przez głos)? Czy emocja ma przebieg, a nie jest jednym tonem od początku do końca?
   Kierunek, który nie przechodzi testu, wymień, nie „dopracowuj”.

## Od skojarzenia do opisu głosu

| Skojarzenie marki lub filmu | Cecha głosu do opisu w nawiasie | Czego unikać |
|---|---|---|
| zaufanie, usługa premium | niski lub średni rejestr, wolne tempo, równy ton, krótkie pauzy | „profesjonalny”: nic nie znaczy dla modelu |
| ciepło, rodzina, lokalność | ciepły, miękki, lekki uśmiech, tempo spokojne | uśmiech w każdym zdaniu: męczy po minucie |
| energia, start produktu | jasny, żywe tempo, wyraźne akcenty | krzyk i przesadna ekspresja: ryzyko zniekształconych słów (hipoteza do sprawdzenia miarą) |
| napięcie, zapowiedź | niski, szept lub przyciszony, wolno, pauzy | szept przez cały tekst: nieczytelny pod muzyką |
| technologia, precyzja | neutralny, równy, szybciej, bez ozdobników | „robotyczny”: prosisz o sztuczność, nie o precyzję |
| wzruszenie, finał | miękki, zwalniający, ostatnie zdanie wolniej | płacz w głosie: ryzyko karykatury (hipoteza do sprawdzenia odsłuchem) |

To punkty wyjścia. Opis w nawiasie ma być konkretny i krótki: płeć, wiek, barwa, tempo, emocja, jedno porównanie
(„jak w filmie dokumentalnym”). Wyniki opisów na tym samym zdaniu: `references/voice-description.md`.

## Tempo i emocja jako parametry zlecenia

- Tempo ustal liczbą, nie przymiotnikiem: miara `znaki_na_s` (znaki wzorca bez spacji i interpunkcji na sekundę mowy)
  pozwala porównać wariant z celem karty głosu. Zmierzone wartości dla opisów „wolne” i „żywe”: `references/measurements.md`.
- Emocja ma jedną dominantę i najwyżej jedną zmianę w przebiegu tekstu. Zmianę realizujesz osobnym opisem głosu dla
  zdania (skrypt `lektor_voxcpm.py` stosuje jeden opis do całości, więc zmianę robisz osobnym przebiegiem i sklejasz
  według mapy segmentów).
- Pod muzyką to muzyka ma mieć mało energii w paśmie mowy (250 Hz–4 kHz), a nie głos: to zadanie dla miksu i podkładu
  instrumentalnego (`integrations.md`, odesłanie do paczki `acestep-ace-synth`), nie dla opisu głosu.

## Banały lektorskie do ominięcia

- „Pewny siebie męski głos z reklamy” do każdego tekstu.
- Jedno tempo od pierwszego do ostatniego zdania: dramaturgia mowy to zmiana tempa i pauza, nie głośność.
- Emocja podana wprost w opisie („bardzo smutny”) zamiast okoliczności („mówi do siebie, po cichu, po długim dniu”).
- Wybór głosu po pierwszym losowaniu: pierwszy plik jest zwykle poprawny i anonimowy.
- Głos, który nie pasuje do tego, kto w filmie mówi (dziecko w kadrze i głos 60-latka bez uzasadnienia).

## Karta głosu

Wypełnij `assets/karta-glosu.yaml` przed generowaniem: rdzeń, słuchacz, złoża, trzy kierunki, tempo, emocja, cel dostawy,
słowa z polskimi znakami do kontroli. Po wyborze dopisz wariant, ziarno i powód z miarami; to przepis na powtórkę
i przekazanie klientowi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `references/koncepcja-glosu.md`
