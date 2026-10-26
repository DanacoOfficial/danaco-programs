# skill: python-mowa
# danaco-id: danaco-id-0527
# program: python-mowa
# plik: scripts/transkrybuj.py
"""Transkrypcja mowy faster-whisper z listą niepewnych słów i opcjonalnym plikiem SRT.

Użycie (interpreter python-mowa):
  transkrybuj.py NAGRANIE [--model szybki|dokladny|KATALOG] [--jezyk pl] [--beam 1] [--vad]
                 [--prompt "nazwy własne"] [--srt wynik.srt] [--prog 0.5] [--watki 4]
Wypisuje tekst, czas pracy i słowa o pewności poniżej --prog (do ręcznej weryfikacji).
Modele: szybki = /danaco-nexus/danaco-programs/models/mowa (small), dokladny = whisper-large-v3-turbo.
"""
import argparse
import time

from faster_whisper import WhisperModel

MODELE = {
    "szybki": "/danaco-nexus/danaco-programs/models/mowa",
    "dokladny": "/danaco-nexus/danaco-programs/models/whisper-large-v3-turbo",
}

p = argparse.ArgumentParser(description="Transkrypcja faster-whisper")
p.add_argument("nagranie")
p.add_argument("--model", default="szybki", help="szybki, dokladny albo katalog modelu CTranslate2")
p.add_argument("--jezyk", default="pl")
p.add_argument("--beam", type=int, default=1)
p.add_argument("--vad", action="store_true", help="filtr ciszy Silero przed transkrypcją")
p.add_argument("--prompt", default=None, help="podpowiedź słownictwa (initial_prompt)")
p.add_argument("--srt", default=None)
p.add_argument("--prog", type=float, default=0.5, help="próg pewności słowa")
p.add_argument("--watki", type=int, default=4)
a = p.parse_args()


def czas_srt(t):
    h, m = int(t // 3600), int(t % 3600 // 60)
    return f"{h:02d}:{m:02d}:{t % 60:06.3f}".replace(".", ",")


t0 = time.time()
model = WhisperModel(MODELE.get(a.model, a.model), device="cpu", compute_type="int8", cpu_threads=a.watki)
segmenty, info = model.transcribe(a.nagranie, language=a.jezyk, beam_size=a.beam, vad_filter=a.vad,
                                  initial_prompt=a.prompt, word_timestamps=True)
segmenty = list(segmenty)
print(" ".join(s.text.strip() for s in segmenty))
niepewne = [f"{w.word.strip()}@{w.start:.1f}s" for s in segmenty for w in s.words if w.probability < a.prog]
print(f"jezyk={info.language} segmentow={len(segmenty)} czas={time.time() - t0:.1f} s niepewne={len(niepewne)}")
for slowo in niepewne:
    print("  niepewne:", slowo)
if a.srt:
    with open(a.srt, "w", encoding="utf-8") as f:
        for i, s in enumerate(segmenty, 1):
            f.write(f"{i}\n{czas_srt(s.start)} --> {czas_srt(s.end)}\n{s.text.strip()}\n\n")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-mowa` · danaco-id-0527 · plik `scripts/transkrybuj.py`
