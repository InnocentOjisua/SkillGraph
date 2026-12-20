"""Replay the offline builders in an isolated folder and compare served data."""
from pathlib import Path
import os, runpy, tempfile, shutil, json
from unittest.mock import patch

root=Path(__file__).resolve().parent
original_open=open

def csv_open(path,*args,**kw):
    if isinstance(path,str) and path.startswith("companies/"):
        path=root/path
    return original_open(path,*args,**kw)

def compare(name):
    assert json.loads(Path(name).read_text(encoding="utf8"))==json.loads((root/name).read_text(encoding="utf8")), name
    print("Verified",name,flush=True)

def run(scores_only=False):
    cwd=Path.cwd()
    with tempfile.TemporaryDirectory(dir=root) as folder:
        try:
            os.chdir(folder)
            for name in ("template.html","anchors.npy","local_train.npz","local_test.npz"):
                shutil.copyfile(root/name,name)
            steps = [
                ("build",["sample.json"]), ("prepare",["records.json"]),
                ("expand",["local_cohort.json"]), ("labels_v3",["local_train.json","local_test.json"]),
                ("fit_v3",["model_v3.json"]), ("evaluate_v3",["summary_v3.json"])]
            if scores_only:
                for name in ("local_train.json","local_test.json","model_v3.json"):
                    shutil.copyfile(root/name,name)
                steps=steps[-1:]
            for script,outputs in steps:
                with patch("builtins.open",csv_open):
                    runpy.run_path(str(root/(script+".py")),run_name="__main__")
                for out in outputs:
                    compare(out)
            assert Path("holdout.csv").read_bytes()==(root/"holdout.csv").read_bytes()
            print("Verified holdout.csv")
        finally:
            os.chdir(cwd)

if __name__=="__main__":
    import sys
    run("--scores-only" in sys.argv)

