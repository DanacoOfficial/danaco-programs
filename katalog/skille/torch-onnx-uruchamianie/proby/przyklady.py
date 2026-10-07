import torch, torch.distributed as dist, os
dist.init_process_group(backend="gloo")
rank = dist.get_rank()
world = dist.get_world_size()
tensor = torch.tensor([float(rank + 1)])
dist.all_reduce(tensor, op=dist.ReduceOp.SUM)
print(f"rank={rank} world={world} suma_all_reduce={tensor.item()}")
dist.destroy_process_group()
import os, torch
print(f"OMP_NUM_THREADS={os.environ.get('OMP_NUM_THREADS')}, torch.get_num_threads()={torch.get_num_threads()}")
