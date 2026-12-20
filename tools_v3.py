"""Versioned tool labels for the extension cohort."""
import re
ALIASES = {
    "SQL":r"SQL|MySQL|PostgreSQL|T-SQL", "Power BI":"Power ?BI",
    "Excel":r"(?:Microsoft |MS )?Excel(?! (?:in|at|as|with|within))",
    "Spark":"(?:Py)?Spark","scikit-learn":"scikit[ -]learn|sklearn",
    "AWS":"AWS|Amazon Web Services","GCP":"GCP|Google Cloud",
    "React":r"React(?:\.?js)?(?! to\b)","Node.js":r"Node\.?js",
    "C++":r"C\+\+", "C#":"C#", ".NET":r"\.NET",
    "Active Directory":"Active Directory","Google Analytics":"Google Analytics",
    "After Effects":"After Effects","REST API":r"REST(?:ful)? APIs?",
    "Illustrator":r"(?:Adobe )?Illustrator","MS Project":"(?:MS|Microsoft) Project",
}
for name in ("dbt Python Tableau SAS Snowflake Azure Airflow Hadoop Databricks Java Scala "
             "Docker Kubernetes TensorFlow PyTorch Looker Alteryx Pandas NumPy Kafka Redshift "
             "BigQuery MATLAB Jira Salesforce SAP JavaScript TypeScript HTML CSS Angular Vue "
             "Git GitHub Jenkins Linux Unix Ansible Terraform VMware Cisco PowerShell Bash "
             "MongoDB Redis Oracle QuickBooks NetSuite Workday PowerPoint SharePoint Visio "
             "Figma Photoshop InDesign WordPress HubSpot PHP Ruby Django Splunk ServiceNow "
             "Confluence Asana AutoCAD Revit Primavera").split():
    ALIASES[name]=name
NAMES=list(ALIASES)
RX=re.compile(r"(?<!\w)(?:"+"|".join(f"(?P<t{i}>{p})" for i,p in enumerate(ALIASES.values()))+r")(?!\w)",re.I)
def detect(text):
    return sorted({NAMES[int(m.lastgroup[1:])] for m in RX.finditer(text)})

