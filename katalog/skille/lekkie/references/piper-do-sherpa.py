import json, onnx, sys
src, cfg, dst = sys.argv[1:4]
m = onnx.load(src); c = json.load(open(cfg))
meta = {"model_type": "vits", "comment": "piper", "language": c["language"]["name_english"],
        "voice": c["espeak"]["voice"], "has_espeak": "1", "n_speakers": str(c.get("num_speakers", 1)),
        "sample_rate": str(c["audio"]["sample_rate"])}
for k, v in meta.items():
    e = m.metadata_props.add(); e.key = k; e.value = v
onnx.save(m, dst); print(meta)
