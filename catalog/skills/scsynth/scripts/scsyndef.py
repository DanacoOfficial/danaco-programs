# skill: scsynth · danaco-id: danaco-id-0531 · program: scsynth · plik: scripts/scsyndef.py
"""scsyndef.py – mała biblioteka do budowy definicji syntezatorów SuperCollider (SCgf v2) i partytur NRT
bez sclang. Użycie: zobacz SKILL.md i references/przepisy-rozszerzone.md albo uruchom `python3 scsyndef.py demo.osc`.

Model: każdy UGen to obiekt z nazwą, tempem (AR=2 audio, KR=1 sterowanie, IR=0 inicjalizacja),
wejściami (liczby -> stałe, wyjścia innych UGenów, parametry) i liczbą wyjść. Kolejność tworzenia
UGenów = kolejność w definicji (wejście musi powstać przed użyciem – w Pythonie wynika to samo).
"""
import struct
import sys

AR, KR, IR = 2, 1, 0
_BIEZACA = None          # aktywna definicja (SynthDef w bloku with)


def _ps(s):
    b = s.encode()
    return struct.pack(">B", len(b)) + b


class Wy:
    """Wyjście UGena (ugen, indeks) – można mnożyć, dodawać, odejmować, dzielić."""
    def __init__(self, ugen, idx):
        self.ugen, self.idx = ugen, idx

    @property
    def rate(self):
        return self.ugen.rate

    def _op(self, inny, kod, odwr=False):
        a, b = (inny, self) if odwr else (self, inny)
        return BinOp(kod, a, b)

    def __mul__(self, o): return self._op(o, 2)
    def __rmul__(self, o): return self._op(o, 2, True)
    def __add__(self, o): return self._op(o, 0)
    def __radd__(self, o): return self._op(o, 0, True)
    def __sub__(self, o): return self._op(o, 1)
    def __rsub__(self, o): return self._op(o, 1, True)
    def __truediv__(self, o): return self._op(o, 4)


class UGen:
    def __init__(self, nazwa, rate, wejscia, n_wy=1, special=0):
        self.nazwa, self.rate, self.wejscia, self.n_wy, self.special = nazwa, rate, list(wejscia), n_wy, special
        _BIEZACA._dodaj(self)
        self.wy = [Wy(self, i) for i in range(n_wy)]

    def __getitem__(self, i):
        return self.wy[i]

    # pojedyncze wyjście zachowuje się jak Wy
    def _jedno(self):
        return self.wy[0]

    def __mul__(self, o): return self._jedno() * o
    def __rmul__(self, o): return o * self._jedno() if not isinstance(o, (int, float)) else BinOp(2, o, self._jedno())
    def __add__(self, o): return self._jedno() + o
    def __radd__(self, o): return BinOp(0, o, self._jedno())
    def __sub__(self, o): return self._jedno() - o
    def __rsub__(self, o): return BinOp(1, o, self._jedno())
    def __truediv__(self, o): return self._jedno() / o


def _rate_of(x):
    if isinstance(x, (int, float)):
        return IR
    if isinstance(x, UGen):
        return x.rate
    return x.rate


def BinOp(kod, a, b):
    """BinaryOpUGen: 0 +, 1 -, 2 *, 4 /; tempo = maksimum temp wejść."""
    r = max(_rate_of(a), _rate_of(b))
    return UGen("BinaryOpUGen", r, [a, b], 1, kod)


class SynthDef:
    def __init__(self, nazwa, **parametry):
        self.nazwa, self.parametry = nazwa, parametry
        self.ugeny, self.stale = [], []

    def __enter__(self):
        global _BIEZACA
        _BIEZACA = self
        if self.parametry:
            self.ctl = UGen("Control", KR, [], len(self.parametry))
            for i, k in enumerate(self.parametry):
                setattr(self, k, self.ctl.wy[i])
        return self

    def __exit__(self, *a):
        global _BIEZACA
        _BIEZACA = None

    def _dodaj(self, u):
        self.ugeny.append(u)

    def _stala(self, v):
        v = float(v)
        if v not in self.stale:
            self.stale.append(v)
        return self.stale.index(v)

    def bajty(self):
        # najpierw zbierz stałe
        for u in self.ugeny:
            for w in u.wejscia:
                if isinstance(w, (int, float)):
                    self._stala(w)
        d = b"SCgf" + struct.pack(">iH", 2, 1) + _ps(self.nazwa)
        d += struct.pack(">i", len(self.stale)) + b"".join(struct.pack(">f", c) for c in self.stale)
        p = list(self.parametry.items())
        d += struct.pack(">i", len(p)) + b"".join(struct.pack(">f", float(v)) for _, v in p)
        d += struct.pack(">i", len(p)) + b"".join(_ps(k) + struct.pack(">i", i) for i, (k, _) in enumerate(p))
        d += struct.pack(">i", len(self.ugeny))
        for u in self.ugeny:
            d += _ps(u.nazwa) + struct.pack(">biih", u.rate, len(u.wejscia), u.n_wy, u.special)
            for w in u.wejscia:
                if isinstance(w, (int, float)):
                    d += struct.pack(">ii", -1, self._stala(w))
                else:
                    wy = w.wy[0] if isinstance(w, UGen) else w
                    d += struct.pack(">ii", self.ugeny.index(wy.ugen), wy.idx)
            d += b"".join(struct.pack(">b", u.rate) for _ in range(u.n_wy))
        d += struct.pack(">h", 0)          # brak wariantów
        return d


# --- najczęstsze UGeny (kolejność wejść jak w SuperCollider) ---
def SinOsc(freq=440, phase=0, rate=AR): return UGen("SinOsc", rate, [freq, phase])
def Saw(freq=440, rate=AR): return UGen("Saw", rate, [freq])
def Pulse(freq=440, width=0.5, rate=AR): return UGen("Pulse", rate, [freq, width])
def LFTri(freq=440, iphase=0, rate=AR): return UGen("LFTri", rate, [freq, iphase])
def WhiteNoise(rate=AR): return UGen("WhiteNoise", rate, [])
def PinkNoise(rate=AR): return UGen("PinkNoise", rate, [])
def LPF(x, freq=1000): return UGen("LPF", AR, [x, freq])
def HPF(x, freq=100): return UGen("HPF", AR, [x, freq])
def RLPF(x, freq=1000, rq=0.5): return UGen("RLPF", AR, [x, freq, rq])
def Line(start, end, dur, done=0, rate=KR): return UGen("Line", rate, [start, end, dur, done])
def XLine(start, end, dur, done=0, rate=KR): return UGen("XLine", rate, [start, end, dur, done])
def Pan2(x, pos=0, level=1): return UGen("Pan2", AR, [x, pos, level], 2)
def FreeVerb(x, mix=0.33, room=0.5, damp=0.5): return UGen("FreeVerb", AR, [x, mix, room, damp])
def CombN(x, maxdelay=0.2, delay=0.2, decay=1): return UGen("CombN", AR, [x, maxdelay, delay, decay])
def Out(bus, *kanaly): return UGen("Out", AR, [bus, *kanaly], 0)
def In(bus, n=1): return UGen("In", AR, [bus], n)
def PlayBuf(n, buf, rate=1, trig=1, start=0, loop=0, done=2):
    return UGen("PlayBuf", AR, [buf, rate, trig, start, loop, done], n)


def EnvGen(env, gate=1, level_scale=1, level_bias=0, time_scale=1, done=2, rate=KR, release_node=-99):
    """env: lista [poziom_start, (poziom, czas, krzywa), ...]; krzywa: 'lin', 'exp', 'sin' albo liczba.
    done=2 zwalnia syntezator po końcu obwiedni (nie trzeba /n_free).
    release_node=k: obwiednia zatrzymuje się po osiągnięciu węzła k, dopóki gate > 0 (nuta trzymana);
    gate=0 (/n_set węzeł "gate" 0.0) uruchamia dalsze odcinki (wybrzmienie)."""
    start, odc = env[0], env[1:]
    tab = [start, len(odc), release_node, -99]
    for poz, czas, krz in odc:
        if isinstance(krz, str):
            tab += [poz, czas, {"step": 0, "lin": 1, "exp": 2, "sin": 3, "welch": 4}[krz], 0]
        else:
            tab += [poz, czas, 5, krz]
    return UGen("EnvGen", rate, [gate, level_scale, level_bias, time_scale, done, *tab])


def perc(atak=0.01, zanik=1.0, poziom=1.0, krzywa=-4):
    """Obwiednia perkusyjna jak Env.perc."""
    return [0, (poziom, atak, krzywa), (0, zanik, krzywa)]


def asr(atak=0.01, poziom=1.0, wybrzmienie=0.5, krzywa=-4):
    """Obwiednia trzymana jak Env.asr – użyj z EnvGen(..., gate=sd.gate, release_node=1)."""
    return [0, (poziom, atak, krzywa), (0, wybrzmienie, krzywa)]


# --- partytura NRT ---
def _pad(b): return b + b"\0" * (-len(b) % 4)
def _s(s): return _pad(s.encode() + b"\0")


def msg(adres, *arg):
    tag, dane = ",", b""
    for a in arg:
        if isinstance(a, bytes):
            tag += "b"; dane += struct.pack(">i", len(a)) + _pad(a)
        elif isinstance(a, int):
            tag += "i"; dane += struct.pack(">i", a)
        elif isinstance(a, float):
            tag += "f"; dane += struct.pack(">f", a)
        else:
            tag += "s"; dane += _s(a)
    return _s(adres) + _s(tag) + dane


class Partytura:
    def __init__(self):
        self.zd = []            # (czas, [wiadomości])
        self.nr = 1000

    def dodaj(self, t, *m):
        self.zd.append((float(t), list(m)))

    def definicja(self, sd, t=0.0):
        self.dodaj(t, msg("/d_recv", sd.bajty()))

    def nuta(self, t, nazwa, akcja=1, **param):
        """Nowy syntezator w czasie t; zwraca numer węzła. akcja: 1 = na koniec grupy 0 (domyślnie),
        0 = na początek grupy 0. Kolejność węzłów = kolejność obliczeń: źródło musi być PRZED efektem,
        który czyta jego szynę – efekt dodawaj na koniec (1), źródła na początek (0)."""
        self.nr += 1
        a = []
        for k, v in param.items():
            a += [k, float(v)]
        self.dodaj(t, msg("/s_new", nazwa, self.nr, akcja, 0, *a))
        return self.nr

    def zapisz(self, plik, koniec):
        self.dodaj(koniec, msg("/c_set", 0, 0.0))          # ostatni pakiet wyznacza długość pliku
        out = b""
        for t, ms in sorted(self.zd, key=lambda z: z[0]):
            body = b"#bundle\0" + struct.pack(">Q", int(t * 2 ** 32) if t > 0 else 1)
            for m in ms:
                body += struct.pack(">i", len(m)) + m
            out += struct.pack(">i", len(body)) + body
        open(plik, "wb").write(out)


if __name__ == "__main__":
    # demo: piłokształtna z filtrem, obwiednią perkusyjną i panoramą – trzy nuty akordu
    with SynthDef("pila", freq=220.0, amp=0.2, pan=0.0) as sd:
        env = EnvGen(perc(0.01, 1.5), done=2)
        x = LPF(Saw(sd.freq), 1800) * env * sd.amp
        p = Pan2(x, sd.pan)
        Out(0, p[0], p[1])
    pt = Partytura()
    pt.definicja(sd)
    for i, (f, pan) in enumerate([(220, -0.5), (277.18, 0), (329.63, 0.5)]):
        pt.nuta(i * 0.25, "pila", freq=f, pan=pan)
    pt.zapisz(sys.argv[1] if len(sys.argv) > 1 else "demo.osc", 2.5)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
