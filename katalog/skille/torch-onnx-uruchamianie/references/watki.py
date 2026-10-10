"""watki.py MODEL.onnx [n_iter] - opóźnienie (ms) i przepustowość wg liczby wątków intra-op; wejście losowe o wymiarach z modelu (dynamiczne -> 1 lub 512)."""
import sys, time, numpy as np, onnxruntime as ort
M = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 20
def wejscia(s):
    d = {}
    for i in s.get_inputs():
        ksz = [x if isinstance(x, int) else (1 if k == 0 else 512) for k, x in enumerate(i.shape)]
        typ = np.float32 if 'float' in i.type else np.int64
        d[i.name] = np.random.rand(*ksz).astype(typ)
    return d
for w in (1, 2, 4, 8, 16):
    o = ort.SessionOptions(); o.intra_op_num_threads = w; o.inter_op_num_threads = 1
    s = ort.InferenceSession(M, o, providers=['CPUExecutionProvider']); x = wejscia(s)
    s.run(None, x)                      # rozgrzewka
    t = []
    for _ in range(N):
        a = time.perf_counter(); s.run(None, x); t.append((time.perf_counter() - a) * 1000)
    t = np.array(t)
    print(f'watki {w:2d}: mediana {np.median(t):7.1f} ms  p95 {np.percentile(t,95):7.1f} ms  -> {1000/np.median(t):6.1f} wyw./s, na watek {1000/np.median(t)/w:5.1f}')
