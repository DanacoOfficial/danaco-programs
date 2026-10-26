---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/przeplyw-pracy.md
temat: "Przepływ pracy od zlecenia do pliku w celu dostawy: kolejność kroków, budżet czasu, decyzje na rozwidleniach"
---

# Przepływ pracy: od zlecenia do dostawy

## Kiedy czytać ten plik

Czytaj na początku zlecenia, gdy planujesz kolejność kroków i budżet serwera, oraz gdy nie wiesz, czy po wyborze wariantu
przerabiać, przedłużać czy generować od nowa.

## Kolejność kroków

1. **Koncepcja** (`references/koncepcja-brzmienia.md`): zastosowanie, rdzeń, trzy kierunki, karta `assets/karta-brzmienia.yaml`.
2. **Opis dla modelu** (`references/opis-modelu.md`): po angielsku, gatunek → instrumenty → nastrój → tempo i tonacja → produkcja.
   Jeden opis na kierunek. Zapisz `zadania.tsv` (wzór: `assets/zadania-wzor.tsv`).
3. **Seria krótkich wariantów**: 6–10 s, po jednym ziarnie na kierunek, potem dwa–trzy ziarna dla dwóch najlepszych.
   `bash "$SKILL_DIR/scripts/seria-wariantow.sh" small-music zadania.tsv w`. Dla efektów `small-sfx`, 2 s.
4. **Ocena** (`miary.tsv`): Audiobox (PQ, CE), CLAP do opisu, tempo, cisza na końcu, szew; progi w `references/kryteria-jakosci.md`.
   Odsiew wad miarą, o idei decyduje karta. Dwa wyniki różniące się o mniej niż 0,3 punktu CE to remis.
5. **Wybór**: wpisz do karty wariant, ziarno, powód z liczbami. Wybrany kierunek nie przechodzi miar: wróć do kroku 2, nie
   „naprawiaj” dźwięku obróbką.
6. **Przedłużenie lub przeróbka** wybranego (`references/przerobka-i-przedluzenie.md`): dłuższy podkład przez `--inpaint-audio`,
   zmiana stylu przez `--init-audio`. Krótsze niż 12 s generujesz od razu w docelowej długości.
7. **Pętla** (`references/petle.md`), jeśli zastosowaniem jest pętla: generowanie o 3 s więcej, `scripts/petla.py`, pomiar szwu.
8. **Mastering i eksport** (`references/mastering-i-eksport.md`): `scripts/dostawa.sh` z celem; dla lektora
   `scripts/podklad-pod-mowe.py`. Wynik ZGODNY albo kod 1.
9. **Zapis przepisu odtworzenia**: model, opis, ziarno, kroki, długość, tryb i parametry przeróbki w karcie (ten sam zestaw
   daje ten sam wariant).

## Budżet serwera

Serwer bywa obciążony (load kilkadziesiąt do kilkuset), więc czas generowania rośnie wielokrotnie; liczby w
`references/pomiary.md`. Zasady:

- generuj krótkie fragmenty 4–10 s i najwyżej kilkanaście generowań na zlecenie; długi dźwięk dopiero po wyborze kierunku;
- jedna seria = jeden proces (jedno wczytanie modelu, ok. 8 s na wolnym serwerze i kilka razy więcej pod obciążeniem);
- ciężką próbę (generowanie dźwięku) uruchamiaj przez kolejkę ciężkich prób serwera, jeśli obowiązuje, z `nice -n 10`,
  `timeout` i `OMP_NUM_THREADS=8` najwyżej; długą serię w tle i pracuj nad dokumentem lub miksem;
- zatrzymuj procesy po własnym PID, nie po nazwie.

## Rozwidlenia

| Sytuacja | Decyzja |
|---|---|
| potrzebny wokal, tekst, piosenka | nie ten program: `acestep-ace-synth` |
| potrzebny lektor | `python-lektor-voxcpm`, podkład wyceniasz pod niego od początku |
| dźwięk ma być dokładnie taki sam przy każdym użyciu | `python-dawdreamer`, `csound`; model daje wariacje |
| gotowy nagrany efekt (prawdziwy dźwięk, nie syntezowany) | `freesound` |
| wariant dobry, ale za krótki | `--inpaint-audio` z oknem od początku taktu |
| wariant dobry, ale zły styl | `--init-audio`, poziom szumu 0,5–0,7 |
| wariant dobry, ale zły fragment | `--inpaint-audio` z oknem na ten fragment |
| wszystkie ziarna mają tempo spoza tolerancji | zmień opis (inne słowa o rytmie), potem `rubberband-r3` na gotowym pliku |
| CLAP < 0,2 mimo dobrego PQ | opis nie pasuje do dźwięku: popraw opis, nie ziarno |
| PQ ≥ 8, CE < 7 | technicznie czysto, ale nudno: koncepcja zbyt anonimowa, wróć do kroku 1 |

## Czego nie robić

Nie generuj od razu 60 s „na próbę”. Nie wybieraj ziarna z jednego losowania. Nie masteruj surowych wariantów przed wyborem
(miary porównuj na surowych plikach, bo mastering wyrównuje głośność i ukrywa różnice). Nie oddawaj pliku bez miary
tempa, szwu (pętla) i ciszy na końcu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/przeplyw-pracy.md`
