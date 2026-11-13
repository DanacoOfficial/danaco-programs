---
skill: flux-kontext
danaco-id: danaco-id-0035
program: flux-kontext
plik: references/diagnosis.md
temat: "Objaw, przyczyna, naprawa: zmiana nie zaszła, zmieniło się za dużo, twarz odpłynęła, brak pamięci, długi czas, błędy uruchomienia"
---

# Diagnoza

## Kiedy czytać ten plik

Czytaj, gdy wynik jest zły albo proces nie kończy się poprawnie. Najpierw dopasuj objaw do wiersza, potem sprawdź przyczynę, dopiero potem poprawiaj.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| cały kadr przefarbowany jednym kolorem, zniknęło światło z obiektu (zmierzone przy zmianie pory dnia: granatowa mgła na całym obrazie) | polecenie o „nastroju sceny” bez wskazania, co zostaje świecić; guidance 2,5 wzmacnia zmianę globalną | wskaż, co ma zostać ciepłe i oświetlone, `--guidance 2`, zmiana w dwóch zdaniach: co się dzieje za oknem i co zostaje w pokoju |
| zmiana nie zaszła | polecenie po polsku, ogólne albo bez nazwanego obiektu | angielskie zdanie z obiektem i cechą, guidance 3 |
| zmieniło się tło i ubiór naraz | brak zdania „zostaje” | dopisz konkretną listę |
| twarz inna niż na oryginale | rozmiar 256 px daje twarzy za mało pikseli; polecenie bez zasady tożsamości | 384 px, trzecie zdanie „keep the same person, face and pose”, mniejsza zmiana |
| obiekt dodany w środku kadru | brak miejsca w poleceniu | „to the left of the jar”, „in the lower right corner” |
| wynik identyczny przy różnych „wariantach” | domyślne ziarno 42 | `--seed` różne dla każdego wariantu |
| `killed` lub zniknięcie procesu, brak pamięci | kilka procesów dyfuzyjnych naraz (12–14 GB każdy) | jeden naraz, `free -g` przed startem |
| edycja trwa ponad 10 minut | 16 wątków na zajętym serwerze, 512 px w szkicu | `KONTEXT_WATKI=8`, szkic 256 px i 4 kroki, `ciezka-proba.sh` w sesjach katalogu |
| `failed to load` / brak pliku modelu | nieobecny jeden z plików kompletu | przepis „Komplet plików modelu” w `SKILL.md` wskaże, którego brakuje |
| log „auto-fit: no GPU devices” | informacja: serwer nie ma GPU | nic; to nie błąd |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `references/diagnosis.md`
