---
skill: python-awatar-ditto
danaco-id: danaco-id-1155
program: python-awatar-ditto
plik: references/zdjecie-i-dzwiek.md
temat: "Przygotowanie zdjęcia i nagrania dla Ditto: kadr, światło, format dźwięku, normalizacja, typowe usterki wyniku"
---

# Zdjęcie i dźwięk dla Ditto

## Kiedy czytać ten plik

Sięgnij po ten plik przed pierwszą animacją na nowym zdjęciu albo nowym głosie oraz wtedy, gdy wynik ma
widoczne usterki (drżąca broda, sztywna twarz, rozjechane usta) i trzeba ustalić, czy winne jest wejście.

## Zdjęcie

| Cecha | Dobrze | Źle |
|---|---|---|
| ułożenie głowy | en face lub lekki skos do 20 stopni | profil, głowa mocno odchylona |
| twarz w kadrze | od czoła do brody, głowa wypełnia 40–60% wysokości | sama twarz od brwi do ust, głowa ucięta |
| oczy | otwarte, spojrzenie w obiektyw lub tuż obok | zamknięte, przymrużone, okulary z odblaskiem |
| usta | zamknięte lub neutralny uśmiech | szeroko otwarte, zęby w dużym uśmiechu |
| światło | miękkie, z jednej strony, bez ostrych cieni na ustach | kontrowe, mocne cienie pod nosem |
| tło | spokojne, bez drobnych wzorów przy konturze głowy | tłum, rośliny przy włosach, jasne tło z jasnymi włosami |
| rozdzielczość | 512–1500 px po dłuższym boku | poniżej 400 px, mocno skompresowany JPEG |

Wynik ma dokładnie rozmiar zdjęcia (przykładowe 1432×1432 daje 1432×1432), a czas pracy rośnie z liczbą
pikseli. Zdjęcie większe niż 1500 px zmniejsz przed animacją: `ffmpeg -i duze.jpg -vf scale=1280:-2 portret.png`.
Zdjęcie panoramiczne przytnij do kwadratu lub pionu 4:5 wokół głowy, bo program kadruje twarz sam, ale
przenosi na wynik całe tło.

Film zamiast zdjęcia jest dopuszczalny, gdy chcesz zachować ruch tła; wtedy twarz powinna być w kadrze
przez cały film i nie zmieniać się skokowo.

## Dźwięk

- Format: WAV, mono, 16–24 kHz. Wejścia MP3 i inne kodeki działają przez librosa, ale WAV usuwa różnice
  przy dekodowaniu i pozwala sprawdzić długość bez ffmpeg.
- Czystość: sam głos. Muzyka i szum zmieniają ruch ust, bo model wnioskuje ruch z całego sygnału.
- Cisza na początku i końcu: 0,2–0,4 s; bez ciszy usta zaczynają się ruszać w pierwszej klatce.
- Głośność: wyrównaj przed animacją, np. `ffmpeg -i lektor.mp3 -ar 24000 -ac 1 -af loudnorm=I=-16 lektor.wav`.
- Tempo: naturalne 130–170 słów na minutę; tempo bardzo szybkie daje rozmyty ruch ust.

## Skracanie dźwięku do próby

```bash
python3 - lektor.wav 1.5 próba.wav <<'EOF'
import sys, wave
src = wave.open(sys.argv[1])
dst = wave.open(sys.argv[3], "wb")
dst.setparams(src.getparams())
dst.writeframes(src.readframes(int(src.getframerate() * float(sys.argv[2]))))
dst.close()
EOF
```

Próbę na 1,5 s robi się ok. 70 s, więc pierwszy przebieg na nowym zdjęciu zawsze zrób na skróconym dźwięku.

## Diagnoza usterek

| Objaw | Przyczyna | Co zmienić |
|---|---|---|
| broda i dolna warga drżą | zdjęcie z szeroko otwartymi ustami lub niska rozdzielczość | zdjęcie z zamkniętymi ustami, większe |
| usta ledwie się ruszają | dźwięk cichy lub z szumem | normalizacja, czyszczenie, WAV mono |
| twarz „pływa” względem tła | zdjęcie z wzorzystym tłem przy konturze | prostsze tło lub rozmycie tła przed animacją |
| głowa sztywna | zdjęcie en face z bardzo neutralną miną | zdjęcie z lekkim skosem i delikatnym uśmiechem |
| wynik krótszy lub dłuższy od dźwięku o ułamek sekundy | zaokrąglenie do pełnych klatek 25 kl/s | to normalne; `kontrola-wyniku.sh` dopuszcza 0,15 s |
| błąd detektora twarzy | twarz za mała, zasłonięta lub w profilu | większy kadr, bez zasłon |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-ditto` · danaco-id-1155 · plik `references/zdjecie-i-dzwiek.md`
