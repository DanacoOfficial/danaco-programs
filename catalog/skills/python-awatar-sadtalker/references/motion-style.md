---
skill: python-awatar-sadtalker
danaco-id: danaco-id-1161
program: python-awatar-sadtalker
plik: references/motion-style.md
temat: "SadTalker: dobór stylu ruchu głowy, siły mimiki, kadrowania, wzmacniacza twarzy i referencji ruchu"
---

# Styl ruchu w SadTalkerze

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy domyślny ruch nie pasuje do roli postaci albo gdy kadr, ostrość lub naturalność wyniku
wymagają zmiany opcji.

## Opcje i ich skutek

| Opcja | Skutek | Wskazówka |
|---|---|---|
| `--pose_style N` | styl ruchu głowy (0–45) | próbuj kilka wartości na 1,5 s nagrania i porównaj; zapisz wybraną w notatce zlecenia |
| `--expression_scale X` | siła mimiki, domyślnie 1,0 | 0,7–0,9 dla spokojnego lektora, 1,2–1,4 dla żywej wypowiedzi |
| `--preprocess crop` | kadr samej twarzy, najszybszy | domyślny wybór |
| `--preprocess full --still` | całe zdjęcie z nieruchomym tłem | tylko ze zdjęciem z szerszym kadrem; wolniej |
| `--preprocess resize` | przeskalowanie zdjęcia do kwadratu | gdy zdjęcie jest już wykadrowane na twarz |
| `--still` | ograniczony ruch głowy | gdy ruch ma być bardzo oszczędny |
| `--enhancer gfpgan` | wygładzenie i odszumienie twarzy | znacząco wydłuża pracę; tylko do oddania |
| `--ref_eyeblink`, `--ref_pose` | mruganie i poza z filmu wzorcowego | gdy ruch ma naśladować konkretnego aktora |
| `--size 512` | większa rozdzielczość renderera | kilkakrotnie dłuższy czas; do oddania |

## Procedura wyboru stylu

1. Skróć nagranie do 1,5 s: `python3 -c` z modułem `wave` (przepis w `SKILL.md`) albo `ffmpeg -t 1.5`.
2. Wygeneruj 3–4 warianty `--pose_style` przy `--size 256`, każdy do osobnego pliku; opcje programu podajesz
   za trzema argumentami skryptu: `bash $SKILL_DIR/scripts/sadtalker.sh portret.png probka.wav styl3.mp4 --pose_style 3 --expression_scale 0.8`.
3. Obejrzyj warianty obok siebie; wybierz ten, w którym ruch głowy nie odciąga uwagi od treści.
4. Dopiero wybrany styl uruchom z `--size 512` lub `--enhancer gfpgan` na pełnym nagraniu.

## Zdjęcie i nagranie

- Zdjęcie en face, usta zamknięte, równe światło; kadr z głową wypełniającą połowę wysokości.
- Nagranie mono, bez muzyki, głośność wyrównana (`ffmpeg … -af loudnorm=I=-16`).
- Ujęcia do 15 s; dłuższą wypowiedź tnij na ujęcia z jednym zdaniem przewodnim.

## Typowe usterki

| Objaw | Przyczyna | Zmiana |
|---|---|---|
| głowa „pływa” względem szyi | `--preprocess full` bez `--still` | `crop` albo dodaj `--still` |
| zniekształcone usta przy dużym otwarciu | zdjęcie z otwartymi ustami | zdjęcie z zamkniętymi ustami |
| rozmyta twarz | rozdzielczość 256 rozciągnięta | `--size 512` lub `--enhancer gfpgan` |
| twarz wypada poza kadr | `crop` przy zdjęciu z bardzo małą twarzą | większy kadr twarzy lub `--preprocess resize` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-sadtalker` · danaco-id-1161 · plik `references/motion-style.md`
