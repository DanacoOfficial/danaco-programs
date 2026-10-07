#!/usr/bin/env python3
"""Zbadaj model na dysku BEZ wczytywania wag: architektura, liczba parametrów, typy danych,
szacunek pamięci, licencja z karty. Obsługuje katalog (config.json + *.safetensors, README.md),
pojedynczy plik .safetensors i .gguf. Tylko biblioteka standardowa.
Użycie: python3 zbadaj-model.py ŚCIEŻKA [ŚCIEŻKA ...]"""
import json, os, re, struct, sys, glob

BAJTY = {'F64': 8, 'F32': 4, 'F16': 2, 'BF16': 2, 'I64': 8, 'I32': 4, 'I16': 2, 'I8': 1, 'U8': 1,
         'BOOL': 1, 'F8_E4M3': 1, 'F8_E5M2': 1}

def safetensors_naglowek(p):
    with open(p, 'rb') as f:
        n = struct.unpack('<Q', f.read(8))[0]
        return json.loads(f.read(n))

def safetensors(pliki):
    typy = {}
    for p in pliki:
        for k, v in safetensors_naglowek(p).items():
            if k == '__metadata__':
                continue
            n = 1
            for d in v['shape']:
                n *= d
            typy[v['dtype']] = typy.get(v['dtype'], 0) + n
    return typy

def gguf(p):
    T = {0: '<B', 1: '<b', 2: '<H', 3: '<h', 4: '<I', 5: '<i', 6: '<f', 7: '<?', 10: '<Q', 11: '<q', 12: '<d'}
    with open(p, 'rb') as f:
        if f.read(4) != b'GGUF':
            raise ValueError('to nie GGUF')
        wer, nt, nkv = struct.unpack('<IQQ', f.read(20))
        def s():
            return f.read(struct.unpack('<Q', f.read(8))[0]).decode('utf-8', 'replace')
        def wartosc(t):
            if t == 8:
                return s()
            if t == 9:
                tt, n = struct.unpack('<IQ', f.read(12))
                if tt == 8:
                    for _ in range(n):
                        f.seek(struct.unpack('<Q', f.read(8))[0], 1)
                else:
                    f.seek(struct.calcsize(T[tt]) * n, 1)
                return f'[tablica {n}]'
            fmt = T[t]
            return struct.unpack(fmt, f.read(struct.calcsize(fmt)))[0]
        kv = {}
        for _ in range(nkv):
            k = s(); t = struct.unpack('<I', f.read(4))[0]; kv[k] = wartosc(t)
        par = 0
        for _ in range(nt):
            s(); nd = struct.unpack('<I', f.read(4))[0]
            wym = struct.unpack('<' + 'Q' * nd, f.read(8 * nd)); f.read(12)
            n = 1
            for d in wym:
                n *= d
            par += n
    return wer, nt, kv, par

def licencja(katalog):
    r = os.path.join(katalog, 'README.md')
    if os.path.exists(r):
        m = re.search(r'^license:\s*(.+)$', open(r, encoding='utf-8', errors='replace').read(4000), re.M)
        if m:
            return m.group(1).strip()
    for n in ('LICENSE', 'LICENSE.md', 'LICENSE.txt'):
        if os.path.exists(os.path.join(katalog, n)):
            return f'plik {n} (przeczytaj)'
    return 'brak informacji – nie zakładaj licencji'

def gb(x):
    return f'{x / 1e9:.2f} GB'

def raport(sciezka):
    print(f'== {sciezka}')
    if sciezka.endswith('.gguf'):
        wer, nt, kv, par = gguf(sciezka)
        print(f'GGUF v{wer}, tensorów {nt}, parametrów {par / 1e9:.2f} mld, plik {gb(os.path.getsize(sciezka))}')
        for k in ('general.architecture', 'general.name', 'general.file_type', 'general.license',
                  'general.quantization_version'):
            if k in kv:
                print(f'  {k} = {kv[k]}')
        arch = kv.get('general.architecture', '')
        for k in (f'{arch}.context_length', f'{arch}.block_count', f'{arch}.embedding_length'):
            if k in kv:
                print(f'  {k} = {kv[k]}')
        print(f'  bitów na parametr ≈ {8 * os.path.getsize(sciezka) / max(par, 1):.2f}')
        return
    if os.path.isdir(sciezka):
        pliki = sorted(glob.glob(os.path.join(sciezka, '*.safetensors')))
        cfg = os.path.join(sciezka, 'config.json')
        if os.path.exists(cfg):
            c = json.load(open(cfg))
            print(f"  model_type={c.get('model_type')} architectures={c.get('architectures')} "
                  f"torch_dtype={c.get('torch_dtype') or c.get('dtype')}")
            for k in ('max_position_embeddings', 'hidden_size', 'num_hidden_layers', 'vocab_size'):
                if k in c:
                    print(f'  {k}={c[k]}')
        print(f'  licencja: {licencja(sciezka)}')
    else:
        pliki = [sciezka]
    if not pliki:
        print('  brak *.safetensors (inne formaty: .bin/.pt/.onnx – licz z rozmiaru plików)')
        return
    typy = safetensors(pliki)
    razem = sum(typy.values())
    bajty = sum(n * BAJTY.get(t, 2) for t, n in typy.items())
    print(f'  pliki safetensors: {len(pliki)}, parametrów {razem / 1e9:.3f} mld, typy {typy}')
    print(f'  wagi w obecnej postaci: {gb(bajty)}; fp16/bf16: {gb(razem * 2)}; int8: {gb(razem)}; '
          f'4 bit: {gb(razem * 0.5625)}')

for a in sys.argv[1:]:
    try:
        raport(a)
    except Exception as e:
        print(f'  błąd: {e}')
