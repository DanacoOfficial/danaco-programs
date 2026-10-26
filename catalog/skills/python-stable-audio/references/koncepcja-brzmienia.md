---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/koncepcja-brzmienia.md
temat: "Koncepcja brzmienia przed generowaniem: zastosowanie, rdzeń, złoża znaczeń, kierunki, parametry dla podkładu, pętli, dżingla i efektu interfejsu"
---

# Koncepcja brzmienia przed generowaniem

## Kiedy czytać ten plik

Czytaj przed napisaniem pierwszego opisu dla modelu i przy każdym zleceniu, w którym o jakości decyduje pomysł, a nie samo
uruchomienie generatora. Dźwięk, który pasuje do każdej marki i sceny, nie pasuje do żadnej.

Model dyfuzyjny nie ma pomysłu ani gustu: z „calm background music” zrobi poprawny, anonimowy podkład. Idea musi przyjść od
Ciebie, zanim powstanie pierwszy plik, a pierwszy plik ma ją sprawdzić, nie zastąpić. Wariant 8 s kosztuje na obciążonym serwerze
minuty, więc koncepcja jest tańsza niż poprawianie losowania.

## Cztery kroki

1. **Zastosowanie i rdzeń w jednym zdaniu.** Gdzie gra dźwięk, ile razy słuchacz go usłyszy i co ma po nim poczuć. Nie „spokojna
   muzyka do aplikacji”, tylko „pętla w ekranie oczekiwania aplikacji do rezerwacji: słuchana kilkadziesiąt razy w ciągu minuty,
   ma obniżać napięcie i nie męczyć, więc bez melodii, którą da się zanucić”. Zastosowanie wyznacza długość, tempo, gęstość
   i miary odbioru (tabela niżej).
2. **Złoża znaczeń.** Zapisz 5–8 skojarzeń marki albo sceny i przełóż każde na parametr brzmienia: instrument, rejestr, rytm,
   przestrzeń. Szukasz skojarzenia nieoczywistego, ale z podłożem. Marka z „drzwiami do przestrzeni z AI w środku” (znak Nexusa)
   ma brzmieć jak otwarcie: cichy, szeroki akord, który się rozchyla, i dopiero potem rytm — nie „futurystyczna elektronika”
   z katalogu. Dla pasieki ciepło lata to drewno, szczotki i oddech pokoju, nie „upbeat corporate”.
3. **Trzy kierunki różniące się ideą**, nie wariantami jednego opisu. Każdy w jednym zdaniu, zanim padnie jakikolwiek opis dla
   modelu. „Piano, cieplej” i „piano, szybciej” to jeden kierunek. Kierunki to np. ciepło wnętrza (filcowy fortepian i powietrze
   pokoju), ruch lata (gitara i szczotki, jasny rejestr), cisza przed otwarciem (pad i pojedyncze dzwonki).
4. **Test koncepcji przed generowaniem.** Czy każdy kierunek da się opisać dźwiękiem, którego drugi nie ma? Czy dźwięk
   przeszkadza w tym, co słuchacz ma usłyszeć (lektor, powiadomienie, dialog w grze)? Czy da się go słuchać dziesiąty raz?
   Kierunek, który nie przechodzi, wymień, nie dopracowuj.

## Parametry według zastosowania

| Zastosowanie | Model | Długość | Tempo i tonacja | Instrumentarium | Gęstość i nastrój | Cel dostawy |
|---|---|---|---|---|---|---|
| podkład pod lektora | `small-music` | 30–60 s w jednym lub w pętli (dłuższy: `references/przerobka-i-przedluzenie.md`) | 60–90 BPM, tonacja durowa lub modalna, jedna | fortepian filcowy, gitara palcami, pad, delikatne szczotki | rzadka, bez melodii w rejestrze mowy (250 Hz–4 kHz), nastrój neutralny lub ciepły | `podklad` (−16 LUFS, miejsce na głos) |
| pętla do aplikacji, ekranu, gry | `small-music` | pełne takty: 4 takty przy 80 BPM = 12 s | 70–100 BPM, tonacja stała, bez modulacji | tekstura bez wyraźnego początku i końca: pad, lo-fi, pulsujący bas | stała w czasie, bez narastania i wybrzmienia, bez melodii-hasła | `siec` (−14 LUFS) po zszyciu |
| dżingiel, sygnet dźwiękowy marki | `small-music` | 2–6 s | 90–130 BPM, tonacja durowa albo kwarta, kwinta w motywie | 1–2 barwy rozpoznawalne: dzwonki, pizzicato, syntezator | motyw 3–5 dźwięków, wyraźny koniec na akordzie, bez ciszy po nim | `dzingiel` (−14 LUFS, sufit −1 dBTP) |
| efekt interfejsu (kliknięcie, potwierdzenie, błąd) | `small-sfx` | 0,1–1,0 s po przycięciu (generuj 2 s) | bez tempa; wysokość: potwierdzenie w górę, błąd w dół | jedna barwa: szkło, drewno, miękki puls | suchy, bez pogłosu, bez ogona | `efekt-ui` (szczyt −3 dBFS, bez trzasków) |
| efekt narracyjny (whoosh, kroki, drzwi) | `small-sfx` | 1–5 s | bez tempa | źródło, czynność, przestrzeń | jedno zdarzenie na plik | `film` lub `siec` po przycięciu |

Wartości są punktem wyjścia. Tempo i tonację wpisujesz do opisu słowami („80 BPM”, „A minor”) i **mierzysz po generowaniu**
(`scripts/miary.py`, kolumna `tempo_bpm`): model nie zawsze je dotrzymuje, wynik tempa pokazują pomiary w `references/pomiary.md`.

## Muzyka pod lektorem: koncepcja jest osobna

Lektor zajmuje pasmo 250 Hz–4 kHz, więc podkład ma być ciemny i rzadki, a koncepcja pyta: co podkład robi w pauzach lektora?
Dwa dobre kierunki: tło, które dopiero w pauzie robi ruch (dzwonek, arpeggio), i tło-oddech, które nigdy nie wychodzi przed głos.
Błąd typowy: podkład z wyraźną melodią w rejestrze mowy; lektor z nią konkuruje i słuchacz traci słowa. Miejsce na głos
ustawia się dwa razy: w opisie (rzadko, cicho, ciemno) i w miksie (`scripts/podklad-pod-mowe.py`, odstęp mierzony w dB).

## Dżingiel: koncepcja i test sygnetu

Sygnet dźwiękowy ma być rozpoznawalny po 1 s i nieszkodliwy po setnym razu. Rozpisz: jakiej barwy marki nikt inny nie ma
(drewniany marimba zamiast domyślnego dzwonka), jaki ruch melodii (w górę: otwarcie, w dół: zamknięcie), co jest ostatnim
dźwiękiem (tonika: koniec, kwinta: zaproszenie). Test: zanuć motyw z pamięci po jednym odsłuchu; jeśli nie potrafisz, motyw
jest zbyt gęsty. Dla dźwięków deterministycznych (dokładnie ta sama nuta za każdym razem) użyj `python-dawdreamer` lub `csound`:
model generuje wariacje, nie dokładną powtórkę.

## Efekty interfejsu: rodzina dźwięków

Efekty interfejsu tworzą rodzinę. Zapisz zasady rodziny przed pierwszym plikiem: jedna barwa (np. szkło), kierunek wysokości
(potwierdzenie w górę, błąd w dół), długość (0,15–0,4 s), brak pogłosu. Potem generuj każdy efekt tą samą barwą w opisie i mierz
wysokość oraz długość. Efekt, który różni się od rodziny barwą, jest błędem, nie wariantem.

## Banały branży do ominięcia

- „Epic cinematic” albo „upbeat corporate” do każdej marki.
- Fortepian i smyczki jako domyślne „emocje”.
- Podkład z melodią w rejestrze głosu pod lektorem.
- Pętla z narastaniem i wybrzmieniem (przy zapętleniu słychać „ósmy raz początek”).
- Dżingiel dłuższy niż 5 s i z pogłosem, który nakłada się na następny dźwięk aplikacji.
- Efekt kliknięcia z ogonem pogłosu.

## Wynik kroku

Wypełniona `assets/karta-brzmienia.yaml`: zastosowanie, rdzeń, trzy kierunki z opisem dla modelu, długość, tempo, cel dostawy.
Dopiero z kartą przechodzisz do `references/opis-modelu.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/koncepcja-brzmienia.md`
