"""SkillGraph Streamlit entry point."""
import csv
from collections import Counter
from pathlib import Path
import streamlit as st
from engine import graph, gain, load, portfolios, alternatives

st.set_page_config(page_title="SkillGraph", page_icon="🌱", layout="centered")
from navigation import navigation, overview

page = navigation()
if page == "planner":
    from planner import render
    render()
    st.stop()
if page == "market":
    from analysis_view import render
    render()
    st.stop()
if page == "research":
    overview()
    st.stop()
if page == "holdout":
    from lab import render
    render()
    st.stop()
records = load()
roles = sorted({r[0] for r in records})
tools = sorted({t for _, _, ad, _ in records for t in ad})
with st.sidebar:
    st.title("SkillGraph")
    st.caption("LINKEDIN POSTINGS  /  APR 2024")
    role = st.selectbox("Target occupation", roles, index=roles.index("Data Engineer"))
    subset = [r for r in records if r[0] == role]
    sectors = Counter(s for r in subset for s in r[3])
    sector = st.selectbox("Industry", ["All industries"] + sorted(sectors),
                          format_func=lambda s: f"{s} ({sectors[s]})" if s in sectors else s)
    known = set(st.multiselect("Tools you already use", tools, default=["SQL", "Excel"]))
    k = st.slider("Maximum new tools", 1, 3, 3)
    st.caption("Each tool costs one slot. Time and difficulty vary. Only tools detected in this dataset are available.")
ads = [r[2] for r in subset if sector == "All industries" or sector in r[3]]
nodes, edges = graph(ads)
before, gaps, methods = portfolios(ads, known, k)
st.caption(f"{role.upper()}   /   {len(ads)} ADS WITH TRACKED TOOLS")
st.title("Compare ranking methods")
st.write("Compare approaches for seven occupations. Choose a role in the sidebar, or open Research results for tests across employers.")
if len(ads) < 30:
    st.warning("Fewer than 30 ads match. A single employer could drive this result. Try a broader filter.")
plan, network, study = st.tabs(["Your shortlist", "Skill graph", "Research results"])
with plan:
    strategy = st.radio("Shortlist strategy", ["Coverage", "Light prior"], horizontal=True)
    methods.update(alternatives(ads, known, k))
    if strategy == "Light prior":
        st.caption("Experimental. Each complete match earns one point, plus 0.1 per ad mentioning each proposed tool. This can trade complete matches for wider demand.")
    choice = set(methods[strategy])
    n = gain(gaps, choice)
    # Remove spare slots if a smaller set yields the same score.
    if strategy == 'Coverage':
        choice = set().union(*(g for g in gaps if g <= choice))
    with st.container(border=True):
        if choice:
            st.caption("HIGHEST COVERAGE IN THIS SAMPLE  /  UNORDERED" if strategy == "Coverage" else "COVERAGE WITH DEMAND WEIGHTING  /  UNORDERED")
            if not n:
                st.warning("This set adds no complete matches. Check the Coverage strategy.")
            st.header(" + ".join(sorted(choice)))
        else:
            st.info("No additional set of mentions can be covered within this budget. Try another role or change your inputs.")
        a, b, c = st.columns(3)
        a.metric("Already covered", f"{before} / {len(ads)}")
        b.metric("With shortlist", f"{before+n} / {len(ads)}")
        c.metric("Additional ads", f"+{n}")
        st.progress((before+n)/len(ads))
        st.caption("An ad counts when every tracked tool it mentions is in your combined set. Other skills and experience are outside this calculation.")
    if n:
        st.subheader("What did the shortlist add?")
        st.table([{"Previously missing": " + ".join(sorted(g)), "Additional ads": v}
                  for g, v in gaps.most_common() if g <= choice])
    st.subheader("Compare strategies")
    st.table([{"Strategy": m, "Tools within budget": " + ".join(v) or "None",
               "Additional ads": gain(gaps, set(v))} for m,v in methods.items()])
    st.caption("Frequency picks common tools. Coverage tests every combination. Graph favors strong connections. Strategies use all available slots when possible. Coverage removes redundant tools from its shortlist. Light and Strong prior add 0.1 and 0.5 points per mention to complete matches. Fractional sums the fraction of each missing set covered. Balanced adds that sum to complete matches. Scores here reuse the same ads.")
with network:
    st.subheader("Which tools appear together?")
    focus = st.selectbox("Explore a tool", sorted(nodes), index=sorted(nodes).index(
        sorted(choice)[0] if choice else nodes.most_common(1)[0][0]))
    pairs = [(b if a == focus else a, v) for (a,b),v in edges.most_common() if focus in (a,b)][:8]
    st.write(f"{focus} appears in {nodes[focus]} of {len(ads)} ads. Each line shows the number of shared ads with a neighboring tool.")
    if pairs:
        dot = ['graph G { rankdir=LR; node [shape=box style="rounded,filled" fontname="Helvetica" color="#17665b" fontcolor="#153b36"];',
               f'"{focus}" [fillcolor="#ace4c9"];']
        for tool, count in pairs:
            color = "#ffe5a6" if tool in choice else "#edf5f1"
            dot += [f'"{tool}" [fillcolor="{color}"];',
                    f'"{focus}" -- "{tool}" [label=" {count} " color="#529981" penwidth={1+4*count/nodes[focus]}];']
        st.graphviz_chart(" ".join(dot)+"}")
        st.caption("Up to eight neighbors by count. Gold marks shortlisted neighbors. Shared mentions do not imply prerequisites.")
    else:
        st.info("No other tracked tool appears with this one.")
with study:
    st.subheader("How well did each strategy transfer?")
    st.write("Five employer folds across all industries. Each prediction used the other four folds. These fixed experiments are independent of your sidebar settings.")
    path = Path(__file__).with_name("comparison.csv")
    with path.open(encoding="utf8") as file:
        results = list(csv.DictReader(file))
    st.write("Across all 12 scenarios, Light prior gained 28 cases over frequency. Choosing a method inside each training split (Nested) gained eight. Both differences could be due to sampling variation.")
    with st.expander("Compare all scenarios"):
        totals = {m: sum(int(r["Gain"]) for r in results if r["Method"] == m) for m in [*methods,"Nested"]}
        st.table([{"Method": m, "Additional matches": v, "Difference vs frequency": v-totals["Frequency"]}
                  for m,v in sorted(totals.items(), key=lambda item:-item[1])])
        st.caption("1,500 ads evaluated 12 times each. Nested selects one strategy across profiles by inner employer folds. The approximate 95% employer bootstrap interval for its difference is -46 to +64. These are repeated cases, not distinct jobs.")
    profile = st.selectbox("Starting tools", sorted({r["Profile"] for r in results}), index=1)
    budget = st.radio("Experiment budget", [1,2,3], index=2, horizontal=True)
    table = []
    for target in roles:
        rows = [r for r in results if r["Role"] == target and r["Profile"] == profile and int(r["Budget"]) == budget]
        table.append({"Role": target, **{m: sum(int(r["Gain"]) for r in rows if r["Method"] == m) for m in [*methods, "Nested"]}})
    table.append({"Role":"All roles", **{m:sum(row[m] for row in table) for m in [*methods, "Nested"]}})
    st.table(table)
    st.caption("Additional ads covered out of 1,500 across all roles. The graph uses cosine similarity of tool mentions. No test of statistical significance or employment outcomes.")
    st.download_button("Download fold results", path.read_bytes(), "comparison.csv", "text/csv")

