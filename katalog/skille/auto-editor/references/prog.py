"""prog.py NAGRANIE - proponuje --edit audio:threshold dla auto-editor: między poziomem tła a mowy (względem szczytu pliku)."""
import sys, subprocess, numpy as np
r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.abs(np.frombuffer(r, np.float32)); w = 400                       # okna 25 ms (auto-editor liczy szczyt w klatce)
p = x[: len(x) // w * w].reshape(-1, w).max(1) / x.max()
tlo, mowa = np.percentile(p, 10), np.percentile(p, 60)
print(f'tło {tlo:.3f}, mowa {mowa:.3f} szczytu; proponowany próg {np.sqrt(tlo * mowa):.3f} (średnia geometryczna)')
