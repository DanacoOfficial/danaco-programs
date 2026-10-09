"""ocena_aes.py PLIK... - Audiobox Aesthetics (Meta): PQ jakość produkcji, PC złożoność, CE przyjemność, CU użyteczność (skala ok. 1-10).
Pliki czyta soundfile i podaje tensor (torchaudio.load w tym środowisku wymaga brakującego torchcodec)."""
import sys, torch, soundfile as sf
from audiobox_aesthetics.infer import initialize_predictor
p = initialize_predictor('/danaco-nexus/danaco-programs/modele/ocena/audiobox-aesthetics/checkpoint.pt')
for f in sys.argv[1:]:
    x, sr = sf.read(f, always_2d=True, dtype='float32')
    r = p.forward([{'path': torch.from_numpy(x.T.copy()), 'sample_rate': sr}])[0]
    print(f, ' '.join(f'{k}={v:.2f}' for k, v in r.items()))
