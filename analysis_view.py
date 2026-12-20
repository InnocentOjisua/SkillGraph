"""Descriptive counts from the same prepared ads used by the planner."""
import json
from collections import Counter
from pathlib import Path
from html import escape
import streamlit as st
from engine import load, graph


SHORT = {
    "IT Services and IT Consulting": "IT services & consulting",
    "Financial Services": "Finance",
    "Software Development": "Software dev.",
    "Hospitals and Health Care": "Health care",
    "Staffing and Recruiting": "Staffing",
    "Data Infrastructure and Analytics": "Data infra. & analytics",
    "Business Consulting and Services": "Business consulting",
    "Information Technology & Services": "IT services",
}


def chart_html(pairs, total):
    peak = max(1, max(n for _,n in pairs))
    cells=[]
    for label,count in pairs:
        pct = count/total
        short = SHORT.get(label,label.replace(" and "," & "))
        detail = escape(f"{label} | {count} of {total} ads ({pct:.1%})")
        cells.append(f"""<div class="mi-cell" style="--h:{100*count/peak:.5f}%" tabindex="0" aria-label="{detail}">
        <div class="mi-track"><div class="mi-value"><strong>{count}</strong><span>{pct:.1%}</span></div><div class="mi-fill"></div></div>
        <div class="mi-name">{escape(short)}</div><div class="mi-tip">{detail}</div></div>""")
    return f'<div class="mi-wrap"><div class="mi-chart" style="--cols:{len(cells)};--small:{min(5,len(cells))}">'+''.join(cells)+'</div></div>'


def bars(pairs, total):
    if pairs:
        st.html(chart_html(pairs,total))
    else:
        st.info("No tools appear together in these ads.")


def render():
    original = load()
    expanded = json.loads(Path("model_v3.json").read_text(encoding="utf8"))["roles"]
    roles = sorted({r[0] for r in original} | set(expanded))
    st.html("""<style>
    [data-testid="stMainBlockContainer"]{padding-block:3.85rem .25rem}
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]{gap:7px}
    .mi-wrap{container-type:inline-size}
    .mi-chart{position:relative;display:grid;grid-template-columns:repeat(var(--cols),minmax(0,1fr));text-align:center;color:#13443e}
    .mi-cell{min-width:0;padding-top:38px}
    .mi-track{height:clamp(82px,calc(100dvh - 435px),200px);display:flex;align-items:flex-end;justify-content:center;position:relative;background:repeating-linear-gradient(to top,#d6e4de 0 1px, transparent 1px 33.33%)}
    .mi-value{position:absolute;bottom:var(--h);line-height:16px;font-variant-numeric:tabular-nums;padding-bottom:3px}
    .mi-value strong{display:block;font-size:15px}
    .mi-value span{font-size:12px;color:#466760}
    .mi-fill{background:#138372;width:min(62%,55px);height:var(--h);border-radius:5px 5px 0 0}
    .mi-name{font-size:12px;font-weight:550;line-height:14px;overflow-wrap:anywhere;padding:7px 2px 0;text-wrap:balance}
    .mi-tip{display:none;position:absolute;z-index:1;left:0;right:0;top:0;padding:6px;background:#103f3b;color:white;border-radius:8px;font-size:14px;pointer-events:none}
    .mi-cell:is(:hover,:focus) .mi-tip{display:block}
    .mi-cell:is(:hover,:focus) .mi-fill{background:#d48a23}
    @container(max-width:610px){.mi-chart{grid-template-columns:repeat(var(--small),minmax(0,1fr));row-gap:12px}.mi-track{height:95px}}
    </style>""")
    title,selector=st.columns([1,1],vertical_alignment="center")
    title.subheader("Market Insights")
    previous = st.session_state.get("last_analysis_role","Data Analyst")
    roles = ["Data Analyst"] + [r for r in roles if r!="Data Analyst"]
    role = selector.selectbox("Choose a job", roles, label_visibility="collapsed", index=roles.index(previous), key="analysis_job")
    st.session_state.last_analysis_role = role
    sectors = Counter()
    if role in expanded:
        ads = [tools for tools,_ in expanded[role]["rows"]]
        source = "Expanded study. Employers reserved for testing are excluded."
    else:
        ads = [tools for name,_,tools,_ in original if name==role]
        sectors.update(s for name,_,_,labels in original if name==role for s in labels)
        source = "Original seven-role study."
    total = len(ads)
    tools, pairs = graph(ads)
    top, count = tools.most_common(1)[0]
    leaders = sorted(t for t,n in tools.items() if n==count)
    subject = f"**{top}** appeared" if len(leaders)==1 else f"**{', '.join(leaders)}** tied for first. Each appeared"
    st.markdown(f"April 2024 | {subject} in **{count} of {total} ads** ({count/total:.1%}).")
    if total < 30:
        st.warning("This sample has fewer than 30 ads. A single employer can strongly affect the results.")
    titles = ["Top tools","Tool pairs","Tools per ad"]
    if sectors:
        titles.append("Industries")
    tabs=st.tabs(titles)
    with tabs[0]:
        bars(tools.most_common(10),total)
        st.caption("An ad can mention several tools. Each tool counts once per ad.")
    with tabs[1]:
        bars([(" + ".join(pair),n) for pair,n in pairs.most_common(10)],total)
        st.caption("Each bar shows the share of ads that mention both tools.")
    with tabs[2]:
        sizes = Counter(min(len(a),5) for a in ads)
        bars([(f"{n} tools" if n>1 else "1 tool",sizes[n]) for n in range(1,5)]+[("5+ tools",sizes[5])],total)
    if sectors:
        with tabs[3]:
            bars(sectors.most_common(10),total)
            st.caption("An ad can have several industry labels or none.")
    st.caption(source+" Only ads with detected tools are counted.")

