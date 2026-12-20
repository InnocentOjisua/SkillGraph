"""One decision surface for both historical cohorts."""
import json
import base64
from collections import Counter
from pathlib import Path
from html import escape
import streamlit as st
from engine import load, portfolios


def names(items):
    return " + ".join(sorted(items)) or "None"


def explain(ads, known, k):
    before, gaps, methods = portfolios(ads, known, k)
    complete = {g:n for g,n in gaps.most_common() if g <= set(methods["Coverage"])}
    chosen = set().union(*complete)
    popular = set(methods["Frequency"])
    counts = Counter(t for ad in ads for t in ad)
    evidence = []
    for t in sorted(chosen):
        solo = complete.get(frozenset([t]), 0)
        joint = sum(n for g,n in complete.items() if t in g and len(g)>1)
        evidence.append((t,counts[t],solo,joint))
    return dict(before=before, chosen=chosen, extra=sum(complete.values()),
                popular=popular, baseline=sum(n for g,n in gaps.items() if g<=popular),
                evidence=evidence, complete=complete, unobserved=known-counts.keys())


def make_report(role, source, sector, known, k, total, res):
    lines = ["# SkillGraph · "+role, "", source, "Industry filter — "+sector,
             "Starting tools — "+names(known), f"Maximum additions — {k}",
             "", "## Suggested set", names(res["chosen"]),
             f"Coverage changes from {res['before']} to {res['before']+res['extra']} of {total} ads.",
             f"Popularity selects {names(res['popular'])} and adds {res['baseline']} matches.",
             "", "## Evidence behind the set"]
    if res["unobserved"]:
        lines.insert(5,"No detected mentions in this sample - "+names(res["unobserved"])+". These tools do not change the counts.")
    if total<30:
        lines.insert(3,f"Small sample of {total} ads. One employer can strongly affect the result.")
    for t, freq, solo, joint in res["evidence"]:
        lines.append(f"- {t} appears in {freq} ads. It completes {solo} alone and participates in {joint} joint matches.")
    lines += ["", "## Newly covered ads by exact missing set"]
    lines.extend(f"- {names(g)} — {n}" for g,n in res["complete"].items())
    lines.extend(["","Joint counts overlap across tools. Each exact missing set counts once.",
        "We chose the tools that match the most ads in this sample. Other combinations may work just as well.",
        "Mentions may be optional or misclassified. This is an unordered set, with no estimate of study time or hiring probability."])
    return "\n\n".join(lines)


def related_counts(ads, focus, cutoff):
    counts=Counter(t for ad in ads if focus in ad for t in set(ad) if t!=focus)
    return [(t,n) for t,n in sorted(counts.items(),key=lambda x:(-x[1],x[0]))
            if n>=cutoff][:8]


def network(ads, known, chosen):
    nodes=Counter(t for ad in ads for t in ad)
    options=sorted(nodes,key=lambda t:(t not in chosen,-nodes[t],t))
    a,b=st.columns(2)
    focus=a.selectbox("Choose a tool",options)
    cutoff=b.selectbox("Minimum shared ads",[1,2,5,10,20])
    pairs=related_counts(ads,focus,cutoff)
    if not pairs:
        st.info("No other tools appear that often with this one. Try a lower minimum or another tool.")
        return
    peak=pairs[0][1]
    columns=[]
    for tool,count in pairs:
        status="Already known" if tool in known else "Suggested" if tool in chosen else ""
        tip=f"{count} of {nodes[focus]} ads mentioning {focus} also mention {tool}."
        if status:
            tip+=" "+status+"."
        columns.append(f"""<div class="sg-col" title="{escape(tip)}">
        <span class="sg-tool">{escape(tool)}</span>
        <div class="sg-track"><div class="sg-bar" style="--amount:{100*count/peak:.4f}%"></div></div>
        <b class="sg-count" style="--amount:{100*count/peak:.4f}%">{count}</b></div>""")
    st.html(f"""<style>
    .sg-chart{{container-type:inline-size;color:#123e39}}
    .sg-chart-title{{font-size:14px;line-height:20px;margin:0 0 4px}}
    .sg-columns{{display:flex;justify-content:center;gap:5px;padding-top:22px}}
    .sg-col{{position:relative;flex:1 1 0;min-width:0;max-width:170px;text-align:center}}
    .sg-track{{height:clamp(72px,calc(100dvh - 450px),155px);display:flex;align-items:end;justify-content:center;
    background:repeating-linear-gradient(to top,#d9e7e1 0 1px,transparent 1px 33.33%)}}
    .sg-bar{{background:#148275;width:min(66%,54px);height:var(--amount);border-radius:5px 5px 0 0}}
    .sg-count{{position:absolute;bottom:var(--amount);left:0;width:100%;font-size:14px;line-height:20px}}
    .sg-tool{{position:absolute;top:100%;left:0;width:100%;padding-top:5px;font-size:13px;line-height:16px;overflow-wrap:anywhere}}
    .sg-col:hover .sg-bar{{background:#0c483f}}
    .sg-columns{{padding-bottom:37px}}
    @container (max-width:620px){{
      .sg-columns{{display:grid;padding:6px 0;gap:8px;grid-template-columns:1fr}}
      .sg-col{{display:grid;grid-template-columns:105px 1fr 30px;gap:6px;align-items:center;max-width:none;text-align:left}}
      .sg-tool,.sg-count{{position:static;padding:0}}
      .sg-count{{text-align:right}}
      .sg-track{{height:12px;justify-content:start;background:#e0ece7;border-radius:3px}}
      .sg-bar{{height:100%;width:var(--amount);border-radius:3px}}
    }}
    </style><section class="sg-chart">
    <div class="sg-chart-title">Of the <b>{nodes[focus]} {"ads" if nodes[focus]!=1 else "ad"}</b> mentioning <b>{escape(focus)}</b>, how many also mention each tool?</div>
    <div class="sg-columns">{''.join(columns)}</div></section>""")


def artwork(markup):
    start = markup.index("<svg")
    end = markup.index("</svg>")+6
    svg = markup[start:end].replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ')
    payload = base64.b64encode(svg.encode()).decode()
    st.html(markup[:start] + f'<img style="max-width:100%" alt="" src="data:image/svg+xml;base64,{payload}">' + markup[end:])


def brand():
    artwork("""
    <style>
    .sg-brand{display:flex;align-items:center;gap:11px;font-size:24px;font-weight:750;letter-spacing:-.9px}
    .sg-brand img{width:37px;height:37px}.sg-tag{margin-left:auto;font:600 12px monospace;letter-spacing:1.5px;color:#42685f}
    .sg-hero{background:linear-gradient(112deg,#0a3835,#10534c);position:relative;isolation:isolate;
      overflow:hidden;border-radius:20px;padding:clamp(22px,3vw,30px);color:#fff}
    .sg-hero h1{color:#fff9e8;font-size:clamp(32px,3vw,39px);line-height:1.05;letter-spacing:-.045em;margin:0!important;padding:0 0 16px!important}
    .sg-hero .intro{font-size:clamp(15px,1.2vw,16px);line-height:1.5;max-width:53ch;color:#e0f3eb}
    .sg-hero .copy{width:67%}
    .sg-hero img{position:absolute;right:0;top:0;height:100%;width:39%;object-fit:cover;z-index:-1}
    .sg-kicker{font:600 12px monospace;letter-spacing:2px;color:#a8edcb;margin-bottom:15px}
    .st-key-questions{background:#fff;border-radius:18px;padding:clamp(16px,2vw,34px);border:1px solid #cfdfd8}
    .st-key-questions label p{font-size:16px;font-weight:550}
    .st-key-generate button{min-height:48px;border-radius:11px}
    [data-testid="stMainBlockContainer"]{margin-inline:auto}
    @media(min-width:761px) and (max-height:680px){
      [data-testid="stMainBlockContainer"]{padding-top:3.9rem;padding-bottom:1rem}
      .sg-hero{padding:18px 24px}
      .sg-hero h1{font-size:34px;padding-bottom:10px!important}
      .sg-kicker{margin-bottom:9px}
      .st-key-questions{padding:16px 22px}
    }
    @media(min-width:761px) and (max-height:730px){
      [data-testid="stMainBlockContainer"]:has(.st-key-questions){padding-block:3.85rem .25rem}
      [data-testid="stMainBlockContainer"]:has(.st-key-questions) [data-testid="stVerticalBlock"]{gap:8px}
      .sg-hero{padding:13px 22px}
      .sg-hero h1{font-size:32px;padding-bottom:6px!important}
      .sg-kicker{margin-bottom:5px}
      .sg-hero .intro{line-height:1.3}
      .st-key-questions{padding:11px 18px}
      .st-key-generate button{min-height:41px}
    }
    @media(max-width:760px){
      .sg-hero .copy{width:100%}.sg-hero img{opacity:.13;width:100%}
      .sg-tag{font-size:10px;letter-spacing:.5px}.sg-hero h1{font-size:34px}
    }
    </style>
    <div class="sg-brand"><svg viewBox="0 0 40 40" width="37" height="37" aria-hidden="true">
    <rect width="40" height="40" rx="11" fill="#0b4942"/>
    <path stroke="#aeefd0" stroke-width="2" fill="none" d="M10 26L19 11L30 22L10 26"/>
    <g fill="#aff6ce"><circle cx="10" cy="26" r="4"/><circle cx="19" cy="11" r="4"/></g>
    <circle cx="30" cy="22" r="4" fill="#ffdb91"/></svg>SkillGraph</div>
    """)


def welcome():
    artwork("""
    <section class="sg-hero">
    <div class="copy"><div class="sg-kicker">CAREER PLANNER</div>
    <h1>What should I learn next?</h1>
    <div class="intro">Choose a job and add the tools you know.</div></div>
    <svg viewBox="0 0 440 240" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
    <defs><pattern id="sgDots" width="17" height="17" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1" fill="#80c7b5" opacity=".32"/></pattern></defs>
    <rect width="440" height="240" fill="url(#sgDots)"/>
    <g stroke="#81d9bd" fill="none" opacity=".4">
    <path d="M12 169L95 146L134 46L225 116L95 146L175 207L225 116L293 185L175 207L134 46L293 185L383 126L225 116L325 50L383 126L454 59M325 50L293 185L416 250M134 46L212 -10L325 50L450 11M95 146L75 256M383 126L454 160"/>
    <circle cx="225" cy="116" r="90" opacity=".5"/><circle cx="225" cy="116" r="69" stroke-dasharray="3 6"/>
    </g><path stroke="#bcf7d6" stroke-width="2" fill="none" d="M95 146L225 116L325 50M134 46L225 116L293 185"/>
    <g fill="#a3f3d0" stroke="#216558" stroke-width="5"><circle cx="95" cy="146" r="9"/>
    <circle cx="134" cy="46" r="11"/><circle cx="325" cy="50" r="12"/><circle cx="293" cy="185" r="10"/>
    <circle cx="175" cy="207" r="7"/><circle cx="383" cy="126" r="7"/></g>
    <circle cx="225" cy="116" r="28" fill="#ffdc90" opacity=".16"/>
    <circle cx="225" cy="116" r="16" fill="#ffdc90" stroke="#fff4cb" stroke-width="2"/>
    </svg></section>
    """)


def render():
    original = load()
    expanded = json.loads(Path("model_v3.json").read_text())["roles"]
    roles = sorted({r[0] for r in original}|set(expanded))
    all_tools = sorted({t for item in expanded.values() for a,_ in item["rows"] for t in a}
                       | {t for _,_,a,_ in original for t in a})
    saved=st.session_state.get("profile", {})
    with st.container():
        if not st.session_state.get("show_plan",False):
            welcome()
            with st.container(key="questions"):
                left,right=st.columns([2,3],gap="small")
                role=left.selectbox("Which job interests you?",roles,
                                  index=roles.index(saved["role"]) if saved.get("role") else None,
                                  placeholder="Choose a job",key="target_role")
                rows=[r for r in original if r[0]==role]
                sector="All industries"
                if rows:
                    sectors=[sector]+sorted({s for r in rows for s in r[3]})
                    sector=left.selectbox("Industry (optional)",sectors,
                        index=sectors.index(saved["sector"]) if saved.get("role")==role else 0,key="industry_"+role)
                known=right.multiselect("Which tools do you already use?",all_tools,default=saved.get("known",[]),
                    placeholder="Type a tool name, or leave this blank",key="known_tools")
                if rows:
                    limit,action=right,st
                else:
                    limit,action=st.columns(2,gap="medium",vertical_alignment="bottom")
                k=limit.radio("How many new tools could you learn?",[1,2,3],
                           index=saved.get("k",2)-1,horizontal=True,key="tool_limit")
                st.session_state.profile=dict(role=role,known=known,k=k,sector=sector)
                if action.button("Show my recommendations",type="primary",width="stretch",key="generate"):
                    if role is None:
                        st.warning("Choose a job first.")
                    else:
                        st.session_state.show_plan=True
                        st.rerun()
            st.caption("Based on historical LinkedIn job ads from April 2024. Some tools may be optional.")
        else:
            role,known,k,sector=saved["role"],set(saved["known"]),saved["k"],saved["sector"]
            if role in expanded:
                ads=[a for a,_ in expanded[role]["rows"]]
                source="April 2024 | Expanded study"
            else:
                ads=[a for job,_,a,sectors in original if job==role and (sector=="All industries" or sector in sectors)]
                source="April 2024 | Original study"
            show_results(role,source,sector,known,k,ads)


def join_tools(items,ordered=False):
    tools=list(items) if ordered else sorted(items)
    if len(tools)<2:
        return "".join(tools)
    return ", ".join(tools[:-1])+" and "+tools[-1]


def reason(result):
    n=result["extra"]
    if len(result["complete"])==1:
        if len(result["chosen"])==1:
            return f"This was the only tool you were missing in {n} {'ad' if n==1 else 'ads'}."
        return f"These were the only tools missing from your list in {n} {'ad' if n==1 else 'ads'}."
    if len(result["chosen"])==2 and all(len(g)==1 for g in result["complete"]):
        a,b=result["evidence"]
        return f"{a[0]} was the only tool you were missing in {a[2]} {'ad' if a[2]==1 else 'ads'}. {b[0]} was the only one missing in {b[2]} more."
    return f"With these, you would know every tool we found in {n} more job ads."


def show_results(role,source,sector,known,k,ads):
    r=explain(ads,known,k)
    chosen=r["chosen"]
    n=r["extra"]
    total=len(ads)
    report=make_report(role,source,sector,known,k,total,r).replace("\n## ","\n").removeprefix("# ")
    st.html("""<style>
    [data-testid="stMainBlockContainer"]{padding-block:3.85rem 0.25rem}
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]{gap:.45rem}
    .sg-details{font-size:14px;line-height:1.45;color:#45625d;overflow-wrap:anywhere}
    .sg-details strong{color:#123e39}
    .sg-plan{display:grid;grid-template-columns:1fr 1.1fr;gap:12px;align-items:stretch}
    .sg-pick,.sg-reasons{border-radius:15px;padding:15px 17px;font-size:14px;line-height:1.4}
    .sg-pick{background:#103f3b;color:white}
    .sg-pick b{font-size:11px;letter-spacing:1.5px;color:#b0e5cf}
    .sg-pick strong{display:block;color:#fff1cd;font:normal 27px/1.13 Georgia;margin:7px 0;overflow-wrap:anywhere}
    .sg-reasons{border:1px solid #ccded7;background:white}
    .sg-row{display:flex;justify-content:space-between;padding:4px 0;gap:6px;border-bottom:1px solid #e3ede8}
    .sg-row span:last-child{white-space:nowrap;color:#176356}
    .sg-note{margin-top:7px;font-size:13px}
    .sg-caution{background:#fff1d3;color:#73460b;border-radius:8px;font-size:14px;padding:7px 12px;margin-top:9px}
    .sg-next:not(:empty){display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px;padding:12px 0;border-bottom:1px solid #d9e3dd}
    .sg-pick strong{font-size:32px}
    .sg-pick{font-size:16px;padding:19px 22px}
    .sg-fine{color:#48665f;font-size:13px;line-height:1.35;margin-top:8px}
    @media(max-width:600px){.sg-plan{grid-template-columns:1fr;gap:7px}.sg-pick,.sg-reasons{padding:12px}}
    </style>""")
    with st.container(horizontal=True,horizontal_alignment="distribute",vertical_alignment="center"):
        st.subheader(role,width="content")
        with st.container(horizontal=True,width="content",gap="small"):
            st.button("Edit my answers",key="edit",on_click=st.session_state.update,args=({"show_plan":False},))
            st.download_button("Download my plan",report,"SkillGraph-"+role.replace(" ","-")+".txt","text/plain",type="primary")
    plan, explore, evidence = st.tabs(["My plan", "Related tools", "How we chose"])
    with plan:
        heading="What to learn next"
        headline=join_tools(chosen)
        other=Counter(t for ad in ads for t in ad if t not in known|chosen)
        if chosen:
            line=reason(r)
        elif r["before"]==total:
            heading="Your tools"
            headline="You already cover all the tools we found."
            line="Try another job to see what else you could learn."
        else:
            heading="Your tools"
            headline="No new match yet"
            line="Try increasing the number of tools you can learn." if k<3 else "Try another job or review the tools you know."
        note=(f"Only {total} job {'ad' if total==1 else 'ads'} to compare. Treat this as a starting point." if total<30
              else f"Based on the tools we found in {total} job ads from April 2024. Some may be optional.")
        field=escape(sector)+" &middot; " if sector!="All industries" else ""
        more=join_tools([name for name,_ in other.most_common(2)],ordered=True)
        secondary=(f'<span>Other tools in these ads</span><b>{escape(more)}</b>' if more and all(v>=2 for _,v in other.most_common(2)) else "")
        st.markdown(f"""<section class="sg-pick">
        <b>{heading.upper()}</b><strong>{escape(headline)}</strong>{escape(line)}</section>
        <div class="sg-next">{secondary}</div>
        <div class="{'sg-caution' if total<30 else 'sg-fine'}">{field}{note}</div>""",unsafe_allow_html=True)
    with explore:
        network(ads, known, chosen)
    with evidence:
        st.write(f"**Your tools**  {', '.join(sorted(known)) or 'None selected'}")
        st.write(f"We tried sets of up to {k} new {'tool' if k==1 else 'tools'} and picked one that covers all the tools in the most ads.")
        if chosen:
            st.html(''.join(f'<div class="sg-row"><span>{escape(t)}</span><span>In {freq} of {total} ads</span></div>' for t,freq,_,_ in r["evidence"]))
        st.write(f"With your current tools, you cover every tool we found in **{r['before']}** ads. With the suggested tools, that becomes **{r['before']+n}**.")
        if r["unobserved"]:
            missing=sorted(r["unobserved"])
            short=", ".join(missing[:4])+(f" and {len(missing)-4} more" if len(missing)>4 else "")
            st.caption(f"We didn't find {short} in this sample. We only check a limited list of tools.")
        st.caption("Some tools are optional. A tool match does not mean you meet every job requirement.")
