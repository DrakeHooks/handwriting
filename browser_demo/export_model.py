"""Export only inference tensors from the original checkpoint into a private QA artifact."""
from pathlib import Path
import ast
import json
import re
import shutil
import sys
import numpy as np
import tensorflow as tf

root = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
src = root / "handwriting_synthesis"
tree = ast.parse((src / "drawing/operations.py").read_text(encoding="utf-8"))
alphabet = next(ast.literal_eval(n.value) for n in tree.body
                if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "alphabet" for t in n.targets))
checkpoint = tf.train.latest_checkpoint(str(src / "model/checkpoint"))
if not checkpoint:
    raise RuntimeError("No bundled model checkpoint")
weights = tf.train.load_checkpoint(checkpoint)
shapes = weights.get_variable_to_shape_map()
h, a, g = 400, 10, 20
layers = sorted((k[:-7] for k in shapes if re.fullmatch(r"rnn/LSTMAttentionCell/lstm_cell(?:_\d+)?/kernel", k)),
                key=lambda k: int(re.search(r"_(\d+)$", k)[1]) if re.search(r"_(\d+)$", k) else 0)
if len(layers) != 3:
    raise RuntimeError(f"Unexpected recurrent layer count: {len(layers)}")
names = [
    (layers[0], "kernel", "bias", len(alphabet) + 3 + h, 4 * h),
    (layers[1], "kernel", "bias", len(alphabet) + 3 + 2 * h, 4 * h),
    (layers[2], "kernel", "bias", len(alphabet) + 3 + 2 * h, 4 * h),
    ("rnn/LSTMAttentionCell/attention", "weights", "biases", len(alphabet) + 3 + h, 3 * a),
    ("rnn/gmm", "weights", "biases", h, 6 * g + 1),
]
layout = []
with (out / "weights.bin").open("wb") as stream:
    for prefix, kernel, bias, in_size, out_size in names:
        matrix = weights.get_tensor(f"{prefix}/{kernel}")
        offsets = weights.get_tensor(f"{prefix}/{bias}")
        if matrix.shape != (in_size, out_size) or offsets.shape != (out_size,):
            raise RuntimeError(f"Shape mismatch: {prefix}: {matrix.shape}, {offsets.shape}")
        if not np.isfinite(matrix).all() or not np.isfinite(offsets).all():
            raise RuntimeError(f"Nonfinite tensor: {prefix}")
        stream.write(matrix.T.astype("<f4").tobytes())
        stream.write(offsets.astype("<f4").tobytes())
        layout.append([in_size, out_size])
(out / "model.json").write_text(json.dumps(dict(alphabet=alphabet, recurrent=h, attention=a, mixtures=g,
                                              layout=layout)), encoding="utf-8")
for name in ("index.html", "app.mjs", "worker.mjs", "engine.mjs"):
    shutil.copyfile(root / "browser_demo" / name, out / name)
(out / "static").mkdir(exist_ok=True)
for name in ("favicon.ico", "pop.png"):
    shutil.copyfile(root / "static" / name, out / "static" / name)
(out / ".nojekyll").touch()
