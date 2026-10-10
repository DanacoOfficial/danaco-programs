# skill: python-dawdreamer
# danaco-id: danaco-id-0519
# program: python-dawdreamer
# plik: scripts/surge_patch.py
"""surge_patch.py - wczytanie patcha Surge XT (.fxp z patches_factory) do procesora DawDreamer.

DawDreamer load_preset() nie rozumie plików .fxp Surge XT (zwraca False, brzmienie bez zmian).
Stan wtyczki VST3 to XML JUCE z polem <IComponent>, którego zawartość (kodowanie JUCE base64) jest
surowym blokiem patcha Surge „sub3…”. Plik .fxp ma ten sam blok po 60-bajtowym nagłówku CcnK.
Podmieniamy blok i wczytujemy stan przez load_state().

  from surge_patch import wczytaj_patch, PATCHE
  wczytaj_patch(synth, PATCHE + 'Pads/Pad 1.fxp', silnik)   # silnik = RenderEngine: rozgrzewka
"""
import os
import re
import tempfile

PATCHE = '/danaco-nexus/danaco-programs/dzwiek/instrumenty/surge-xt/program/share/surge-xt/patches_factory/'
SURGE = '/danaco-nexus/danaco-programs/dzwiek/instrumenty/surge-xt/program/lib/vst3/Surge XT.vst3'
_A = ".ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+"


def _dek(s):
    n, d = s.split(".", 1); n = int(n); out = bytearray(n)
    for i, ch in enumerate(d):
        v = _A.index(ch)
        for b in range(6):
            bit = i * 6 + b
            if bit // 8 < n and (v >> b) & 1:
                out[bit // 8] |= 1 << (bit % 8)
    return bytes(out)


def _kod(b):
    n = len(b); s = []
    for i in range((n * 8 + 5) // 6):
        v = 0
        for k in range(6):
            bit = i * 6 + k
            if bit // 8 < n and (b[bit // 8] >> (bit % 8)) & 1:
                v |= 1 << k
        s.append(_A[v])
    return f"{n}." + "".join(s)


def wczytaj_patch(proc, fxp, silnik=None):
    dane = open(fxp, 'rb').read()
    if dane[:4] != b'CcnK' or dane[60:64] != b'sub3':
        raise ValueError(f'to nie jest patch Surge XT: {fxp}')
    with tempfile.TemporaryDirectory() as kat:
        stan_plik = os.path.join(kat, 'stan.bin')
        proc.save_state(stan_plik)
        stan = open(stan_plik, 'rb').read()
        m = re.search(rb"<IComponent>(.*?)</IComponent>", stan)
        if not m or not _dek(m.group(1).decode()).startswith(b'sub3'):
            raise RuntimeError('nieoczekiwany format stanu wtyczki')
        nowy = stan[:m.start(1)] + _kod(dane[60:]).encode() + stan[m.end(1):]
        # nagłówek JUCE „VC2!” + długość XML bez końcowego bajtu zerowego (little endian)
        xml = nowy[8:]
        nowy = b'VC2!' + (len(xml) - 1).to_bytes(4, 'little') + xml
        open(stan_plik, 'wb').write(nowy)
        proc.load_state(stan_plik)
    if silnik is not None:
        # Surge podmienia patch w trakcie przetwarzania: pierwszy render po wczytaniu jest ciszą.
        # Pusty render rozgrzewający; potem graf trzeba ustawić ponownie (load_graph).
        # Usuwa wcześniej dodane nuty - dodawaj je po wczytaniu patcha.
        proc.clear_midi()
        silnik.load_graph([(proc, [])])
        silnik.render(0.25)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-dawdreamer` · danaco-id-0519 · plik `scripts/surge_patch.py`
