"""Disjoint extension cohort. Keep descriptions and company keys local."""
import csv, re, hashlib, json
from pathlib import Path
from collections import Counter

csv.field_size_limit(10000000)
legacy = re.compile(r'\b(data analyst|data scientist|data engineer|business analyst|machine learning engineer|financial analyst|business intelligence analyst)s?\b',re.I)
patterns = {
    "DevOps Engineer":r"devops engineer",
    "Cloud Engineer":r"cloud engineer",
    "Security Analyst":r"(?:cyber ?|information )?security analyst",
    "Network Engineer":r"network engineer",
    "Database Administrator":r"database administrator",
    "Web Developer":r"web developer",
    "Frontend Developer":r"front[ -]?end (?:developer|engineer)",
    "Backend Developer":r"back[ -]?end (?:developer|engineer)",
    "Software Engineer":r"software (?:developer|engineer)",
    "Systems Administrator":r"systems? administrator",
    "Product Manager":r"product manager",
    "Project Manager":r"project manager",
    "Accountant":r"accountant",
    "Marketing Manager":r"marketing manager",
    "UX Designer":r"(?:ux|user experience) designer",
    "Graphic Designer":r"graphic designer",
}
rx = [(name,re.compile(r"\b(?:"+pat+r")s?\b",re.I)) for name,pat in patterns.items()]
def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()

excluded, names, ids = set(),set(),set()
pending = {}
with open("companies/postings.csv",encoding="utf-8-sig",newline="") as file:
    for row in csv.DictReader(file):
        title = row["title"]
        old = legacy.search(title)
        role = None if old else next((n for n,r in rx if r.search(title)),None)
        if not old and not role:
            continue
        ad = " ".join(row["description"].split())
        key = digest(ad.lower())
        name = row["company_name"].strip().casefold()
        cid = row["company_id"]
        if old:
            excluded.add(key)
            names.add(name)
            ids.add(cid)
        elif ad and name and cid:
            pending.setdefault(key,(role,name,cid,ad))
# Group aliases using connected components of names and IDs.
parent = {}
def root(x):
    while parent.setdefault(x,x)!=x:
        parent[x]=parent[parent[x]]
        x=parent[x]
    return x

for role,name,cid,ad in pending.values():
    parent[root("id:"+cid)] = root("name:"+name)
blocked = {root("name:"+n) for n in names} | {root("id:"+i) for i in ids}
cohort=[]
for key,(role,name,cid,ad) in pending.items():
    group = root("id:"+cid)
    if group in blocked or key in excluded:
        continue
    h = digest("SkillGraph-v3/"+group)
    cohort.append([role,h,key,ad])
Path("local_cohort.json").write_text(json.dumps(cohort),encoding="utf8")
print(len(cohort), Counter(r for r,*_ in cohort))
