# skill: python-awatar-fasterlp
# danaco-id: danaco-id-1157
# program: python-awatar-fasterlp
# plik: scripts/uruchom-cpu.py
"""Uruchamia run.py FasterLivePortrait na CPU: wyłącza sounddevice i podmienia wywołania torch.cuda."""
import runpy
import sys
import types

import torch

sys.modules["sounddevice"] = None
torch.cuda.current_device = lambda: "cpu"
torch.cuda.current_stream = lambda *a, **k: types.SimpleNamespace(cuda_stream=0)
PROGRAM = "/danaco-nexus/danaco-programs/wideo/awatary/fasterliveportrait/program"
sys.path.insert(0, PROGRAM)
sys.argv = [PROGRAM + "/run.py"] + sys.argv[1:]
runpy.run_path(PROGRAM + "/run.py", run_name="__main__")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-awatar-fasterlp` · danaco-id-1157 · plik `scripts/uruchom-cpu.py`
