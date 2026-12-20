"""Extension cohort explorer. Only uses prepared, text-free exports."""
import csv, json
from collections import Counter, defaultdict
from pathlib import Path
import streamlit as st
from ranker import predict
from engine import graph, portfolios

def render():
    model=json.loads(Path("model_v3.json").read_text())
    report=json.loads(Path("summary_v3.json").read_text())
    roles=model["roles"]
    tools=sorted({t for item in roles.values() for a,_ in item["rows"] for t in a})
    with st.sidebar:
        st.title("SkillGraph")
        st.caption("NEW OCCUPATIONS  /  RESEARCH")
        role=st.selectbox("Target occupation",list(roles),index=list(roles).index("Software Engineer"))
        known=set(st.multiselect("Tools you already use",tools,default=["SQL","Python"]))
        k=st.slider("Maximum new tools",1,3,3)
        st.caption("The shortlist uses development ads only. Employers reserved for testing stay out of recommendations.")
    info=roles[role]
    rows=info["rows"]
    st.caption(f"{role.upper()}   /   {len(rows)} OF {info['total']} DEVELOPMENT ADS MENTION TRACKED TOOLS")
    st.title("Testing on unseen employers")
    st.write("See how the methods performed across 16 occupations. Use the sidebar to explore examples in Shortlist and Inferred tasks.")
    results,shortlist,tasks=st.tabs(["Test results","Shortlist","Inferred tasks"])
    with shortlist:
        if len(rows)<30:
            st.warning("Fewer than 30 eligible training ads. Treat the ordering as exploratory.")
        full=portfolios([a for a,_ in rows],known,k)[2]["Coverage"]
        methods={"Full coverage":full, **predict(rows,known,k,model["weights"])}
        selected=st.radio("Ranking method",list(methods),index=0,horizontal=True)
        choice=set(methods[selected])
        gaps=[set(a)-known for a,_ in rows]
        start=sum(not g for g in gaps)
        def gain(c):
            return sum(bool(g) and g<=set(c) for g in gaps)
        if selected == "Full coverage":
            choice=set().union(*(g for g in gaps if g<=choice))
            if not choice:
                st.info("No extra complete match fits this budget.")
        with st.container(border=True):
            st.caption("TOOL SET  /  NO LEARNING ORDER IMPLIED")
            st.header(" + ".join(sorted(choice)) or "No additional shortlist")
            a,b,c=st.columns(3)
            a.metric("Already covered",start)
            b.metric("Additional ads",gain(choice))
            c.metric("Total covered",f"{start+gain(choice)} / {len(rows)}")
            st.caption("An ad counts only when all its tracked tool mentions are covered. Mentions may be optional. This does not measure eligibility.")
        st.table([{"Method":m,"Proposed tools":" + ".join(v) or "None","Additional ads":gain(v)} for m,v in methods.items()])
        st.caption("The full coverage headline omits unused slots. Full coverage searches all detected tools. The other methods consider up to 12 common missing tools. Coverage (12) maximizes complete matches in that smaller pool. Rank only learns from tool counts. Rank + text also weights ads by similarity to typical role descriptions.")
        if choice:
            nodes,edges=graph([a for a,_ in rows])
            st.subheader("Evidence for each tool")
            for t in sorted(choice):
                nearby=[f"{b if a==t else a} ({n})" for (a,b),n in edges.most_common() if t in (a,b)][:3]
                st.write(f"**{t}** appears in {nodes[t]} ads. Frequent neighbors include " + ", ".join(nearby) + "." if nearby else f"**{t}** appears in {nodes[t]} ads without other tracked tools.")
    with tasks:
        st.subheader("What work appears in these descriptions?")
        n=sum(v for _,v in info["topics"])
        st.write(f"MiniLM assigned one candidate task to {n} of {info['total']} development ads. The remaining ads fell below the similarity cutoff.")
        for name,count in info["topics"][:8]:
            st.progress(count/info["total"],text=f"{name} · {count} ads")
            st.caption(model["tasks"][name])
        st.info("These descriptions are reference phrases written for this study. The assignments are unverified guesses based on one excerpt per ad. They do not count toward tool coverage.")
    with results:
        st.subheader("Did text features improve the ranking?")
        st.write(f"{report['eligible']} eligible ads from {report['test_groups']} employer groups. Each ad was scored for four fixed profiles at three budgets. Sidebar choices do not change this test.")
        totals=report["totals"]
        st.table([{"Method":m,"Additional matches":v,"Against popularity":v-totals["Frequency"]} for m,v in sorted(totals.items(),key=lambda z:-z[1])])
        st.caption("Full coverage searches all observed tools. The other methods use the same 12-tool candidate limit. Totals count repeated scenarios.")
        for m in ("Frequency","Rank only"):
            diff,lo,hi=report["intervals"][m]
            st.write(f"Rank + text versus {m} **{diff:+d}** matches, with an approximate 95% employer bootstrap interval from {lo:+d} to {hi:+d}.")
        st.caption("Employer groups were held out within the same historical source. Intervals exclude model refitting. Results do not demonstrate current hiring outcomes.")
        diff,lo,hi=report["secondary"]
        st.write(f"Full coverage gained **{diff:+d}** matches over popularity. The secondary comparison has an approximate interval of {lo:+d} to {hi:+d}.")
        by_role=defaultdict(Counter)
        by_budget=defaultdict(Counter)
        with open("holdout.csv",encoding="utf8") as file:
            for row in csv.DictReader(file):
                for group,key in ((by_role,"Role"),(by_budget,"Budget")):
                    group[row[key]][row["Method"]]+=int(row["Gain"])
        with st.expander("Where did the gain come from?"):
            st.write("Software Engineer accounts for 61 of the 86 extra matches. Across profiles, the one-tool budget favored popularity.")
            for group,label in ((by_budget,"Tool budget"),(by_role,"Role")):
                st.table([{label:key,"Full coverage":c["Full coverage"],"Popularity":c["Frequency"],
                           "Difference":c["Full coverage"]-c["Frequency"]} for key,c in sorted(group.items())])
        with st.expander("How sensitive is the result?"):
            checks=json.loads(Path("robustness.json").read_text())
            probe=json.loads(Path("probe4.json").read_text())
            st.write("Without Software Engineer the lead shrank to 25 matches. Its interval includes zero, so the remaining roles provide weaker evidence.")
            cases=[{"Check":name,"Ads":row["ads"],"Gain vs popularity":row["difference"],
                    "95% interval":f"{row['interval'][0]:+d} to {row['interval'][1]:+d}"}
                   for name,row in checks.items() if name!="task_counts"]
            cases.append({"Check":"Three rule changes","Ads":probe["results"]["eligible"],
                          "Gain vs popularity":probe["delta"],"95% interval":f"{probe['interval'][0]:+d} to {probe['interval'][1]:+d}"})
            st.table(cases)
            st.caption("Exploratory reruns on the same split. The three changes address Excel, standalone JS and a figurative use of Spark. The original recommendations remain unchanged.")
            st.write("How many of the 868 held-out descriptions receive a task label?")
            st.table([{"Cosine cutoff":t,"Labeled ads":n} for t,n in checks["task_counts"].items()])
            st.caption("Changing the cutoff affects labeling volume. Independent accuracy review is pending.")
        st.download_button("Download all holdout results",Path("holdout.csv").read_bytes(),"holdout.csv","text/csv")

