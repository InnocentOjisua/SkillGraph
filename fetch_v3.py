"""Download only the two pinned model artifacts. Do not upload source data."""
from urllib.request import urlopen
from pathlib import Path
import hashlib
base="https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/1110a243fdf4706b3f48f1d95db1a4f5529b4d41/"
for path,name,expected in [
    ("tokenizer.json","tokenizer.json","be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037"),
    ("onnx/model_quint8_avx2.onnx","minilm.onnx","b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21")]:
    with urlopen(base+path,timeout=120) as response:
        data=response.read()
    if hashlib.sha256(data).hexdigest()!=expected:
        raise ValueError("Unexpected model file: "+name)
    Path(name).write_bytes(data)

