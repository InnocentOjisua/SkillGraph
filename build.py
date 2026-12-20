import csv,re,json,datetime,hashlib
from pathlib import Path
csv.field_size_limit(10000000)
roles=re.compile(r'\b(data analyst|data scientist|data engineer|business analyst|machine learning engineer|financial analyst|business intelligence analyst)s?\b',re.I)
terms={'SQL':r'SQL|MySQL|PostgreSQL|T-SQL','Power BI':'Power ?BI','Excel':r'(?:Microsoft |MS )?Excel(?! (?:in|at|as|with|within))','Spark':'(?:Py)?Spark','scikit-learn':'scikit[ -]learn|sklearn','AWS':'AWS|Amazon Web Services','GCP':'GCP|Google Cloud','dbt':'dbt'}
for t in 'Python Tableau SAS Snowflake Azure Airflow Hadoop Databricks Java Scala Docker Kubernetes TensorFlow PyTorch Looker Alteryx Pandas NumPy Kafka Redshift BigQuery MATLAB Jira Salesforce SAP'.split(): terms[t]=t
pattern=re.compile(r'\b(?:'+'|'.join(f'(?P<t{i}>{p})' for i,p in enumerate(terms.values()))+r')\b',re.I)
names=list(terms)
rows={}
seen=set()
with open('companies/postings.csv',encoding='utf-8-sig',newline='') as f:
 for x in csv.DictReader(f):
    m=roles.search(x['title'])
    if not m: continue
    d=' '.join(x['description'].split())
    if not d: continue
    key=hashlib.sha256(d.lower().encode()).digest()
    if key in seen: continue
    seen.add(key)
    hits={}
    for h in pattern.finditer(d):
        hits.setdefault(names[int(h.lastgroup[1:])],d[max(0,h.start()-65):h.end()+85])
    day=datetime.datetime.fromtimestamp(float(x['listed_time'])/1000,datetime.timezone.utc).date().isoformat()
    rows.setdefault(m[1].title(),[]).append([day,x['company_name'],x['title'],hits,x['job_id']])
for k,a in rows.items():
 a.sort(key=lambda r:r[0])
 print(k,len(a),sum(bool(r[3]) for r in a),a[0][0],a[-1][0])
Path('sample.json').write_text(json.dumps(rows),encoding='utf8')
Path('Compass.html').write_text(Path('template.html').read_text(encoding='utf-8-sig').replace('__DATA__',json.dumps(rows).replace('<',r'\u003c')),encoding='utf8')
