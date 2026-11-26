"""Downloads hkunlp/instructor-xl and saves a bfloat16 safetensors copy in models/instructor-xl.

The published weights are one 5 GB float32 pickle file, and loading it needs the file plus
a converted copy in memory at once (about 7.5 GB). This converts it once, one tensor at a
time from a memory-mapped file, into a 2.5 GB file that later loads straight into memory."""
import shutil
from pathlib import Path

import torch
from huggingface_hub import snapshot_download
from safetensors.torch import save_file

OUT = Path(__file__).resolve().parent.parent / "models" / "instructor-xl"

if __name__ == "__main__":
    src = Path(snapshot_download("hkunlp/instructor-xl"))
    shutil.copytree(src, OUT, dirs_exist_ok=True,              # everything except the big weights file
                    ignore=lambda d, names: ["pytorch_model.bin"] if Path(d) == src else [])
    weights = torch.load(src / "pytorch_model.bin", map_location="cpu", weights_only=True)
    half = {}
    for name in list(weights):          # pop each float32 tensor so its memory is freed as we go
        half[name] = weights.pop(name).to(torch.bfloat16)
    save_file(half, OUT / "model.safetensors", metadata={"format": "pt"})
    print(f"wrote {OUT} ({(OUT / 'model.safetensors').stat().st_size / 1e9:.2f} GB)")
