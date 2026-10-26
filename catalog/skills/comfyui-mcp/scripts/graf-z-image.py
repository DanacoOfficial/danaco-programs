# skill: comfyui-mcp
# danaco-id: danaco-id-0033
# program: comfyui-mcp
# plik: scripts/graf-z-image.py
import argparse
import json

p = argparse.ArgumentParser(description="Graf ComfyUI (format API) dla Z-Image-Turbo GGUF na CPU.")
p.add_argument("opis", help="opis obrazu po angielsku")
p.add_argument("--rozmiar", type=int, default=512)
p.add_argument("--kroki", type=int, default=8)
p.add_argument("--ziarno", type=int, default=42)
p.add_argument("--prefiks", default="zimage")
a = p.parse_args()
graf = {
    "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "z_image_turbo-Q8_0.gguf"}},
    "2": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3.0}},
    "3": {"class_type": "CLIPLoaderGGUF", "inputs": {"clip_name": "Qwen3-4B-Q8_0.gguf", "type": "lumina2"}},
    "4": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
    "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 0], "text": a.opis}},
    "6": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["5", 0]}},
    "7": {"class_type": "EmptySD3LatentImage", "inputs": {"width": a.rozmiar, "height": a.rozmiar, "batch_size": 1}},
    "8": {"class_type": "KSampler", "inputs": {"model": ["2", 0], "positive": ["5", 0], "negative": ["6", 0],
                                               "latent_image": ["7", 0], "seed": a.ziarno, "steps": a.kroki, "cfg": 1.0,
                                               "sampler_name": "res_multistep", "scheduler": "simple", "denoise": 1.0}},
    "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["4", 0]}},
    "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": a.prefiks}},
}
print(json.dumps({"action": "enqueue", "workflow": graf}, ensure_ascii=False))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `comfyui-mcp` · danaco-id-0033 · plik `scripts/graf-z-image.py`
