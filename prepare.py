"""Export compact, text-free posting records after running build.py."""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path


def read(name):
    with open(f"companies/{name}.csv", encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


names = {r["industry_id"]: r["industry_name"] for r in read("industries")}
links = defaultdict(set)
for row in read("job_industries"):
    if row["industry_id"] in names:
        links[row["job_id"]].add(names[row["industry_id"]])

records = []
for role, ads in json.loads(Path("sample.json").read_text()).items():
    for date, company, title, hits, job in ads:
        if hits:
            group = hashlib.sha256(company.strip().lower().encode()).hexdigest()
            records.append([role, int(group, 16) % 5, sorted(hits), sorted(links[job])])
Path("records.json").write_text(json.dumps(records), encoding="utf8")
print(len(records), "eligible ads,", sum(bool(r[3]) for r in records), "with industry")

