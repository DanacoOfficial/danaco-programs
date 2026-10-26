# skill: python-awatar-fasterlp | danaco-id: danaco-id-1157 | program: python-awatar-fasterlp | plik: scripts/uruchom-cpu.py
"""Uruchamia run.py FasterLivePortrait na CPU: wyłącza sounddevice i podmienia wywołania torch.cuda.

Wpis sys.modules["sounddevice"] = None sprawia, że import tej biblioteki kończy się ImportError zamiast
szukania urządzeń audio. torch.cuda.current_device zwraca "cpu", a current_stream obiekt z cuda_stream=0.
Argumenty skryptu trafiają bez zmian do run.py z katalogu programu.
"""
import runpy
import sys
import types

import torch

sys.modules["sounddevice"] = None
torch.cuda.current_device = lambda: "cpu"
torch.cuda.current_stream = lambda *a, **k: types.SimpleNamespace(cuda_stream=0)
PROGRAM = "/danaco-nexus/danaco-programs/video/awatary/fasterliveportrait/program"
sys.path.insert(0, PROGRAM)
sys.argv = [PROGRAM + "/run.py"] + sys.argv[1:]
runpy.run_path(PROGRAM + "/run.py", run_name="__main__")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
