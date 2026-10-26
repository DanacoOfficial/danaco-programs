# skill: python-mowa
# danaco-id: danaco-id-0527
# program: python-mowa
# plik: scripts/porownaj_nastawy.py
"""porownaj_nastawy.py MODEL_KATALOG plik.wav ... - WER względem pliku z WZORZEC (zmienna środowiskowa, domyślnie wzorzec.txt) i czas dla beam 1/5 i vad_filter."""
import sys, time, re
from faster_whisper import WhisperModel
M = sys.argv[1]; pliki = sys.argv[2:]
t = time.time(); m = WhisperModel(M, device='cpu', compute_type='int8', cpu_threads=8); print('wczytanie', round(time.time()-t,1), flush=True)
ref = re.findall(r'\w+', open(__import__('os').environ.get('WZORZEC', 'wzorzec.txt')).read().lower())
def wer(h):

    r = ref; d = list(range(len(h)+1))
    for i in range(1, len(r)+1):
        p, d[0] = d[0], i
        for j in range(1, len(h)+1): p, d[j] = d[j], min(d[j]+1, d[j-1]+1, p + (r[i-1] != h[j-1]))
    return 100*d[-1]/len(r)
for f in pliki:
    for beam, vad in [(1, False), (5, False), (5, True)]:
        t = time.time()
        seg, info = m.transcribe(f, language='pl', beam_size=beam, vad_filter=vad)
        tekst = ' '.join(s.text for s in seg)
        print(f'{f.split("/")[-1]:14} beam {beam} vad {vad!s:5} {time.time()-t:5.1f} s  WER {wer(re.findall(r"\w+", tekst.lower())):.1f}%', flush=True)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-mowa` · danaco-id-0527 · plik `scripts/porownaj_nastawy.py`
