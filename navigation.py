"""Navigation shared by the planner, market charts and validation studies."""
import csv
import json
from pathlib import Path

import streamlit as st
from planner import brand


def go(page):
    if page == "home":
        st.session_state.show_plan = False
        page = "planner"
    st.session_state.destination = page


def navigation():
    page = st.session_state.get("destination", "planner")
    has_plan = st.session_state.get("show_plan", False)
    st.html("""<style>
    [data-testid="stMainBlockContainer"]{padding-top:4rem}
    .st-key-navigation{position:sticky;top:3.75rem;z-index:50;background:#FCFBF7;
      border-bottom:1px solid #dce7e2;padding-bottom:5px}
    .st-key-navigation button{color:#0c574e;border-color:#b4d2ca;padding-inline:10px}
    .st-key-navigation button[kind="primary"]{color:white}
    @media(max-width:620px){.st-key-navigation button p{font-size:13px}
      .st-key-navigation button{padding-inline:6px}.st-key-navigation{position:static}}
    </style>""")
    with st.container(key="navigation",horizontal=True,horizontal_alignment="distribute",vertical_alignment="center",gap="small"):
        if page=="planner" and not has_plan:
            with st.container(width=163):
                brand()
        else:
            st.button("Home",icon=":material/home:",key="home",help="Edit your saved answers in Career Planner",on_click=go,args=("home",))
        if page!="planner" and has_plan:
            st.button("Back to my plan",key="return_plan",on_click=go,args=("planner",))
        if page!="market":
            st.button("Market Insights",key="market_link",on_click=go,args=("market",))
        if page!="research":
            st.button("Research & Validation",key="research_link",on_click=go,args=("research",))
    return page


def overview():
    report=json.loads(Path("summary_v3.json").read_text(encoding="utf8"))
    numbers=report["totals"]
    st.html("""<style>
    [data-testid="stMainBlockContainer"]{padding-bottom:0.25rem}
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]{gap:9px}
    </style>""")
    with Path("holdout.csv").open(encoding="utf8") as f:
        contribution=sum(int(row["Gain"])*(1 if row["Method"]=="Full coverage" else -1)
                         for row in csv.DictReader(f) if row["Role"]=="Software Engineer"
                         and row["Method"] in ("Full coverage","Frequency"))
    st.subheader("Research & Validation")
    st.write("**How reliable are the suggestions?** We tested the planner on ads from employers left out of training.")
    results,method,limits=st.tabs(["Results","How we tested","Limitations"])
    with results:
        diff,low,high=report["secondary"]
        st.html(f"""
        <section style="display:grid;gap:12px;line-height:1.45">
          <div style="border-radius:14px;padding:15px 20px;background:#103f3b;color:#fff">
            <strong style="display:block;font-size:clamp(17px,2vw,21px);line-height:1.3;color:#fff1cd;margin-bottom:6px">
              {numbers['Full coverage']:,} matches for the planner &nbsp;&middot;&nbsp; {numbers['Frequency']:,} for popular tools
            </strong>
            <div>The planner added {diff} more matches. Software Engineer accounted for {contribution} of them.</div>
          </div>
          <div style="font-size:14px;color:#49635f">We tested {report['eligible']} ads in 12 scenarios each. A match means the suggested tools filled all the gaps we found in an ad.</div>
        </section>""")
    with method:
        st.write(f"We reserved {report['test_total']} ads for testing. Of those, {report['eligible']} mentioned tracked tools across {report['test_groups']} employer groups. We tried four starting profiles with one, two and three new tools.")
        st.write("A match counts when the new tools complete an ad’s list of detected tools. The planner checks combinations. The popularity method picks the most frequently mentioned tools.")
    with limits:
        st.write("These are April 2024 job ads. Some tools are optional, and the extraction rules can miss or misread names. No hiring outcomes were recorded.")
        st.write(f"The gain varied by occupation. Our estimated 95% interval was {low} to {high} extra matches. Without Software Engineer, the advantage was uncertain.")
        st.caption("The planner checks combinations. Adding text features to a separate ranking model showed no clear advantage.")
    st.markdown("**Detailed experiments**")
    a,b=st.columns(2)
    a.button("Compare ranking methods",width="stretch",key="methods",on_click=go,args=("methods",))
    b.button("Test on unseen employers",width="stretch",key="holdout",on_click=go,args=("holdout",))

