"""Embed task-rich excerpts with a pinned MiniLM model, locally."""
import json, re, hashlib
from pathlib import Path
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

TASKS = {
"Financial reporting":"Prepare financial statements, reconciliations and general ledger accounts",
"Audit":"Examine accounting records for audit controls and regulatory compliance",
"Project planning":"Manage project timelines budgets resources and delivery milestones",
"Vendor management":"Negotiate contracts with suppliers and manage vendor relationships",
"Product strategy":"Define product roadmap and prioritize features based on customer needs",
"Market research":"Analyze competitors and customer behavior to identify market opportunities",
"Digital marketing":"Optimize digital advertising campaigns social media and search performance",
"Graphic design":"Create visual designs illustrations and branding assets",
"UX research":"Conduct usability testing and interviews with users to inform design",
"Interface design":"Design wireframes prototypes and user interfaces for applications",
"Web development":"Build responsive web applications and interactive frontend components",
"API development":"Develop backend services and REST APIs to integrate applications",
"Software testing":"Write automated unit and integration tests to verify software quality",
"Cloud infrastructure":"Deploy and manage infrastructure in cloud environments",
"Delivery automation":"Automate software build and deployment pipelines with CI/CD",
"Network administration":"Configure and troubleshoot network switches routers and firewalls",
"Security monitoring":"Investigate security alerts threats vulnerabilities and incident response",
"Database administration":"Manage database backups and tune database queries for performance",
"Systems support":"Troubleshoot server operating systems and support users",
"Data analysis":"Analyze data and build dashboards to communicate insights",
}
def excerpt(ad):
    # Choose one task-rich passage, never append role or tool labels.
    parts = re.split(r"(?<=[.!?])\s+|[•●]", ad)
    verbs = r"\b(?:develop|manage|design|implement|build|support|create|deploy|analy[sz]e|prepare|maintain|monitor|conduct|configure|lead|write|review|plan|coordinate|troubleshoot|test|optimize|ensure)\w*\b"
    best = max(parts, key=lambda p: len(re.findall(verbs,p[:500],re.I)) + min(len(p),200)/250)
    i = ad.find(best)
    return ad[i:i+700]

def embed(texts):
    for file,h in [("minilm.onnx","b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21"),
                   ("tokenizer.json","be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037")]:
        assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==h
    tok = Tokenizer.from_file("tokenizer.json").compile()
    opts = ort.SessionOptions()
    opts.intra_op_num_threads=3
    session=ort.InferenceSession("minilm.onnx",opts,providers=["CPUExecutionProvider"])
    vectors=[]
    for start in range(0,len(texts),16):
        batch=tok.encode_batch(texts[start:start+16])
        ids=np.array([b.ids for b in batch],dtype=np.int64)[:,:96].copy()
        mask=(ids!=0).astype(np.int64)
        ids[:,-1]=np.where(ids[:,-1]!=0,102,0)
        outputs=session.run(None,{"input_ids":ids,"attention_mask":mask,"token_type_ids":np.zeros_like(ids)})[0]
        pooled=(outputs*mask[:,:,None]).sum(1)
        vectors.append(pooled/np.linalg.norm(pooled,axis=1,keepdims=True))
        if start%512==0: print(start,len(texts),flush=True)
    return np.vstack(vectors).astype(np.float32)

if __name__=="__main__":
    rows=json.loads(Path("local_cohort.json").read_text())
    # Reserve one fifth of groups. Run partitions separately for dynamic quantization.
    for split in ("train","test"):
        selected=[(k,excerpt(ad)) for _,g,k,ad in rows if (int(g,16)%5==0)==(split=="test")]
        vec=embed(list(TASKS.values())) if split=="train" else np.load("anchors.npy")
        if split=="train": np.save("anchors.npy",vec)
        docs=embed([s for _,s in selected])
        np.savez("local_"+split+".npz", keys=[k for k,_ in selected], vectors=docs)
        print(split,docs.shape,flush=True)

