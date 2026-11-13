---
skill: python-awatar-liveportrait
danaco-id: danaco-id-1159
program: python-awatar-liveportrait
plik: references/motion-pattern.md
temat: "Nagranie wzorcowe dla LivePortrait: dobór ruchu, przygotowanie, szablony .pkl, opcje wpływające na jakość"
---

# Nagranie wzorcowe i opcje jakości

## Kiedy czytać ten plik

Sięgnij po ten plik przed pierwszą animacją na własnym materiale, gdy ruch wygląda nienaturalnie albo gdy ta
sama animacja ma trafić na wiele zdjęć.

## Nagranie wzorcowe

| Cecha | Dobrze | Źle |
|---|---|---|
| twarz | jedna, en face lub lekki skos, cała w kadrze | kilka twarzy, profil, twarz ucięta |
| ruch głowy | spokojny, do kilkunastu stopni | szybkie obroty, pochylenia w dół |
| mimika | wyraźna, ale nie przesadzona | grymasy, szeroko otwarte usta |
| cięcia | brak | montaż z cięciami wewnątrz nagrania |
| długość | 2–6 s | powyżej 10 s (czas liczy się w minutach) |
| format | 25 kl/s, H.264, kwadratowy lub pionowy kadr wokół twarzy | film z kamery 4K |

Przygotowanie: `ffmpeg -i aktor.mov -t 5 -vf "fps=25,scale=-2:720" -c:v libx264 wzorzec.mp4`. Nagranie z dźwiękiem
zachowuje dźwięk w wyniku; usuń go przez `-an`, jeśli ma zostać sam obraz.

## Opcje

| Opcja | Kiedy |
|---|---|
| `--driving-option pose-friendly` | ruch głowy ma być wierny wzorcowi (domyślnie `expression-friendly` dopasowuje ruch do zdjęcia) |
| `--no-flag-stitching` | duży ruch głowy we wzorcu lub źródło to zwierzę |
| `--flag-crop-driving-video` | nagranie wzorcowe nie jest wykadrowane na twarz |
| `--no-flag-pasteback` | wynik ma być samym kadrem twarzy |
| `--flag-normalize-lip` | zdjęcie ma otwarte usta, a animacja zaczyna się od zamkniętych |

## Szablon .pkl: ta sama animacja na wielu zdjęciach

Po pierwszym przebiegu obok nagrania wzorcowego powstaje `wzorzec.pkl`. Podanie go jako wzorca pomija analizę filmu:

```bash
for z in portrety/*.jpg; do
  bash $SKILL_DIR/scripts/liveportrait.sh "$z" wzorzec.pkl wyniki
done
```

Przebiegi wykonuj kolejno. Program dostarcza też gotowe szablony w `assets/examples/driving/*.pkl`
(m.in. `shy.pkl`, `wink.pkl`, `laugh.pkl`, `talking.pkl`, `shake_face.pkl`), które nadają się do prób bez własnego wzorca.

## Typowe usterki

| Objaw | Przyczyna | Zmiana |
|---|---|---|
| twarz „topi się” przy obrocie | za duży obrót we wzorcu | spokojniejszy wzorzec, `--no-flag-stitching` |
| tło faluje wokół głowy | zdjęcie z wzorzystym tłem przy włosach | prostsze tło lub rozmycie tła przed animacją |
| oczy zawsze otwarte lub zamknięte | zdjęcie z przymkniętymi oczami | zdjęcie z naturalnie otwartymi oczami |
| wynik krótszy niż oczekiwano | długość wyznacza wzorzec | dłuższy wzorzec lub zapętlenie w montażu (`ffmpeg -stream_loop`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-liveportrait` · danaco-id-1159 · plik `references/motion-pattern.md`
