"""Cache local labels. No text or employer key goes into public artifacts."""
from pathlib import Path
import json
from tools_v3 import detect
source=json.loads(Path("local_cohort.json").read_text())
for split in ("train","test"):
    rows=[[role,g,k,detect(ad)] for role,g,k,ad in source if (int(g,16)%5==0)==(split=="test")]
    Path("local_"+split+".json").write_text(json.dumps(rows),encoding="utf8")
    if split=="train":
        print(len(rows),sum(bool(a) for *_,a in rows))

