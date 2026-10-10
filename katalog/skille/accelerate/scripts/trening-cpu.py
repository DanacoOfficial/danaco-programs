# skill: accelerate
# danaco-id: danaco-id-0030
# program: accelerate
# plik: scripts/trening-cpu.py
import torch
from accelerate import Accelerator

acc = Accelerator()
torch.manual_seed(0)
x = torch.randn(256, 4)
y = x @ torch.tensor([1.0, -2.0, 0.5, 3.0]) + 0.1
model = torch.nn.Linear(4, 1)
opt = torch.optim.SGD(model.parameters(), lr=0.1)
dane = torch.utils.data.DataLoader(torch.utils.data.TensorDataset(x, y), batch_size=32)
model, opt, dane = acc.prepare(model, opt, dane)
for epoka in range(30):
    for xb, yb in dane:
        strata = torch.nn.functional.mse_loss(model(xb).squeeze(-1), yb)
        acc.backward(strata)
        opt.step()
        opt.zero_grad()
srednia = acc.gather(strata.detach().reshape(1)).mean().item()
acc.print(f"procesy {acc.num_processes}, typ {acc.distributed_type}, strata {srednia:.4f}")
acc.save_state("stan")
acc.print("stan zapisany")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `accelerate` · danaco-id-0030 · plik `scripts/trening-cpu.py`
