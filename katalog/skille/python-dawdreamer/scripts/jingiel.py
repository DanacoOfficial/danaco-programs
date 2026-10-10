# skill: python-dawdreamer
# danaco-id: danaco-id-0519
# program: python-dawdreamer
# plik: scripts/jingiel.py
"""jingiel.py WYJ.wav [patch_melodii] [patch_akordow] - 4-sekundowy dżingiel: melodia + akordy na Surge XT,
kompresor i pogłos DawDreamer, zapis 48 kHz float. Patche względem patches_factory Surge XT."""
import sys, os, numpy as np, soundfile as sf, dawdreamer as daw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from surge_patch import wczytaj_patch, PATCHE, SURGE

SR, BPM = 48000, 120
wyj = sys.argv[1]
p_mel = sys.argv[2] if len(sys.argv) > 2 else 'Keys/Dirt.fxp'
p_akk = sys.argv[3] if len(sys.argv) > 3 else 'Pads/Pad 1.fxp'
e = daw.RenderEngine(SR, 256)
# Procesory Fausta twórz PRZED pierwszym render() (później make_faust_processor rzuca
# „undefined symbol : process”).
# make_reverb_processor i make_delay_processor w DawDreamer 0.9.0 dają ciszę - pogłos z biblioteki Fausta:
pog = e.make_faust_processor('pog')
pog.set_dsp_string('import("stdfaust.lib"); process = _,_ <: (_,_), (re.zita_rev1_stereo(0, 200, 6000, 2.5, 2.0, 48000) : *(0.25),*(0.25)) :> _,_;')
assert pog.compile()
mel = e.make_plugin_processor('mel', SURGE); wczytaj_patch(mel, PATCHE + p_mel, e)
akk = e.make_plugin_processor('akk', SURGE); wczytaj_patch(akk, PATCHE + p_akk, e)
cw = 60 / BPM                                     # ćwierćnuta w sekundach
rng = np.random.default_rng(7)                    # drobne odchyłki = mniej „maszynowo”
for i, (nuta, dl) in enumerate([(72, 1), (76, 1), (79, 1), (84, 3)]):
    start = sum(d for _, d in [(72, 1), (76, 1), (79, 1), (84, 3)][:i]) * cw
    mel.add_midi_note(nuta, int(95 + rng.integers(-8, 8)), start + rng.uniform(0, 0.01), dl * cw * 0.95)
for nuta in (60, 64, 67, 71):                     # Cmaj7 przez cały dżingiel
    akk.add_midi_note(nuta, 70, 0.0, 6 * cw)
miks = e.make_add_processor('miks', [0.8, 0.5])
komp = e.make_compressor_processor('komp', -18.0, 3.0, 5.0, 120.0)

e.load_graph([(mel, []), (akk, []), (miks, ['mel', 'akk']), (komp, ['miks']), (pog, ['komp'])])
e.render(6 * cw + 2.0)                            # +2 s na ogon pogłosu
a = e.get_audio()
szczyt = float(np.abs(a).max())
print(f'{a.shape[1]/SR:.2f} s, szczyt {20*np.log10(szczyt):.1f} dBFS')
sf.write(wyj, (a / max(szczyt, 1e-9) * 0.7).T, SR, subtype='FLOAT')   # zapas, poziom ustawi mastering

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-dawdreamer` · danaco-id-0519 · plik `scripts/jingiel.py`
