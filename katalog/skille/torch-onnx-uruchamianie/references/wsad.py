"""wsad.py MODEL.onnx N_OBRAZOW WATKI - część wsadu na proces wg RANK/WORLD_SIZE (torchrun) albo całość (bez torchrun)."""
import os, sys, time, numpy as np, onnxruntime as ort
M, N, W = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
r, ws = int(os.environ.get('RANK', 0)), int(os.environ.get('WORLD_SIZE', 1))
o = ort.SessionOptions(); o.intra_op_num_threads = W; o.inter_op_num_threads = 1
s = ort.InferenceSession(M, o, providers=['CPUExecutionProvider'])
i = s.get_inputs()[0]; x = np.random.rand(*[d if isinstance(d, int) else 1 for d in i.shape]).astype(np.float32)
moje = range(r, N, ws); t = time.perf_counter()
for _ in moje: s.run(None, {i.name: x})
print(f'rank {r}: {len(moje)} obrazów, {time.perf_counter()-t:.1f} s', flush=True)
