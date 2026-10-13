# skill: torchfrtrace | danaco-id: danaco-id-0050 | program: torchfrtrace | plik: scripts/proba-zrzutu.py
"""Próbny trening rozproszony (gloo) zapisujący zrzut flight recordera każdego procesu do KATALOG_SLADOW/slad_RANK.

Każdy proces wykonuje trzy all_reduce w grupie "trening". Z flagą --niezgodnosc proces 0 wysyła jeszcze
jedno all_reduce, którego pozostałe nie wykonują, więc torchfrtrace ma niedopasowaną operację do wykrycia.
Uruchamiany przez torchrun; KATALOG_SLADOW domyślnie "slady".
"""
import os
import sys

import torch
import torch.distributed as dist
from torch._C._distributed_c10d import _dump_fr_trace

katalog = os.environ.get("KATALOG_SLADOW", "slady")
dist.init_process_group(backend="gloo")
rank = dist.get_rank()
grupa = dist.new_group(list(range(dist.get_world_size())), group_desc="trening")
tensor = torch.ones(4)
for _ in range(3):
    dist.all_reduce(tensor, group=grupa)
if rank == 0 and "--niezgodnosc" in sys.argv:
    dist.all_reduce(torch.ones(4), group=grupa, async_op=True)
os.makedirs(katalog, exist_ok=True)
with open(f"{katalog}/slad_{rank}", "wb") as f:
    f.write(_dump_fr_trace())
print(f"rank {rank}: zrzut zapisany")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
